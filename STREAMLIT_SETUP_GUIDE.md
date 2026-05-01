# 🚀 Streamlit Frontend - Complete Setup Guide

**Date**: 2026-01-03  
**Purpose**: Complete guide to set up and use the Streamlit frontend for PC to Mobile testing

---

## ✅ WHAT'S BEEN CREATED

### Files Created:
1. ✅ `frontend/streamlit_app.py` - Complete Streamlit application
2. ✅ `frontend/requirements.txt` - All dependencies
3. ✅ `frontend/README.md` - Detailed documentation
4. ✅ `frontend/run_frontend.bat` - Windows startup script
5. ✅ `frontend/run_frontend.sh` - Linux/Mac startup script

---

## 📦 STEP 1: INSTALL DEPENDENCIES

### Option A: Install All at Once

```bash
pip install -r frontend/requirements.txt
```

### Option B: Install Individually

```bash
# Core Streamlit
pip install streamlit

# HTTP requests
pip install requests

# WebRTC support (optional but recommended)
pip install streamlit-webrtc av aiortc
```

### Verify Installation

```bash
# Check Streamlit
streamlit --version

# Check Python packages
python -c "import streamlit; import requests; print('✅ All packages installed')"
```

---

## 🖥️ STEP 2: START BACKEND SERVER

**Terminal 1:**

```bash
# Navigate to project directory
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"

# Start backend server
python main.py
```

**Expected Output:**
```
Starting health check server on port 8000
 * Running on http://0.0.0.0:8000
```

**Verify Backend:**
- Open browser: http://localhost:8000/health
- Should see: `{"status": "healthy", "service": "scalable-video-calling", "version": "1.0.0"}`

---

## 📹 STEP 3: START STREAMLIT FRONTEND

### Option A: Using Startup Script (Easiest)

**Windows:**
```bash
frontend\run_frontend.bat
```

**Linux/Mac:**
```bash
chmod +x frontend/run_frontend.sh
./frontend/run_frontend.sh
```

### Option B: Manual Start

**Terminal 2:**

```bash
# Navigate to project directory
cd "C:\Users\RITAM JASH\Scalable_Video_Calling_App"

# Start Streamlit
streamlit run frontend/streamlit_app.py --server.address 0.0.0.0
```

**Expected Output:**
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.1.100:8501
```

---

## 📱 STEP 4: ACCESS FROM MOBILE

### Find Your PC's IP Address

**Windows:**
```bash
ipconfig
# Look for "IPv4 Address" (e.g., 192.168.1.100)
```

**Linux/Mac:**
```bash
hostname -I
# or
ifconfig
```

### On Your Mobile Device

1. **Connect to same WiFi network** as your PC
2. **Open browser** (Chrome, Safari, Firefox)
3. **Go to**: `http://YOUR_PC_IP:8501`
   - Example: `http://192.168.1.100:8501`
4. **Allow camera/microphone permissions** when prompted

---

## 🔧 STEP 5: CONFIGURE FIREWALL (If Needed)

### Windows Firewall

**PowerShell (Run as Administrator):**
```powershell
New-NetFirewallRule -DisplayName "Streamlit" -Direction Inbound -LocalPort 8501 -Protocol TCP -Action Allow
```

**Or via GUI:**
1. Windows Security → Firewall & network protection
2. Advanced settings
3. Inbound Rules → New Rule
4. Port → TCP → 8501 → Allow

### Linux Firewall

```bash
# Ubuntu/Debian
sudo ufw allow 8501/tcp

# CentOS/RHEL
sudo firewall-cmd --add-port=8501/tcp --permanent
sudo firewall-cmd --reload
```

---

## 🎯 STEP 6: TEST THE APPLICATION

### On PC (http://localhost:8501)

1. **Check Server Health**
   - Sidebar → Click "🔍 Check Server Health"
   - Should show: ✅ Server is healthy

2. **Create Room**
   - Tab: "📞 Call"
   - Click "🏠 Create Room"
   - Should show: ✅ Room created successfully

3. **Join Room**
   - Click "🚪 Join Room"
   - Should show: ✅ Joined room

### On Mobile (http://YOUR_PC_IP:8501)

1. **Open the same URL**
2. **Join the same room** (use same Room ID)
3. **Start video call**

---

## 📋 FEATURES OVERVIEW

### Tab 1: 📞 Call
- **Create Room**: Create a new video call room
- **Join Room**: Join an existing room
- **Leave Room**: Leave current room
- **Video Interface**: Local and remote video display
- **WebRTC Support**: Real video/audio (if streamlit-webrtc installed)

### Tab 2: 📊 Status
- **Connection Status**: Real-time connection info
- **Room Information**: Room details and participants
- **Server Health**: Backend and signaling server status

