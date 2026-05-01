# Step-by-Step Terminal Commands

## Problem Fixed! ✅

The error was **missing dependencies**, not distutils. All dependencies are now installed.

---

## Complete Step-by-Step Commands

### Step 1: Navigate to Project

```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
```

---

### Step 2: Activate Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

**You should see:**
```
(venv) PS C:\Users\RITAM JASH\Scalable_Video_Calling_App>
```

---

### Step 3: Install Dependencies (One-Time Setup)

**If you haven't installed dependencies yet:**

```powershell
pip install "aioredis<2.0" "redis[hiredis]" aiohttp python-socketio aiortc setuptools flask flask-cors
```

**Important:** Use `aioredis<2.0` because version 2.0+ has compatibility issues with Python 3.12.

**For frontend:**
```powershell
cd frontend
pip install -r requirements.txt
cd ..
```

**Verify installation:**
```powershell
python -c "import aioredis; print('aioredis: OK')"
python -c "import aiohttp; print('aiohttp: OK')"
python -c "import socketio; print('socketio: OK')"
python -c "import aiortc; print('aiortc: OK')"
```

---

### Step 4: Start Backend API Server

**Open a NEW PowerShell window (Terminal 1):**

```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
.\venv\Scripts\Activate.ps1
python api_server.py
```

**Expected output:**
```
 * Running on http://127.0.0.1:8000
 * Running on http://0.0.0.0:8000
Press CTRL+C to quit
```

**✅ Keep this terminal open!**

---

### Step 5: Start Signaling Server

**Open a NEW PowerShell window (Terminal 2):**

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

**✅ Keep this terminal open!**

**If you see errors:**
- Make sure dependencies are installed (Step 3)
- Check port 8080 is not in use

---

### Step 6: Start Streamlit Frontend

**Open a NEW PowerShell window (Terminal 3):**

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

**✅ Keep this terminal open!**

---

### Step 7: Test on PC

1. **Open browser:** `http://localhost:8501`

2. **In the sidebar, configure:**
   - Backend Server URL: `http://localhost:8000`
   - Signaling Server URL: `http://localhost:8080`
   - Room ID: `test_p2p_001`
   - Participant ID: `PC_User`

3. **Click "Create Room"**

4. **Click "Join Room"**

5. **Allow camera/microphone access**

6. **You should see your local video** ✅

---

### Step 8: Test on Mobile

1. **Find your PC's IP address:**
   - Shown in Streamlit sidebar
   - Example: `192.168.0.101`

2. **On mobile browser, open:**
   - `http://YOUR_IP:8501`
   - Example: `http://192.168.0.101:8501`

3. **In the sidebar, configure:**
   - Backend Server URL: `http://YOUR_IP:8000`
   - Signaling Server URL: `http://YOUR_IP:8080`
   - Room ID: `test_p2p_001` (same as PC)
   - Participant ID: `Mobile_User`

4. **Click "Join Room"**

5. **Allow camera/microphone access**

6. **You should see:**
   - ✅ Your local video
   - ✅ PC user's remote video (after connection)

---

## Summary: All Commands

### Setup (One-Time):
```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
.\venv\Scripts\Activate.ps1
pip install aioredis aiohttp python-socketio aiortc setuptools flask flask-cors
cd frontend
pip install -r requirements.txt
cd ..
```

### Run (Every Time - 3 Terminals):

**Terminal 1:**
```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
.\venv\Scripts\Activate.ps1
python api_server.py
```

**Terminal 2:**
```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
.\venv\Scripts\Activate.ps1
python start_signaling_server.py
```

**Terminal 3:**
```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
.\venv\Scripts\Activate.ps1
cd frontend
streamlit run streamlit_app.py
```

---

## Troubleshooting

### Port Already in Use

**Check what's using the port:**
```powershell
netstat -ano | findstr :8000
netstat -ano | findstr :8080
netstat -ano | findstr :8501
```

**Kill the process:**
```powershell
taskkill /PID <PID_NUMBER> /F
```

### Module Not Found

**Install missing module:**
```powershell
pip install <module_name>
```

### Signaling Server Won't Start

**Check dependencies:**
```powershell
python -c "from server.signaling_server import SignalingServer; print('OK')"
```

**If error, install:**
```powershell
pip install aioredis aiohttp python-socketio aiortc
```

---

## Quick Reference

| Service | Port | Command |
|---------|------|---------|
| Backend API | 8000 | `python api_server.py` |
| Signaling Server | 8080 | `python start_signaling_server.py` |
| Streamlit | 8501 | `streamlit run streamlit_app.py` |

---

## Next Steps

After all servers are running:

1. ✅ Test on PC
2. ✅ Test on Mobile
3. ✅ Create room on PC
4. ✅ Join same room on mobile
5. ✅ See each other's video!

**See:** `START_P2P_IMPLEMENTATION.md` for detailed testing guide.

