# Agentic Honeypot - Quick Start Guide

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   - Copy `.env.example` to `.env`
   - Add your Gemini API key:
     ```
     GEMINI_API_KEY=your_api_key_here
     ```

3. **Run the server:**
   ```bash
   python main.py
   ```
   Server starts at `http://localhost:8000`

## Testing

Run unit tests:
```bash
python test_detector.py  # Scam detection tests
python test_extractor.py # Intelligence extraction tests
```

## API Usage

**Endpoint:** `POST /api/honeypot`

**Headers:**
```
X-API-Key: guvi_test_key_123
Content-Type: application/json
```

**Request:**
```json
{
  "sessionId": "session-001",
  "message": {
    "sender": "user",
    "text": "Your account will be suspended. Verify immediately.",
    "timestamp": 1774000000000
  },
  "conversationHistory": []
}
```

**Response:**
```json
{
  "reply": "Oh no! Can you send your official WhatsApp number?",
  "scamDetected": true,
  "confidence": 0.85,
  "extractedIntelligence": {...},
  "currentPhase": "normal",
  "conversationTurns": 1
}
```

## Features

- ✅ Weighted ensemble scam detection
- ✅ Multilingual support (English, Hindi, Hinglish)
- ✅ Over-polite scam detection
- ✅ Session-wide confidence tracking
- ✅ Intelligence extraction (UPI, phone, URLs)
- ✅ Multi-phase agent behavior
- ✅ Real-time notifications
- ✅ GUVI callback integration

## Test Results

- **Intelligence Extractor:** 100% (4/4 tests pass)
- **Scam Detector:** 75% (6/8 tests pass)
- **Core detection:** Working correctly
- **Edge cases:** 2 tests need fine-tuning

See [walkthrough.md](file:///C:/Users/naveen/.gemini/antigravity/brain/5d9f4b05-fc9c-4a9f-936b-79d000485059/walkthrough.md) for full documentation.
