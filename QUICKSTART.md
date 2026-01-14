# 🚀 Quick Start Guide

This is a **5-minute quick start** to get the Cart Recovery Agent running.

## ✅ Prerequisites

- Python 3.8+
- Vapi AI account
- Twilio account
- 10 minutes of setup time

---

## 📋 Step-by-Step Setup

### 1️⃣ Install Dependencies (1 min)

```bash
cd cart-recovery-agent
pip install -r requirements.txt
```

### 2️⃣ Configure Credentials (3 min)

```bash
# Copy the example environment file
cp config/.env.example config/.env

# Edit config/.env with your credentials
# - Get Vapi API key from: https://dashboard.vapi.ai/
# - Get Twilio credentials from: https://console.twilio.com/
```

**Required credentials:**
- `VAPI_API_KEY` - From Vapi dashboard
- `PHONE_NUMBER_ID` - From Vapi phone numbers
- `ASSISTANT_ID` - From Vapi assistants
- `TWILIO_ACCOUNT_SID` - From Twilio console
- `TWILIO_AUTH_TOKEN` - From Twilio console
- `TWILIO_FROM_NUMBER` - Your Twilio phone number

### 3️⃣ Upload Knowledge Base (2 min)

1. Log in to [Vapi Dashboard](https://dashboard.vapi.ai/)
2. Go to your Assistant
3. Upload `knowledge_base/store_knowledge_v1.txt` as a knowledge base file
4. Copy `prompts/vapi_system_prompt.txt` to the System Prompt field
5. Save

### 4️⃣ Prepare Customer Data (1 min)

Edit `data/input.csv`:

```csv
customerName,language,phone,cartItems,cartValue,email,location,city,country
John Doe,en,+1234567890,Blue Sweater,$99,john@example.com,Main St,New York,USA
```

**Important**: Use E.164 phone format (+country_code + number)

### 5️⃣ Test Run (2 min)

```bash
# Dry run (no actual calls)
python src/working.py --dry

# Real test call (use your own phone number in input.csv)
python src/working.py
```

---

## 🎯 What Happens Next?

1. ✅ System reads `data/input.csv`
2. ✅ Makes AI voice call via Vapi
3. ✅ AI agent (Tina) conducts conversation
4. ✅ Sends SMS/Email with checkout link
5. ✅ Logs everything to `data/output.csv`

---

## 📊 Check Results

```bash
# View call logs
cat data/output.csv

# Or open in Excel/Google Sheets
```

---

## 🆘 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| "Missing environmental variables" | Fill all fields in `config/.env` |
| Calls not connecting | Check phone format: +1234567890 |
| SMS not sending | Verify Twilio credentials |
| Import errors | Run from project root directory |

---

## 📚 Need More Help?

- **Detailed Setup**: See `SETUP.md`
- **Full Documentation**: See `DOCUMENTATION.md`
- **Vapi Docs**: https://docs.vapi.ai/

---

**Ready to scale?** Add more customers to `data/input.csv` and run again!
