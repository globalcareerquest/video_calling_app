# Quick Mobile Setup - Fix Your Issue

## Your Problem
You tried: `https://192.168.0.102.8501/` ❌

## The Fix

### 1. Correct URL Format

**Your PC IP:** `192.168.0.101` (from `ipconfig`)

**Correct Mobile URL:**
```
http://192.168.0.101:8501
```

**NOT:**
- ❌ `https://192.168.0.102.8501/` (https + wrong IP + dot)
- ❌ `http://192.168.0.102.8501/` (wrong IP + dot)
- ✅ `http://192.168.0.101:8501` (correct!)

### 2. Start Streamlit with Network Access

**Current command (might not work):**
```powershell
streamlit run frontend/streamlit_app.py
```

**Correct command (allows mobile access):**
```powershell
streamlit run frontend/streamlit_app.py --server.address 0.0.0.0 --server.port 8501
```

Or use the batch file:
```powershell
cd frontend
.\run_frontend.bat
```

### 3. Configure Backend URL on Mobile

When you open the app on mobile:

1. Open the **sidebar** (☰ menu)
2. Find **"Server Configuration"**
3. Change **"Backend Server URL"** to:
   ```
   http://192.168.0.101:8000
   ```
   (Replace `192.168.0.101` with YOUR PC's IP)

4. Click **"📱 Use IP"** button (I added this for you!)

5. Click **"🔍 Check Server Health"** - should show ✅

### 4. Test

1. On mobile, open: `http://192.168.0.101:8501`
2. In sidebar, set backend to: `http://192.168.0.101:8000`
3. Click "Create Room"
4. Should work! ✅

## Quick Checklist

- [ ] Found PC IP: `192.168.0.101` (run `ipconfig`)
- [ ] Started Streamlit with `--server.address 0.0.0.0`
- [ ] Opened `http://192.168.0.101:8501` on mobile (not https, colon not dot)
- [ ] Changed backend URL to `http://192.168.0.101:8000` in sidebar
- [ ] Clicked "Check Server Health" - shows ✅
- [ ] "Create Room" works!

## Common Mistakes

| Wrong | Right | Why |
|-------|-------|-----|
| `https://...` | `http://...` | No SSL certificate |
| `...102...` | `...101...` | Wrong IP address |
| `...8501` | `...:8501` | Need colon `:` not dot `.` |
| `localhost:8000` | `192.168.0.101:8000` | Mobile can't access localhost |

## Still Not Working?

1. **Check PC IP again:**
   ```powershell
   ipconfig | findstr IPv4
   ```

2. **Verify Streamlit is running:**
   - Terminal should show: `Network URL: http://192.168.0.101:8501`

3. **Check Windows Firewall:**
   - Might be blocking connections
   - Allow Python through firewall

4. **Verify same WiFi:**
   - PC and mobile must be on same WiFi network

5. **Test backend directly:**
   - On mobile browser: `http://192.168.0.101:8000/health`
   - Should show JSON, not error

