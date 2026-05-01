"""
Test script to diagnose mobile access issues
Run this to check if your server is accessible from mobile
"""

import socket
import requests
import subprocess
import sys
from typing import Tuple, List

def get_local_ip() -> str:
    """Get local IP address"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "localhost"

def check_port_listening(port: int) -> bool:
    """Check if a port is listening"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(('localhost', port))
        sock.close()
        return result == 0
    except Exception:
        return False

def check_port_accessible(ip: str, port: int) -> Tuple[bool, str]:
    """Check if a port is accessible from network"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex((ip, port))
        sock.close()
        if result == 0:
            return True, "Port is accessible"
        else:
            return False, f"Port connection failed (code: {result})"
    except Exception as e:
        return False, f"Error: {str(e)}"

def check_backend_health(ip: str, port: int = 8000) -> Tuple[bool, str]:
    """Check if backend server is healthy"""
    try:
        url = f"http://{ip}:{port}/health"
        response = requests.get(url, timeout=2)
        if response.status_code == 200:
            return True, "Backend is healthy"
        else:
            return False, f"Backend returned status {response.status_code}"
    except requests.exceptions.ConnectionError:
        return False, "Cannot connect to backend"
    except Exception as e:
        return False, f"Error: {str(e)}"

def check_streamlit_accessible(ip: str, port: int = 8501) -> Tuple[bool, str]:
    """Check if Streamlit is accessible"""
    try:
        url = f"http://{ip}:{port}"
        response = requests.get(url, timeout=2)
        if response.status_code == 200:
            return True, "Streamlit is accessible"
        else:
            return False, f"Streamlit returned status {response.status_code}"
    except requests.exceptions.ConnectionError:
        return False, "Cannot connect to Streamlit"
    except Exception as e:
        return False, f"Error: {str(e)}"

def get_firewall_status() -> List[str]:
    """Get Windows Firewall status"""
    try:
        result = subprocess.run(
            ["netsh", "advfirewall", "show", "allprofiles", "state"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.stdout.split('\n')
    except Exception:
        return ["Could not check firewall status"]

def main():
    print("=" * 70)
    print("MOBILE ACCESS DIAGNOSTIC TOOL")
    print("=" * 70)
    print()
    
    # Get local IP
    local_ip = get_local_ip()
    print(f"Your PC IP Address: {local_ip}")
    print()
    
    # Check ports
    print("=" * 70)
    print("PORT STATUS CHECK")
    print("=" * 70)
    
    # Backend port (8000)
    backend_listening = check_port_listening(8000)
    print(f"Backend Port 8000:")
    print(f"  Listening on localhost: {'[OK] Yes' if backend_listening else '[FAIL] No'}")
    
    if backend_listening:
        backend_accessible, backend_msg = check_port_accessible(local_ip, 8000)
        print(f"  Accessible from network: {'[OK] Yes' if backend_accessible else '[FAIL] No'}")
        if not backend_accessible:
            print(f"    ⚠️  {backend_msg}")
            print(f"    💡 This might be a firewall issue")
    
    print()
    
    # Streamlit port (8501)
    streamlit_listening = check_port_listening(8501)
    print(f"Streamlit Port 8501:")
    print(f"  Listening on localhost: {'[OK] Yes' if streamlit_listening else '[FAIL] No'}")
    
    if streamlit_listening:
        streamlit_accessible, streamlit_msg = check_port_accessible(local_ip, 8501)
        print(f"  Accessible from network: {'[OK] Yes' if streamlit_accessible else '[FAIL] No'}")
        if not streamlit_accessible:
            print(f"    ⚠️  {streamlit_msg}")
            print(f"    💡 This might be a firewall issue")
    
    print()
    
    # Check services
    print("=" * 70)
    print("SERVICE HEALTH CHECK")
    print("=" * 70)
    
    # Backend health
    backend_healthy, backend_health_msg = check_backend_health(local_ip, 8000)
    print(f"Backend Server ({local_ip}:8000):")
    print(f"  Status: {'[OK] Healthy' if backend_healthy else '[FAIL] Unhealthy'}")
    if not backend_healthy:
        print(f"    [WARN] {backend_health_msg}")
    
    print()
    
    # Streamlit accessibility
    streamlit_healthy, streamlit_health_msg = check_streamlit_accessible(local_ip, 8501)
    print(f"Streamlit Frontend ({local_ip}:8501):")
    print(f"  Status: {'[OK] Accessible' if streamlit_healthy else '[FAIL] Not Accessible'}")
    if not streamlit_healthy:
        print(f"    ⚠️  {streamlit_health_msg}")
    
    print()
    
    # Firewall check
    print("=" * 70)
    print("FIREWALL STATUS")
    print("=" * 70)
    firewall_info = get_firewall_status()
    for line in firewall_info[:10]:  # Show first 10 lines
        if line.strip():
            print(f"  {line.strip()}")
    
    print()
    print("=" * 70)
    print("MOBILE ACCESS URLS")
    print("=" * 70)
    print()
    print(f"Correct Mobile URLs:")
    print(f"   Streamlit: http://{local_ip}:8501")
    print(f"   Backend:   http://{local_ip}:8000")
    print()
    print(f"Common Mistakes:")
    print(f"   https://{local_ip}.8501  (https + dot)")
    print(f"   http://{local_ip}.8501   (dot instead of colon)")
    print(f"   {local_ip}:8501          (missing http://)")
    print()
    
    # Summary
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    
    all_ok = (
        backend_listening and 
        streamlit_listening and 
        backend_healthy and 
        streamlit_healthy
    )
    
    if all_ok:
        print("[PASS] All checks passed! Mobile access should work.")
        print()
        print(f"On your mobile, open: http://{local_ip}:8501")
        print(f"   (Make sure mobile is on same WiFi network)")
    else:
        print("[FAIL] Some checks failed. See issues above.")
        print()
        print("Troubleshooting:")
        if not backend_listening:
            print("   - Backend server is not running. Start with: python api_server.py")
        if not streamlit_listening:
            print("   - Streamlit is not running. Start with: streamlit run frontend/streamlit_app.py --server.address 0.0.0.0")
        if backend_listening and not backend_healthy:
            print("   - Backend might be blocked by firewall. Allow Python through Windows Firewall.")
        if streamlit_listening and not streamlit_healthy:
            print("   - Streamlit might be blocked by firewall. Allow Python through Windows Firewall.")
        print()
        print("   To allow Python through firewall:")
        print("   1. Open Windows Defender Firewall")
        print("   2. Click 'Allow an app through firewall'")
        print("   3. Find Python and enable both Private and Public")
    
    print("=" * 70)

if __name__ == "__main__":
    main()

