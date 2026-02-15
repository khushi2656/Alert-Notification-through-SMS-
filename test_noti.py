from notification_service import NotificationService
from models import ExtractedData

notifier = NotificationService()
result = notifier.send_scam_alert(
    session_id="test-001",
    confidence=0.85,
    extracted_data={'upiIds': ['test@paytm'], 'phoneNumbers': ['9876543210']},
    message_text="Test scam message",
    detection_breakdown={'financialThreat': 0.9, 'urgency': 0.8}
)
print(result)  # {'webhook': False, 'sms': True, 'telegram': False}