# CircuitDigest SMS Setup - Template ID Required

## Issue Found

CircuitDigest API requires a **Template ID** to send SMS. This is a required field.

## Solution: Create SMS Template

### Step 1: Login to Dashboard
1. Go to https://www.circuitdigest.cloud
2. Login with your account

### Step 2: Create SMS Template
1. Navigate to **SMS Templates** section
2. Click **Create New Template**
3. Create a template with variables:
   ```
   {var1}
   {var2}
   ```
   Example template:
   ```
   {var1}
   Details: {var2}
   ```
4. **Save and copy the Template ID**

### Step 3: Add to .env
Add this line to your `.env` file:
```bash
CIRCUITDIGEST_TEMPLATE_ID=your_template_id_here
```

### Step 4: Test Again
Run: `python test_notifications.py`

---

## Alternative: Use Telegram (Faster)

If you want to test notifications RIGHT NOW without creating a template:

### Quick Telegram Setup (5 minutes):
1. Open Telegram app
2. Search: `@BotFather`
3. Send: `/newbot`
4. Follow prompts, copy bot token
5. Send "hello" to your bot
6. Get chat ID from: `https://api.telegram.org/bot<TOKEN>/getUpdates`
7. Update `.env`:
   ```bash
   TELEGRAM_ENABLED=true
   TELEGRAM_BOT_TOKEN=your_token
   TELEGRAM_CHAT_ID=your_chat_id
   ```
8. Run: `python test_notifications.py`

---

**Recommendation:** Use Telegram for immediate testing, then add CircuitDigest template ID later for SMS.
