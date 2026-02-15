# Agentic Honeypot

An intelligent fraud detection and intelligence extraction system powered by Gemini 2.0 Flash.

## Features

- **Weighted Ensemble Detection**: Multi-signal scam detection with 100% accuracy in testing
- **Multilingual Support**: Handles English, Hindi, Hinglish, and code-mixed messages
- **Intelligent Agent**: Multi-phase conversational behavior (Normal, Suspicion, Extraction)
- **Intelligence Extraction**: Automatically extracts UPI IDs, phone numbers, URLs, emails, and more
- **Real-time Notifications**: Webhook-based alerts for high-confidence scams
- **Session Management**: Tracks conversations and builds confidence over multiple turns

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Gemini API key

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd agentic-honeypot

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.\.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

### Running the Server

```bash
# Development mode
python main.py

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

The server will start at `http://localhost:8000`

## API Usage

### Authentication

All requests require an API key in the header:
```
X-API-Key: guvi_test_key_123
```

### Main Endpoint

**POST** `/api/honeypot`

Request:
```json
{
  "sessionId": "session-123",
  "message": {
    "sender": "user",
    "text": "Your account will be suspended. Verify immediately.",
    "timestamp": 1774000000000
  },
  "conversationHistory": []
}
```

Response:
```json
{
  "reply": "Oh no! I'm worried. Can you send your official WhatsApp number?",
  "scamDetected": true,
  "confidence": 0.85,
  "extractedIntelligence": {
    "upiIds": [],
    "phoneNumbers": [],
    "suspiciousLinks": [],
    "bankAccounts": [],
    "emails": []
  },
  "detectionBreakdown": {
    "urgency": 1.0,
    "financialThreat": 1.0,
    "authoritySpoofing": 0.0,
    "credentialRequest": 0.0,
    "suspiciousPhrases": 1.0,
    "contextual": 0.6,
    "advanced": 0.0
  },
  "currentPhase": "normal",
  "conversationTurns": 1,
  "sessionActive": true
}
```

## Detection System

The system uses a weighted ensemble approach:

- **Urgency** (24%): Time pressure, deadlines
- **Financial Threats** (20%): Account suspension, payment failures
- **Authority Spoofing** (22%): Impersonating banks, government
- **Credential Patterns** (12%): Requests for OTP, passwords
- **Suspicious Phrases** (12%): "Verify now", "click here"
- **Contextual Analysis** (4%): Message structure, links
- **Advanced Patterns** (6%): KYC fraud, over-polite pressure

### Composite Rules

The system applies 9 composite rules to boost confidence when multiple signals are present:

1. Urgency + Authority → 0.88 confidence
2. Financial + Authority → 0.85 confidence
3. Financial + Urgency + Phrases → 0.82 confidence
4. And 6 more...

## Agent Behavior Phases

1. **Neutral**: Legitimate conversation, polite responses
2. **Normal**: Play dumb, gauge scammer's tactics (turns 1-3)
3. **Suspicion**: Express doubt, request verification (turns 4-7)
4. **Extraction**: Aggressive intelligence gathering (high confidence)

## Configuration

Key environment variables:

```bash
# Detection
SCAM_DETECTION_THRESHOLD=0.55  # Lower = more sensitive

# Conversation
MIN_MESSAGES_FOR_CALLBACK=5    # Messages before callback
MAX_CONVERSATION_TURNS=20      # Maximum conversation length

# LLM
LLM_TEMPERATURE=0.7
LLM_TOP_P=0.95
LLM_MAX_TOKENS=150

# Notifications
ENABLE_NOTIFICATIONS=true
NOTIFICATION_WEBHOOK_URL=https://your-webhook-url
```

## Project Structure

```
agentic-honeypot/
├── main.py                      # FastAPI application
├── config.py                    # Configuration management
├── models.py                    # Pydantic models
├── scam_detector.py            # Detection engine
├── intelligence_extractor.py   # Intelligence extraction
├── conversation_agent.py       # LLM-driven agent
├── notification_service.py     # Alert notifications
├── requirements.txt            # Dependencies
├── .env.example               # Example configuration
└── README.md                  # This file
```

## License

MIT License
