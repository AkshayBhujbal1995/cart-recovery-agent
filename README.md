# 🎯 Cart Recovery Agent - Voice AI System

A production-ready abandoned cart recovery system powered by Vapi AI that makes personalized voice calls to customers, handles objections, offers dynamic discounts, and sends checkout links via SMS/Email.

## 📋 Overview

This system automatically:
- ✅ Makes personalized AI voice calls to customers with abandoned carts
- ✅ Handles multi-currency conversations (USD, EUR, GBP, INR, AED)
- ✅ Offers tiered discounts based on cart value and customer objections
- ✅ Sends checkout links via SMS (Twilio) or Email (SMTP)
- ✅ Schedules callbacks at customer's preferred time
- ✅ Logs comprehensive call analytics (sentiment, lead scoring, transcripts)
- ✅ Suggests products from knowledge base
- ✅ Supports multilingual conversations

## 🏗️ Project Structure

```
cart-recovery-agent/
│
├── data/
│   ├── input.csv              # Customer data input
│   ├── output.csv             # Call results and logs
│   └── .gitkeep               # Keep folder in git
│
├── config/
│   ├── .env                   # Environment variables (API keys, credentials)
│   └── .env.example           # Example env file (without secrets)
│
├── knowledge_base/
│   ├── store_knowledge_v1.txt      # Store information KB
│   ├── products.csv                # Product catalog
│   ├── products.txt                # Additional products
│   ├── kb_products.json            # Generated product KB
│   └── kb_products_small.json      # Compact product KB
│
├── scripts/
│   ├── build_kb_products.py        # KB builder script
│   └── create_kb_compact.py        # Compact KB creator
│
├── prompts/
│   ├── vapi_system_prompt.txt      # Vapi system prompt (PRIMARY)
│   └── prompt.txt                  # Alternative prompt (backup)
│
├── src/
│   └── working.py                  # Main application
│
├── logs/
│   └── .gitkeep                    # Keep folder in git
│
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── SETUP.md                        # Detailed setup instructions
└── .gitignore                      # Git ignore file
```

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.8+
- Vapi AI account with API key
- Twilio account (for SMS)
- SMTP credentials (optional, for email)

### 2. Installation

```bash
# Clone or download the project
cd cart-recovery-agent

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp config/.env.example config/.env

# Edit config/.env with your credentials
```

### 3. Configuration

Edit `config/.env` with your credentials:

```env
# Vapi Configuration
VAPI_API_KEY=your_vapi_api_key_here
PHONE_NUMBER_ID=your_vapi_phone_number_id
ASSISTANT_ID=your_vapi_assistant_id

# Twilio Configuration (for SMS)
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
TWILIO_FROM_NUMBER=+1234567890

# SMTP Configuration (optional, for email)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASS=your_app_password
SMTP_FROM=info@yourstore.com
```

### 4. Prepare Customer Data

Edit `data/input.csv` with your customer information:

```csv
customerName,language,phone,cartItems,cartValue,email,location,city,country
John Doe,en,+1234567890,Blue Sweater,$99,john@example.com,Main St,New York,USA
```

### 5. Upload Knowledge Base to Vapi

