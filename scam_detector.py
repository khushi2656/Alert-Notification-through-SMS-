"""
Weighted ensemble scam detection engine.
Detects scams using multi-signal pattern matching with composite rules.
"""
import re
from typing import Dict, Tuple
from models import DetectionBreakdown


class ScamDetector:
    """Multi-signal weighted ensemble scam detection."""
    
    # Category weights (must sum to 1.0)
    WEIGHTS = {
        'urgency': 0.24,
        'financial': 0.20,
        'authority': 0.22,
        'credentials': 0.12,
        'phrases': 0.12,
        'contextual': 0.04,
        'advanced': 0.06
    }
    
    # Urgency patterns (24% weight)
    URGENCY_PATTERNS = [
        r'\b(immediately|urgent|asap|right now|turant|abhi|jaldi)\b',
        r'\b(within \d+ hours?|today|tonight|aaj)\b',
        r'\b(last chance|final warning|akhri mauka)\b',
        r'\b(expires?|expiring|khatam ho jayega)\b',
        r'\b(hurry|quick|fast|tezi se)\b'
    ]
    
    # Financial threat patterns (20% weight)
    FINANCIAL_PATTERNS = [
        r'\b(suspend|block|freeze|deactivate|band|lock)\b.*\b(account|khata)\b',
        r'\b(account|khata)\b.*\b(suspend|block|freeze|band)\b',
        r'\b(payment fail|transaction fail|payment pending)\b',
        r'\b(unauthorized|unauthorised)\b.*\b(transaction|payment)\b',
        r'\b(transaction|payment)\b.*\b(unauthorized|unauthorised)\b',
        r'\b(fine|penalty|charge|jurmana|fees)\b',
        r'\b(refund|cashback|reward|inam)\b.*\b(claim|collect|le lo)\b',
        r'\b(incomplete|pending|expired)\b.*\b(kyc|verification)\b'
    ]
    
    # Authority spoofing patterns (22% weight)
    AUTHORITY_PATTERNS = [
        r'\b(bank|paytm|phonepe|google pay|gpay)\b.*\b(official|team|support|care)\b',
        r'\b(customer care|support team|help desk|helpline)\b',
        r'\b(government|sarkar|rbi|income tax|police)\b',
        r'\b(from bank|bank ki taraf se|main.*bol raha hun)\b',
        r'\b(officer|agent|representative|adhikari)\b'
    ]
    
    # Credential request patterns (12% weight)
    CREDENTIAL_PATTERNS = [
        r'\b(otp|cvv|pin|password|passcode)\b',
        r'\b(card number|debit card|credit card)\b',
        r'\b(account number|bank account|khata number)\b',
        r'\b(aadhar|aadhaar|pan card)\b',
        r'\b[\w\.-]+@(?:paytm|ybl|okaxis|oksbi|phonepe)\b'  # UPI IDs in message
    ]
    
    # Suspicious phrases (12% weight)
    SUSPICIOUS_PHRASES = [
        r'\b(verify now|update now|confirm now|abhi verify)\b',
        r'\b(click here|click link|link par click)\b',
        r'\b(send|share|provide|dijiye|bhejo|de do)\b.*\b(details|info|information)\b',
        r'\b(kindly|kripya|meherbani)\b.*\b(urgent|immediately|turant)\b',
        r'\b(congratulations|winner|prize|lottery|jeet)\b'
    ]
    
    # Over-polite pressure patterns
    POLITE_PRESSURE_PATTERNS = [
        r'\b(kindly|kripya|please|meherbani)\b',
        r'\b(sir|madam|respected|dear customer)\b',
        r'\b(request|humble request|anurodh)\b'
    ]
    
    # Hindi/Hinglish patterns
    HINDI_PATTERNS = [
        r'\b(aapka|aapko|aap|tumhara)\b',
        r'\b(karo|kijiye|dijiye|bhejo)\b',
        r'\b(nahin to|warna|otherwise)\b',
        r'\b(abhi|turant|jaldi|immediately)\b'
    ]
    
    def __init__(self, threshold: float = 0.55):
        """Initialize detector with confidence threshold."""
        self.threshold = threshold
    
    def detect(self, text: str) -> Tuple[bool, float, DetectionBreakdown]:
        """
        Detect if text is a scam.
        
        Returns:
            (is_scam, confidence, breakdown)
        """
        text_lower = text.lower()
        
        # Calculate individual scores
        urgency_score = self._score_patterns(text_lower, self.URGENCY_PATTERNS)
        financial_score = self._score_patterns(text_lower, self.FINANCIAL_PATTERNS)
        authority_score = self._score_patterns(text_lower, self.AUTHORITY_PATTERNS)
        credential_score = self._score_patterns(text_lower, self.CREDENTIAL_PATTERNS)
        phrases_score = self._score_patterns(text_lower, self.SUSPICIOUS_PHRASES)
        
        # Contextual analysis
        contextual_score = self._analyze_context(text, text_lower)
        
        # Advanced patterns
        advanced_score = self._detect_advanced_patterns(text_lower)
        
        # Weighted ensemble score
        weighted_score = (
            urgency_score * self.WEIGHTS['urgency'] +
            financial_score * self.WEIGHTS['financial'] +
            authority_score * self.WEIGHTS['authority'] +
            credential_score * self.WEIGHTS['credentials'] +
            phrases_score * self.WEIGHTS['phrases'] +
            contextual_score * self.WEIGHTS['contextual'] +
            advanced_score * self.WEIGHTS['advanced']
        )
        
        # Apply composite rules for confidence boost
        confidence = self._apply_composite_rules(
            weighted_score,
            urgency_score,
            financial_score,
            authority_score,
            credential_score,
            phrases_score
        )
        
        # Create breakdown
        breakdown = DetectionBreakdown(
            urgency=urgency_score,
            financialThreat=financial_score,
            authoritySpoofing=authority_score,
            credentialRequest=credential_score,
            suspiciousPhrases=phrases_score,
            contextual=contextual_score,
            advanced=advanced_score
        )
        
        is_scam = confidence >= self.threshold
        
        return is_scam, confidence, breakdown
    
    def _score_patterns(self, text: str, patterns: list) -> float:
        """Score text against a list of regex patterns."""
        matches = sum(1 for pattern in patterns if re.search(pattern, text, re.IGNORECASE))
        # More sensitive scoring: each match contributes more
        return min(matches / max(len(patterns) * 0.2, 1), 1.0)
    
    def _analyze_context(self, text: str, text_lower: str) -> float:
        """Analyze contextual signals."""
        score = 0.0
        
        # Excessive capitalization
        if sum(1 for c in text if c.isupper()) / max(len(text), 1) > 0.3:
            score += 0.3
        
        # Excessive punctuation
        if text.count('!') + text.count('?') > 3:
            score += 0.2
        
        # Very short messages with urgency
        if len(text) < 50 and any(word in text_lower for word in ['urgent', 'immediately', 'now']):
            score += 0.3
        
        # Links in message
        if re.search(r'https?://|www\.|bit\.ly|tinyurl', text_lower):
            score += 0.4
        
        return min(score, 1.0)
    
    def _detect_advanced_patterns(self, text: str) -> float:
        """Detect advanced fraud patterns."""
        score = 0.0
        
        # Over-polite + urgency combination
        polite_count = sum(1 for pattern in self.POLITE_PRESSURE_PATTERNS 
                          if re.search(pattern, text, re.IGNORECASE))
        if polite_count >= 2:
            score += 0.4
        
        # Code-mixing detection (Hindi + English)
        hindi_count = sum(1 for pattern in self.HINDI_PATTERNS 
                         if re.search(pattern, text, re.IGNORECASE))
        english_words = len(re.findall(r'\b[a-z]+\b', text))
        
        if hindi_count >= 2 and english_words >= 3:
            score += 0.3  # Code-mixed message
        
        # KYC fraud pattern
        if re.search(r'\bkyc\b', text, re.IGNORECASE):
            kyc_indicators = [
                re.search(r'\b(incomplete|pending|update|verify)\b', text, re.IGNORECASE),
                re.search(r'\b(suspend|block|close)\b', text, re.IGNORECASE),
                re.search(r'\b(click|link|website)\b', text, re.IGNORECASE)
            ]
            if sum(bool(x) for x in kyc_indicators) >= 2:
                score += 0.5
        
        return min(score, 1.0)
    
    def _apply_composite_rules(self, base_score: float, urgency: float, 
                               financial: float, authority: float,
                               credential: float, phrases: float) -> float:
        """Apply composite detection rules for confidence boost."""
        confidence = base_score
        
        # Rule 1: Urgency + Authority = High-confidence scam
        if urgency >= 0.6 and authority >= 0.6:
            confidence = max(confidence, 0.88)
        
        # Rule 2: Financial + Authority = Account takeover
        if financial >= 0.6 and authority >= 0.6:
            confidence = max(confidence, 0.85)
        
        # Rule 3: Financial + Urgency + Phrases
        if financial >= 0.7 and urgency >= 0.7 and phrases >= 0.5:
            confidence = max(confidence, 0.82)
        
        # Rule 4: Urgency + Credentials
        if urgency >= 0.7 and credential >= 0.6:
            confidence = max(confidence, 0.78)
        
        # Rule 5: Authority + Credentials
        if authority >= 0.6 and credential >= 0.6:
            confidence = max(confidence, 0.85)
        
        # Rule 6: Financial + Credentials
        if financial >= 0.6 and credential >= 0.6:
            confidence = max(confidence, 0.80)
        
        # Rule 7: Phrases + Urgency
        if phrases >= 0.6 and urgency >= 0.6:
            confidence = max(confidence, 0.75)
        
        # Rule 8: Authority + Phrases
        if authority >= 0.6 and phrases >= 0.6:
            confidence = max(confidence, 0.75)
        
        # Rule 9: Phrases + Credentials
        if phrases >= 0.6 and credential >= 0.6:
            confidence = max(confidence, 0.72)
        
        return min(confidence, 1.0)
