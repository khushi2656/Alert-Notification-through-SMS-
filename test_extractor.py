"""
Test script for intelligence extractor.
Tests extraction of UPI IDs, phone numbers, URLs, etc.
"""
from intelligence_extractor import IntelligenceExtractor
from models import ExtractedData


def test_extractor():
    """Run extractor tests."""
    extractor = IntelligenceExtractor()
    
    test_cases = [
        {
            "text": "Send payment to scammer@paytm or call 9876543210",
            "expected": {
                "upiIds": ["scammer@paytm"],
                "phoneNumbers": ["9876543210"],
                "urls": [],
                "emails": []
            },
            "description": "UPI ID + phone number"
        },
        {
            "text": "Visit bit.ly/fake-kyc and email us at support@scam.com",
            "expected": {
                "upiIds": [],
                "phoneNumbers": [],
                "urls": ["bit.ly/fake-kyc"],
                "emails": ["support@scam.com"]
            },
            "description": "URL + email"
        },
        {
            "text": "WhatsApp me on +91-9123456789 or pay to fraud@ybl",
            "expected": {
                "upiIds": ["fraud@ybl"],
                "phoneNumbers": ["9123456789"],
                "urls": [],
                "emails": []
            },
            "description": "Phone with +91 + UPI"
        },
        {
            "text": "Normal conversation without any sensitive data",
            "expected": {
                "upiIds": [],
                "phoneNumbers": [],
                "urls": [],
                "emails": []
            },
            "description": "No extraction"
        }
    ]
    
    print("=" * 70)
    print("INTELLIGENCE EXTRACTOR TEST RESULTS")
    print("=" * 70)
    
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_cases, 1):
        result = extractor.extract(test["text"])
        expected = test["expected"]
        
        # Check each field
        checks = [
            len(result.upiIds) == len(expected["upiIds"]),
            len(result.phoneNumbers) == len(expected["phoneNumbers"]),
            len(result.suspiciousLinks) == len(expected["urls"]),
            len(result.emails) == len(expected["emails"])
        ]
        
        status = "[PASS]" if all(checks) else "[FAIL]"
        if all(checks):
            passed += 1
        else:
            failed += 1
        
        print(f"\nTest {i}: {test['description']}")
        print(f"Text: {test['text']}")
        print(f"Expected: UPI={len(expected['upiIds'])}, "
              f"Phone={len(expected['phoneNumbers'])}, "
              f"URL={len(expected['urls'])}, "
              f"Email={len(expected['emails'])}")
        print(f"Result: UPI={len(result.upiIds)}, "
              f"Phone={len(result.phoneNumbers)}, "
              f"URL={len(result.suspiciousLinks)}, "
              f"Email={len(result.emails)}")
        print(f"Status: {status}")
        
        if result.upiIds:
            print(f"  UPI IDs: {result.upiIds}")
        if result.phoneNumbers:
            print(f"  Phones: {result.phoneNumbers}")
        if result.suspiciousLinks:
            print(f"  URLs: {result.suspiciousLinks}")
        if result.emails:
            print(f"  Emails: {result.emails}")
    
    print("\n" + "=" * 70)
    print(f"SUMMARY: {passed} passed, {failed} failed out of {len(test_cases)} tests")
    print(f"Accuracy: {passed / len(test_cases) * 100:.1f}%")
    print("=" * 70)
    
    return passed == len(test_cases)


if __name__ == "__main__":
    success = test_extractor()
    exit(0 if success else 1)
