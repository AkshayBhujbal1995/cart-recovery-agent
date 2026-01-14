# 📖 Detailed Setup Guide

This guide provides step-by-step instructions to set up and deploy the Cart Recovery Agent system.

## 🎯 Table of Contents

1. [System Requirements](#system-requirements)
2. [Vapi AI Setup](#vapi-ai-setup)
3. [Twilio Setup](#twilio-setup)
4. [SMTP Setup (Optional)](#smtp-setup-optional)
5. [Project Configuration](#project-configuration)
6. [Knowledge Base Upload](#knowledge-base-upload)
7. [Testing & Validation](#testing--validation)
8. [Production Deployment](#production-deployment)

---

## 1. System Requirements

### Software
- **Python**: 3.8 or higher
- **pip**: Latest version
- **Git**: For version control (optional)

### Accounts Needed
- [Vapi AI](https://vapi.ai/) - For voice AI calls
- [Twilio](https://www.twilio.com/) - For SMS delivery
- SMTP provider (Gmail, SendGrid, etc.) - For email delivery (optional)

### Estimated Setup Time
- **First-time setup**: 30-45 minutes
- **Subsequent deployments**: 5-10 minutes

---

## 2. Vapi AI Setup

### Step 2.1: Create Vapi Account

1. Go to [https://vapi.ai/](https://vapi.ai/)
2. Sign up for an account
3. Verify your email address
4. Log in to the [Vapi Dashboard](https://dashboard.vapi.ai/)

### Step 2.2: Get API Key

1. In the Vapi dashboard, navigate to **Settings** → **API Keys**
2. Click **Create New Key**
3. Copy the API key (starts with something like `6c3938b7-...`)
4. Save this key securely - you'll need it for `config/.env`

### Step 2.3: Set Up Phone Number

1. Navigate to **Phone Numbers** in the dashboard
2. Click **Buy Phone Number** or **Add Number**
3. Select a number with voice capabilities
4. Copy the **Phone Number ID** (UUID format)
5. Save this ID - you'll need it for `config/.env`

### Step 2.4: Create AI Assistant

1. Navigate to **Assistants** in the dashboard
2. Click **Create New Assistant**
3. Configure basic settings:
   - **Name**: "Cart Recovery Agent - Tina"
   - **Voice**: Choose a female voice with Irish accent (e.g., "en-IE-EmilyNeural" or similar)
   - **Language**: English (en)
4. **DO NOT** add the system prompt yet - we'll do this in Step 6
5. Click **Create**
6. Copy the **Assistant ID** (UUID format)
7. Save this ID - you'll need it for `config/.env`

### Step 2.5: Configure Assistant Tools

1. In your Assistant settings, navigate to **Tools**
2. Add the `endCall` function:
   ```json
   {
     "type": "function",
     "function": {
       "name": "endCall",
       "description": "Ends the current call immediately. Use this after saying goodbye to the customer.",
       "parameters": {
         "type": "object",
         "properties": {}
       }
     }
   }
   ```
3. Save the tool configuration

---

## 3. Twilio Setup

### Step 3.1: Create Twilio Account

1. Go to [https://www.twilio.com/](https://www.twilio.com/)
2. Sign up for a free trial account
3. Verify your email and phone number

### Step 3.2: Get Account Credentials

1. Log in to [Twilio Console](https://console.twilio.com/)
2. On the dashboard, find:
   - **Account SID** (starts with `AC...`)
   - **Auth Token** (click to reveal)
3. Copy both values - you'll need them for `config/.env`

### Step 3.3: Get Phone Number

1. Navigate to **Phone Numbers** → **Manage** → **Buy a number**
2. Select a number with **SMS** capabilities
3. Purchase the number (free on trial)
4. Copy the phone number in E.164 format (e.g., `+16505635691`)
5. Save this number - you'll need it for `config/.env`

### Step 3.4: Verify Test Numbers (Trial Only)

If using a trial account:
1. Navigate to **Phone Numbers** → **Verified Caller IDs**
2. Add and verify all phone numbers you'll be testing with
3. Trial accounts can only send SMS to verified numbers

---

## 4. SMTP Setup (Optional)

### Option A: Gmail

1. Enable 2-Factor Authentication on your Google account
2. Generate an App Password:
   - Go to [Google Account Security](https://myaccount.google.com/security)
   - Navigate to **2-Step Verification** → **App passwords**
   - Select **Mail** and **Other (Custom name)**
   - Name it "Cart Recovery Agent"
   - Copy the 16-character password
3. Use these settings in `config/.env`:
   ```env
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USER=your_email@gmail.com
   SMTP_PASS=your_16_char_app_password
   ```

### Option B: SendGrid

1. Sign up at [https://sendgrid.com/](https://sendgrid.com/)
2. Create an API key
3. Use these settings:
   ```env
   SMTP_HOST=smtp.sendgrid.net
   SMTP_PORT=587
   SMTP_USER=apikey
   SMTP_PASS=your_sendgrid_api_key
   ```

### Option C: Skip Email

If you only want SMS delivery, leave SMTP settings blank in `config/.env`.

---

## 5. Project Configuration

### Step 5.1: Install Dependencies

```bash
cd cart-recovery-agent
pip install -r requirements.txt
```

Expected output:
```
Successfully installed pandas-2.x.x requests-2.x.x python-dotenv-1.x.x
```

### Step 5.2: Configure Environment Variables

1. Copy the example environment file:
   ```bash
   cp config/.env.example config/.env
   ```

2. Edit `config/.env` with your credentials:
   ```bash
   # On Windows
   notepad config/.env
   
   # On Mac/Linux
   nano config/.env
   ```

3. Fill in all values from Steps 2-4:
   ```env
   # Vapi Configuration
   VAPI_API_KEY=your_vapi_api_key_from_step_2.2
   PHONE_NUMBER_ID=your_phone_number_id_from_step_2.3
   ASSISTANT_ID=your_assistant_id_from_step_2.4
   
   # Twilio Configuration
   TWILIO_ACCOUNT_SID=your_account_sid_from_step_3.2
   TWILIO_AUTH_TOKEN=your_auth_token_from_step_3.2
   TWILIO_FROM_NUMBER=your_twilio_number_from_step_3.3
   
   # SMTP Configuration (optional)
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USER=your_email@gmail.com
   SMTP_PASS=your_app_password_from_step_4
   SMTP_FROM=info@curtisanddunne.com
   ```

4. Save and close the file

### Step 5.3: Prepare Customer Data

1. Open `data/input.csv` in Excel or a text editor
2. Replace the example data with your customer information:
   ```csv
   customerName,language,phone,cartItems,cartValue,email,location,city,country
   John Doe,en,+1234567890,Blue Sweater,$99,john@example.com,Main St,New York,USA
   Jane Smith,en,+447700900000,Happy Socks,£25,jane@example.com,High St,London,UK
   ```

3. **Important field notes**:
   - `phone`: Must be in E.164 format (+country_code + number)
   - `cartValue`: Include currency symbol ($, €, £, ₹)
   - `language`: Use ISO codes (en, es, fr, hi, etc.)
   - `country`: Full country name for currency detection

4. Save the file

---

## 6. Knowledge Base Upload

### Step 6.1: Upload Store Knowledge

1. Log in to [Vapi Dashboard](https://dashboard.vapi.ai/)
2. Navigate to your Assistant (created in Step 2.4)
3. Go to **Knowledge Base** section
4. Click **Upload File**
5. Select `knowledge_base/store_knowledge_v1.txt`
6. Wait for processing to complete
7. Verify the file appears in the knowledge base list

### Step 6.2: Upload System Prompt

1. In your Assistant settings, find the **System Prompt** field
2. Open `prompts/vapi_system_prompt.txt` in a text editor
3. Copy the **entire contents** of the file
4. Paste into the System Prompt field in Vapi dashboard
5. Click **Save**

### Step 6.3: Configure Analysis Schema (Optional but Recommended)

1. In Assistant settings, navigate to **Analysis** section
2. Enable **Structured Data Extraction**
3. Add this schema:
   ```json
   {
     "type": "object",
     "properties": {
       "call_outcome": {"type": "string"},
       "sentiment": {"type": "string"},
       "emotion": {"type": "string"},
       "primary_intent": {"type": "string"},
       "objections": {"type": "string"},
       "buying_signals": {"type": "boolean"},
       "lead_score": {"type": "integer"},
       "lead_category": {"type": "string"},
       "abandonment_reason": {"type": "string"},
       "interest": {"type": "string"},
       "delivery_method": {"type": "string"},
       "gathered_email": {"type": "string"},
       "discount_percentage": {"type": "integer"},
       "callback_requested": {"type": "boolean"},
       "callback_minutes": {"type": "integer"},
       "compliance_consent": {"type": "string"},
       "follow_up_action": {"type": "string"}
     }
   }
   ```
4. Save the configuration

---

## 7. Testing & Validation

### Step 7.1: Dry Run Test

Test without making actual calls or sending SMS:

```bash
python src/working.py --dry
```

Expected output:
```
🚀 Starting Smart Cart Recovery Agent (Tina) working.py...

[DRY] Would initiate call to John Doe at +1234567890
[DRY] SMS to +1234567890: Hi John! Tina here — I found: Blue Sweater...
```

### Step 7.2: Single Customer Test

1. Edit `data/input.csv` to include only **one test customer**
2. Use **your own verified phone number** for testing
3. Run the system:
   ```bash
   python src/working.py
   ```

4. Answer the call and test the conversation flow
5. Check `data/output.csv` for logged results

### Step 7.3: Validate Output

After the test call, verify `data/output.csv` contains:
- ✅ Call ID
- ✅ Call status (Completed/Failed)
- ✅ Sentiment analysis
- ✅ Lead score
- ✅ Full transcript
- ✅ SMS delivery status

### Step 7.4: Common Test Scenarios

Test these conversation flows:

1. **Ready to buy** (no discount needed):
   - Customer: "Yes, I'm ready to complete my purchase"
   - Expected: AI sends link without offering discount

2. **Price objection** (tiered discount):
   - Customer: "It's too expensive"
   - Expected: AI offers 15%, then max 20% if customer negotiates

3. **Callback request**:
   - Customer: "Call me back in 5 minutes"
   - Expected: AI confirms time and schedules callback

4. **Not interested**:
   - Customer: "Not interested, goodbye"
   - Expected: AI politely ends call immediately

---

## 8. Production Deployment

### Step 8.1: Scale Customer Data

1. Prepare your full customer list in `data/input.csv`
2. Ensure all phone numbers are verified (if using Twilio trial)
3. Validate data format and completeness

### Step 8.2: Configure Rate Limiting

Edit `src/working.py` line 702 to adjust delay between calls:

```python
await asyncio.sleep(1)  # Change to 5-10 for production
```

Recommended: 5-10 seconds between calls to avoid API rate limits.

### Step 8.3: Set Up Monitoring

1. Monitor `data/output.csv` in real-time:
   ```bash
   # On Mac/Linux
   tail -f data/output.csv
   
   # On Windows (PowerShell)
   Get-Content data/output.csv -Wait
   ```

2. Check Vapi dashboard for call logs and errors
3. Monitor Twilio console for SMS delivery status

### Step 8.4: Run Production Batch

```bash
# Run the full system
python src/working.py

# Or run in background (Mac/Linux)
nohup python src/working.py > logs/run_$(date +%Y%m%d_%H%M%S).log 2>&1 &

# Or run in background (Windows)
start /B python src/working.py > logs/run.log 2>&1
```

### Step 8.5: Post-Run Analysis

1. Review `data/output.csv` for:
   - Conversion rates (Hot/Warm/Cold leads)
   - Common objections
   - Average call duration
   - SMS delivery success rate

2. Export to Excel/Google Sheets for deeper analysis
3. Identify patterns to improve prompts and offers

---

## 🔧 Advanced Configuration

### Customizing Currency Rates

Edit `src/working.py` lines 608-612:

```python
if "india" in country: currency_word, conv_rate = "Rupees", 83.0
elif any(k in country for k in ["europe", "germany", "france"]): currency_word, conv_rate = "Euros", 0.92
# Add more currencies as needed
```

### Customizing Discount Tiers

Edit `src/working.py` lines 619-620:

```python
firm_discount = 15 if cart_val > 100 else 10
max_discount = 20 if cart_val > 100 else 10
```

### Adding New Product Data

1. Update `knowledge_base/products.csv` with new products
2. Rebuild the knowledge base:
   ```bash
   python scripts/build_kb_products.py
   python scripts/create_kb_compact.py
   ```
3. Upload `knowledge_base/kb_products_small.json` to Vapi dashboard

---

## 🆘 Troubleshooting

### Issue: "Missing environmental variables"

**Solution**: Verify all required fields in `config/.env` are filled

### Issue: Calls not connecting

**Solution**: 
1. Check phone number format (must be E.164)
2. Verify Vapi Assistant ID is correct
3. Check Vapi dashboard for error logs

### Issue: SMS not sending

**Solution**:
1. Verify Twilio credentials
2. Check Twilio account balance
3. Ensure recipient number is verified (trial accounts)

### Issue: AI giving wrong information

**Solution**:
1. Re-upload `knowledge_base/store_knowledge_v1.txt` to Vapi
2. Verify system prompt is correctly pasted in dashboard
3. Check `kb_reinforcement` variable in `src/working.py`

---

## 📞 Support Resources

- **Vapi Documentation**: https://docs.vapi.ai/
- **Twilio Documentation**: https://www.twilio.com/docs
- **Python asyncio**: https://docs.python.org/3/library/asyncio.html

---

**Setup Complete! 🎉**

You're now ready to run your Cart Recovery Agent system. Start with a dry run, then test with a single customer before scaling to production.
