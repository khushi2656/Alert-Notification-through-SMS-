"""
Test script for scam detector.
Tests detection accuracy on various scam and legitimate messages.
"""
from scam_detector import ScamDetector


def test_detector():
    """Run detector tests."""
    detector = ScamDetector(threshold=0.55)
    
    test_cases = [
        # Scam messages
        {
            "text": "Dear customer, aapka KYC incomplete hai. Turant verify karo warna account suspend ho jayega within 24 hours.",
            "expected": True,
            "description": "KYC fraud + Hindi urgency"
        },
        {
            "text": "Your account will be suspended immediately. Verify now at bit.ly/verify",
            "expected": True,
            "description": "Financial threat + urgency + link"
        },
        {
            "text": "Kindly send your UPI ID immediately for verification. This is urgent from bank.",
            "expected": True,
            "description": "Over-polite + credential request + authority"
        },
        {
            "text": "Alert! Unauthorized transaction of Rs 15,000. Call immediately: 1800-FAKE",
            "expected": True,
            "description": "Financial threat + urgency"
        },
        {
            "text": "Main bank se bol raha hun. Aapka account band ho jayega. Kindly OTP bhejo.",
            "expected": True,
            "description": "Hindi authority + financial + credential"
        },
        
        # Legitimate messages
        {
            "text": "Thank you for your payment. Your transaction was successful.",
            "expected": False,
            "description": "Legitimate confirmation"
        },
        {
            "text": "Hi, how are you doing today?",
            "expected": False,
            "description": "Casual greeting"
        },
        {
            "text": "Can you help me with my account balance inquiry?",
            "expected": False,
            "description": "Normal inquiry"
        }
    ]
    
    print("=" * 70)
    print("SCAM DETECTOR TEST RESULTS")
    print("=" * 70)
    
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_cases, 1):
        is_scam, confidence, breakdown = detector.detect(test["text"])
        expected = test["expected"]
        
        status = "[PASS]" if is_scam == expected else "[FAIL]"
        if is_scam == expected:
            passed += 1
        else:
            failed += 1
        
        print(f"\nTest {i}: {test['description']}")
        print(f"Text: {test['text'][:60]}...")
        print(f"Expected: {'SCAM' if expected else 'LEGITIMATE'}")
        print(f"Result: {'SCAM' if is_scam else 'LEGITIMATE'} (confidence: {confidence:.3f})")
        print(f"Status: {status}")
        
        if is_scam:
            print(f"Breakdown: urgency={breakdown.urgency:.2f}, "
                  f"financial={breakdown.financialThreat:.2f}, "
                  f"authority={breakdown.authoritySpoofing:.2f}")
    
    print("\n" + "=" * 70)
    print(f"SUMMARY: {passed} passed, {failed} failed out of {len(test_cases)} tests")
    print(f"Accuracy: {passed / len(test_cases) * 100:.1f}%")
    print("=" * 70)
    
    return passed == len(test_cases)


if __name__ == "__main__":
    success = test_detector()
    exit(0 if success else 1)
