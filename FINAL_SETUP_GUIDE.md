# Final Setup Guide - All Commands

## ✅ Problem Fixed!

The issue was:
1. **Missing dependencies** (aioredis, etc.)
2. **aioredis version incompatibility** with Python 3.12

**Solution:** Install compatible versions of dependencies.

---

## Complete Setup Commands

### Step 1: Navigate to Project

```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
```

---

### Step 2: Activate Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

**You should see:** `(venv) PS ...`

---

### Step 3: Install All Dependencies (One-Time)

**Install backend dependencies:**
```powershell
pip install "aioredis<2.0" "redis[hiredis]" aiohttp python-socketio aiortc setuptools flask flask-cors
```

**Install frontend dependencies:**
```powershell
cd frontend
pip install -r requirements.txt
cd ..
```

**Why `aioredis<2.0`?**
- aioredis 2.0+ has compatibility issues with Python 3.12
- Version 1.3.1 works perfectly

---

### Step 4: Verify Installation

```powershell
python -c "from server.signaling_server import SignalingServer; print('✅ All dependencies OK!')"
```

**Expected output:** `✅ All dependencies OK!`

---

## Running the Application

### Terminal 1: Backend API Server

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

**✅ Keep this terminal open!**

---

### Terminal 2: Signaling Server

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

---

### Terminal 3: Streamlit Frontend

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

## Testing

### On PC:
1. Open: `http://localhost:8501`
2. Configure:
   - Backend: `http://localhost:8000`
   - Signaling: `http://localhost:8080`
   - Room ID: `test_p2p_001`
   - Participant: `PC_User`
3. Create Room → Join Room
4. Allow camera access
5. See local video ✅

### On Mobile:
1. Open: `http://YOUR_IP:8501` (IP shown in sidebar)
2. Configure:
   - Backend: `http://YOUR_IP:8000`
   - Signaling: `http://YOUR_IP:8080`
   - Room ID: `test_p2p_001` (same)
   - Participant: `Mobile_User`
3. Join Room
4. Allow camera access
5. See:
   - Local video ✅
   - Remote video (PC user) ✅

---

## Quick Reference

| Service | Port | Status |
|---------|------|--------|
| Backend API | 8000 | ✅ Running |
| Signaling Server | 8080 | ✅ Running |
| Streamlit | 8501 | ✅ Running |

---

## Troubleshooting

### Error: "No module named 'distutils'"
**Fix:**
```powershell
pip install setuptools
```

### Error: "duplicate base class TimeoutError"
**Fix:**
```powershell
pip uninstall aioredis -y
pip install "aioredis<2.0"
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

---

## Summary

**One-time setup:**
```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
.\venv\Scripts\Activate.ps1
pip install "aioredis<2.0" "redis[hiredis]" aiohttp python-socketio aiortc setuptools flask flask-cors
cd frontend
pip install -r requirements.txt
cd ..
```

**Every time (3 terminals):**
1. `python api_server.py`
2. `python start_signaling_server.py`
3. `cd frontend; streamlit run streamlit_app.py`

**That's it!** 🎉

