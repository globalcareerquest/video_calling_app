"""
Quick test script to verify API endpoints are working
Run this to test if the backend is responding correctly
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_endpoint(method, endpoint, data=None):
    """Test an API endpoint"""
    try:
        if method == "GET":
            response = requests.get(f"{BASE_URL}{endpoint}", timeout=5)
        elif method == "POST":
            response = requests.post(
                f"{BASE_URL}{endpoint}",
                json=data,
                headers={"Content-Type": "application/json"},
                timeout=5
            )
        
        print(f"\n{method} {endpoint}")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:200]}")
        
        if response.status_code in [200, 201]:
            print("✅ SUCCESS")
            return True
        else:
            print("❌ FAILED")
            return False
    except requests.exceptions.ConnectionError:
        print(f"\n{method} {endpoint}")
        print("❌ ERROR: Cannot connect to server")
        print("   Make sure the server is running: python main.py")
        return False
    except Exception as e:
        print(f"\n{method} {endpoint}")
        print(f"❌ ERROR: {e}")
        return False

if __name__ == "__main__":
    print("="*70)
    print("TESTING API ENDPOINTS")
    print("="*70)
    
    # Test 1: Health check
    print("\n1. Testing Health Endpoint...")
    test_endpoint("GET", "/health")
    
    # Test 2: Root endpoint
    print("\n2. Testing Root Endpoint...")
    test_endpoint("GET", "/")
    
    # Test 3: Create room
    print("\n3. Testing Create Room Endpoint...")
    test_endpoint("POST", "/api/rooms", {
        "room_id": "test_room_001",
        "max_participants": 10,
        "enable_recording": False
    })
    
    # Test 4: Join room
    print("\n4. Testing Join Room Endpoint...")
    test_endpoint("POST", "/api/rooms/join", {
        "room_id": "test_room_001",
        "participant_id": "user_001",
        "device_type": "web"
    })
    
    # Test 5: Get room status
    print("\n5. Testing Get Room Status Endpoint...")
    test_endpoint("GET", "/api/rooms/test_room_001/status")
    
    # Test 6: List rooms
    print("\n6. Testing List Rooms Endpoint...")
    test_endpoint("GET", "/api/rooms")
    
    print("\n" + "="*70)
    print("TESTING COMPLETE")
    print("="*70)
    print("\nIf all tests passed, your API is working correctly!")
    print("If tests failed, make sure:")
    print("  1. Server is running: python main.py")
    print("  2. Server was restarted after code changes")
    print("  3. No port conflicts (check if port 8000 is in use)")


