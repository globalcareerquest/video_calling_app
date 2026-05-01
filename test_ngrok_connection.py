"""
Test ngrok connection
Run this after starting ngrok to verify it's working
"""

import requests
import json
import sys

def get_ngrok_url():
    """Get ngrok public URL from ngrok API"""
    try:
        # ngrok web interface API
        response = requests.get("http://127.0.0.1:4040/api/tunnels", timeout=2)
        if response.status_code == 200:
            data = response.json()
            tunnels = data.get('tunnels', [])
            if tunnels:
                for tunnel in tunnels:
                    if tunnel.get('proto') == 'https':
                        return tunnel.get('public_url')
        return None
    except requests.exceptions.ConnectionError:
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_ngrok_connection(url):
    """Test if ngrok URL is accessible"""
    try:
        response = requests.get(url, timeout=5, allow_redirects=True)
        if response.status_code == 200:
            return True, "Connection successful"
        else:
            return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)

def main():
    print("=" * 70)
    print("NGROK CONNECTION TEST")
    print("=" * 70)
    print()
    
    print("Checking if ngrok is running...")
    ngrok_url = get_ngrok_url()
    
    if not ngrok_url:
        print("[FAIL] ngrok is not running or not accessible")
        print()
        print("To start ngrok:")
        print("  .\\start_ngrok.bat")
        print("  OR")
        print("  C:\\ngrok\\ngrok.exe http 8501")
        print()
        return 1
    
    print(f"[OK] ngrok is running")
    print(f"  HTTPS URL: {ngrok_url}")
    print()
    
    print("Testing connection...")
    success, message = test_ngrok_connection(ngrok_url)
    
    if success:
        print(f"[OK] {message}")
        print()
        print("=" * 70)
        print("SUCCESS!")
        print("=" * 70)
        print()
        print(f"Use this URL on mobile: {ngrok_url}")
        print("Camera will work! ✅")
        print()
        return 0
    else:
        print(f"[FAIL] {message}")
        print()
        print("Make sure:")
        print("  1. Streamlit is running on port 8501")
        print("  2. ngrok is forwarding to port 8501")
        print()
        return 1

if __name__ == "__main__":
    sys.exit(main())

