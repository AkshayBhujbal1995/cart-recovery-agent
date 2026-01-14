# 📚 Project Documentation - Cart Recovery Agent

## 🎯 Project Purpose

This is a **production-ready abandoned cart recovery system** that uses Vapi AI to make personalized voice calls to customers who have left items in their shopping cart. The AI agent (Tina) conducts natural conversations, handles objections, offers dynamic discounts, and sends checkout links via SMS or email.

---

## 🏗️ Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Cart Recovery System                      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────┐
        │     working.py (Orchestrator)       │
        │  - Reads customer data              │
        │  - Manages call lifecycle           │
        │  - Handles SMS/Email delivery       │
        │  - Logs comprehensive analytics     │
        └─────────────────────────────────────┘
                 │              │              │
        ┌────────┴────┐    ┌───┴────┐    ┌───┴────┐
        │             │    │        │    │        │
        ▼             ▼    ▼        ▼    ▼        ▼
   ┌────────┐   ┌────────┐   ┌────────┐   ┌────────┐
   │ Vapi   │   │ Twilio │   │  SMTP  │   │  CSV   │
   │  AI    │   │  SMS   │   │ Email  │   │  Logs  │
   └────────┘   └────────┘   └────────┘   └────────┘
```

### Data Flow

```
1. INPUT: data/input.csv
   ├── Customer information (name, phone, cart items, etc.)
   └── Loaded by working.py

2. PROCESSING:
   ├── Currency conversion based on country
   ├── Price-to-words conversion for TTS
   ├── Dynamic discount calculation
   └── Vapi API call with personalized variables

3. AI CONVERSATION:
   ├── Vapi AI conducts voice call
   ├── Uses system prompt from prompts/vapi_system_prompt.txt
   ├── References knowledge base (store_knowledge_v1.txt)
   └── Suggests products from kb_products.json

4. POST-CALL ACTIONS:
   ├── Extract structured data (sentiment, lead score, etc.)
   ├── Send SMS via Twilio (if requested)
   ├── Send Email via SMTP (if requested)
   └── Schedule callback (if requested)

5. OUTPUT: data/output.csv
   └── Comprehensive call logs with analytics
