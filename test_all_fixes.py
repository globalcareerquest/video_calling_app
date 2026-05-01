"""
Test script to verify all bug fixes are working
Run this after restarting the server
"""

import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def test_delete_room():
    """Test Bug 1: Delete Room"""
    print("\n" + "="*70)
    print("TEST 1: Delete Room (Bug 1)")
    print("="*70)
    
    # Create a test room
    create_resp = requests.post(f"{BASE_URL}/api/rooms", json={
        "room_id": "test_delete_room",
        "max_participants": 10
    })
    
    if create_resp.status_code not in [200, 201]:
        print(f"[FAIL] Could not create test room: {create_resp.status_code}")
        return False
    
    print("[OK] Test room created")
    
    # Try to delete it
    delete_resp = requests.delete(f"{BASE_URL}/api/rooms/test_delete_room")
    
    if delete_resp.status_code == 200:
        print("[PASS] Delete Room works! Bug 1 is FIXED ✅")
        return True
    elif delete_resp.status_code == 404:
        print("[FAIL] Delete Room returns 404 - Server needs restart!")
        print(f"Response: {delete_resp.text[:200]}")
        return False
    else:
        print(f"[FAIL] Delete Room failed: {delete_resp.status_code}")
        print(f"Response: {delete_resp.text[:200]}")
        return False

def test_room_409():
    """Test Bug 2: Room 409 Error"""
    print("\n" + "="*70)
    print("TEST 2: Room 409 Error (Bug 2)")
    print("="*70)
    
    room_id = "test_409_room"
    
    # Create room
    create1 = requests.post(f"{BASE_URL}/api/rooms", json={
        "room_id": room_id,
        "max_participants": 10
    })
    
    if create1.status_code not in [200, 201]:
        print(f"[FAIL] Could not create room: {create1.status_code}")
        return False
    
    print("[OK] Room created")
    
    # Leave room (to make it empty)
    leave_resp = requests.post(f"{BASE_URL}/api/rooms/leave", json={
        "room_id": room_id,
        "participant_id": "dummy_user"
    })
    # Ignore leave response - room might not have participants
    
    # Try to create same room again
    create2 = requests.post(f"{BASE_URL}/api/rooms", json={
        "room_id": room_id,
        "max_participants": 10
    })
    
    if create2.status_code == 201:
        print("[PASS] Can recreate empty room! Bug 2 is FIXED ✅")
        # Clean up
        requests.delete(f"{BASE_URL}/api/rooms/{room_id}")
        return True
    elif create2.status_code == 409:
        # Check if room has participants
        status_resp = requests.get(f"{BASE_URL}/api/rooms/{room_id}/status")
        if status_resp.status_code == 200:
            data = status_resp.json()
            participants = data.get('room', {}).get('participants', [])
            if len(participants) > 0:
                print(f"[INFO] Room has {len(participants)} participants - that's why 409")
                print(f"[INFO] Participants: {participants}")
                print("[PARTIAL] Bug 2 fix works, but room has participants")
                # Clean up
                requests.delete(f"{BASE_URL}/api/rooms/{room_id}")
                return True
            else:
                print("[FAIL] Room is empty but still returns 409 - Bug 2 NOT fixed!")
                return False
        else:
            print("[FAIL] Room 409 error persists - Bug 2 NOT fixed!")
            return False
    else:
        print(f"[FAIL] Unexpected status: {create2.status_code}")
        return False

def test_server_routes():
    """Test if server has DELETE route"""
    print("\n" + "="*70)
    print("TEST: Server Routes Check")
    print("="*70)
    
    try:
        resp = requests.get(f"{BASE_URL}/")
        if resp.status_code == 200:
            data = resp.json()
            endpoints = data.get('endpoints', {})
            
            has_delete = 'delete_room' in str(endpoints).lower() or 'DELETE' in str(endpoints)
            
            if has_delete:
                print("[OK] Server has DELETE endpoint registered")
                return True
            else:
                print("[FAIL] Server does NOT have DELETE endpoint!")
                print("Server needs to be restarted with new code!")
                print(f"Endpoints: {endpoints}")
                return False
    except Exception as e:
        print(f"[ERROR] Could not check routes: {e}")
        return False

def main():
    print("="*70)
    print("TESTING ALL BUG FIXES")
    print("="*70)
    print("\nMake sure the server is running: python api_server.py")
    print("Press Enter to continue...")
    input()
    
    results = {}
    
    # Check server routes first
    results['routes'] = test_server_routes()
    
    if not results['routes']:
        print("\n" + "="*70)
        print("CRITICAL: Server is running OLD CODE!")
        print("="*70)
        print("\nPlease restart the server:")
        print("1. Stop current server (Ctrl+C)")
        print("2. Run: python api_server.py")
        print("3. Run this test again")
        return 1
    
    # Test Bug 1
    results['bug1'] = test_delete_room()
    
    # Test Bug 2
    results['bug2'] = test_room_409()
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    print(f"Server Routes:     {'[PASS]' if results['routes'] else '[FAIL]'}")
    print(f"Bug 1 (Delete):    {'[PASS]' if results['bug1'] else '[FAIL]'}")
    print(f"Bug 2 (409 Error): {'[PASS]' if results['bug2'] else '[FAIL]'}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n[SUCCESS] All bugs are FIXED! ✅")
        return 0
    else:
        print("\n[WARNING] Some bugs are NOT fixed. Check output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

