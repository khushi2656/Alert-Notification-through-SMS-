"""
Notification service for scam detection alerts.
Supports CircuitDigest SMS, Telegram Bot, and Webhooks.
"""
import requests
import logging
from typing import Dict, Any, Optional
from config import Config

logger = logging.getLogger(__name__)


class NotificationService:
    """Service to send notifications when scams are detected."""
    
    def __init__(self):
        """Initialize notification service."""
        self.enabled = Config.ENABLE_NOTIFICATIONS
        self.webhook_url = Config.NOTIFICATION_WEBHOOK_URL
        
        # SMS configuration (CircuitDigest)
        self.sms_enabled = getattr(Config, 'SMS_ENABLED', False)
        self.sms_api_key = getattr(Config, 'CIRCUITDIGEST_API_KEY', None)
        self.sms_api_url = getattr(Config, 'CIRCUITDIGEST_API_URL', 'https://www.circuitdigest.cloud/api/v1/send_sms')
        self.sms_recipient = getattr(Config, 'SMS_RECIPIENT_NUMBER', None)
        
        # Telegram configuration
        self.telegram_enabled = getattr(Config, 'TELEGRAM_ENABLED', False)
        self.telegram_bot_token = getattr(Config, 'TELEGRAM_BOT_TOKEN', None)
        self.telegram_chat_id = getattr(Config, 'TELEGRAM_CHAT_ID', None)
    
    def send_scam_alert(self, session_id: str, confidence: float, 
                       extracted_data: Dict[str, Any], 
                       message_text: str,
                       detection_breakdown: Optional[Dict[str, float]] = None) -> Dict[str, bool]:
        """
        Send a scam detection alert via all enabled channels.
        
        Args:
            session_id: Session identifier
            confidence: Detection confidence score
            extracted_data: Extracted intelligence
            message_text: The scam message text
            detection_breakdown: Breakdown of detection scores
            
        Returns:
            Dict with status of each notification channel
        """
        results = {
            'webhook': False,
            'sms': False,
            'telegram': False
        }
        
        if not self.enabled:
            logger.info("Notifications disabled, skipping all alerts")
            return results
        
        # Determine scam type from breakdown
        scam_type = self._determine_scam_type(detection_breakdown or {})
        
        # Send webhook notification
        if self.webhook_url:
            results['webhook'] = self._send_webhook(
                session_id, confidence, extracted_data, message_text
            )
        
        # Send SMS notification
        if self.sms_enabled and self.sms_api_key and self.sms_recipient:
            results['sms'] = self._send_sms(
                session_id, confidence, scam_type, extracted_data, message_text
            )
        
        # Send Telegram notification
        if self.telegram_enabled and self.telegram_bot_token and self.telegram_chat_id:
            results['telegram'] = self._send_telegram(
                session_id, confidence, scam_type, extracted_data, message_text
            )
        
        return results

    
    def _send_webhook(self, session_id: str, confidence: float,
                     extracted_data: Dict[str, Any], message_text: str) -> bool:
        """Send webhook notification."""
        try:
            payload = self._build_payload(session_id, confidence, extracted_data, message_text)
            response = requests.post(
                self.webhook_url,
                json=payload,
                timeout=5
            )
            
            if response.status_code == 200:
                logger.info(f"Webhook alert sent for session {session_id}")
                return True
            else:
                logger.error(f"Webhook failed with status {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending webhook: {e}")
            return False
    
    def _send_sms(self, session_id: str, confidence: float, scam_type: str,
                  extracted_data: Dict[str, Any], message_text: str) -> bool:
        """Send SMS via CircuitDigest API."""
        try:
            # Build SMS components
            severity = self._get_severity(confidence)
            
            # Extract key intelligence
            intel_summary = []
            if extracted_data.get('upiIds'):
                intel_summary.append(f"UPI: {extracted_data['upiIds'][0]}")
            if extracted_data.get('phoneNumbers'):
                intel_summary.append(f"Ph: {extracted_data['phoneNumbers'][0]}")
            
            intel_text = ", ".join(intel_summary[:2]) if intel_summary else "No data yet"
            
            # CircuitDigest API payload (requires template variables)
            payload = {
                'mobiles': self.sms_recipient.replace('+', ''),  # String, not array
                'var1': f"SCAM ALERT: {scam_type}",
                'var2': f"Confidence: {confidence*100:.0f}% | {intel_text}"
            }
            
            headers = {
                'Authorization': self.sms_api_key,
                'Content-Type': 'application/json'
            }
            
            # Add template ID as query parameter if available
            url = self.sms_api_url
            template_id = getattr(Config, 'CIRCUITDIGEST_TEMPLATE_ID', None)
            if template_id:
                url = f"{url}?ID={template_id}"
            
            response = requests.post(
                url,
                json=payload,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info(f"SMS alert sent for session {session_id}")
                return True
            else:
                logger.error(f"SMS failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending SMS: {e}")
            return False
    
    def _send_telegram(self, session_id: str, confidence: float, scam_type: str,
                      extracted_data: Dict[str, Any], message_text: str) -> bool:
        """Send Telegram message via Bot API."""
        try:
            # Build Telegram message with formatting
            telegram_text = self._build_telegram_message(
                scam_type, confidence, extracted_data, message_text, session_id
            )
            
            # Telegram Bot API
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            payload = {
                'chat_id': self.telegram_chat_id,
                'text': telegram_text,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                logger.info(f"Telegram alert sent for session {session_id}")
                return True
            else:
                logger.error(f"Telegram failed with status {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending Telegram: {e}")
            return False
    
    def _build_sms_message(self, scam_type: str, confidence: float,
                          extracted_data: Dict[str, Any], session_id: str) -> str:
        """Build SMS message text (160 char limit friendly)."""
        severity = self._get_severity(confidence)
        
        # Extract key intelligence
        intel_summary = []
        if extracted_data.get('upiIds'):
            intel_summary.append(f"UPI: {extracted_data['upiIds'][0]}")
        if extracted_data.get('phoneNumbers'):
            intel_summary.append(f"Ph: {extracted_data['phoneNumbers'][0]}")
        if extracted_data.get('suspiciousLinks'):
            intel_summary.append("Link detected")
        
        intel_text = ", ".join(intel_summary[:2]) if intel_summary else "No data yet"
        
        # Build concise message
        message = (
            f"🚨 SCAM ALERT\n"
            f"Type: {scam_type}\n"
            f"Confidence: {confidence*100:.0f}%\n"
            f"Severity: {severity.upper()}\n"
            f"Intel: {intel_text}\n"
            f"Session: {session_id[:12]}"
        )
        
        return message
    
    def _build_telegram_message(self, scam_type: str, confidence: float,
                               extracted_data: Dict[str, Any], 
                               message_text: str, session_id: str) -> str:
        """Build rich Telegram message with HTML formatting."""
        severity = self._get_severity(confidence)
        severity_emoji = {
            'critical': '🔴',
            'high': '🟠',
            'medium': '🟡',
            'low': '🟢'
        }.get(severity, '⚪')
        
        # Build intelligence summary
        intel_lines = []
        if extracted_data.get('upiIds'):
            intel_lines.append(f"💳 UPI: <code>{', '.join(extracted_data['upiIds'])}</code>")
        if extracted_data.get('phoneNumbers'):
            intel_lines.append(f"📱 Phone: <code>{', '.join(extracted_data['phoneNumbers'])}</code>")
        if extracted_data.get('suspiciousLinks'):
            intel_lines.append(f"🔗 Links: {len(extracted_data['suspiciousLinks'])} detected")
        if extracted_data.get('emails'):
            intel_lines.append(f"📧 Email: <code>{', '.join(extracted_data['emails'])}</code>")
        
        intel_text = "\n".join(intel_lines) if intel_lines else "No intelligence extracted yet"
        
        # Truncate message for preview
        message_preview = message_text[:100] + "..." if len(message_text) > 100 else message_text
        
        message = (
            f"{severity_emoji} <b>SCAM DETECTED</b>\n\n"
            f"<b>Type:</b> {scam_type}\n"
            f"<b>Confidence:</b> {confidence*100:.0f}%\n"
            f"<b>Severity:</b> {severity.upper()}\n\n"
            f"<b>Message Preview:</b>\n<i>{message_preview}</i>\n\n"
            f"<b>Extracted Intelligence:</b>\n{intel_text}\n\n"
            f"<b>Session ID:</b> <code>{session_id}</code>\n"
            f"<b>Time:</b> {self._get_time_string()}"
        )
        
        return message
    
    def _build_payload(self, session_id: str, confidence: float,
                      extracted_data: Dict[str, Any], message_text: str) -> Dict[str, Any]:
        """Build webhook notification payload."""
        return {
            "type": "scam_detected",
            "sessionId": session_id,
            "confidence": confidence,
            "message": message_text[:200],
            "extractedData": extracted_data,
            "severity": self._get_severity(confidence),
            "timestamp": self._get_timestamp()
        }
    
    def _determine_scam_type(self, breakdown: Dict[str, float]) -> str:
        """Determine scam type from detection breakdown."""
        if not breakdown:
            return "Unknown Scam"
        
        # Find highest scoring category
        max_category = max(breakdown.items(), key=lambda x: x[1])
        category_name = max_category[0]
        
        scam_types = {
            'urgency': 'Urgency Scam',
            'financialThreat': 'Financial Threat',
            'authoritySpoofing': 'Authority Impersonation',
            'credentialRequest': 'Credential Theft',
            'suspiciousPhrases': 'Phishing Attempt',
            'advanced': 'KYC Fraud'
        }
        
        return scam_types.get(category_name, 'General Scam')
    
    def _get_severity(self, confidence: float) -> str:
        """Determine alert severity based on confidence."""
        if confidence >= 0.9:
            return "critical"
        elif confidence >= 0.75:
            return "high"
        elif confidence >= 0.6:
            return "medium"
        else:
            return "low"
    
    def _get_timestamp(self) -> int:
        """Get current timestamp in milliseconds."""
        import time
        return int(time.time() * 1000)
    
    def _get_time_string(self) -> str:
        """Get formatted time string."""
        from datetime import datetime
        return datetime.now().strftime("%I:%M %p, %d %b %Y")
