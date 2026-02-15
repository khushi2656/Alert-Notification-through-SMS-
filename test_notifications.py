"""
Test script for notification service.
Tests SMS and Telegram notifications.
"""
from notification_service import NotificationService
from models import ExtractedData


def test_notifications():
    """Test all notification channels."""
    print("=" * 70)
    print("NOTIFICATION SERVICE TEST")
    print("=" * 70)
    
    # Initialize service
    notifier = NotificationService()
    
    # Test data
    session_id = "test-notification-001"
    confidence = 0.85
    scam_message = "Your account KYC is pending. Verify immediately at bit.ly/fake"
    
    extracted_data = {
        'upiIds': ['scammer@paytm'],
        'phoneNumbers': ['9876543210'],
        'suspiciousLinks': ['bit.ly/fake'],
        'emails': [],
        'bankAccounts': [],
        'cryptoAddresses': []
    }
    
    detection_breakdown = {
        'urgency': 0.8,
        'financialThreat': 0.9,
        'authoritySpoofing': 0.7,
        'credentialRequest': 0.0,
        'suspiciousPhrases': 0.8,
        'contextual': 0.6,
        'advanced': 0.5
    }
    
    print("\nTest Configuration:")
    print(f"  Notifications Enabled: {notifier.enabled}")
    print(f"  SMS Enabled: {notifier.sms_enabled}")
    print(f"  Telegram Enabled: {notifier.telegram_enabled}")
    print(f"  Webhook URL: {notifier.webhook_url or 'Not configured'}")
    
    if not notifier.enabled:
        print("\n⚠️  Notifications are disabled in config!")
        print("   Set ENABLE_NOTIFICATIONS=true in .env to test")
        return
    
    print("\n" + "=" * 70)
    print("Sending test notifications...")
    print("=" * 70)
    
    # Send notifications
    results = notifier.send_scam_alert(
        session_id=session_id,
        confidence=confidence,
        extracted_data=extracted_data,
        message_text=scam_message,
        detection_breakdown=detection_breakdown
    )
    
    print("\nResults:")
    print(f"  Webhook: {'[SENT]' if results['webhook'] else '[FAILED/DISABLED]'}")
    print(f"  SMS: {'[SENT]' if results['sms'] else '[FAILED/DISABLED]'}")
    print(f"  Telegram: {'[SENT]' if results['telegram'] else '[FAILED/DISABLED]'}")
    
    # Summary
    sent_count = sum(results.values())
    total_enabled = sum([
        bool(notifier.webhook_url),
        notifier.sms_enabled,
        notifier.telegram_enabled
    ])
    
    print("\n" + "=" * 70)
    print(f"SUMMARY: {sent_count}/{total_enabled} notifications sent successfully")
    print("=" * 70)
    
    if sent_count == 0:
        print("\n[TIPS]")
        print("   - For SMS: Set SMS_ENABLED=true and add CircuitDigest API key")
        print("   - For Telegram: Set TELEGRAM_ENABLED=true and add bot token/chat ID")
        print("   - See NOTIFICATION_SETUP.md for detailed instructions")
    
    return sent_count > 0


if __name__ == "__main__":
    success = test_notifications()
    exit(0 if success else 1)
