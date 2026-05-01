# Fix: "No module named 'distutils'" Error

## Problem

When running `python start_signaling_server.py`, you get:
```
ERROR - Failed to import signaling server: No module named 'distutils'
```

## Root Cause

Python 3.12+ removed the `distutils` module. Some dependencies (like `aiortc` or `setuptools`) may still require it.

## Solution

Install `setuptools` which provides `distutils` compatibility:

```powershell
pip install setuptools
```

## Complete Fix Steps

### Step 1: Install setuptools
```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
pip install setuptools
```

### Step 2: Install all required dependencies
```powershell
pip install aiohttp python-socketio aioredis aiortc setuptools
```

### Step 3: Verify installation
```powershell
python -c "import setuptools; print('setuptools OK')"
python -c "import aiohttp; print('aiohttp OK')"
python -c "import socketio; print('socketio OK')"
```

### Step 4: Try starting server again
```powershell
python start_signaling_server.py
```

## Alternative: If setuptools doesn't work

If the error persists, try installing `distutils` directly:

```powershell
pip install distutils
```

Or use a compatibility package:

```powershell
pip install setuptools-scm
```

## Why This Happens

- **Python 3.12+**: Removed `distutils` (deprecated since Python 3.10)
- **Old packages**: Some packages still import `distutils`
- **Solution**: `setuptools` provides `distutils` compatibility

## Verification

After installing, test:

```powershell
python -c "from distutils import version; print('distutils available')"
```

If this works, the signaling server should start successfully.

