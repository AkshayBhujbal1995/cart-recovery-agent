import os
import argparse
import asyncio
import pandas as pd
import requests
import json
import re
from datetime import datetime
from urllib.parse import urljoin
from dotenv import load_dotenv
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import mlflow
import mlflow.pyfunc
import mlflow.data
from mlflow.entities import ViewType

# Enable tracing (GenAI Task)
mlflow.tracing.enable()

# Define your experiment
mlflow.set_experiment("cart_recovery_agent")

# --- 5️⃣ Prompt Management (GenAI Task) ---
PROMPT_NAME = "cart_recovery_v" + datetime.now().strftime("%Y%m%d")
try:
    SYSTEM_PROMPT_PATH = PROJECT_ROOT / "prompts" / "vapi_system_prompt.txt"
    if SYSTEM_PROMPT_PATH.exists():
        with open(SYSTEM_PROMPT_PATH, "r", encoding="utf-8") as f:
            PROMPT_TEMPLATE = f.read()
        
        # Register the prompt template in MLflow
        mlflow.genai.register_prompt(
            name="cart_recovery_v1",
            template=PROMPT_TEMPLATE
        )
        print(f"✅ Prompt template 'cart_recovery_v1' registered/updated in MLflow.")
except Exception as e:
    print(f"⚠️ Prompt Management setup failed: {e}")

# -----------------------------
# Load ENV from config/.env
# -----------------------------
import sys
from pathlib import Path

# Get project root (parent of src/)
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Load .env from config directory
load_dotenv(PROJECT_ROOT / "config" / ".env")
# CLI args
parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('--dry', action='store_true', help='Dry run: do not send SMS/emails or make calls')
args, _ = parser.parse_known_args()
DRY_RUN = bool(args.dry)

VAPI_API_KEY = os.getenv("VAPI_API_KEY")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
ASSISTANT_ID = os.getenv("ASSISTANT_ID")

# Twilio Credentials
TWILIO_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_FROM = os.getenv("TWILIO_FROM_NUMBER")

if not DRY_RUN and not all([VAPI_API_KEY, PHONE_NUMBER_ID, ASSISTANT_ID, TWILIO_SID, TWILIO_TOKEN, TWILIO_FROM]):
    print("❌ ERROR: Missing environmental variables. Please check your .env file for Vapi and Twilio keys.")
    exit(1)

VAPI_URL = "https://api.vapi.ai/call"
TWILIO_URL = f"https://api.twilio.com/2010-04-01/Accounts/{TWILIO_SID}/Messages.json"

HEADERS = {
    "Authorization": f"Bearer {VAPI_API_KEY}",
    "Content-Type": "application/json"
}

# -----------------------------
# SMTP / Email settings (optional)
# -----------------------------
SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")
SMTP_FROM = os.getenv("SMTP_FROM", "info@curtisanddunne.com")

USE_SMTP = bool(SMTP_HOST and SMTP_USER and SMTP_PASS)

# -----------------------------
# Files - use paths relative to project root
# -----------------------------
INPUT_FILE = PROJECT_ROOT / "data" / "input.csv"
OUTPUT_FILE = PROJECT_ROOT / "data" / "output.csv"

COLUMNS = [
    "ID", "customerName", "phone", "callStatus", "smsSent", "timestamp", "callId", 
    "duration", "sentiment", "emotion", "primary_intent", "objections", 
    "buying_signals", "lead_score", "lead_category", "interest", "abandonment_reason", 
    "delivery_method", "gathered_email", "discount_percentage", 
    "callbackRequested", "callbackMinutes", "compliance_consent", 
    "follow_up_action", "timezone", "checkoutLink", "summary", "transcript"
]

if not os.path.exists(OUTPUT_FILE):
    pd.DataFrame(columns=COLUMNS).to_csv(OUTPUT_FILE, index=False)

# -----------------------------
# Load store knowledge snippet (used for verification by the assistant)
# -----------------------------
KB_FILE = PROJECT_ROOT / "knowledge_base" / "store_knowledge_v1.txt"
KB_SNIPPET = ""
if os.path.exists(KB_FILE):
    try:
        with open(KB_FILE, "r", encoding="utf-8") as f:
            KB_SNIPPET = f.read()
            if len(KB_SNIPPET) > 3000:
                KB_SNIPPET = KB_SNIPPET[:3000] + "\n\n...(truncated)"
    except Exception as e:
        print(f"⚠️ Could not read {KB_FILE}: {e}")

