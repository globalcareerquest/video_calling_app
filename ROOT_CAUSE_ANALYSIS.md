# Root Cause Analysis: 404 Error on "Create Room"

## Problem Summary
The Streamlit frontend was showing `HTTP 404` errors when clicking "Create Room", even though:
- The backend code (`api_server.py`) had the correct routes
- The server appeared to be running
- Routes were listed in the server output

## Root Cause

**Multiple Flask servers were running simultaneously on port 8000.**

When multiple processes listen on the same port:
- Only one process actually receives the requests
- The other processes are "zombie" processes that hold the port
- Requests can be routed to the wrong server instance
- The old server (`main.py` or a cached version) was intercepting requests

## Evidence

1. **Multiple PIDs on port 8000:**
   ```
   TCP    0.0.0.0:8000           0.0.0.0:0              LISTENING       400660
   TCP    0.0.0.0:8000           0.0.0.0:0              LISTENING       487488
   TCP    [::]:8000              [::]:0                 LISTENING       487488
   ```

2. **Routes check showed 404:**
   ```
   [404] POST /api/rooms                     -> NOT FOUND
   [404] GET  /api/rooms                     -> NOT FOUND
   ```

3. **After killing all processes and starting `api_server.py`:**
   ```
   [OK] POST /api/rooms                     -> 201
   [OK] GET  /api/rooms                     -> 200
   ```

## Why Multiple Servers Started

Common causes:
1. **Server not properly stopped** - Previous server instance wasn't terminated (Ctrl+C didn't work or was missed)
2. **Multiple terminal windows** - Server started in multiple terminals
3. **IDE auto-restart** - Some IDEs auto-restart servers on file changes
4. **Background processes** - Server started in background and wasn't tracked
5. **Port binding issue** - Windows sometimes doesn't immediately release ports

## Solution Applied

1. **Killed all processes on port 8000:**
   ```powershell
   Get-NetTCPConnection -LocalPort 8000 | Select-Object -ExpandProperty OwningProcess | ForEach-Object { Stop-Process -Id $_ -Force }
   ```

2. **Started only `api_server.py`:**
   ```powershell
   python api_server.py
   ```

3. **Verified routes are working:**
   ```powershell
   python check_routes.py
   ```

4. **Tested room creation:**
   ```python
   requests.post('http://localhost:8000/api/rooms', json={'room_id': 'test', 'max_participants': 10})
   # Returns: 201 Created
   ```

## Prevention

1. **Always use `kill_port_8000.ps1` before starting server:**
   ```powershell
   .\kill_port_8000.ps1
   python api_server.py
   ```

2. **Check for running processes before starting:**
   ```powershell
   netstat -ano | findstr :8000
   ```

3. **Use only `api_server.py` for the backend** (not `main.py`)

4. **Verify routes after starting:**
   ```powershell
   python check_routes.py
   ```

5. **Monitor server output** - Make sure it shows all registered routes

## Files Created/Updated

1. **`kill_port_8000.ps1`** - Enhanced script to kill all processes on port 8000
2. **`SERVER_START_GUIDE.md`** - Step-by-step guide for starting the server correctly
3. **`ROOT_CAUSE_ANALYSIS.md`** - This document

## Verification

After applying the fix:
- ✅ All routes return 200/201 (not 404)
- ✅ Room creation works from Streamlit
- ✅ Only one server process on port 8000
- ✅ `api_server.py` is the active server

## Next Steps

1. **Always follow `SERVER_START_GUIDE.md`** when starting the server
2. **If 404 errors return**, first check for multiple processes:
   ```powershell
   netstat -ano | findstr :8000
   ```
3. **Use `kill_port_8000.ps1`** to clean up before starting

## Technical Details

### Why Routes Were "Registered" But Not Working

Flask's route registration happens at import time when the module is loaded. However:
- If multiple Flask apps are running, each has its own route table
- The OS routes incoming connections to one of the listening processes
- If the wrong process receives the request, it returns 404
- The server output showing "registered routes" only shows routes for THAT instance, not all instances

### Port Binding on Windows

Windows allows multiple processes to bind to the same port in some scenarios:
- Processes can share ports in certain configurations
- TIME_WAIT state can hold ports temporarily
- Multiple network interfaces (IPv4 and IPv6) can create separate bindings

This is why we see multiple LISTENING entries for the same port.

## Conclusion

The 404 error was caused by **multiple server instances competing for port 8000**. The solution is to:
1. Always kill all processes on port 8000 before starting
2. Use only `api_server.py` for the backend
3. Verify routes are working after starting

The fix is now permanent and documented in `SERVER_START_GUIDE.md`.

