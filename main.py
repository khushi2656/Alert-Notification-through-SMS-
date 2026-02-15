"""
FastAPI application for Agentic Honeypot.
Main entry point with API endpoints and session management.
"""
from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.middleware.cors import CORSMiddleware
import logging
from typing import Dict, Optional
import requests
import time

from config import Config
from models import (
    APIRequest, APIResponse, Message, ConversationState,
    CallbackPayload, ExtractedData
)
from scam_detector import ScamDetector
from intelligence_extractor import IntelligenceExtractor
from conversation_agent import ConversationAgent
from notification_service import NotificationService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Agentic Honeypot API",
    description="Intelligent scam detection and intelligence extraction system",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
detector = ScamDetector(threshold=Config.SCAM_DETECTION_THRESHOLD)
extractor = IntelligenceExtractor()
agent = ConversationAgent()
notifier = NotificationService()

# Session storage (in-memory)
conversation_sessions: Dict[str, ConversationState] = {}


async def verify_api_key(x_api_key: Optional[str] = Header(None)) -> bool:
    """Verify API key from header."""
    if x_api_key != Config.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return True


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "online",
        "service": "Agentic Honeypot API",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Service health status."""
    return {"status": "healthy"}


@app.post("/api/honeypot", response_model=APIResponse)
async def honeypot_endpoint(
    request: APIRequest,
    x_api_key: Optional[str] = Header(None)
):
    """
    Main honeypot endpoint for scam detection and conversation.
    
    Requires X-API-Key header for authentication.
    """
    # Verify API key
    await verify_api_key(x_api_key)
    
    try:
        # Parse message
        if isinstance(request.message, str):
            message_text = request.message
            message_obj = Message(
                sender="user",
                text=message_text,
                timestamp=int(time.time() * 1000)
            )
        else:
            message_obj = request.message
            message_text = message_obj.text
        
        # Get or create session
        session_id = request.sessionId
        if session_id not in conversation_sessions:
            conversation_sessions[session_id] = ConversationState()
        
        session = conversation_sessions[session_id]
        
        # Detect scam
        is_scam, confidence, breakdown = detector.detect(message_text)
        
        # Update session
        session.turn_count += 1
        session.detection_scores.append(confidence)
        session.last_confidence = confidence
        session.scam_detected = session.scam_detected or is_scam
        
        # Extract intelligence
        session.extracted_intelligence = extractor.extract(
            message_text,
            session.extracted_intelligence
        )
        
        # Generate response
        reply, phase = agent.generate_response(
            message_text,
            session.conversation_history,
            is_scam,
            confidence,
            session.turn_count
        )
        
        # Extract intelligence from bot's response too (fake domains planted)
        session.extracted_intelligence = extractor.extract(
            reply,
            session.extracted_intelligence
        )
        
        # Update conversation history
        session.conversation_history.append(message_obj)
        session.conversation_history.append(Message(
            sender="bot",
            text=reply,
            timestamp=int(time.time() * 1000)
        ))
        
        # Send notification if high-confidence scam detected
        if is_scam and confidence >= 0.75 and not session.callback_sent:
            notifier.send_scam_alert(
                session_id,
                confidence,
                session.extracted_intelligence.dict(),
                message_text,
                detection_breakdown=breakdown.dict()
            )
        
        # Check callback condition
        if (session.turn_count >= Config.MIN_MESSAGES_FOR_CALLBACK and 
            session.scam_detected and not session.callback_sent):
            
            # Send to GUVI callback
            send_callback(session_id, session)
            session.callback_sent = True
        
        # Build response
        response = APIResponse(
            reply=reply,
            scamDetected=is_scam,
            confidence=confidence,
            extractedIntelligence=session.extracted_intelligence,
            detectionBreakdown=breakdown,
            currentPhase=phase,
            conversationTurns=session.turn_count,
            sessionActive=session.turn_count < Config.MAX_CONVERSATION_TURNS
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing request: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/debug")
async def debug_endpoint(request: APIRequest):
    """
    Debug endpoint without authentication (for testing only).
    """
    # Reuse the main logic without API key check
    return await honeypot_endpoint(request, x_api_key=Config.API_KEY)


def send_callback(session_id: str, session: ConversationState):
    """Send callback to GUVI endpoint."""
    try:
        payload = CallbackPayload(
            sessionId=session_id,
            extractedData=session.extracted_intelligence,
            conversationHistory=session.conversation_history,
            detectionDetails={
                "finalConfidence": session.last_confidence,
                "detectionScores": session.detection_scores,
                "averageConfidence": sum(session.detection_scores) / len(session.detection_scores)
            },
            metadata={
                "totalMessages": session.turn_count,
                "intelligenceQuality": extractor.assess_quality(session.extracted_intelligence)
            }
        )
        
        response = requests.post(
            Config.GUVI_CALLBACK_URL,
            json=payload.dict(),
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if response.status_code == 200:
            logger.info(f"Callback sent successfully for session {session_id}")
        else:
            logger.warning(f"Callback failed with status {response.status_code}")
            
    except Exception as e:
        logger.error(f"Error sending callback: {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
