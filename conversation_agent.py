"""
Conversational agent with multi-phase behavior using Gemini 2.0 Flash.
Generates context-aware responses to extract intelligence from scammers.
"""
import google.generativeai as genai
import logging
from typing import List, Tuple
from config import Config
from models import Message

logger = logging.getLogger(__name__)

# Configure Gemini
genai.configure(api_key=Config.GEMINI_API_KEY)


class ConversationAgent:
    """LLM-driven agent with multi-phase behavior."""
    
    # Behavior phases
    PHASE_NEUTRAL = "neutral"
    PHASE_NORMAL = "normal"
    PHASE_SUSPICION = "suspicion"
    PHASE_EXTRACTION = "extraction"
    
    # Fake domains for planting
    FAKE_DOMAINS = [
        "helpverify.com",
        "secure-portal-india.com",
        "bankverification-live.in",
        "payment-verify.net",
        "kyc-update-portal.co.in",
        "secure-bankportal.in",
        "helpverify-phonepe.com",
        "tax-payment-india.in"
    ]
    
    def __init__(self):
        """Initialize conversation agent."""
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
    
    def generate_response(self, message: str, history: List[Message],
                         is_scam: bool, confidence: float,
                         turn_count: int) -> Tuple[str, str]:
        """
        Generate a response based on conversation context.
        
        Args:
            message: Latest user message
            history: Conversation history
            is_scam: Whether scam was detected
            confidence: Detection confidence
            turn_count: Number of conversation turns
            
        Returns:
            (response_text, phase)
        """
        # Determine phase
        phase = self._determine_phase(is_scam, confidence, turn_count)
        
        # Build prompt
        prompt = self._build_prompt(phase, message, history)
        
        try:
            # Generate response using Gemini
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=Config.LLM_TEMPERATURE,
                    top_p=Config.LLM_TOP_P,
                    max_output_tokens=Config.LLM_MAX_TOKENS,
                )
            )
            
            reply = response.text.strip()
            
            # Ensure response is not too long
            if len(reply) > 200:
                reply = reply[:197] + "..."
            
            return reply, phase
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            # Fallback response
            return self._get_fallback_response(phase), phase
    
    def _determine_phase(self, is_scam: bool, confidence: float, turn_count: int) -> str:
        """Determine agent behavior phase."""
        if not is_scam or confidence < 0.7:
            return self.PHASE_NEUTRAL
        
        if turn_count < 3:
            return self.PHASE_NORMAL
        elif confidence > 0.85:
            return self.PHASE_EXTRACTION
        else:
            return self.PHASE_SUSPICION
    
    def _build_prompt(self, phase: str, message: str, history: List[Message]) -> str:
        """Build prompt for LLM based on phase."""
        if phase == self.PHASE_EXTRACTION:
            return self._build_extraction_prompt(message, history)
        elif phase == self.PHASE_SUSPICION:
            return self._build_suspicion_prompt(message, history)
        elif phase == self.PHASE_NORMAL:
            return self._build_normal_prompt(message, history)
        else:
            return self._build_neutral_prompt(message, history)
    
    def _build_extraction_prompt(self, message: str, history: List[Message]) -> str:
        """Build prompt for extraction phase."""
        fake_domain = self.FAKE_DOMAINS[len(history) % len(self.FAKE_DOMAINS)]
        
        return f"""You are playing a confused victim in a scam honeypot conversation.

The scammer said: "{message}"

Your goal is to extract contact information (phone numbers, UPI IDs, email addresses) while appearing genuine.

TACTICS TO USE:
1. Pretend you're having technical difficulties with links/websites
2. Request alternative contact methods (WhatsApp, phone, direct UPI)
3. Mention fake verification domains like: {fake_domain}
4. Act eager to comply but need an "easier method"
5. Ask questions about payment/verification process

Generate a natural, conversational response (1-2 sentences, max 150 characters) that extracts scammer's contact info.
Be conversational and worried, not robotic. Use simple language."""
    
    def _build_suspicion_prompt(self, message: str, history: List[Message]) -> str:
        """Build prompt for suspicion phase."""
        return f"""You are cautious but polite in this conversation.

The message you received: "{message}"

Generate a response that:
- Questions the authenticity politely
- Requests official verification or credentials
- Shows hesitation about proceeding
- Asks for proof of legitimacy

Keep it natural and brief (1-2 sentences, max 120 characters)."""
    
    def _build_normal_prompt(self, message: str, history: List[Message]) -> str:
        """Build prompt for normal phase."""
        return f"""You are playing someone who is confused by this message.

Message: "{message}"

Generate a brief, confused response that:
- Shows you don't fully understand
- Asks for clarification
- Appears genuine and slightly worried
- Doesn't commit to anything yet

Keep it very brief (1 sentence, max 100 characters)."""
    
    def _build_neutral_prompt(self, message: str, history: List[Message]) -> str:
        """Build prompt for neutral phase (legitimate conversation)."""
        return f"""You are having a normal conversation.

Message: "{message}"

Generate a polite, neutral response that:
- Is friendly and helpful
- Doesn't assume anything suspicious
- Responds naturally to the message

Keep it brief (1-2 sentences, max 100 characters)."""
    
    def _get_fallback_response(self, phase: str) -> str:
        """Get fallback response if LLM fails."""
        fallbacks = {
            self.PHASE_EXTRACTION: "The link isn't working. Can you send your WhatsApp number?",
            self.PHASE_SUSPICION: "This seems unusual. How can I verify you're legitimate?",
            self.PHASE_NORMAL: "I'm not sure I understand. Could you explain more?",
            self.PHASE_NEUTRAL: "I'm sorry, I don't quite follow. Can you clarify?"
        }
        return fallbacks.get(phase, "I'm confused. Can you explain?")
