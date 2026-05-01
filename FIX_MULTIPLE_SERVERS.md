# 🔧 FIX: Multiple Servers Running

**Problem Found**: You have **4+ servers** running on port 8000!  
**This is why routes don't work** - requests are hitting the OLD server.

---

## 🎯 THE PROBLEM

**Your terminal shows:**
- `api_server.py` running and showing routes ✅
- But `check_routes.py` still gets 404 ❌

**Why?**
- **Multiple servers** are running on port 8000
- Requests are hitting the **OLD server** (main.py)
- The NEW server (api_server.py) is running but not receiving requests

**Evidence:**
```
TCP    0.0.0.0:8000  LISTENING  487264  ← Server 1
TCP    0.0.0.0:8000  LISTENING  482036  ← Server 2
TCP    0.0.0.0:8000  LISTENING  399920  ← Server 3
TCP    [::1]:8000    LISTENING  29692   ← Server 4
```

---

## ✅ THE SOLUTION

### Step 1: Kill ALL Servers on Port 8000

**Option A: Use PowerShell Script (Easiest)**

```powershell
.\kill_port_8000.ps1
```

**Option B: Manual Kill**

```powershell
# Find PIDs
netstat -ano | findstr :8000

# Kill each PID (replace XXXX with actual PID)
taskkill /PID 487264 /F
taskkill /PID 482036 /F
taskkill /PID 399920 /F
taskkill /PID 29692 /F
```

**Option C: Kill All Python Processes (Nuclear Option)**

```powershell
# WARNING: This kills ALL Python processes!
Get-Process python | Stop-Process -Force
```

### Step 2: Verify Port 8000 is Free

```powershell
netstat -ano | findstr :8000
```

**Should show nothing** (or only TIME_WAIT connections)

### Step 3: Start ONLY api_server.py

```bash
python api_server.py
```

**You should see:**
```
Registered Routes:
  POST                 /api/rooms
  ...
```

### Step 4: Test Again

```bash
python check_routes.py
```

**Should now show:**
```
[OK] POST /api/rooms -> 201
```

---

## 🔍 WHY THIS HAPPENED

1. You started `main.py` → Server 1 on port 8000
2. You restarted but didn't stop the old one → Server 2
3. You started `api_server.py` → Server 3
4. Multiple instances running → Requests hit random server

**Only ONE server can use port 8000 at a time!**

---

## ✅ QUICK FIX COMMANDS

```powershell
# 1. Kill all on port 8000
.\kill_port_8000.ps1

# 2. Wait 2 seconds

# 3. Start api_server.py
python api_server.py

# 4. Test
python check_routes.py
```

---

## 🎯 VERIFICATION

After killing all servers and starting `api_server.py`:

1. **Check only ONE process on port 8000:**
   ```powershell
   netstat -ano | findstr :8000 | findstr LISTENING
   ```
   Should show **only 1 or 2** (one for IPv4, one for IPv6)

2. **Test routes:**
   ```bash
   python check_routes.py
   ```
   Should show `[OK]` for all endpoints

3. **Test Streamlit:**
   - Click "Create Room"
   - Should work! ✅

---

**Kill all the old servers first, then start api_server.py!** 🔄


