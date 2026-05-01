# Mobile Access Guide - PC to Mobile Testing

## Quick Start

### Step 1: Find Your PC's IP Address

**On Windows (PowerShell):**
```powershell
ipconfig | findstr IPv4
```

You should see something like:
```
IPv4 Address. . . . . . . . . . . : 192.168.0.101
```

**Your PC IP is:** `192.168.0.101` (use YOUR actual IP)

### Step 2: Start Backend Server

Make sure the backend is running and accessible on your network:

```powershell
# Kill any existing servers
.\kill_port_8000.ps1

# Start the API server (already configured to listen on 0.0.0.0)
python api_server.py
```

The server should show:
```
Starting server on port 8000...
```

### Step 3: Start Streamlit Frontend

```powershell
cd frontend
streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port 8501
```

**Important:** The `--server.address 0.0.0.0` flag allows access from other devices on your network.

### Step 4: Access from Mobile

**On your mobile device (same WiFi network):**

1. Open a web browser (Chrome, Safari, etc.)
2. Enter this URL (replace `192.168.0.101` with YOUR PC's IP):
   ```
   http://192.168.0.101:8501
   ```

   **⚠️ Common Mistakes:**
   - ❌ `https://192.168.0.101.8501` (wrong: https, dot instead of colon)
   - ❌ `http://192.168.0.102:8501` (wrong IP)
   - ✅ `http://192.168.0.101:8501` (correct format)

3. The Streamlit app should load on your mobile

### Step 5: Configure Backend URL on Mobile

When you open the app on mobile:

1. Look at the **sidebar** (tap the ☰ menu if hidden)
2. Find **"Server Configuration"** section
3. Change **"Backend Server URL"** from:
   - `http://localhost:8000` ❌ (won't work on mobile)
   - To: `http://192.168.0.101:8000` ✅ (use YOUR PC's IP)

4. Click **"🔍 Check Server Health"** to verify connection
5. You should see: **✅ Server is healthy**

### Step 6: Test Room Creation

1. Enter a Room ID (e.g., `test_room_001`)
2. Click **"Create Room"**
3. You should see: **✅ Room 'test_room_001' created successfully!**

## Troubleshooting

### Mobile Can't Connect to Streamlit

**Problem:** Mobile browser shows "This site can't be reached" or connection timeout

**Solutions:**
1. **Check PC IP Address:**
   ```powershell
   ipconfig | findstr IPv4
   ```
   Make sure you're using the correct IP (usually starts with `192.168.x.x`)

2. **Verify Streamlit is listening on 0.0.0.0:**
   - Check the terminal where Streamlit is running
   - Should show: `You can now view your Streamlit app in your browser.`
   - Should show: `Network URL: http://192.168.0.101:8501`

3. **Check Windows Firewall:**
   - Windows might block incoming connections
   - Go to: Windows Defender Firewall → Allow an app
   - Allow Python and Streamlit through firewall

4. **Verify Same WiFi Network:**
   - PC and mobile must be on the **same WiFi network**
   - Mobile data won't work (different network)

5. **Try PC's IP directly:**
   - On mobile, try: `http://192.168.0.101:8501`
   - If it works, the issue is with the URL format

### Backend Server Not Accessible from Mobile

**Problem:** Mobile can access Streamlit but "Check Server Health" fails

**Solutions:**
1. **Verify Backend URL:**
   - In Streamlit sidebar, change from `localhost:8000` to `http://YOUR_PC_IP:8000`
   - Example: `http://192.168.0.101:8000`

2. **Check Backend Server:**
   - Make sure `api_server.py` is running
   - Should show routes registered in terminal

3. **Test Backend from PC:**
   ```powershell
   python check_routes.py
   ```
   All routes should show `[OK]`

4. **Test Backend from Mobile Browser:**
   - Open: `http://192.168.0.101:8000/health`
   - Should show JSON: `{"status": "healthy", ...}`

### Wrong URL Format

**Common Mistakes:**
- ❌ `https://192.168.0.101.8501` (https + dot)
- ❌ `http://192.168.0.101.8501` (dot instead of colon)
- ❌ `192.168.0.101:8501` (missing http://)
- ✅ `http://192.168.0.101:8501` (correct)

**Correct Format:**
```
http://[PC_IP]:[PORT]
```

Examples:
- Streamlit: `http://192.168.0.101:8501`
- Backend: `http://192.168.0.101:8000`

### Firewall Issues

**Windows Firewall may block connections:**

1. **Allow Python through Firewall:**
   - Open: Windows Security → Firewall & network protection
   - Click: "Allow an app through firewall"
   - Find: Python (or add it)
   - Check both: Private and Public

2. **Or temporarily disable firewall for testing:**
   - ⚠️ Only for local network testing
   - Not recommended for production

### Port Already in Use

**If you get "Address already in use":**

```powershell
# Kill processes on port 8501 (Streamlit)
Get-NetTCPConnection -LocalPort 8501 | Select-Object -ExpandProperty OwningProcess | ForEach-Object { Stop-Process -Id $_ -Force }

# Kill processes on port 8000 (Backend)
.\kill_port_8000.ps1
```

## Network Configuration

### Required Setup

1. **PC and Mobile on Same Network:**
   - Both devices must be on the same WiFi network
   - Mobile data (4G/5G) won't work

2. **PC IP Address:**
   - Use the IP from `ipconfig` (usually `192.168.x.x`)
   - Not `127.0.0.1` or `localhost` (these only work on PC)

3. **Ports to Open:**
   - Port `8000` - Backend API server
   - Port `8501` - Streamlit frontend

### Testing Network Connectivity

**From Mobile Browser:**
1. Test Backend: `http://192.168.0.101:8000/health`
2. Test Frontend: `http://192.168.0.101:8501`

**From PC (to verify):**
1. Test Backend: `http://localhost:8000/health`
2. Test Frontend: `http://localhost:8501`

## Complete Setup Checklist

- [ ] Found PC's IP address (`ipconfig`)
- [ ] Started backend server (`python api_server.py`)
- [ ] Verified backend routes work (`python check_routes.py`)
- [ ] Started Streamlit with `--server.address 0.0.0.0`
- [ ] Opened `http://[PC_IP]:8501` on mobile
- [ ] Changed backend URL in Streamlit sidebar to `http://[PC_IP]:8000`
- [ ] Verified "Check Server Health" shows ✅
- [ ] Successfully created a room from mobile

## Quick Reference

**Your PC IP:** `192.168.0.101` (check with `ipconfig`)

**Streamlit URL (Mobile):** `http://192.168.0.101:8501`

**Backend URL (Mobile):** `http://192.168.0.101:8000`

**Backend URL (PC):** `http://localhost:8000`

## Security Note

⚠️ **This setup is for local testing only!**

- The servers are accessible to anyone on your WiFi network
- Don't use this in production without proper security
- For production, use HTTPS, authentication, and proper firewall rules

## Still Having Issues?

1. **Check all terminals:**
   - Backend server running?
   - Streamlit running?
   - Any error messages?

2. **Verify IP address:**
   ```powershell
   ipconfig | findstr IPv4
   ```

3. **Test connectivity:**
   - From mobile: `http://[PC_IP]:8000/health`
   - Should return JSON, not error

4. **Check firewall:**
   - Windows Firewall might be blocking
   - Allow Python through firewall

5. **Restart everything:**
   - Stop all servers
   - Kill all processes on ports 8000 and 8501
   - Start backend
   - Start Streamlit
   - Try mobile access again

