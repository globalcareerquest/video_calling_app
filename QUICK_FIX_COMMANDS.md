# Quick Fix: All Terminal Commands

## The Real Problem

The error `No module named 'distutils'` is misleading. The **actual issue** is missing dependencies:
- `aioredis` (not installed)
- Possibly other dependencies

## Quick Fix (Copy & Paste)

### Step 1: Install All Dependencies

```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
pip install "aioredis<2.0" "redis[hiredis]" aiohttp python-socketio aiortc setuptools
```

**Important:** Use `aioredis<2.0` because version 2.0+ has compatibility issues with Python 3.12.

### Step 2: Verify Installation

```powershell
python -c "import aioredis; print('aioredis: OK')"
python -c "import aiohttp; print('aiohttp: OK')"
python -c "import socketio; print('socketio: OK')"
python -c "import aiortc; print('aiortc: OK')"
```

### Step 3: Test Signaling Server

```powershell
python start_signaling_server.py
```

---

## Complete Setup (All Commands)

### One-Time Setup:

```powershell
# 1. Navigate to project
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"

# 2. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 3. Install all backend dependencies
pip install aioredis aiohttp python-socketio aiortc setuptools flask flask-cors

# 4. Install frontend dependencies
cd frontend
pip install -r requirements.txt
cd ..
```

### Every Time You Run:

**Terminal 1 - Backend API:**
```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
.\venv\Scripts\Activate.ps1
python api_server.py
```

**Terminal 2 - Signaling Server:**
```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
.\venv\Scripts\Activate.ps1
python start_signaling_server.py
```

**Terminal 3 - Streamlit:**
```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
.\venv\Scripts\Activate.ps1
cd frontend
streamlit run streamlit_app.py
```

---

## If Still Getting Errors

### Check what's missing:

```powershell
python -c "from server.signaling_server import SignalingServer"
```

This will show the exact missing module.

### Install missing module:

```powershell
pip install <module_name>
```

---

## Summary

**The fix:**
```powershell
pip install aioredis aiohttp python-socketio aiortc setuptools
```

**Then test:**
```powershell
python start_signaling_server.py
```

See `COMPLETE_TERMINAL_COMMANDS.md` for full step-by-step guide.

