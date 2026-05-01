"""
Verify if DELETE endpoint is registered on the server
Run this to check if server has the DELETE route
"""

import requests
import sys

BASE_URL = "http://localhost:8000"

print("="*70)
print("VERIFYING DELETE ENDPOINT")
print("="*70)
print()

# Check 1: Root endpoint
print("1. Checking root endpoint for DELETE route...")
try:
    resp = requests.get(f"{BASE_URL}/", timeout=2)
    if resp.status_code == 200:
        data = resp.json()
        endpoints = data.get('endpoints', {})
        has_delete = 'delete_room' in str(endpoints).lower() or 'DELETE' in str(endpoints)
        
        if has_delete:
            print("   [OK] DELETE endpoint listed in root endpoint")
        else:
            print("   [FAIL] DELETE endpoint NOT in root endpoint")
            print(f"   Endpoints found: {list(endpoints.keys())}")
            print("\n   [CRITICAL] Server is running OLD CODE!")
            print("   Solution: Restart the server with: python api_server.py")
    else:
        print(f"   [ERROR] Root endpoint returned {resp.status_code}")
except Exception as e:
    print(f"   [ERROR] Could not check root endpoint: {e}")

print()

# Check 2: Try actual DELETE request
print("2. Testing DELETE endpoint directly...")
try:
    # First create a test room
    create_resp = requests.post(f"{BASE_URL}/api/rooms", json={
        "room_id": "test_delete_verify",
        "max_participants": 10
    }, timeout=2)
    
    if create_resp.status_code in [200, 201]:
        print("   [OK] Test room created")
        
        # Now try to delete it
        delete_resp = requests.delete(f"{BASE_URL}/api/rooms/test_delete_verify", timeout=2)
        
        if delete_resp.status_code == 200:
            print("   [OK] DELETE endpoint works! Server has the fix.")
            sys.exit(0)
        elif delete_resp.status_code == 404:
            print("   [FAIL] DELETE endpoint returns 404")
            print("   [CRITICAL] Server is running OLD CODE without DELETE route!")
            print("\n   Solution:")
            print("   1. Stop current server (Ctrl+C)")
            print("   2. Run: python api_server.py")
            print("   3. Verify output shows: DELETE /api/rooms/<room_id>")
            sys.exit(1)
        else:
            print(f"   [WARN] DELETE returned {delete_resp.status_code}")
            print(f"   Response: {delete_resp.text[:200]}")
    else:
        print(f"   [WARN] Could not create test room: {create_resp.status_code}")
        print("   Trying DELETE anyway...")
        delete_resp = requests.delete(f"{BASE_URL}/api/rooms/test_delete_verify", timeout=2)
        if delete_resp.status_code == 404:
            print("   [FAIL] DELETE endpoint returns 404 - Server needs restart!")
            sys.exit(1)
except requests.exceptions.ConnectionError:
    print("   [ERROR] Could not connect to server. Is it running?")
    sys.exit(1)
except Exception as e:
    print(f"   [ERROR] {e}")
    sys.exit(1)

print()
print("="*70)
print("SUMMARY")
print("="*70)
print()
print("[CRITICAL] Server is running OLD CODE!")
print()
print("The DELETE endpoint is NOT registered on the running server.")
print("You MUST restart the server to apply the fixes.")
print()
print("Steps:")
print("1. Stop current server (Ctrl+C in the terminal running api_server.py)")
print("2. Run: python api_server.py")
print("3. Verify the output shows: DELETE /api/rooms/<room_id>")
print("4. Try deleting a room again")
print()
print("="*70)