# -----------------------------
# Load products CSV / kb_products.json and build a name->url lookup
# -----------------------------
PRODUCTS_CSV = PROJECT_ROOT / "knowledge_base" / "products.csv"
PRODUCTS_LOOKUP = {}
KB_PRODUCTS = []
KB_PRODUCTS_SNIPPET = ""
if (PROJECT_ROOT / "knowledge_base" / "kb_products.json").exists():
    try:
        with open(PROJECT_ROOT / "knowledge_base" / "kb_products.json", "r", encoding="utf-8") as f:
            KB_PRODUCTS = json.load(f)
            # build a small snippet for assistantOverrides
            try:
                KB_PRODUCTS_SNIPPET = json.dumps(KB_PRODUCTS[:20], ensure_ascii=False)
            except Exception:
                KB_PRODUCTS_SNIPPET = ""
            # also populate lookup from json items
            for item in KB_PRODUCTS:
                name = (item.get('name') or item.get('title') or '')
                url = item.get('url') or item.get('link') or item.get('product_url')
                if name and url:
                    PRODUCTS_LOOKUP[name.strip().lower()] = url
    except Exception as e:
        print(f"⚠️ Could not read kb_products.json: {e}")

if os.path.exists(PRODUCTS_CSV):
    try:
        dfp = pd.read_csv(PRODUCTS_CSV, dtype=str).fillna("")
        for _, r in dfp.iterrows():
            name = (r.get('name') or r.get('title') or r.get('product_name') or '').strip()
            url = (r.get('url') or r.get('link') or r.get('product_url') or '').strip()
            if name and url:
                PRODUCTS_LOOKUP[name.lower()] = url
    except Exception as e:
        print(f"⚠️ Could not read {PRODUCTS_CSV}: {e}")

# -----------------------------
# Load kb_products (generated by build_kb_products.py)
# -----------------------------
KB_PRODUCTS_FILE = PROJECT_ROOT / "knowledge_base" / "kb_products_small.json" if (PROJECT_ROOT / "knowledge_base" / "kb_products_small.json").exists() else PROJECT_ROOT / "knowledge_base" / "kb_products.json"
KB_PRODUCTS = []
KB_PRODUCTS_SNIPPET = ""
if KB_PRODUCTS_FILE.exists():
    try:
        with open(KB_PRODUCTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            KB_PRODUCTS = data.get("products", []) if isinstance(data, dict) else data
            # keep snippet small for payloads
            try:
                KB_PRODUCTS_SNIPPET = json.dumps(KB_PRODUCTS[:30], ensure_ascii=False)
            except Exception:
                KB_PRODUCTS_SNIPPET = json.dumps(KB_PRODUCTS)[:2000]
    except Exception as e:
        print(f"⚠️ Could not read {KB_PRODUCTS_FILE}: {e}")

# -----------------------------
# Helper: Send SMS (Twilio)
# -----------------------------
@mlflow.trace(name="Send SMS")
def send_sms(to_number, message):
    if DRY_RUN:
        print(f"[DRY] SMS to {to_number}: {message}")
        return True
    try:
        print(f"📡 Sending SMS to {to_number}...")
        resp = requests.post(
            TWILIO_URL,
            data={
                "To": to_number,
                "From": TWILIO_FROM,
                "Body": message
            },
            auth=(TWILIO_SID, TWILIO_TOKEN)
        )
        if resp.status_code in [200, 201]:
            print(f"✅ SMS sent successfully to {to_number}!")
            return True
        else:
            print(f"❌ Twilio SMS failed: {resp.status_code} - {resp.text}")
            return False
    except Exception as e:
        print(f"⚠️ Error sending SMS: {e}")
        return False


@mlflow.trace(name="Send Email")
def send_email(to_email, subject, html_body, plain_body=None):
    if DRY_RUN:
        print(f"[DRY] Email to {to_email} - Subject: {subject}\nHTML:\n{html_body}")
        return True
    if not USE_SMTP:
        print("⚠️ SMTP not configured; skipping email send.")
        return False
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = SMTP_FROM
        msg["To"] = to_email
        if plain_body is None:
            plain_body = re.sub('<[^<]+?>', '', html_body)
        part1 = MIMEText(plain_body, "plain")
        part2 = MIMEText(html_body, "html")
        msg.attach(part1)
        msg.attach(part2)

        context = ssl.create_default_context()
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls(context=context)
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_FROM, to_email, msg.as_string())
        print(f"✅ Email sent to {to_email}")
        return True
    except Exception as e:
        print(f"⚠️ Error sending email to {to_email}: {e}")
        return False

