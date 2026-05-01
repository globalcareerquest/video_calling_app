# 🔴 URGENT: Restart Server to Fix DELETE 404 Error

## Problem Confirmed

✅ **Code has DELETE endpoint** - The file `api_server.py` has the DELETE route  
❌ **Server is running OLD CODE** - The running server does NOT have DELETE route

**Verification:**
- Code file: ✅ Has DELETE route
- Running server: ❌ Missing DELETE route (returns 404)

## Solution: Restart the Server

### Step 1: Stop Current Server

**Find the terminal where `api_server.py` is running:**
- Look for terminal showing: `VIDEO CALLING API SERVER`
- Press `Ctrl+C` to stop it
- Wait until it stops completely

**OR use the kill script:**
```powershell
.\kill_port_8000.ps1
```

### Step 2: Verify Port is Free

```powershell
netstat -ano | findstr :8000
```

Should show **nothing** (or only TIME_WAIT connections). If you see LISTENING, the server is still running.

### Step 3: Restart Server

**Open a NEW terminal:**
```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
python api_server.py
```

### Step 4: Verify DELETE Route is Registered

**Look at the server output.** It should show:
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
  DELETE              /api/rooms/<room_id>    ← THIS MUST BE HERE!
  GET                 /api/rooms/<room_id>/status
  GET                 /api/rooms

Starting server on port 8000...
======================================================================
```

**If you DON'T see `DELETE /api/rooms/<room_id>` in the list, the server is still running old code!**

### Step 5: Test DELETE Endpoint

**In another terminal, run:**
```powershell
python verify_delete_endpoint.py
```

Should show:
```
[OK] DELETE endpoint works! Server has the fix.
```

## Why This Happens

The server loads code when it starts. If you:
1. Start server with old code
2. Update the code file
3. Don't restart the server

→ The server keeps running the old code from memory!

**Solution:** Always restart the server after code changes.

## Quick Checklist

- [ ] Stopped old server (Ctrl+C or kill script)
- [ ] Verified port 8000 is free
- [ ] Started new server: `python api_server.py`
- [ ] Verified DELETE route in server output
- [ ] Tested DELETE endpoint: `python verify_delete_endpoint.py`
- [ ] DELETE Room button works in Streamlit

## After Restart

1. **Delete Room button will work** (no more 404)
2. **Room 409 fix will work** (empty rooms auto-delete)
3. **All bugs will be fixed**

## Still Getting 404?

1. **Check server output:** Does it show DELETE route?
2. **Check file:** Open `api_server.py`, line 251 should have `@app.route('/api/rooms/<room_id>', methods=['DELETE'])`
3. **Clear cache:** `Remove-Item -Recurse -Force __pycache__`
4. **Kill all Python processes:** `Get-Process python | Stop-Process -Force`
5. **Restart server again**

## Summary

**The code is correct. The server needs to be restarted to load the new code.**

**Action:** Stop server → Restart server → Verify DELETE route → Test!