### Tab 3: ⚙️ Controls
- **Audio Controls**: Mute/unmute audio
- **Video Controls**: Enable/disable video
- **Quality Settings**: Video quality selection
- **Codec Settings**: Video/audio codec selection
- **Advanced Settings**: Adaptive bitrate, FEC, etc.

### Tab 4: 📈 Metrics
- **Performance Metrics**: Frame rate, bitrate, latency
- **Network Stats**: Packet loss, bandwidth
- **System Stats**: CPU, memory usage
- **Connection Stats**: Detailed connection information

---

## 🐛 TROUBLESHOOTING

### Issue: Can't access from mobile

**Solutions:**
1. ✅ Verify same WiFi network
2. ✅ Check firewall settings (port 8501)
3. ✅ Use PC's IP address (not localhost)
4. ✅ Verify Streamlit is running on `0.0.0.0`
5. ✅ Check mobile browser allows HTTP (some require HTTPS)

### Issue: Camera/Microphone not working

**Solutions:**
1. ✅ Grant browser permissions
2. ✅ Check device settings
3. ✅ Try different browser
4. ✅ Install `streamlit-webrtc` for full WebRTC support
5. ✅ Verify HTTPS (some browsers require HTTPS for media)

### Issue: Backend connection failed

**Solutions:**
1. ✅ Verify backend is running: `curl http://localhost:8000/health`
2. ✅ Check server URL in sidebar settings
3. ✅ Verify firewall allows port 8000
4. ✅ Check backend logs for errors

### Issue: Streamlit not starting

**Solutions:**
1. ✅ Check if port 8501 is in use:
   ```bash
   # Windows
   netstat -ano | findstr :8501
   
   # Linux/Mac
   lsof -i :8501
   ```
2. ✅ Use different port:
   ```bash
   streamlit run frontend/streamlit_app.py --server.port 8502
   ```
3. ✅ Reinstall Streamlit:
   ```bash
   pip install --upgrade streamlit
   ```

---

## 🎨 CUSTOMIZATION

### Change Default Server URLs

Edit `frontend/streamlit_app.py`:

```python
# Line ~40-45
if 'server_url' not in st.session_state:
    st.session_state.server_url = "http://localhost:8000"  # Change this
if 'signaling_url' not in st.session_state:
    st.session_state.signaling_url = "http://localhost:8080"  # Change this
```

### Add Custom Features

Edit `frontend/streamlit_app.py` to add:
- Custom API endpoints
- Additional metrics
- New controls
- UI improvements

---

## 📊 TESTING CHECKLIST

### Basic Functionality
- [ ] Backend server running
- [ ] Streamlit app running
- [ ] Can access from PC browser
- [ ] Can access from mobile browser
- [ ] Server health check works

### Room Management
- [ ] Can create room
- [ ] Can join room
- [ ] Can leave room
- [ ] Room status displays correctly
- [ ] Participants list updates

### Video/Audio (If WebRTC installed)
- [ ] Camera access works
- [ ] Microphone access works
- [ ] Local video displays
- [ ] Remote video displays (when connected)
- [ ] Audio works

### Controls
- [ ] Mute/unmute works
- [ ] Video enable/disable works
- [ ] Quality settings apply
- [ ] Codec settings apply

### Metrics
- [ ] Metrics display
- [ ] Metrics update
- [ ] Connection stats show

---

## 🚀 QUICK START COMMANDS

### Complete Setup (One Time)

```bash
# 1. Install dependencies
pip install -r frontend/requirements.txt

# 2. Start backend (Terminal 1)
python main.py

# 3. Start frontend (Terminal 2)
streamlit run frontend/streamlit_app.py --server.address 0.0.0.0
```

### Daily Testing

```bash
# Terminal 1: Backend
python main.py

# Terminal 2: Frontend
streamlit run frontend/streamlit_app.py --server.address 0.0.0.0
```

### Access URLs

- **PC**: http://localhost:8501
- **Mobile**: http://YOUR_PC_IP:8501

---

## 📝 NOTES

1. **Testing Interface**: This is a testing interface, not production UI
2. **WebRTC Optional**: Works without WebRTC, but video requires it
3. **Mobile Testing**: Best on same WiFi network
4. **Permissions**: Browser will ask for camera/microphone access
5. **HTTPS**: Some features may require HTTPS in production

---

## 🎉 YOU'RE READY!

Your Streamlit frontend is now set up and ready for PC to Mobile testing!

**Next Steps:**
1. ✅ Test basic functionality
2. ✅ Test PC to Mobile connection
3. ✅ Collect real-world metrics
4. ✅ Iterate based on results

**Happy Testing!** 📹

---

## 📞 SUPPORT

If you encounter issues:
1. Check the troubleshooting section above
2. Verify all dependencies are installed
3. Check backend and frontend logs
4. Ensure firewall allows necessary ports

---

**Setup Complete!** 🎊


