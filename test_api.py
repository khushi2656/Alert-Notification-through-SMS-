"""
Simple API test script for the Agentic Honeypot.
Tests the /api/honeypot endpoint with a scam message.
"""
import requests
import json
import time
from TEST_SMS import sms

def test_api():
    """Test the honeypot API."""
    print("=" * 70)
    print("AGENTIC HONEYPOT API TEST")
    print("=" * 70)
    
    # API endpoint
    url = "http://localhost:8000/api/honeypot"
    
    # Headers
    headers = {
        "Content-Type": "application/json",
        "X-API-Key": "guvi_test_key_123"
    }
    
    # Test message (scam)
    payload = {
        "sessionId": "test-session-001",
        "message": {
            "sender": "User",
            "text": "hello aapke account me EKYC ki jarurat hai, kripaya OTP bheje ",
            "timestamp": 1774000000000
        },
        "conversationHistory": []
    }
    
    print("\n>> Sending scam message to API...")
    print(f"Message: {payload['message']['text']}")
    print("\n>> Waiting for response (this may take a few seconds)...\n")
    
    try:
        start_time = time.time()
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        elapsed = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            
            print("[SUCCESS] Response received in {:.2f} seconds".format(elapsed))
            print("\n" + "=" * 70)
            print("RESPONSE DETAILS")
            print("=" * 70)

            #sms('account',f'RISK , SCAM ALERT FROM {data.get("phoneNumbers", "N/A")}')
            
            print(f"\n[BOT REPLY] {data.get('reply', 'N/A')}")
            print(f"\n[SCAM DETECTED] {'YES' if data.get('scamDetected') else 'NO'}")
            print(f"[CONFIDENCE] {data.get('confidence', 0)*100:.1f}%")
            print(f"[PHASE] {data.get('currentPhase', 'N/A').upper()}")
            print(f"[TURNS] {data.get('conversationTurns', 0)}")
            
            # Extracted intelligence
            intel = data.get('extractedIntelligence', {})
            print(f"\n[EXTRACTED INTELLIGENCE]")
            print(f"   UPI IDs: {len(intel.get('upiIds', []))}")
            print(f"   Phone Numbers: {len(intel.get('phoneNumbers', []))}")
            print(f"   URLs: {len(intel.get('suspiciousLinks', []))}")
            print(f"   Emails: {len(intel.get('emails', []))}")
            
            # Detection breakdown
            breakdown = data.get('detectionBreakdown', {})
            if breakdown:
                print(f"\n[DETECTION BREAKDOWN]")
                for category, score in breakdown.items():
                    if score > 0:
                        print(f"   {category}: {score:.2f}")
            
            print("\n" + "=" * 70)
            print("[PASS] API TEST PASSED!")
            print("=" * 70)
            
            return True
        else:
            print(f"[ERROR] HTTP {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("[ERROR] Request timed out (>30 seconds)")
        print("   This might indicate an issue with the Gemini API key")
        return False
    except requests.exceptions.ConnectionError:
        print("[ERROR] Could not connect to server")
        print("   Make sure the server is running on http://localhost:8000")
        return False
    except Exception as e:
        print(f"[ERROR] {e}")
        return False


if __name__ == "__main__":
    success = test_api()
    exit(0 if success else 1)
