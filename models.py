"""
Pydantic models for request/response validation and session state.
"""
from typing import List, Optional, Union, Dict, Any
from pydantic import BaseModel, Field


class Message(BaseModel):
    """Represents a single message in the conversation."""
    sender: str = Field(..., description="Message sender: 'user' or 'bot'")
    text: str = Field(..., description="Message content")
    timestamp: int = Field(..., description="Unix timestamp in milliseconds")


class Metadata(BaseModel):
    """Optional metadata about the request."""
    userAgent: Optional[str] = None
    ipAddress: Optional[str] = None
    platform: Optional[str] = None


class APIRequest(BaseModel):
    """Request model for the honeypot endpoint."""
    sessionId: str = Field(..., description="Unique session identifier")
    message: Union[Message, str] = Field(..., description="Latest message from user")
    conversationHistory: List[Message] = Field(default_factory=list, description="Previous messages")
    metadata: Optional[Metadata] = None


class ExtractedData(BaseModel):
    """Intelligence extracted from conversation."""
    upiIds: List[str] = Field(default_factory=list, description="UPI IDs found")
    phoneNumbers: List[str] = Field(default_factory=list, description="Phone numbers found")
    bankAccounts: List[str] = Field(default_factory=list, description="Bank account numbers found")
    emails: List[str] = Field(default_factory=list, description="Email addresses found")
    suspiciousLinks: List[str] = Field(default_factory=list, description="Suspicious URLs found")
    cryptoAddresses: List[str] = Field(default_factory=list, description="Cryptocurrency addresses found")


class DetectionBreakdown(BaseModel):
    """Breakdown of detection scores by category."""
    urgency: float = 0.0
    financialThreat: float = 0.0
    authoritySpoofing: float = 0.0
    credentialRequest: float = 0.0
    suspiciousPhrases: float = 0.0
    contextual: float = 0.0
    advanced: float = 0.0


class APIResponse(BaseModel):
    """Response model for the honeypot endpoint."""
    reply: str = Field(..., description="Bot's response to the user")
    scamDetected: bool = Field(..., description="Whether a scam was detected")
    confidence: float = Field(..., description="Detection confidence score (0.0-1.0)")
    extractedIntelligence: ExtractedData = Field(default_factory=ExtractedData)
    detectionBreakdown: DetectionBreakdown = Field(default_factory=DetectionBreakdown)
    currentPhase: str = Field(default="neutral", description="Agent behavior phase")
    conversationTurns: int = Field(default=0, description="Number of conversation turns")
    sessionActive: bool = Field(default=True, description="Whether session is still active")


class ConversationState(BaseModel):
    """State tracking for a conversation session."""
    conversation_history: List[Message] = Field(default_factory=list)
    detection_scores: List[float] = Field(default_factory=list)
    extracted_intelligence: ExtractedData = Field(default_factory=ExtractedData)
    scam_detected: bool = False
    turn_count: int = 0
    last_confidence: float = 0.0
    callback_sent: bool = False


class CallbackPayload(BaseModel):
    """Payload sent to GUVI callback endpoint."""
    sessionId: str
    extractedData: ExtractedData
    conversationHistory: List[Message]
    detectionDetails: Dict[str, Any]
    metadata: Dict[str, Any]
