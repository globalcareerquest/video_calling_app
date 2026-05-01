# Complete Terminal Commands - Step by Step

## Overview

This guide provides **all terminal commands** needed to set up and run the peer-to-peer video calling application.

## Prerequisites

- Python 3.12+ installed
- Virtual environment activated
- All dependencies installed

---

## Step 1: Navigate to Project Directory

```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
```

---

## Step 2: Activate Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

**Expected output:**
```
(venv) PS C:\Users\RITAM JASH\Scalable_Video_Calling_App>
```

---

## Step 3: Fix distutils Error (Python 3.12+)

**Install setuptools (provides distutils compatibility):**

```powershell
pip install setuptools
```

**Verify:**
```powershell
python -c "import setuptools; print('setuptools installed')"
```

---

## Step 4: Install All Dependencies

### 4.1: Install Backend Dependencies

```powershell
pip install aiohttp python-socketio aioredis aiortc setuptools flask flask-cors
```

### 4.2: Install Frontend Dependencies

```powershell
cd frontend
pip install -r requirements.txt
cd ..
```

**Or install individually:**
```powershell
pip install streamlit requests streamlit-webrtc av aiortc python-socketio aiohttp
```

### 4.3: Verify Installations

```powershell
python -c "import aiohttp; print('aiohttp: OK')"
python -c "import socketio; print('socketio: OK')"
python -c "import aiortc; print('aiortc: OK')"
python -c "import streamlit; print('streamlit: OK')"
python -c "import flask; print('flask: OK')"
```

---

## Step 5: Start Backend API Server

**Open Terminal 1 (Backend API):**

```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
.\venv\Scripts\Activate.ps1
python api_server.py
```

**Expected output:**
```
 * Running on http://127.0.0.1:8000
 * Running on http://0.0.0.0:8000
```

**Keep this terminal open!**

---

## Step 6: Start Signaling Server

**Open Terminal 2 (Signaling Server):**

```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
.\venv\Scripts\Activate.ps1
python start_signaling_server.py
```

**Expected output:**
```
============================================================
Signaling Server Started Successfully!
============================================================
Server running on: http://0.0.0.0:8080
WebSocket endpoint: ws://0.0.0.0:8080/socket.io/
============================================================
Press Ctrl+C to stop the server
============================================================
```

**Keep this terminal open!**

**If you get distutils error:**
```powershell
pip install setuptools
python start_signaling_server.py
```

---

## Step 7: Start Streamlit Frontend

**Open Terminal 3 (Streamlit Frontend):**

```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
.\venv\Scripts\Activate.ps1
cd frontend
streamlit run streamlit_app.py
```

**Expected output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.0.101:8501
```

**Keep this terminal open!**

---

## Step 8: Test the Application

### 8.1: On PC

1. Open browser: `http://localhost:8501`
2. **Settings:**
   - Backend Server URL: `http://localhost:8000`
   - Signaling Server URL: `http://localhost:8080`
   - Room ID: `test_p2p_001`
   - Participant ID: `PC_User`
3. Click **"Create Room"**
4. Click **"Join Room"**
5. Allow camera/microphone access
6. You should see your local video

### 8.2: On Mobile

1. Find your PC's IP address (shown in Streamlit sidebar)
2. Open browser on mobile: `http://YOUR_IP:8501`
   - Example: `http://192.168.0.101:8501`
3. **Settings:**
   - Backend Server URL: `http://YOUR_IP:8000`
   - Signaling Server URL: `http://YOUR_IP:8080`
   - Room ID: `test_p2p_001` (same as PC)
   - Participant ID: `Mobile_User`
4. Click **"Join Room"**
5. Allow camera/microphone access
6. You should see:
   - Your local video
   - PC user's remote video (after connection)

---

## Step 9: Verify All Services Running

**Check all three terminals:**

- ✅ **Terminal 1:** Backend API running on port 8000
- ✅ **Terminal 2:** Signaling server running on port 8080
- ✅ **Terminal 3:** Streamlit running on port 8501

---

## Troubleshooting Commands

### Check if ports are in use:

```powershell
netstat -ano | findstr :8000
netstat -ano | findstr :8080
netstat -ano | findstr :8501
```

### Kill process on port (if needed):

```powershell
# Find PID
netstat -ano | findstr :8000

# Kill process (replace PID with actual number)
taskkill /PID <PID> /F
```

### Check Python version:

```powershell
python --version
```

### Check installed packages:

```powershell
pip list | findstr "aiohttp socketio aiortc streamlit flask"
```

### Reinstall if needed:

```powershell
pip uninstall aiohttp python-socketio aiortc -y
pip install aiohttp python-socketio aiortc
```

---

## Quick Start Script (All-in-One)

Create a file `start_all_servers.ps1`:

```powershell
# Start all servers
Write-Host "Starting Backend API..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'C:\Users\RITAM JASH\Scalable_Video_Calling_App'; .\venv\Scripts\Activate.ps1; python api_server.py"

Start-Sleep -Seconds 2

Write-Host "Starting Signaling Server..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'C:\Users\RITAM JASH\Scalable_Video_Calling_App'; .\venv\Scripts\Activate.ps1; python start_signaling_server.py"

Start-Sleep -Seconds 2

Write-Host "Starting Streamlit..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'C:\Users\RITAM JASH\Scalable_Video_Calling_App\frontend'; ..\venv\Scripts\Activate.ps1; streamlit run streamlit_app.py"

Write-Host "All servers started!" -ForegroundColor Green
```

**Run it:**
```powershell
.\start_all_servers.ps1
```

---

## Summary of Commands

### Setup (One-time):
```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
.\venv\Scripts\Activate.ps1
pip install setuptools
pip install aiohttp python-socketio aioredis aiortc setuptools flask flask-cors
cd frontend
pip install -r requirements.txt
cd ..
```

### Run (Every time):
```powershell
# Terminal 1: Backend API
python api_server.py

# Terminal 2: Signaling Server
python start_signaling_server.py

# Terminal 3: Streamlit
cd frontend
streamlit run streamlit_app.py
```

---

## Common Errors & Fixes

### Error: "No module named 'distutils'"
**Fix:**
```powershell
pip install setuptools
```

### Error: "Port already in use"
**Fix:**
```powershell
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Error: "Module not found"
**Fix:**
```powershell
pip install <module_name>
```

### Error: "Signaling server won't start"
**Fix:**
```powershell
pip install aiohttp python-socketio aioredis aiortc setuptools
python start_signaling_server.py
```

---

## Next Steps

After all servers are running:

1. ✅ Test on PC: `http://localhost:8501`
2. ✅ Test on Mobile: `http://YOUR_IP:8501`
3. ✅ Create room on PC
4. ✅ Join same room on mobile
5. ✅ See each other's video!

**See:** `START_P2P_IMPLEMENTATION.md` for detailed testing guide.

