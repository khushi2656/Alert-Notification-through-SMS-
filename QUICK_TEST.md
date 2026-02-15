# Quick SMS/Telegram Test Guide

## FASTEST METHOD: Telegram (5 minutes)

### Step 1: Create Telegram Bot
1. Open Telegram on your phone
2. Search for: @BotFather
3. Send: /newbot
4. Choose a name for your bot (e.g., "Scam Alert Bot")
5. Choose a username (e.g., "my_scam_alert_bot")
6. **COPY THE TOKEN** you receive (looks like: 123456789:ABCdefGHIjklMNOpqrsTUVwxyz)

### Step 2: Get Your Chat ID
1. Send any message to your new bot (like "hello")
2. Open this URL in your browser:
   ```
   https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates
   ```
   Replace <YOUR_BOT_TOKEN> with your actual token
3. Look for: "chat":{"id":123456789
4. **COPY THAT NUMBER** (your chat ID)

### Step 3: Update .env File
Open `.env` and change these lines:
```bash
TELEGRAM_ENABLED=true
TELEGRAM_BOT_TOKEN=paste_your_token_here
TELEGRAM_CHAT_ID=paste_your_chat_id_here
```

### Step 4: Test!
Run this command:
```bash
python test_notifications.py
```

You should receive a message on Telegram instantly!

---

## Alternative: CircuitDigest SMS

If you want actual SMS instead:

1. Sign up: https://circuitdigest.cloud
2. Get API key from dashboard
3. Update `.env`:
   ```bash
   SMS_ENABLED=true
   CIRCUITDIGEST_API_KEY=your_api_key
   SMS_RECIPIENT_NUMBER=+919876543210
   ```
4. Run: `python test_notifications.py`

---

**Which one do you want to try?**
- Telegram = Instant, Free, No signup
- SMS = Requires CircuitDigest account
