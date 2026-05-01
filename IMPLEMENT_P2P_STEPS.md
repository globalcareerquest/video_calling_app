# Step-by-Step: Implement Peer-to-Peer Video

## Overview

This guide shows how to implement peer-to-peer WebRTC connection so participants can see each other.

## Architecture

```
PC (Participant A)          Signaling Server          Mobile (Participant B)
     |                            |                          |
     |--- Join Room ------------->|                          |
     |                            |                          |
     |                            |<--- Join Room -----------|
     |                            |                          |
     |--- Create Offer ---------->|                          |
     |                            |--- Forward Offer ------->|
     |                            |                          |
     |                            |<--- Create Answer -------|
     |<--- Forward Answer ---------|                          |
     |                            |                          |
     |<========== WebRTC Direct Connection ==========>        |
```

## Implementation Steps

### Step 1: Start Signaling Server

**You have:** `server/signaling_server.py`

**Start it:**
```python
# Need to check how to start it
# Probably: python server/signaling_server.py
```

**Or create simple signaling server:**
```python
# simple_signaling_server.py
from flask import Flask
from flask_socketio import SocketIO, emit, join_room, leave_room

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

@socketio.on('join_room')
def on_join(data):
    room_id = data['room_id']
    participant_id = data['participant_id']
    join_room(room_id)
    emit('user_joined', {'participant_id': participant_id}, room=room_id)

@socketio.on('offer')
def on_offer(data):
    room_id = data['room_id']
    emit('offer', data, room=room_id, include_self=False)

@socketio.on('answer')
def on_answer(data):
    room_id = data['room_id']
    emit('answer', data, room=room_id, include_self=False)

@socketio.on('ice_candidate')
def on_ice(data):
    room_id = data['room_id']
    emit('ice_candidate', data, room=room_id, include_self=False)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=8080)
```

### Step 2: Connect Streamlit to Signaling Server

**Add to `frontend/streamlit_app.py`:**

```python
import socketio

# Initialize Socket.IO client
if 'sio' not in st.session_state:
    st.session_state.sio = socketio.Client()
    
    @st.session_state.sio.on('connect')
    def on_connect():
        st.session_state.sio_connected = True
        
    @st.session_state.sio.on('user_joined')
    def on_user_joined(data):
        # Another user joined - create offer
        if st.session_state.call_active:
            create_webrtc_offer()
            
    @st.session_state.sio.on('offer')
    def on_offer(data):
        # Received offer - create answer
        handle_webrtc_offer(data)
        
    @st.session_state.sio.on('answer')
    def on_answer(data):
        # Received answer - set remote description
        handle_webrtc_answer(data)
        
    @st.session_state.sio.on('ice_candidate')
    def on_ice(data):
        # Received ICE candidate
        handle_ice_candidate(data)
```

### Step 3: Create WebRTC Offer

**When joining room:**

```python
def create_webrtc_offer():
    # Get peer connection from webrtc_streamer
    # Create offer
    # Send via WebSocket
    pass
```

### Step 4: Handle WebRTC Answer

**When receiving answer:**

```python
def handle_webrtc_answer(data):
    # Set remote description
    # Establish connection
    pass
```

### Step 5: Display Remote Video

**Handle remote track:**

```python
# In webrtc_streamer callback
def on_remote_track(track):
    # Display remote video
    # Update UI
    pass
```

## Quick Implementation (Simplified)

**For testing, use backend API for SDP exchange:**

### Step 1: Add SDP Storage to Backend

```python
# api_server.py
sdp_offers = {}  # room_id -> {participant_id: offer}
sdp_answers = {}  # room_id -> {participant_id: answer}

@app.route('/api/rooms/<room_id>/offer', methods=['POST'])
def store_offer(room_id):
    data = request.get_json()
    participant_id = data['participant_id']
    offer = data['offer']
    if room_id not in sdp_offers:
        sdp_offers[room_id] = {}
    sdp_offers[room_id][participant_id] = offer
    return jsonify({'success': True})

@app.route('/api/rooms/<room_id>/offer', methods=['GET'])
def get_offers(room_id):
    # Get all offers except own
    return jsonify({'offers': sdp_offers.get(room_id, {})})
```

### Step 2: Exchange SDP via Backend

**In Streamlit:**
1. Create offer → POST to `/api/rooms/<room_id>/offer`
2. Poll for offers → GET `/api/rooms/<room_id>/offer`
3. Create answer → POST answer
4. Get answer → Establish connection

**This is simpler but less efficient than WebSocket.**

## Recommended Approach

**Use WebSocket signaling server:**
1. Start signaling server (port 8080)
2. Connect from Streamlit
3. Exchange SDP offers/answers
4. Handle ICE candidates
5. Display remote video

**See existing code:** `server/signaling_server.py` has the infrastructure!

## Summary

**Current:** Only local video works
**Needed:** WebSocket signaling + SDP exchange + Remote video display
**Complexity:** Medium (2-4 hours of development)

**Quick test:** Use backend API for SDP exchange (simpler but less efficient)

