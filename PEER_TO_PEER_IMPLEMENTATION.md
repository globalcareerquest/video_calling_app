# Peer-to-Peer Video Connection - Implementation Guide

## Current Status

❌ **Peer-to-peer connection is NOT implemented**

**What works:**
- ✅ Local video (you can see yourself)
- ✅ Room management (create, join, leave)
- ✅ Participant tracking (who's in the room)

**What doesn't work:**
- ❌ Seeing other participants' video
- ❌ Hearing other participants' audio
- ❌ WebRTC peer-to-peer connection

## Why Participants Can't See Each Other

**The current implementation:**
- Only shows **local video** (your own camera)
- Does NOT connect to other participants
- Does NOT exchange WebRTC SDP offers/answers
- Does NOT handle ICE candidates

**What's missing:**
1. **WebSocket Signaling Server** - To exchange SDP offers/answers
2. **SDP Offer/Answer Exchange** - WebRTC negotiation
3. **ICE Candidate Exchange** - Network connection setup
4. **Remote Video Track Display** - Show other participants' video

## How WebRTC Peer-to-Peer Works

### Step 1: Signaling (SDP Exchange)

```
Participant A (PC)                    Signaling Server                    Participant B (Mobile)
     |                                        |                                    |
     |--- Create Offer ---------------------->|                                    |
     |                                        |--- Forward Offer ---------------->|
     |                                        |                                    |
     |                                        |<--- Create Answer ----------------|
     |<--- Forward Answer --------------------|                                    |
     |                                        |                                    |
```

### Step 2: ICE Candidates

```
Participant A                          Signaling Server                    Participant B
     |                                        |                                    |
     |--- ICE Candidate 1 ------------------>|                                    |
     |                                        |--- Forward ICE ------------------->|
     |                                        |                                    |
     |<--- ICE Candidate 2 ------------------|<--- ICE Candidate 2 --------------|
     |                                        |                                    |
```

### Step 3: Media Stream

```
Participant A <========== WebRTC Direct Connection ==========> Participant B
     (Video/Audio)                                              (Video/Audio)
```

## What Needs to Be Implemented

### 1. WebSocket Signaling Server Connection

**Current:** Signaling server exists (`server/signaling_server.py`) but not connected

**Needed:**
- Connect to WebSocket server from Streamlit
- Handle connection events
- Send/receive signaling messages

### 2. SDP Offer/Answer Exchange

**When Participant A joins:**
1. Create WebRTC offer
2. Send offer to signaling server
3. Signaling server forwards to Participant B
4. Participant B creates answer
5. Send answer back to Participant A
6. Both set remote descriptions

### 3. ICE Candidate Exchange

**During connection:**
1. Each participant gathers ICE candidates
2. Send candidates to signaling server
3. Signaling server forwards to other participant
4. Add remote ICE candidates to peer connection

### 4. Remote Video Display

**After connection:**
1. Receive remote video track
2. Display in "Remote Video" section
3. Handle track events (ended, muted, etc.)

## Implementation Options

### Option 1: Use Existing Signaling Server (Recommended)

**You have:** `server/signaling_server.py` (Socket.IO based)

**Steps:**
1. Start signaling server
2. Connect Streamlit to WebSocket
3. Implement SDP exchange
4. Handle ICE candidates
5. Display remote video

**Complexity:** ⭐⭐⭐ Medium

### Option 2: Simple P2P with DataChannel

**Use:** WebRTC DataChannel for signaling (no separate server needed)

**Steps:**
1. One participant creates offer
2. Share offer via backend API (temporary)
3. Other participant gets offer, creates answer
4. Exchange via backend API
5. Establish direct WebRTC connection

**Complexity:** ⭐⭐ Easier (but limited)

### Option 3: Use SFU (Selective Forwarding Unit)

**Use:** Your existing SFU implementation

**Steps:**
1. Connect to SFU server
2. Send media to SFU
3. SFU forwards to all participants
4. Receive media from SFU

**Complexity:** ⭐⭐⭐⭐ Complex (but scalable)

## Quick Fix for Mobile Freezing

**Already implemented:** Lower resolution and frame rate for mobile

**Current settings:**
- Mobile: 640x480 @ 15fps
- PC: 1280x720 @ 30fps

**If still freezing:**
- Lower to 320x240 @ 10fps
- Reduce bitrate
- Check device performance

## Current Workaround

**To test group calls:**

1. **Create room on PC:**
   - Room ID: `test_group_001`
   - Participant ID: `PC_User`

2. **Join same room on mobile:**
   - Room ID: `test_group_001` (same)
   - Participant ID: `Mobile_User`

3. **Both can see:**
   - ✅ Their own video
   - ✅ Participant list (Status tab)
   - ❌ Each other's video (not implemented)

**This confirms:**
- ✅ Room management works
- ✅ Both devices connected to same room
- ❌ Peer-to-peer video not connected

## Next Steps to Implement P2P

### Phase 1: Basic Signaling (2 participants)

1. **Start signaling server:**
   ```python
   # server/signaling_server.py exists
   # Need to start it on port 8080
   ```

2. **Connect from Streamlit:**
   ```python
   import socketio
   sio = socketio.Client()
   sio.connect('http://localhost:8080')
   ```

3. **Exchange SDP:**
   - Participant A creates offer
   - Send via WebSocket
   - Participant B receives, creates answer
   - Send answer back

4. **Display remote video:**
   - Handle `on('track')` event
   - Display remote video track

### Phase 2: Multiple Participants (3+)

- Use SFU for 3+ participants
- Or mesh P2P (each connects to all)

## Summary

**Current Status:**
- ✅ Local video works
- ✅ Room management works
- ❌ Peer-to-peer NOT implemented

**Why:**
- No WebSocket signaling connection
- No SDP offer/answer exchange
- No remote video track handling

**Solution:**
- Implement WebSocket signaling
- Exchange SDP offers/answers
- Handle ICE candidates
- Display remote video tracks

**See:** `IMPLEMENT_P2P_STEPS.md` for detailed implementation guide

