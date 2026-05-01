# 📹 Streamlit Frontend for Video Calling App

Complete Streamlit frontend for live testing (PC to Mobile).

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Install Streamlit and dependencies
pip install -r frontend/requirements.txt

# Or install individually
pip install streamlit requests streamlit-webrtc av aiortc
```

### 2. Start Backend Server

```bash
# Terminal 1: Start your backend
python main.py
```

The backend should be running on `http://localhost:8000`

### 3. Start Streamlit Frontend

```bash
# Terminal 2: Start Streamlit
streamlit run frontend/streamlit_app.py
```

The frontend will be available at `http://localhost:8501`

### 4. Access from Mobile

1. **Find your PC's IP address:**
   ```bash
   # Windows
   ipconfig
   # Look for IPv4 Address (e.g., 192.168.1.100)
   
   # Linux/Mac
   hostname -I
   # or
   ifconfig
   ```

2. **On your mobile:**
   - Connect to same WiFi network
   - Open browser (Chrome/Safari)
   - Go to: `http://YOUR_PC_IP:8501`
   - Allow camera/microphone permissions

## 📋 Features

- ✅ **Room Management**: Create, join, leave rooms
- ✅ **WebRTC Support**: Real video/audio streaming (with streamlit-webrtc)
- ✅ **Connection Status**: Real-time connection monitoring
- ✅ **Call Controls**: Mute audio, disable video, quality settings
- ✅ **Performance Metrics**: Frame rate, bitrate, latency, packet loss
- ✅ **Mobile Responsive**: Works on mobile browsers
- ✅ **Server Health Check**: Verify backend connectivity

## 🎯 Usage

### Basic Workflow

1. **On PC:**
   - Open `http://localhost:8501`
   - Click "Create Room" or "Join Room"
   - Start video call

2. **On Mobile:**
   - Open `http://YOUR_PC_IP:8501`
   - Join the same room
   - Start receiving video

### Tabs

- **📞 Call**: Room management and video interface
- **📊 Status**: Connection status and room information
- **⚙️ Controls**: Audio/video controls and settings
- **📈 Metrics**: Performance metrics and statistics

## 🔧 Configuration

### Server URLs

Default configuration:
- **Backend Server**: `http://localhost:8000`
- **Signaling Server**: `http://localhost:8080`

You can change these in the sidebar settings.

### Room Settings

- **Room ID**: Unique identifier for the room
- **Participant ID**: Your unique identifier
- **Max Participants**: Maximum users in room (default: 10)

## 📱 Mobile Access

### Requirements

- Same WiFi network as PC
- Modern browser (Chrome, Safari, Firefox)
- Camera and microphone permissions

### Troubleshooting

**Can't access from mobile:**
1. Check firewall settings (allow port 8501)
2. Verify same WiFi network
3. Use PC's IP address (not localhost)
4. Check Streamlit is running on `0.0.0.0` (not just localhost)

**Camera/Microphone not working:**
1. Grant browser permissions
2. Check device settings
3. Try different browser
4. Verify HTTPS (some browsers require HTTPS for media)

## 🛠️ Development

### File Structure

```
frontend/
├── streamlit_app.py      # Main Streamlit application
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

### Customization

Edit `frontend/streamlit_app.py` to:
- Add new features
- Customize UI
- Integrate with your backend API
- Add WebRTC functionality

## 📊 Testing Checklist

- [ ] Backend server running
- [ ] Streamlit app running
- [ ] Can access from PC browser
- [ ] Can access from mobile browser
- [ ] Can create room
- [ ] Can join room
- [ ] Video works (if WebRTC installed)
- [ ] Audio works (if WebRTC installed)
- [ ] Controls work
- [ ] Metrics display

## 🐛 Troubleshooting

### Streamlit not starting

```bash
# Check if port 8501 is in use
netstat -ano | findstr :8501  # Windows
lsof -i :8501                 # Linux/Mac

# Use different port
streamlit run frontend/streamlit_app.py --server.port 8502
```

### WebRTC not working

```bash
# Install streamlit-webrtc
pip install streamlit-webrtc

# May need additional dependencies
pip install av aiortc
```

### Backend connection issues

1. Verify backend is running: `curl http://localhost:8000/health`
2. Check server URL in sidebar
3. Verify firewall settings
4. Check backend logs

## 📝 Notes

- This is a **testing interface**, not production-ready UI
- WebRTC requires `streamlit-webrtc` package
- Some features may require backend API implementation
- Mobile testing works best on same WiFi network

## 🚀 Next Steps

1. Test basic functionality (create/join rooms)
2. Test WebRTC video/audio (if installed)
3. Test PC to Mobile connection
4. Collect real-world metrics
5. Iterate based on test results

---

**Happy Testing!** 📹


