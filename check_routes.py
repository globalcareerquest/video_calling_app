"""
Check if Flask routes are actually registered
Run this while the server is running
"""

import requests
import json

BASE_URL = "http://localhost:8000"

print("="*70)
print("CHECKING FLASK ROUTES")
print("="*70)

# Test each endpoint
endpoints = [
    ("GET", "/health"),
    ("GET", "/"),
    ("POST", "/api/rooms", {"room_id": "test", "max_participants": 10}),
    ("GET", "/api/rooms"),
]

for endpoint in endpoints:
    method = endpoint[0]
    path = endpoint[1]
    data = endpoint[2] if len(endpoint) > 2 else None
    
    try:
        if method == "GET":
            r = requests.get(f"{BASE_URL}{path}", timeout=2)
        else:
            r = requests.post(
                f"{BASE_URL}{path}",
                json=data,
                headers={"Content-Type": "application/json"},
                timeout=2
            )
        
        status = r.status_code
        if status == 200 or status == 201:
            print(f"[OK] {method:4} {path:30} -> {status}")
        elif status == 404:
            print(f"[404] {method:4} {path:30} -> NOT FOUND")
        else:
            print(f"[{status}] {method:4} {path:30} -> {status}")
    except Exception as e:
        print(f"[ERR] {method:4} {path:30} -> {str(e)[:50]}")

print("="*70)
print("\nIf you see [404] for /api/rooms, the routes are NOT registered.")
print("This means the server is running OLD code.")
print("\nSolution: Stop server (Ctrl+C) and restart: python main.py")
print("="*70)


