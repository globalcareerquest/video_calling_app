# Server Start Guide - Fix for 404 Errors

## Problem
If you're getting `HTTP 404` errors when clicking "Create Room" in Streamlit, it means:
- **Multiple servers are running on port 8000**, OR
- **The wrong server is running** (old `main.py` instead of `api_server.py`)

## Solution: Always Use `api_server.py`

### Step 1: Kill All Processes on Port 8000

**Option A: Use the PowerShell Script (Recommended)**
```powershell
.\kill_port_8000.ps1
```

**Option B: Manual PowerShell Command**
```powershell
Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess | ForEach-Object { Stop-Process -Id $_ -Force }
```

**Option C: Check and Kill Manually**
```powershell
# Check what's running
netstat -ano | findstr :8000

# Kill specific PID (replace XXXX with actual PID)
taskkill /PID XXXX /F
```

### Step 2: Start the Correct Server

**ALWAYS use `api_server.py` (NOT `main.py`):**
```powershell
python api_server.py
```

You should see output like:
```
======================================================================
VIDEO CALLING API SERVER
======================================================================

Registered Routes:
  GET                 /health
  GET                 /
  POST                /api/rooms
  POST                /api/rooms/join
  POST                /api/rooms/leave
  GET                 /api/rooms/<room_id>/status
  GET                 /api/rooms

Starting server on port 8000...
======================================================================
```

### Step 3: Verify Routes Are Working

In a **new terminal window**, run:
```powershell
python check_routes.py
```

You should see:
```
[OK] GET  /health                        -> 200
[OK] GET  /                              -> 200
[OK] POST /api/rooms                     -> 201
[OK] GET  /api/rooms                     -> 200
```

If you see `[404]` for `/api/rooms`, the wrong server is still running. Go back to Step 1.

### Step 4: Start Streamlit Frontend

In a **new terminal window**, run:
```powershell
cd frontend
streamlit run streamlit_app.py
```

## Why This Happens

1. **`main.py`** is the original entry point but doesn't have the API routes properly registered
2. **`api_server.py`** is the correct server with all routes defined at module level
3. When multiple servers run, requests can hit the wrong one
4. Python bytecode cache (`__pycache__`) can sometimes serve old code

## Quick Checklist

- [ ] Killed all processes on port 8000
- [ ] Started `api_server.py` (not `main.py`)
- [ ] Verified routes with `check_routes.py` (all [OK])
- [ ] Started Streamlit frontend
- [ ] "Create Room" button works without 404 error

## Troubleshooting

### Still Getting 404?

1. **Check which server is running:**
   ```powershell
   netstat -ano | findstr :8000
   ```

2. **Verify the server output shows all routes:**
   Look at the terminal where `api_server.py` is running. It should list all routes.

3. **Clear Python cache:**
   ```powershell
   Remove-Item -Recurse -Force __pycache__
   ```

4. **Restart everything:**
   - Stop all servers (Ctrl+C)
   - Run `kill_port_8000.ps1`
   - Start `api_server.py`
   - Start Streamlit

### Port Already in Use?

If you get "Address already in use" error:
1. Run `kill_port_8000.ps1`
2. Wait 2-3 seconds
3. Try starting `api_server.py` again

### Routes Not Listed in Server Output?

If `api_server.py` doesn't show the routes when starting:
- Make sure you're running `api_server.py`, not `main.py`
- Check that `api_server.py` exists and has all the route definitions
- Try deleting `__pycache__` folder

## Summary

**The Golden Rule:** Always use `api_server.py` for the backend API server. Never use `main.py` for the API endpoints.