```

---

## 📁 Directory Structure Explained

### `/data/`
**Purpose**: Stores input customer data and output call logs

- `input.csv`: Customer information for calls (name, phone, cart items, etc.)
- `output.csv`: Comprehensive call logs with analytics
- `.gitkeep`: Preserves directory in git

**Usage**: Edit `input.csv` before running, review `output.csv` after calls

---

### `/config/`
**Purpose**: Configuration and credentials

- `.env`: Your actual API keys and credentials (NOT committed to git)
- `.env.example`: Template showing required environment variables

**Setup**: Copy `.env.example` to `.env` and fill in your credentials

---

### `/knowledge_base/`
**Purpose**: Product catalog and store information for AI agent

- `store_knowledge_v1.txt`: Store policies, shipping, returns, contact info
- `products.csv`: Full product catalog (1.2MB)
- `products.txt`: Additional product information
- `kb_products.json`: Generated product knowledge base
- `kb_products_small.json`: Compact version for Vapi dashboard

**Important**: Upload `store_knowledge_v1.txt` to Vapi dashboard as knowledge base

---

### `/scripts/`
**Purpose**: Utility scripts for knowledge base generation

- `build_kb_products.py`: Generates `kb_products.json` from `products.csv`
- `create_kb_compact.py`: Creates compact version for Vapi upload

**Usage**:
```bash
python scripts/build_kb_products.py
python scripts/create_kb_compact.py
```

---

### `/prompts/`
**Purpose**: AI agent system prompts

- `vapi_system_prompt.txt`: **PRIMARY** - Complete system prompt for Vapi (238 lines)
- `prompt.txt`: Alternative/backup prompt (197 lines)

**Important**: Copy `vapi_system_prompt.txt` to your Vapi Assistant's system prompt field

---

### `/src/`
**Purpose**: Main application code

- `working.py`: Core orchestration script (711 lines)
  - Async call management
  - Currency conversion
  - SMS/Email delivery
  - Analytics logging
  - Callback scheduling

**Usage**: `python src/working.py` or `python src/working.py --dry`

---

### `/logs/`
**Purpose**: Application logs (future use)

- `.gitkeep`: Preserves directory in git

---

## 🔑 Key Features

### 1. **Multi-Currency Support**
Automatic conversion and natural language pricing:
- 🇺🇸 USD (Dollars)
- 🇮🇳 INR (Rupees) - 83x
- 🇪🇺 EUR (Euros) - 0.92x
- 🇬🇧 GBP (Pounds) - 0.79x
- 🇦🇪 AED (Dirhams) - 3.67x

Example: "$1009" → "one thousand nine Dollars, which is about eighty three thousand seven hundred forty seven Dirhams"

### 2. **Tiered Discount Strategy**
Smart discount offering based on cart value and customer objections:
- **Cart > $100**: 15% firm, 20% max
- **Cart ≤ $100**: 10% firm, 10% max
- **No discount** if customer is ready to buy without objection

### 3. **Lead Scoring & Categorization**
Automatic classification based on conversation:
- **Hot (90-100)**: Highly interested, ready to buy
- **Warm (40-89)**: Interested but has hesitations
- **Cold (0-39)**: Not interested or callback requested

### 4. **Callback Scheduling**
Asynchronous callback system:
- Customer requests callback time
- System schedules automatic retry
- Callback context preserved

### 5. **Product Recommendations**
AI suggests products from knowledge base:
- Matches customer preferences
- Provides name, price, size, description
- Sends product URLs via SMS/Email

### 6. **Comprehensive Analytics**
Every call logs:
- Sentiment & emotion
- Primary intent
- Objections raised
- Buying signals
- Full transcript
- Checkout link sent

---

## 🔧 Configuration Details

### Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `VAPI_API_KEY` | Vapi API key | `6c3938b7-...` |
| `PHONE_NUMBER_ID` | Vapi phone number UUID | `de94b39a-...` |
| `ASSISTANT_ID` | Vapi assistant UUID | `af19a110-...` |
| `TWILIO_ACCOUNT_SID` | Twilio account SID | `ACda60d1d...` |
| `TWILIO_AUTH_TOKEN` | Twilio auth token | `deffee75b...` |
| `TWILIO_FROM_NUMBER` | Twilio phone number | `+16505635691` |
| `SMTP_HOST` | SMTP server | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP port | `587` |
| `SMTP_USER` | SMTP username | `your@email.com` |
| `SMTP_PASS` | SMTP password/app password | `abcd1234...` |
| `SMTP_FROM` | From email address | `info@store.com` |

---

## 📊 Input CSV Format

### Required Columns

```csv
customerName,language,phone,cartItems,cartValue,email,location,city,country
```

### Field Descriptions

- **customerName**: Customer's full name (used in conversation)
- **language**: ISO language code (`en`, `es`, `fr`, `hi`, etc.)
- **phone**: E.164 format (`+1234567890`)
- **cartItems**: Description of items in cart
- **cartValue**: Cart total with currency symbol (`$99`, `€50`, `£25`)
- **email**: Customer email (optional, can be collected during call)
- **location**: Street address or area
- **city**: City name
- **country**: Full country name (used for currency detection)

### Example

```csv
customerName,language,phone,cartItems,cartValue,email,location,city,country
John Doe,en,+1234567890,Blue Sweater,$99,john@example.com,Main St,New York,USA
Marie Dubois,fr,+33123456789,Red Jacket,€120,marie@example.fr,Rue de Paris,Paris,France
Raj Kumar,hi,+919876543210,Happy Socks,₹1500,raj@example.in,MG Road,Mumbai,India
```

---

## 📈 Output CSV Format

### Logged Data

Each call creates a row with 28 columns:

| Column | Description |
|--------|-------------|
| `ID` | Unique log ID |
| `customerName` | Customer name |
| `phone` | Phone number |
| `callStatus` | Completed/Failed |
| `smsSent` | SMS delivery status |
| `timestamp` | Call completion time |
| `callId` | Vapi call ID |
| `duration` | Call duration |
| `sentiment` | Positive/Neutral/Negative |
| `emotion` | Satisfied/Curious/Frustrated/etc. |
| `primary_intent` | Main conversation goal |
| `objections` | Price/Time/Trust/etc. |
| `buying_signals` | Yes/No |
| `lead_score` | 0-100 |
| `lead_category` | Hot/Warm/Cold |
| `interest` | Yes/No |
| `abandonment_reason` | Why cart was abandoned |
| `delivery_method` | SMS/Email |
| `gathered_email` | Email collected during call |
| `discount_percentage` | Discount offered |
| `callbackRequested` | Yes/No |
| `callbackMinutes` | Callback delay |
| `compliance_consent` | Consent status |
| `follow_up_action` | Next action |
| `timezone` | Customer timezone |
| `checkoutLink` | Generated checkout URL |
| `summary` | AI-generated call summary |
| `transcript` | Full conversation transcript |

---

## 🚀 Running the System

### Basic Usage

```bash
# From project root
python src/working.py
```

### Dry Run (Testing)

```bash
# Test without making actual calls or sending SMS
python src/working.py --dry
```

### Expected Output

```
🚀 Starting Smart Cart Recovery Agent (Tina) working.py...

📞 Initiating call to John Doe...
✅ Call initiated! ID: 019b7e8e-821a-7223-a62d-ea85627220e0
📡 Polling results for call 019b7e8e-821a-7223-a62d-ea85627220e0...
📡 Sending SMS to +1234567890...
✅ SMS sent successfully to +1234567890!

