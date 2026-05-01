# Start Peer-to-Peer Implementation

## Quick Start Guide

### Step 1: Install Dependencies

```bash
cd frontend
pip install -r requirements.txt
```

This installs:
- `python-socketio>=5.10.0` (WebSocket client)
- `aiohttp>=3.9.0` (Async HTTP)

### Step 2: Start Signaling Server

**Terminal 1:**
```bash
python start_signaling_server.py
```

You should see:
```
✓ Signaling Server started on 0.0.0.0:8080
```

**Note:** If you get import errors, you may need to install:
```bash
pip install aiohttp python-socketio aioredis aiortc
```

### Step 3: Start Backend API Server

**Terminal 2:**
```bash
python api_server.py
```

### Step 4: Start Streamlit Frontend

**Terminal 3:**
```bash
cd frontend
streamlit run streamlit_app.py
```

### Step 5: Test Peer-to-Peer Connection

1. **PC:**
   - Open: `http://localhost:8501`
   - Create room: `test_p2p_001`
   - Participant ID: `PC_User`
   - Click "Join Room"

2. **Mobile:**
   - Open: `http://YOUR_IP:8501` (or ngrok HTTPS URL)
   - Room ID: `test_p2p_001` (same as PC)
   - Participant ID: `Mobile_User`
   - Click "Join Room"

3. **Expected Result:**
   - Both should see their local video
   - Both should see each other's remote video
   - Video should be smooth (no freezing on mobile)

## Current Implementation Status

### ✅ Completed
1. Signaling server startup script
2. WebSocket signaling client (`frontend/webrtc_signaling.py`)
3. Custom WebRTC component (`frontend/components/webrtc_peer.py`)
4. Requirements updated

### ⚠️ Integration Needed
The WebRTC component needs to be integrated into the main Streamlit app. Currently it's a separate component.

**Next Step:** Add the component to `streamlit_app.py` when users join a room.

## How It Works

1. **User joins room:**
   - Connects to signaling server via WebSocket
   - Joins signaling room
   - Gets local video stream

2. **Another user joins:**
   - First user receives `user_joined` event
   - Creates WebRTC offer
   - Sends offer via signaling server

3. **Second user receives offer:**
   - Creates WebRTC answer
   - Sends answer back via signaling server

4. **ICE candidates exchanged:**
   - Both users exchange ICE candidates
   - Establish direct peer-to-peer connection

5. **Media streams:**
   - Direct video/audio connection
   - Both see each other

## Troubleshooting

### Signaling Server Won't Start
- Check port 8080 is available: `netstat -ano | findstr :8080`
- Install missing dependencies
- Check Redis is running (if using Redis)

### No Remote Video
- Check both users joined room
- Check browser console for errors
- Verify signaling server is running
- Check offers/answers are being exchanged

### Mobile Video Still Freezing
- Already fixed with lower resolution (640x480 @ 15fps)
- If still freezing, check device performance
- Close other apps

## Files Created

1. `start_signaling_server.py` - Start signaling server
2. `frontend/webrtc_signaling.py` - Python WebSocket client
3. `frontend/components/webrtc_peer.py` - JavaScript WebRTC component
4. `P2P_IMPLEMENTATION_GUIDE.md` - Detailed guide

## Next Steps

1. **Integrate component into Streamlit app:**
   - Add WebRTC component when user joins room
   - Pass room_id, user_id, signaling_url
   - Display remote video

2. **Test thoroughly:**
   - PC to PC
   - PC to Mobile
   - Multiple participants

3. **Handle edge cases:**
   - User leaves
   - Connection drops
   - Multiple peers (mesh or SFU)

