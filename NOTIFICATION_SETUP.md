# SMS and Telegram Notification Setup Guide

## Option 1: CircuitDigest SMS (Recommended for India)

### Step 1: Create Account
1. Go to https://circuitdigest.cloud
2. Sign up for a free account
3. Verify your email

### Step 2: Get API Key
1. Login to your dashboard
2. Navigate to API section
3. Copy your API key

### Step 3: Configure
Add to your `.env` file:
```bash
SMS_ENABLED=true
CIRCUITDIGEST_API_KEY=your_api_key_here
SMS_RECIPIENT_NUMBER=+919131544566  # Your phone number with country code
```

### SMS Format
You'll receive messages like:
```
🚨 SCAM ALERT
Type: KYC Fraud
Confidence: 85%
Severity: HIGH
Intel: UPI: scammer@paytm
Session: session-abc1
```

---

## Option 2: Telegram Bot (Free & Unlimited)

### Step 1: Create Bot
1. Open Telegram app
2. Search for `@BotFather`
3. Send `/newbot`
4. Follow prompts to create your bot
5. Copy the **Bot Token** (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Step 2: Get Chat ID
1. Send a message to your bot (any message)
2. Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
3. Find `"chat":{"id":123456789}` in the response
4. Copy that number (your Chat ID)

### Step 3: Configure
Add to your `.env` file:
```bash
TELEGRAM_ENABLED=true
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789
```

### Telegram Message Format
You'll receive rich formatted messages with:
- 🔴 Severity indicator (color-coded emoji)
- Scam type and confidence
- Message preview
- Extracted intelligence (UPI, phone, links)
- Session ID and timestamp

---

## Testing Notifications

### Test SMS:
```python
from notification_service import NotificationService
from models import ExtractedData

notifier = NotificationService()
result = notifier.send_scam_alert(
    session_id="test-001",
    confidence=0.85,
    extracted_data={'upiIds': ['test@paytm'], 'phoneNumbers': ['9876543210']},
    message_text="Test scam message",
    detection_breakdown={'financialThreat': 0.9, 'urgency': 0.8}
)
print(result)  # {'webhook': False, 'sms': True, 'telegram': False}
```

### Test Telegram:
Same code as above, but with `TELEGRAM_ENABLED=true` in `.env`

---

## Troubleshooting

### SMS Not Sending
- ✅ Check API key is correct
- ✅ Verify phone number format: `+91` prefix required
- ✅ Check CircuitDigest account has credits
- ✅ Look at logs for error messages

### Telegram Not Sending
- ✅ Verify bot token is correct
- ✅ Make sure you sent at least one message to the bot first
- ✅ Check chat ID is a number (not a username)
- ✅ Ensure bot is not blocked

### Both Enabled
You can enable both SMS and Telegram simultaneously. The system will send to all enabled channels.

---

## Cost Comparison

| Service | Free Tier | Cost per SMS | Best For |
|---------|-----------|--------------|----------|
| CircuitDigest | Limited free credits | Varies | Production, India |
| Telegram | Unlimited | Free | Development, Testing |

**Recommendation:** Use Telegram for development and testing, switch to SMS for production alerts.
