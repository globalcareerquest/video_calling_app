# URGENT: Fix All Bugs - Step by Step

## Problem Identified

The server is running **OLD CODE** that doesn't have the fixes. You need to **restart the server** to apply the fixes.

Also, the room `test_room_001` has **8 participants**, so it can't be recreated until it's empty.

## Step-by-Step Fix

### Step 1: Stop All Servers

**Option A: Use the restart script (Easiest)**
```powershell
.\restart_servers.ps1
```

**Option B: Manual stop**
```powershell
# Stop backend (in the terminal where api_server.py is running, press Ctrl+C)

# Stop Streamlit (in the terminal where streamlit is running, press Ctrl+C)

# Or kill all processes:
.\kill_port_8000.ps1
Get-NetTCPConnection -LocalPort 8501 | Select-Object -ExpandProperty OwningProcess | ForEach-Object { Stop-Process -Id $_ -Force }
```

### Step 2: Clear Existing Rooms (Important!)

The room `test_room_001` has 8 participants. We need to delete it first:

```powershell
# After restarting server, run this to delete the room:
python -c "import requests; r = requests.delete('http://localhost:8000/api/rooms/test_room_001'); print(f'Status: {r.status_code}'); print(r.json() if r.status_code == 200 else r.text)"
```

Or manually delete all rooms by restarting the server (rooms are in-memory, so restart clears them).

### Step 3: Restart Backend Server

**Open Terminal 1:**
```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"
python api_server.py
```

**Verify it shows DELETE route:**
Look for this in the output:
```
DELETE                /api/rooms/<room_id>
```

If you DON'T see DELETE route, the server is still running old code!

### Step 4: Restart Streamlit

**Open Terminal 2:**
```powershell
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App\frontend"
streamlit run streamlit_app.py --server.address 0.0.0.0
```

### Step 5: Test All Fixes

#### Test 1: Delete Room
1. Create a room: `test_room_new`
2. Click "Delete Room (Force)"
3. Should work without 404 error ✅

#### Test 2: Room 409 Fix
1. Create room: `test_room_new`
2. Leave room (or delete it)
3. Create same room again: `test_room_new`
4. Should work without 409 error ✅

#### Test 3: Join Room ID
1. Clear participant ID field
2. Click "Join Room"
3. Should show error asking for ID ✅

#### Test 4: Video (PC)
1. Join a room
2. Click START in Local Video
3. Camera should show (if streamlit-webrtc installed)

## Why Bugs Still Exist

1. **Delete Room 404:** Server is running old code without DELETE route
2. **Room 409:** Room has participants, can't recreate until empty
3. **Video:** Requires streamlit-webrtc and proper setup

## Quick Verification

After restarting, verify the server has the DELETE route:

```powershell
python -c "import requests; r = requests.get('http://localhost:8000/'); import json; endpoints = r.json().get('endpoints', {}); print('DELETE endpoint:', 'delete_room' in str(endpoints))"
```

Should print: `DELETE endpoint: True`

## If Still Not Working

1. **Check server output:** Does it show DELETE route in the list?
2. **Check room status:** Does the room have participants?
3. **Clear Python cache:** `Remove-Item -Recurse -Force __pycache__`
4. **Verify file:** Open `api_server.py` and check line 247 has `@app.route('/api/rooms/<room_id>', methods=['DELETE'])`

## Summary

✅ **Code is fixed** - All fixes are in the files
❌ **Server needs restart** - Running old code
❌ **Room has participants** - Need to delete/leave first

**Action:** Restart servers and test again!