🟢 All calls and SMS processed.
```

---

## 🛡️ Security & Privacy

### Data Protection

1. **Credentials**: Never commit `config/.env` to version control
2. **Sensitive Data**: AI refuses to share payment info, passwords, CVV
3. **Consent**: Tracks customer consent for callbacks and email storage
4. **GDPR**: Compliant data handling and storage

### Privacy Rules in System Prompt

```
- Never disclose payment details, card numbers, CVV, passwords
- If asked for sensitive info, refuse politely and offer store contact
- Confirm personal data before stating as fact
- Use verification templates for location, email, etc.
```

---

## 🐛 Troubleshooting

### Common Issues

#### 1. "Missing environmental variables"
**Solution**: Check `config/.env` has all required fields filled

#### 2. Calls not initiating
**Solution**: 
- Verify Vapi credentials in `.env`
- Check phone number format (E.164: +1234567890)
- Review Vapi dashboard for errors

#### 3. SMS not sending
**Solution**:
- Verify Twilio credentials
- Check Twilio account balance
- Ensure recipient numbers are verified (trial accounts)

#### 4. AI hallucinating data
**Solution**:
- Upload `store_knowledge_v1.txt` to Vapi dashboard
- Verify system prompt includes data verification rules
- Check `kb_reinforcement` variable in `working.py`

#### 5. Import errors when running
**Solution**:
- Ensure you're in project root when running
- Check Python version (3.8+)
- Reinstall dependencies: `pip install -r requirements.txt`

---

## 📝 Customization Guide

### Changing AI Personality

Edit `prompts/vapi_system_prompt.txt`:
- Line 1-6: Identity and accent
- Line 36-42: Language switching rules
- Line 46-64: Conversational goals

### Adjusting Discount Tiers

Edit `src/working.py` lines 619-620:
```python
firm_discount = 15 if cart_val > 100 else 10  # First offer
max_discount = 20 if cart_val > 100 else 10   # Maximum offer
```

### Adding New Currencies

Edit `src/working.py` lines 608-612:
```python
if "india" in country: currency_word, conv_rate = "Rupees", 83.0
elif "japan" in country: currency_word, conv_rate = "Yen", 150.0  # Add new
```

### Updating Store Information

Edit `knowledge_base/store_knowledge_v1.txt`:
- Lines 7-18: Store details and contact
- Lines 20-38: Shipping and returns policies
- Lines 40-50: FAQs and payment methods

**Important**: Re-upload to Vapi dashboard after changes

---

## 🔄 Workflow for New Deployment

1. **Setup Credentials**
   ```bash
   cp config/.env.example config/.env
   # Edit config/.env with your API keys
   ```

2. **Prepare Customer Data**
   ```bash
   # Edit data/input.csv with customer information
   ```

3. **Upload Knowledge Base**
   - Log in to Vapi dashboard
   - Upload `knowledge_base/store_knowledge_v1.txt`
   - Copy `prompts/vapi_system_prompt.txt` to Assistant

4. **Test with Dry Run**
   ```bash
   python src/working.py --dry
   ```

5. **Run Single Test Call**
   ```bash
   # Edit data/input.csv to have only 1 customer (your phone)
   python src/working.py
   ```

6. **Review Results**
   ```bash
   # Check data/output.csv for call logs
   ```

7. **Scale to Production**
   ```bash
   # Add all customers to data/input.csv
   python src/working.py
   ```

---

## 📞 Support & Maintenance

### Regular Maintenance

- **Weekly**: Review `data/output.csv` for patterns and improvements
- **Monthly**: Update `knowledge_base/store_knowledge_v1.txt` with new products/policies
- **Quarterly**: Review and optimize system prompts based on call transcripts

### Monitoring

- **Vapi Dashboard**: Monitor call logs and errors
- **Twilio Console**: Track SMS delivery rates
- **Output CSV**: Analyze conversion rates and lead quality

---

## 🎓 Learning Resources

- **Vapi Documentation**: https://docs.vapi.ai/
- **Twilio SMS Guide**: https://www.twilio.com/docs/sms
- **Python asyncio**: https://docs.python.org/3/library/asyncio.html
- **Pandas DataFrame**: https://pandas.pydata.org/docs/

---

## 📄 File Manifest

```
cart-recovery-agent/
├── README.md                           # Quick start guide
├── SETUP.md                            # Detailed setup instructions
├── DOCUMENTATION.md                    # This file - comprehensive docs
├── requirements.txt                    # Python dependencies
├── .gitignore                          # Git ignore rules
│
├── config/
│   ├── .env                           # Your credentials (not in git)
│   └── .env.example                   # Template for credentials
│
├── data/
│   ├── input.csv                      # Customer data input
│   ├── output.csv                     # Call logs output
│   └── .gitkeep                       # Git folder preservation
│
├── knowledge_base/
│   ├── store_knowledge_v1.txt         # Store info (153 lines)
│   ├── products.csv                   # Product catalog (1.2MB)
│   ├── products.txt                   # Additional products
│   ├── kb_products.json               # Generated KB (1MB)
│   └── kb_products_small.json         # Compact KB (535KB)
│
├── scripts/
│   ├── build_kb_products.py           # KB generator
│   └── create_kb_compact.py           # Compact KB creator
│
├── prompts/
│   ├── vapi_system_prompt.txt         # PRIMARY prompt (238 lines)
│   └── prompt.txt                     # Backup prompt (197 lines)
│
├── src/
│   └── working.py                     # Main application (711 lines)
│
└── logs/
    └── .gitkeep                       # Git folder preservation
```

---

**Last Updated**: January 2026  
**Version**: 1.0  
**Maintainer**: Development Team