1. Log in to your [Vapi Dashboard](https://dashboard.vapi.ai/)
2. Navigate to your Assistant settings
3. Upload `knowledge_base/store_knowledge_v1.txt` as a knowledge base file
4. Copy the system prompt from `prompts/vapi_system_prompt.txt` to your Assistant's system prompt field

### 6. Run the System

```bash
# From the project root
python src/working.py

# For dry run (no actual calls/SMS)
python src/working.py --dry
```

## 📊 How It Works

### Call Flow

```
1. Read customer data from data/input.csv
2. For each customer:
   ├── Calculate currency conversion based on country
   ├── Convert prices to words for natural TTS
   ├── Make Vapi AI call with personalized variables
   ├── AI agent conducts conversation using system prompt
   ├── Poll call status asynchronously
   └── When call ends:
       ├── Extract structured data (sentiment, lead score, etc.)
       ├── Send SMS/Email with checkout link (if requested)
       ├── Schedule callback (if requested)
       └── Log everything to data/output.csv
```

### AI Agent Capabilities

**Tina** (the AI agent) can:
- Greet customers warmly with Irish accent
- Understand abandonment reasons
- Handle price objections with tiered discounts (15% → 20% max)
- Switch languages instantly (multilingual support)
- Collect email addresses
- Suggest products from knowledge base
- Schedule callbacks
- Terminate calls naturally using `endCall` tool

### Data Captured

Each call logs to `data/output.csv`:
- Call metadata (ID, duration, timestamp)
- Customer sentiment & emotion
- Lead score (0-100) & category (Hot/Warm/Cold)
- Buying signals & objections
- Discount offered
- Callback requests
- Full transcript
- Checkout link sent

## 🔧 Advanced Usage

### Building Product Knowledge Base

```bash
# Generate kb_products.json from products.csv
python scripts/build_kb_products.py

# Create compact version for Vapi dashboard
python scripts/create_kb_compact.py
```

### Customizing the AI Prompt

Edit `prompts/vapi_system_prompt.txt` to customize:
- Agent personality and accent
- Discount tiers
- Product suggestion logic
- Termination behavior
- Language switching rules

**Important**: After editing, copy the updated prompt to your Vapi dashboard.

### Currency Support

Automatic conversion for:
- 🇺🇸 USD (Dollars) - 1.0x
- 🇮🇳 INR (Rupees) - 83.0x
- 🇪🇺 EUR (Euros) - 0.92x
- 🇬🇧 GBP (Pounds) - 0.79x
- 🇦🇪 AED (Dirhams) - 3.67x

Edit conversion rates in `src/working.py` (lines 608-612).

## 📈 Analytics & Reporting

### Lead Scoring

- **Hot (90-100)**: Highly interested, ready to buy
- **Warm (40-89)**: Interested but has hesitations
- **Cold (0-39)**: Not interested or callback requested

### Sentiment Analysis

Extracted from call transcripts:
- Positive, Neutral, Negative
- Emotions: Satisfied, Curious, Frustrated, etc.

### Export Data

`data/output.csv` can be imported into:
- Google Sheets / Excel for analysis
- CRM systems (Salesforce, HubSpot)
- BI tools (Tableau, Power BI)

## 🛡️ Privacy & Compliance

- ✅ GDPR compliant data handling
- ✅ Consent tracking for callbacks
- ✅ Email opt-in with confirmation
- ✅ No sensitive data disclosure (payment info, passwords)
- ✅ Secure credential storage (.env not committed)

## 🐛 Troubleshooting

### Calls Not Initiating

1. Check `config/.env` credentials are correct
2. Verify Vapi Assistant ID is active
3. Check phone number format (E.164: +1234567890)
4. Review Vapi dashboard for error logs

### SMS Not Sending

1. Verify Twilio credentials in `config/.env`
2. Check Twilio account balance
3. Ensure phone numbers are verified (Twilio trial)
4. Review `output.csv` for "Failed (SMS)" status

### AI Hallucinating Data

1. Ensure `store_knowledge_v1.txt` is uploaded to Vapi
2. Verify system prompt includes data verification rules
3. Check `kb_reinforcement` variable in `src/working.py`
4. Test with `--dry` flag to review payload

### Callback Not Triggering

1. Check `callback_requested` in `output.csv`
2. Verify `callback_minutes` is a valid integer
3. Review async task creation in `src/working.py` (line 447)

## 📝 Best Practices

1. **Test with Dry Run**: Always test with `--dry` flag first
2. **Start Small**: Begin with 1-2 customers in `input.csv`
3. **Monitor Logs**: Watch `output.csv` in real-time during calls
4. **Update Knowledge Base**: Keep `store_knowledge_v1.txt` current
5. **Review Transcripts**: Analyze conversations to improve prompts
6. **Rate Limiting**: Add delays between calls to avoid API limits

## 🔄 Updating the System

### Update AI Prompt
1. Edit `prompts/vapi_system_prompt.txt`
2. Copy to Vapi dashboard
3. Test with a single call

### Update Product Catalog
1. Edit `knowledge_base/products.csv`
2. Run `python scripts/build_kb_products.py`
3. Upload new `kb_products_small.json` to Vapi

### Update Store Policies
1. Edit `knowledge_base/store_knowledge_v1.txt`
2. Re-upload to Vapi dashboard

## 📞 Support

For issues or questions:
- Review `SETUP.md` for detailed configuration
- Check Vapi documentation: https://docs.vapi.ai/
- Review call transcripts in `data/output.csv`

## 📄 License

This project is provided as-is for internal use.

---

**Built with ❤️ using Vapi AI, Twilio, and Python**