# -----------------------------
# Helper: Price to Words (TTS Optimized)
# -----------------------------
def price_to_words(num):
    num = int(num)
    if num == 0: return "zero"
    
    units = ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    tens = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
    teens = ["ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]

    def convert_below_1000(n):
        res = ""
        if n >= 100:
            res += units[n // 100] + " hundred "
            n %= 100
        if n >= 10 and n <= 19:
            res += teens[n - 10]
        else:
            if n >= 20:
                res += tens[n // 10] + " "
                n %= 10
            if n > 0:
                res += units[n]
        return res.strip()

    words = ""
    if num >= 1000:
        words += convert_below_1000(num // 1000) + " thousand "
        num %= 1000
    
    words += convert_below_1000(num)
    return words.strip().replace("  ", " ")

# -----------------------------
# Helper: Time & Day Context
# -----------------------------
def get_time_of_day():
    hour = datetime.now().hour
    if 5 <= hour < 12: return "morning"
    elif 12 <= hour < 18: return "afternoon"
    elif 18 <= hour < 22: return "evening"
    else: return "night"

def is_weekend():
    # 5 is Saturday, 6 is Sunday
    return datetime.now().weekday() >= 5

# -----------------------------
# Helper: Log Results
# -----------------------------
def log_call_result(data):
    row = {col: data.get(col, "") for col in COLUMNS}
    pd.DataFrame([row]).to_csv(OUTPUT_FILE, mode="a", index=False, header=False)

# -----------------------------
# Logic: Poll Results & Trigger SMS
# -----------------------------
@mlflow.trace(name="Poll Call Results")
async def poll_call_results(call_id, row):
    print(f"📡 Polling results for call {call_id}...")
    while True:
        try:
            response = await asyncio.to_thread(requests.get, f"{VAPI_URL}/{call_id}", headers=HEADERS)
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") == "ended":
                analysis = data.get("analysis", {})
                structured_data = analysis.get("structuredData", {})
                
                delivery_status = "No Link Sent"
                dest = structured_data.get("delivery_method", "").lower()
                outcome = structured_data.get("call_outcome", "").lower()
                is_interested = str(structured_data.get("interest", "")).lower() == "yes"
                
                # Pre-generate checkout link for logging
                checkout_link = f"https://curtisdunne.com/checkout/{call_id[:8]}" 

                # ULTRA-STRICT AUTOMATION: Only send if customer EXPLICITLY requested SMS or said Yes
                if "sms" in dest or (is_interested and ("successful" in outcome or "answered" in outcome)):
                    name = row.get("customerName", "there")
                    discount = structured_data.get("discount_percentage", "10")
                    # Check for any product links suggested by the assistant
                    product_links = []
                    # single product fields
                    for key in ("product_url", "suggested_product_url", "selected_product_url", "product_link", "suggested_link"):
                        val = structured_data.get(key)
                        if val:
                            try:
                                # if it's a JSON list string, parse
                                if isinstance(val, str) and val.strip().startswith("["):
                                    import json as _json
                                    lst = _json.loads(val)
                                    for u in lst:
                                        if u and u not in product_links: product_links.append(u)
                                else:
                                    if val not in product_links:
                                        product_links.append(val)
                            except Exception:
                                if val not in product_links:
                                    product_links.append(val)
                    # multiple suggestions
                    sp = structured_data.get("suggested_products")
                    if sp:
                        try:
                            import json as _json
                            parsed = sp if isinstance(sp, list) else _json.loads(sp)
                            for item in parsed:
                                if isinstance(item, dict):
                                    u = item.get('url') or item.get('product_url') or item.get('link')
                                    if u and u not in product_links: product_links.append(u)
                                elif isinstance(item, str) and item not in product_links:
                                    product_links.append(item)
                        except Exception:
                            pass

                    # If assistant provided a combined checkout URL override, prefer it for combined purchases
                    combined_checkout = structured_data.get("combined_checkout_url") or structured_data.get("combined_checkout")
                    if combined_checkout:
                        checkout_link = combined_checkout

                    # Build a clean product summary and SMS message
                    # Attempt to extract product metadata from structured_data or suggested_products
                    product_name = structured_data.get('product_name') or structured_data.get('name')
                    product_price = structured_data.get('product_price') or structured_data.get('price')
                    product_size = structured_data.get('product_size') or structured_data.get('size')
                    product_desc = structured_data.get('product_description') or structured_data.get('description')

                    # If suggested_products provided as structured items, prefer that metadata
                    sp_meta = None
                    sp = structured_data.get('suggested_products')
                    if sp:
                        try:
                            import json as _json
                            parsed = sp if isinstance(sp, list) else _json.loads(sp)
                            if parsed:
                                first = parsed[0]
                                if isinstance(first, dict):
                                    sp_meta = first
                                    product_name = product_name or (first.get('name') or first.get('title'))
                                    product_price = product_price or first.get('price')
                                    product_size = product_size or first.get('sizes') or first.get('size')
                                    product_desc = product_desc or first.get('description')
                        except Exception:
                            pass

                    # Normalize product URLs to clean forms
                    clean_urls = []
                    for u in product_links:
                        if not u: continue
                        if u.startswith('/'):
                            u = urljoin('https://curtisdunne.com', u)
                        if u not in clean_urls:
                            clean_urls.append(u)

                    # Fallback: if no product URLs provided by assistant, try lookup by name from PRODUCTS_LOOKUP
                    if not clean_urls:
                        lookup_name = (product_name or '').strip().lower()
                        if lookup_name:
                            found = PRODUCTS_LOOKUP.get(lookup_name)
                            if not found:
                                # try substring match
                                for k, v in PRODUCTS_LOOKUP.items():
                                    if lookup_name in k:
                                        found = v
                                        break
                            if found:
                                clean_urls.append(found)

                    # Decide whether to include checkout link in the SMS: only if assistant indicated sending it
                    follow_action = str(structured_data.get('follow_up_action') or '').lower()
                    send_checkout_flag = False
                    if 'send_checkout' in follow_action or 'send_checkout_link' in follow_action or ('checkout' in follow_action and 'sms' in follow_action):
                        send_checkout_flag = True

                    # Compose product summary text
                    summary_parts = []
                    if product_name: summary_parts.append(product_name)
                    if product_price: summary_parts.append(str(product_price))
                    if product_size: summary_parts.append(f"Size(s): {product_size}")
                    if product_desc and not product_name:
                        summary_parts.append(product_desc)
                    product_summary = ", ".join(summary_parts)

                    # Build SMS
                    if product_summary:
                        msg = f"Hi {name}! Tina here — I found: {product_summary}."
                    else:
                        msg = f"Hi {name}! Tina here from Curtis & Dunne."

                    # Always include the unique checkout link
                    msg += f" Your unique checkout link: {checkout_link}."

                    # Include a short product page URL as a second link when available
                    if clean_urls:
                        msg += f" Product page: {clean_urls[0]}"

                    msg += " Thank you for shopping with Curtis & Dunne!"
                    if send_sms(row.get("phone"), msg):
                        delivery_status = "Sent (SMS)"
                    else:
                        delivery_status = "Failed (SMS)"
                elif "email" in dest:
                    delivery_status = "Pending (Email Manual)"

                result = {
                    "ID": f"LOG_{int(datetime.now().timestamp())}_{call_id[-4:]}",
                    "customerName": row.get("customerName", ""),
                    "phone": row.get("phone", ""),
                    "callStatus": "Completed",
                    "smsSent": delivery_status,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "callId": call_id,
                    "duration": data.get("duration", ""),
                    "sentiment": structured_data.get("sentiment", ""),
                    "emotion": structured_data.get("emotion", ""),
                    "primary_intent": structured_data.get("primary_intent", ""),
                    "objections": structured_data.get("objections", ""),
                    "buying_signals": "Yes" if structured_data.get("buying_signals") else "No",
                    "lead_score": structured_data.get("lead_score", ""),
                    "lead_category": structured_data.get("lead_category", ""),
                    "interest": structured_data.get("interest", ""),
                    "abandonment_reason": structured_data.get("abandonment_reason", ""),
                    "delivery_method": structured_data.get("delivery_method", ""),
                    "gathered_email": structured_data.get("gathered_email", ""),
                    "discount_percentage": structured_data.get("discount_percentage", ""),
                    "callbackRequested": "Yes" if structured_data.get("callback_requested") else "No",
                    "callbackMinutes": structured_data.get("callback_minutes", ""),
                    "compliance_consent": structured_data.get("compliance_consent", ""),
                    "follow_up_action": structured_data.get("follow_up_action", ""),
                    "timezone": row.get("timezone", "UTC"),
                    "checkoutLink": checkout_link,
                    "summary": analysis.get("summary", ""),
                    "transcript": data.get("artifact", {}).get("transcript", "")
                }
                log_call_result(result)

                # Callback handling
                if structured_data.get("callback_requested"):
                    mins = structured_data.get("callback_minutes")
                    if mins:
                        try:
                            mins = int(mins)
                            asyncio.create_task(schedule_callback(row, mins))
                        except: pass
                # EMAIL handling: send email when requested and save if user consented
                try:
                    gathered_email = structured_data.get("gathered_email") or ""
                    delivery = str(structured_data.get("delivery_method", "")).lower()
                    save_email_flag = str(structured_data.get("save_email", "")).lower() in ["yes", "true"]
                    if gathered_email and ("email" in delivery or delivery == "email"):
                            checkout_link = result.get("checkoutLink") or f"https://curtisdunne.com/checkout/{call_id[:8]}"
                            discount = structured_data.get("discount_percentage")
                            discount_text = f" Your special {discount}% discount has been applied." if discount else ""
                            # include any product links suggested by the assistant
                            product_links = []
                            for key in ("product_url", "suggested_product_url", "selected_product_url", "product_link", "suggested_link"):
                                val = structured_data.get(key)
                                if val:
                                    try:
                                        if isinstance(val, str) and val.strip().startswith("["):
                                            import json as _json
                                            lst = _json.loads(val)
                                            for u in lst:
                                                if u and u not in product_links: product_links.append(u)
                                        else:
                                            if val not in product_links:
                                                product_links.append(val)
                                    except Exception:
                                        if val not in product_links:
                                            product_links.append(val)
                            sp = structured_data.get("suggested_products")
                            if sp:
                                try:
                                    import json as _json
                                    parsed = sp if isinstance(sp, list) else _json.loads(sp)
                                    for item in parsed:
                                        if isinstance(item, dict):
                                            u = item.get('url') or item.get('product_url') or item.get('link')
                                            if u and u not in product_links: product_links.append(u)
                                        elif isinstance(item, str) and item not in product_links:
                                            product_links.append(item)
                                except Exception:
                                    pass

                            product_links_html = ""
                            clean_urls = []
                            for u in product_links:
                                if not u: continue
                                if u.startswith('/'):
                                    u = urljoin('https://curtisdunne.com', u)
                                if u not in clean_urls:
                                    clean_urls.append(u)
                            # Fallback lookup from PRODUCTS_LOOKUP when assistant didn't return URLs
                            if not clean_urls:
                                lookup_name = (product_name or '').strip().lower()
                                if lookup_name:
                                    found = PRODUCTS_LOOKUP.get(lookup_name)
                                    if not found:
                                        for k, v in PRODUCTS_LOOKUP.items():
                                            if lookup_name in k:
                                                found = v
                                                break
                                    if found:
                                        clean_urls.append(found)
                            if clean_urls:
                                links_html = []
                                for u in clean_urls[:5]:
                                    links_html.append(f"<li><a href=\"{u}\">{u}</a></li>")
                                product_links_html = f"<p>Product links you might like:</p><ul>{''.join(links_html)}</ul>"

                            # Build a clean product summary for email
                            product_name = structured_data.get('product_name') or structured_data.get('name')
                            product_price = structured_data.get('product_price') or structured_data.get('price')
                            product_size = structured_data.get('product_size') or structured_data.get('size')
                            product_desc = structured_data.get('product_description') or structured_data.get('description')
                            summary_parts = []
                            if product_name: summary_parts.append(product_name)
                            if product_price: summary_parts.append(str(product_price))
                            if product_size: summary_parts.append(f"Size(s): {product_size}")
                            product_summary = ", ".join(summary_parts)

                            follow_action = str(structured_data.get('follow_up_action') or '').lower()
                            send_checkout_flag = False
                            if 'send_checkout' in follow_action or 'send_checkout_link' in follow_action or ('checkout' in follow_action and 'email' in follow_action):
                                send_checkout_flag = True

                            html_body = f"<p>Hi {row.get('customerName','')}</p>"
                            if product_summary:
                                html_body += f"<p>Found: {product_summary}.</p>"
                            if product_desc and not product_summary:
                                html_body += f"<p>{product_desc}</p>"
                            if send_checkout_flag:
                                html_body += f"<p>Here is your checkout link: <a href=\"{checkout_link}\">{checkout_link}</a>.{discount_text}</p>"
                            if product_links_html:
                                html_body += product_links_html
                            html_body += '<p>Thanks for shopping with Curtis & Dunne.</p>'
                            sent_ok = send_email(gathered_email, "Your Curtis & Dunne checkout link", html_body)
                            if sent_ok:
                                print(f"✅ Email sent to {gathered_email}")
                            else:
                                print(f"❌ Failed to send email to {gathered_email}")

                            # Save email back to input.csv if requested
                            if save_email_flag:
                                try:
                                    if os.path.exists(INPUT_FILE):
                                        df_input = pd.read_csv(INPUT_FILE, dtype=str)
                                        phone_val = row.get('phone')
                                        matched = False
                                        if 'phone' in df_input.columns and phone_val:
                                            mask = df_input['phone'].astype(str) == str(phone_val)
                                            if mask.any():
                                                df_input.loc[mask, 'email'] = gathered_email
                                                matched = True
                                        if not matched and 'customerName' in df_input.columns:
                                            mask = df_input['customerName'].astype(str) == str(row.get('customerName',''))
                                            if mask.any():
                                                df_input.loc[mask, 'email'] = gathered_email
                                                matched = True
                                        if not matched:
                                            new_row = row.to_dict()
                                            new_row['email'] = gathered_email
                                            df_input = pd.concat([df_input, pd.DataFrame([new_row])], ignore_index=True)
                                        df_input.to_csv(INPUT_FILE, index=False)
                                        print(f"✅ Saved email {gathered_email} to {INPUT_FILE}")
                                except Exception as e:
                                    print(f"⚠️ Error saving email to {INPUT_FILE}: {e}")
                except Exception as e:
                    print(f"⚠️ Email handling error: {e}")
                break
            elif data.get("status") == "failed":
                log_call_result({
                    "ID": f"FAIL_{int(datetime.now().timestamp())}_{call_id[-4:]}" if call_id else f"ERR_{int(datetime.now().timestamp())}",
                    "customerName": row.get("customerName", ""), 
                    "phone": row.get("phone", ""), 
                    "callStatus": "Failed", 
                    "timestamp": str(datetime.now()), 
                    "checkoutLink": f"https://curtisdunne.com/checkout/{call_id[:8]}" if call_id else ""
                })
                break
        except Exception as e:
            print(f"⚠️ Error polling: {e}")
        await asyncio.sleep(10)

async def schedule_callback(row, minutes):
    print(f"⏰ Scheduling callback for {row['customerName']} in {minutes} min...")
    await asyncio.sleep(minutes * 60)
    await make_call(row, is_callback=True)

# -----------------------------
# Main Make Call
# -----------------------------
@mlflow.trace(name="Make Call")
async def make_call(row, is_callback=False):
    name = row.get("customerName", "Customer")
    phone = row.get("phone")
    if not phone: return

    # Currency & Price Logic (TTS Optimized)
    raw_val_str = str(row.get("cartValue", "0"))
    match = re.search(r"(\d+(\.\d+)?)", raw_val_str)
    cart_val = float(match.group(1)) if match else 0.0

    country = row.get("country", "").strip().lower()
    currency_word, conv_rate = "Dollars", 1.0
    if "india" in country: currency_word, conv_rate = "Rupees", 83.0
    elif any(k in country for k in ["europe", "germany", "france", "ireland"]): currency_word, conv_rate = "Euros", 0.92
    elif "uk" in country or "britain" in country: currency_word, conv_rate = "Pounds", 0.79
    elif any(k in country for k in ["dubai", "uae", "emirates"]): currency_word, conv_rate = "Dirhams", 3.67

    local_val = int(cart_val * conv_rate)
    cart_val_words = price_to_words(cart_val)
    local_val_words = price_to_words(local_val)

    price_mention = f"{cart_val_words} {currency_word}" if conv_rate == 1.0 else f"{cart_val_words} {currency_word}, which is about {local_val_words} {currency_word}"
    firm_discount = 15 if cart_val > 100 else 10
    max_discount = 20 if cart_val > 100 else 10

    # Dynamic Greeting Logic
    time_of_day = get_time_of_day()
    if is_callback:
        first_msg = f"Hi {name}! You asked me to call you back about those items in your cart. Is now a good time to pick up where we left off?"
    else:
        first_msg = f"Good {time_of_day}, {name}. I am Tina, the AI agent calling you from Curtis and Dunne store. Is it a good time to chat?"

    payload = {
        "assistantId": ASSISTANT_ID,
        "phoneNumberId": PHONE_NUMBER_ID,
        "customer": {"number": phone, "name": name},
        "assistantOverrides": {
            "variableValues": {
                "customerName": name,
                "language": row.get("language", "en"),
                "cartItems": row.get("cartItems", ""),
                "cartValue": f"{cart_val_words} Dollars", 
                "priceMention": price_mention,
                "firmDiscount": firm_discount,
                "maxDiscount": max_discount,
                "isCallback": "Yes" if is_callback else "No",
                "callbackContext": f"calling back about your {row.get('cartItems', 'items')}",
                "location": row.get("location", ""),
                "city": row.get("city", ""),
                "country": row.get("country", ""),
                "timezone": row.get("timezone", ""),
                "timeOfDay": get_time_of_day(),
                "isWeekend": "Yes" if is_weekend() else "No",
                "kb_reinforcement": "IMPORTANT: You are calling from Curtis & Dunne (pronounced 'done'). We are located at 12 Dyer Street, Drogheda, Co. Louth, Ireland. NOT Dublin. Always refer to the uploaded knowledge base (store_knowledge_v1.txt) for accurate data. \n\nTERMINATION RULE: Immediately after you say a final goodbye or confirm a callback time (e.g., 'Perfect. I'll call you back in one minute. Goodbye.'), you MUST call 'endCall' to hang up strictly and immediately. Do not wait for the user to say anything else.",
                "cart_json": json.dumps(row.to_dict(), default=str),
                "kb_snippet": KB_SNIPPET,
                "kb_products": KB_PRODUCTS_SNIPPET,
                "kb_products_present": "Yes" if KB_PRODUCTS else "No",
                "sensitive_fields": "payment_method,card_number,cvv,ssn,password",
                "privacy_rules": "DO NOT share sensitive personal or payment information. If asked, politely refuse and offer store contact.",
                # Verified fields derived from the input row (assistant MUST use these for personal info)
                "verified_location": (row.get('city','') + ", " + row.get('country','')).strip().strip(', '),
                "email_on_file": row.get('email',''),
                "email_present": "Yes" if row.get('email','') else "No",
                "require_confirmation_template": "I have {value} on file for you. Is that correct?"
            },
            "analysisPlan": {
                "structuredDataPrompt": "Extract: call_outcome (answered, voicemail, dropped, successful, callback), sentiment, emotion, primary_intent, objections (Price, Time, Trust, Need approval), buying_signals (bool), lead_score (0-100), lead_category (Hot, Warm, Cold), abandonment_reason, interest (Yes/No), delivery_method (SMS/Email), gathered_email, discount_percentage (int), callback_requested (bool), callback_minutes (int), compliance_consent, follow_up_action. For lead_category: Categorize as 'Hot' if highly interested and ready to buy, 'Warm' if interested but has minor hesitations, 'Cold' if not interested.",
                "structuredDataSchema": {
                    "type": "object",
                    "properties": {
                        "call_outcome": {"type": "string"}, "sentiment": {"type": "string"}, "emotion": {"type": "string"},
                        "primary_intent": {"type": "string"}, "objections": {"type": "string"}, "buying_signals": {"type": "boolean"},
                        "lead_score": {"type": "integer"}, "lead_category": {"type": "string"}, "abandonment_reason": {"type": "string"}, "interest": {"type": "string"},
                        "delivery_method": {"type": "string"}, "gathered_email": {"type": "string"}, "discount_percentage": {"type": "integer"},
                        "callback_requested": {"type": "boolean"}, "callback_minutes": {"type": "integer"}, "compliance_consent": {"type": "string"},
                        "follow_up_action": {"type": "string"}
                    }
                }
            }
        }
    }

    # CALLBACK OVERRIDE: If it's a callback, we provide a specific first message.
    if is_callback:
        payload["assistantOverrides"]["firstMessage"] = f"Hi {name}! You asked me to call you back about those items in your cart. Is now a good time to pick up where we left off?"

    try:
        print(f"📞 Initiating call to {name}...")
        resp = requests.post(VAPI_URL, headers=HEADERS, json=payload, timeout=30)
        resp.raise_for_status()
        call_id = resp.json().get("id")
        print(f"✅ Call initiated! ID: {call_id}")
        asyncio.create_task(poll_call_results(call_id, row))
    except Exception as e:
        print(f"❌ Failed to initiate: {e}")

async def main():
    run_name = f"Batch_Run_{datetime.now().strftime('%Y-%m-%d_%H-%M')}"
    
    with mlflow.start_run(run_name=run_name):
        print(f"\n🚀 Starting Smart Cart Recovery Agent (Tina) with MLflow - {run_name}...\n")
        
        # 1. Log Parameters (Inputs)
        mlflow.log_param("dry_run", DRY_RUN)
        mlflow.log_param("assistant_id", ASSISTANT_ID)
        mlflow.log_param("input_file", str(INPUT_FILE))
        mlflow.log_param("prompt_name", "cart_recovery_v1")
        
        if not os.path.exists(INPUT_FILE):
            print(f"❌ ERROR: Input file {INPUT_FILE} not found.")
            return
            
        df = pd.read_csv(INPUT_FILE, dtype=str).fillna("")
        mlflow.log_param("total_customers", len(df))
        
        # 2. Run your normal orchestrator
        tasks = []
        for _, row in df.iterrows():
            tasks.append(make_call(row))
            await asyncio.sleep(1)
            
        await asyncio.gather(*tasks)
        
        # Wait for all background polling tasks to complete
        print("⏳ Waiting for all calls to finish and logs to be written...")
        while len(asyncio.all_tasks()) > 1:
            await asyncio.sleep(5)
            
        print("\n🟢 All calls and SMS processed.")

        # 3. After calls complete, calculate metrics
        try:
            if os.path.exists(OUTPUT_FILE):
                output_df = pd.read_csv(OUTPUT_FILE)
                # Ensure we only look at the calls from this session if possible, 
                # or just the last N calls based on the input size
                current_run_df = output_df.tail(len(df))
                
                # Convert numeric columns to float for calculation
                current_run_df["lead_score"] = pd.to_numeric(current_run_df["lead_score"], errors='coerce')
                current_run_df["duration"] = pd.to_numeric(current_run_df["duration"], errors='coerce')

                # Log Metrics
                mlflow.log_metric("avg_lead_score", current_run_df["lead_score"].mean())
                mlflow.log_metric("hot_leads_pct", (current_run_df["lead_category"] == "Hot").mean() * 100)
                mlflow.log_metric("warm_leads_pct", (current_run_df["lead_category"] == "Warm").mean() * 100)
                mlflow.log_metric("cold_leads_pct", (current_run_df["lead_category"] == "Cold").mean() * 100)
                mlflow.log_metric("avg_call_duration", current_run_df["duration"].mean())
                
                # Interest rate (Conversion)
                interest_rate = (current_run_df["interest"].astype(str).str.lower() == "yes").mean() * 100
                mlflow.log_metric("conversion_rate", interest_rate)
                
                # 4. Save artifacts
                mlflow.log_artifact(str(OUTPUT_FILE))
                print(f"📊 MLflow Metrics logged for {len(current_run_df)} calls.")
            else:
                print("⚠️ No output file found to calculate metrics.")
        except Exception as e:
            print(f"⚠️ Error calculating metrics for MLflow: {e}")

if __name__ == "__main__":
    asyncio.run(main())
