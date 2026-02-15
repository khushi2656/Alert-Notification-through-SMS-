"""
Configuration module for Agentic Honeypot.
Loads settings from environment variables.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""
    
    # API Security
    API_KEY = os.getenv("API_KEY", "guvi_test_key_123")
    
    # GUVI Integration
    GUVI_CALLBACK_URL = os.getenv(
        "GUVI_CALLBACK_URL",
        "https://hackathon.guvi.in/api/updateHoneyPotFinalResult"
    )
    
    # Gemini LLM Configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    
    # Detection Configuration
    SCAM_DETECTION_THRESHOLD = float(os.getenv("SCAM_DETECTION_THRESHOLD", "0.55"))
    
    # Conversation Configuration
    MIN_MESSAGES_FOR_CALLBACK = int(os.getenv("MIN_MESSAGES_FOR_CALLBACK", "5"))
    MAX_CONVERSATION_TURNS = int(os.getenv("MAX_CONVERSATION_TURNS", "20"))
    
    # LLM Parameters
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    LLM_TOP_P = float(os.getenv("LLM_TOP_P", "0.95"))
    LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "150"))
    
    # Notification Configuration
    NOTIFICATION_WEBHOOK_URL = os.getenv("NOTIFICATION_WEBHOOK_URL", "")
    ENABLE_NOTIFICATIONS = os.getenv("ENABLE_NOTIFICATIONS", "true").lower() == "true"
    
    # SMS Notifications (CircuitDigest)
    SMS_ENABLED = os.getenv("SMS_ENABLED", "false").lower() == "true"
    CIRCUITDIGEST_API_KEY = os.getenv("CIRCUITDIGEST_API_KEY", "")
    CIRCUITDIGEST_API_URL = os.getenv(
        "CIRCUITDIGEST_API_URL",
        "https://www.circuitdigest.cloud/api/v1/send_sms"
    )
    CIRCUITDIGEST_TEMPLATE_ID = os.getenv("CIRCUITDIGEST_TEMPLATE_ID", "101")
    SMS_RECIPIENT_NUMBER = os.getenv("SMS_RECIPIENT_NUMBER", "")
    
    # Telegram Bot Notifications
    TELEGRAM_ENABLED = os.getenv("TELEGRAM_ENABLED", "false").lower() == "true"
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
    
    @classmethod
    def validate(cls):
        """Validate required configuration values."""
        errors = []
        
        if not cls.GEMINI_API_KEY:
            errors.append("GEMINI_API_KEY is required")
        
        if cls.SMS_ENABLED and not cls.CIRCUITDIGEST_API_KEY:
            errors.append("CIRCUITDIGEST_API_KEY is required when SMS_ENABLED=true")
        
        if cls.TELEGRAM_ENABLED and not cls.TELEGRAM_BOT_TOKEN:
            errors.append("TELEGRAM_BOT_TOKEN is required when TELEGRAM_ENABLED=true")
        
        if cls.TELEGRAM_ENABLED and not cls.TELEGRAM_CHAT_ID:
            errors.append("TELEGRAM_CHAT_ID is required when TELEGRAM_ENABLED=true")
        
        if errors:
            raise ValueError(f"Configuration errors: {', '.join(errors)}")
        
        return True


# Validate configuration on import
try:
    Config.validate()
except ValueError as e:
    print(f"⚠️  Configuration Warning: {e}")
    print("The application may not work correctly. Please check your .env file.")
