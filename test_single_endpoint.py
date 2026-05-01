"""
Test a single endpoint to debug the issue
"""

import requests
import json

BASE_URL = "http://localhost:8000"

print("Testing POST /api/rooms endpoint...")
print(f"URL: {BASE_URL}/api/rooms")

try:
    response = requests.post(
        f"{BASE_URL}/api/rooms",
        json={
            "room_id": "debug_test_room",
            "max_participants": 10,
            "enable_recording": False
        },
        headers={"Content-Type": "application/json"},
        timeout=5
    )
    
    print(f"\nStatus Code: {response.status_code}")
    print(f"Headers: {dict(response.headers)}")
    print(f"Response Text: {response.text[:500]}")
    
    if response.status_code == 201:
        print("\n✅ SUCCESS - Endpoint works!")
    elif response.status_code == 404:
        print("\n❌ 404 - Endpoint not found")
        print("\nPossible causes:")
        print("1. Server is running old code (restart needed)")
        print("2. Route not registered properly")
        print("3. Flask app not loading routes")
    else:
        print(f"\n⚠️ Unexpected status: {response.status_code}")
        
except Exception as e:
    print(f"\n❌ ERROR: {e}")


