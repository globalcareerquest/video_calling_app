"""
Streamlit Frontend for Video Calling App
Complete implementation for PC to Mobile testing

Usage:
    streamlit run frontend/streamlit_app.py
"""

import streamlit as st
import requests
import json
import time
import socket
from typing import Optional, Dict, Any
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Video Calling App - Live Test",
    page_icon="📹",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better mobile support
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .status-box {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .status-connected {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .status-disconnected {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
    }
    .metric-box {
        background-color: #f8f9fa;
        padding: 0.75rem;
        border-radius: 0.25rem;
        margin: 0.25rem 0;
    }
    @media (max-width: 768px) {
        .main-header {
            font-size: 1.5rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'connected' not in st.session_state:
    st.session_state.connected = False
if 'room_id' not in st.session_state:
    st.session_state.room_id = None
if 'participant_id' not in st.session_state:
    st.session_state.participant_id = None
if 'server_url' not in st.session_state:
    st.session_state.server_url = "http://localhost:8000"
if 'signaling_url' not in st.session_state:
    st.session_state.signaling_url = "http://localhost:8080"
if 'call_active' not in st.session_state:
    st.session_state.call_active = False
if 'connection_stats' not in st.session_state:
    st.session_state.connection_stats = {}
if 'room_participants' not in st.session_state:
    st.session_state.room_participants = []


def get_local_ip():
    """Get local IP address for mobile access"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "localhost"


def check_server_health(server_url: str) -> bool:
    """Check if backend server is healthy"""
    try:
        response = requests.get(f"{server_url}/health", timeout=2)
        return response.status_code == 200
    except Exception:
        return False


def create_room(server_url: str, room_id: str, max_participants: int = 10) -> Dict[str, Any]:
    """Create a new room"""
    try:
        response = requests.post(
            f"{server_url}/api/rooms",
            json={
                "room_id": room_id,
                "max_participants": max_participants,
                "enable_recording": False
            },
            timeout=5
        )
        if response.status_code in [200, 201]:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": str(e)}


def join_room(server_url: str, room_id: str, participant_id: str, device_type: str = "web") -> Dict[str, Any]:
    """Join an existing room"""
    try:
        response = requests.post(
            f"{server_url}/api/rooms/join",
            json={
                "room_id": room_id,
                "participant_id": participant_id,
                "device_type": device_type
            },
            timeout=5
        )
        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": str(e)}


def get_room_status(server_url: str, room_id: str) -> Dict[str, Any]:
    """Get room status"""
    try:
        response = requests.get(
            f"{server_url}/api/rooms/{room_id}/status",
            timeout=5
        )
        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}"}
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": str(e)}


def leave_room(server_url: str, room_id: str, participant_id: str) -> Dict[str, Any]:
    """Leave a room"""
    try:
        response = requests.post(
            f"{server_url}/api/rooms/leave",
            json={
                "room_id": room_id,
                "participant_id": participant_id
            },
            timeout=5
        )
        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}"}
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": str(e)}


def delete_room(server_url: str, room_id: str) -> Dict[str, Any]:
    """Delete a room (force delete)"""
    try:
        response = requests.delete(
            f"{server_url}/api/rooms/{room_id}",
            timeout=5
        )
        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": str(e)}


# Main UI
st.markdown('<div class="main-header">📹 Video Calling App - Live Test</div>', unsafe_allow_html=True)

# Sidebar - Settings
with st.sidebar:
    st.header("⚙️ Settings")
    
    # Auto-detect IP and show mobile access info
    local_ip = get_local_ip()
    st.subheader("📱 Mobile Access")
    st.info(f"""
    **PC IP Address:** `{local_ip}`
    
    **Mobile URL:** `http://{local_ip}:8501`
    
    **Backend URL (for mobile):** `http://{local_ip}:8000`
    """)
    
    # Server configuration
    st.subheader("Server Configuration")
    
    # Auto-detect if we're on mobile (check if accessing via IP vs localhost)
    # If server_url is localhost but we're on mobile, suggest IP
    current_url = st.session_state.server_url
    if current_url == "http://localhost:8000" and local_ip != "localhost":
        # Suggest using IP for better mobile compatibility
        suggested_url = f"http://{local_ip}:8000"
    else:
        suggested_url = current_url
    
    server_url = st.text_input(
        "Backend Server URL",
        value=suggested_url,
        help=f"URL of your backend server. Use {local_ip} instead of localhost for mobile access."
    )
    st.session_state.server_url = server_url
    
    # Quick buttons to switch between localhost and IP
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🖥️ Use Localhost", use_container_width=True):
            st.session_state.server_url = "http://localhost:8000"
            st.rerun()
    with col2:
        if st.button("📱 Use IP", use_container_width=True):
            st.session_state.server_url = f"http://{local_ip}:8000"
            st.rerun()
    
    signaling_url = st.text_input(
        "Signaling Server URL",
        value=st.session_state.signaling_url,
        help="URL of your signaling server (default: http://localhost:8080)"
    )
    st.session_state.signaling_url = signaling_url
    
    # Check server health
    if st.button("🔍 Check Server Health"):
        with st.spinner("Checking server..."):
            if check_server_health(server_url):
                st.success("✅ Server is healthy")
            else:
                st.error("❌ Server is not accessible")
    
    st.markdown("---")
    
    # Room configuration
    st.subheader("Room Configuration")
    room_id = st.text_input(
        "Room ID",
        value=st.session_state.room_id or "test_room_001",
        help="Unique room identifier"
    )
    st.session_state.room_id = room_id
    
    participant_id = st.text_input(
        "Your Participant ID *",
        value=st.session_state.participant_id or "",
        help="Your unique identifier in the room (REQUIRED for joining)",
        placeholder="Enter your name or ID"
    )
    st.session_state.participant_id = participant_id
    
    if not participant_id or participant_id.strip() == "":
        st.warning("⚠️ Participant ID is required to join a room!")
    
    max_participants = st.number_input(
        "Max Participants",
        min_value=2,
        max_value=100,
        value=10,
        help="Maximum number of participants in the room"
    )
    
    st.markdown("---")
    
    # Quick actions
    st.subheader("Quick Actions")
    if st.button("🔄 Refresh Status"):
        st.rerun()
    
    if st.button("🧹 Clear Session"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# Main content area
tab1, tab2, tab3, tab4 = st.tabs(["📞 Call", "📊 Status", "⚙️ Controls", "📈 Metrics"])

# Tab 1: Call Management
with tab1:
    st.header("Call Management")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🏠 Create Room", use_container_width=True, type="primary"):
            with st.spinner("Creating room..."):
                result = create_room(server_url, room_id, max_participants)
                if result["success"]:
                    st.success(f"✅ Room '{room_id}' created successfully!")
                    st.session_state.connected = True
                else:
                    st.error(f"❌ Failed to create room: {result.get('error', 'Unknown error')}")
    
    with col2:
        if st.button("🚪 Join Room", use_container_width=True, type="primary"):
            # Validate participant ID before joining
            if not participant_id or participant_id.strip() == "":
                st.error("❌ Please enter a Participant ID in the sidebar before joining!")
            elif not room_id or room_id.strip() == "":
                st.error("❌ Please enter a Room ID before joining!")
            else:
                with st.spinner("Joining room..."):
                    result = join_room(server_url, room_id, participant_id)
                    if result["success"]:
                        st.success(f"✅ Joined room '{room_id}' as '{participant_id}'!")
                        st.session_state.connected = True
                        st.session_state.call_active = True
                    else:
                        st.error(f"❌ Failed to join room: {result.get('error', 'Unknown error')}")
    
    with col3:
        if st.button("🚪 Leave Room", use_container_width=True, type="secondary"):
            with st.spinner("Leaving room..."):
                # Use room_id from input field, and participant_id from input or session
                current_room_id = room_id  # From input field
                current_participant_id = participant_id if participant_id and participant_id.strip() else st.session_state.participant_id
                
                if not current_room_id or not current_room_id.strip():
                    st.error("❌ Please enter a Room ID first!")
                elif not current_participant_id or not current_participant_id.strip():
                    st.error("❌ Please enter a Participant ID first!")
                else:
                    result = leave_room(server_url, current_room_id, current_participant_id)
                    if result["success"]:
                        room_deleted = result.get("data", {}).get("room_deleted", False)
                        if room_deleted:
                            st.success("✅ Left room and room was deleted (empty)")
                        else:
                            st.success("✅ Left room successfully")
                        st.session_state.connected = False
                        st.session_state.call_active = False
                        # Clear session state
                        if current_room_id == st.session_state.room_id:
                            st.session_state.room_id = None
                        if current_participant_id == st.session_state.participant_id:
                            st.session_state.participant_id = None
                    else:
                        error_msg = result.get('error', 'Unknown error')
                        # If participant not in room, try to delete room if empty
                        if "not found" in error_msg.lower() or "not in" in error_msg.lower():
                            st.warning(f"⚠️ {error_msg}")
                            st.info("💡 Try using 'Delete Room (Force)' button below to remove the room")
                        else:
                            st.warning(f"⚠️ {error_msg}")
    
    st.markdown("---")
    
    # Delete room button (force delete) - Always visible, uses room_id from input
    st.subheader("🗑️ Room Management")
    col_delete1, col_delete2 = st.columns(2)
    
    with col_delete1:
        if st.button("🗑️ Delete Room (Force)", use_container_width=True, type="secondary"):
            if not room_id or not room_id.strip():
                st.error("❌ Please enter a Room ID first!")
            else:
                with st.spinner("Deleting room..."):
                    result = delete_room(server_url, room_id)
                    if result["success"]:
                        st.success(f"✅ Room '{room_id}' deleted successfully")
                        st.session_state.connected = False
                        st.session_state.call_active = False
                        st.session_state.room_id = None
                    else:
                        st.error(f"❌ Failed to delete room: {result.get('error', 'Unknown error')}")
    
    with col_delete2:
        if st.button("🧹 Clear All Participants", use_container_width=True, type="secondary"):
            if not room_id or not room_id.strip():
                st.error("❌ Please enter a Room ID first!")
            else:
                with st.spinner("Clearing participants..."):
                    # Get room status first
                    status_result = get_room_status(server_url, room_id)
                    if status_result["success"]:
                        participants = status_result["data"].get("room", {}).get("participants", [])
                        if len(participants) == 0:
                            st.info("ℹ️ Room is already empty")
                        else:
                            # Leave room for each participant (simplified - just delete room)
                            delete_result = delete_room(server_url, room_id)
                            if delete_result["success"]:
                                # Recreate empty room
                                create_result = create_room(server_url, room_id, 10)
                                if create_result["success"]:
                                    st.success(f"✅ Cleared {len(participants)} participants and recreated empty room")
                                else:
                                    st.warning(f"⚠️ Cleared participants but couldn't recreate room: {create_result.get('error')}")
                            else:
                                st.error(f"❌ Failed to clear participants: {delete_result.get('error')}")
                    else:
                        st.error(f"❌ Could not get room status: {status_result.get('error')}")
    
    st.markdown("---")
    
    # WebRTC Video Section
    st.subheader("📹 Video/Audio")
    
    # Check if streamlit-webrtc is available
    try:
        from streamlit_webrtc import webrtc_streamer, RTCConfiguration, VideoProcessorBase
        import av
        
        WEBRTC_AVAILABLE = True
    except ImportError:
        WEBRTC_AVAILABLE = False
        st.warning("⚠️ `streamlit-webrtc` not installed. Install with: `pip install streamlit-webrtc`")
        st.info("For now, using placeholder video interface.")
    
    if WEBRTC_AVAILABLE and st.session_state.call_active:
        # Detect mobile device (simplified - check if accessing via IP vs localhost)
        is_mobile = server_url != "http://localhost:8000" and ("192.168" in server_url or "ngrok" in server_url.lower() or "127.0.0.1" not in server_url)
        
        # Adaptive video quality based on device
        if is_mobile:
            # Mobile: Lower resolution and frame rate to prevent freezing
            video_constraints = {
                "width": {"ideal": 640, "max": 640},
                "height": {"ideal": 480, "max": 480},
                "frameRate": {"ideal": 15, "max": 20},  # Lower FPS for mobile
                "facingMode": "user"
            }
            st.info("📱 Mobile mode: Using 640x480 @ 15fps for better performance")
        else:
            # PC: Higher quality
            video_constraints = {
                "width": {"ideal": 1280, "max": 1280},
                "height": {"ideal": 720, "max": 720},
                "frameRate": {"ideal": 30, "max": 30},
                "facingMode": "user"
            }
        
        # WebRTC Configuration
        rtc_configuration = RTCConfiguration(
            {"iceServers": [
                {"urls": ["stun:stun.l.google.com:19302"]},
                {"urls": ["stun:stun1.l.google.com:19302"]}
            ]}
        )
        
        col_video1, col_video2 = st.columns(2)
        
        with col_video1:
            st.subheader("📹 Local Video")
            try:
                webrtc_streamer(
                    key="local-video",
                    rtc_configuration=rtc_configuration,
                    media_stream_constraints={
                        "video": video_constraints,
                        "audio": {
                            "echoCancellation": True,
                            "noiseSuppression": True,
                            "autoGainControl": True,
                            "sampleRate": 48000
                        }
                    },
                    video_html_attrs={
                        "style": {"width": "100%", "border-radius": "8px"}
                    },
                    async_processing=True
                )
            except Exception as e:
                error_msg = str(e)
                if "mediaDevices" in error_msg or "undefined" in error_msg.lower():
                    st.error("""
                    ❌ **Camera Access Error:**
                    
                    Mobile browsers require **HTTPS** for camera access!
                    
                    **Quick Solutions:**
                    
                    **1. Use ngrok (Easiest - Recommended):**
                       - Install: https://ngrok.com/download
                       - Run: `ngrok http 8501`
                       - Use HTTPS URL on mobile
                       - Camera will work! ✅
                    
                    **2. Use Firefox Mobile:**
                       - Firefox allows HTTP camera access
                       - Install Firefox on mobile
                       - Open: `http://YOUR_IP:8501`
                       - Camera will work! ✅
                    
                    **3. Use localhost on PC:**
                       - On PC: `http://localhost:8501`
                       - Works without HTTPS ✅
                    
                    **Note:** Chrome/Safari on mobile require HTTPS for camera.
                    The "Insecure Content" setting doesn't exist in newer Chrome versions.
                    """)
                else:
                    st.error(f"❌ Video Error: {error_msg}")
        
        with col_video2:
            st.subheader("📹 Remote Video")
            
            # Check if other participants are in room
            if st.session_state.room_participants and len(st.session_state.room_participants) > 1:
                other_participants = [p for p in st.session_state.room_participants if p != st.session_state.participant_id]
                if other_participants:
                    # Try to use WebRTC peer component for P2P connection
                    try:
                        from frontend.components.webrtc_peer import webrtc_peer_component
                        
                        # Check if signaling server is accessible
                        signaling_url = st.session_state.signaling_url
                        room_id = st.session_state.room_id
                        participant_id = st.session_state.participant_id
                        
                        if room_id and participant_id:
                            st.info(f"🔗 Connecting to signaling server for peer-to-peer...")
                            st.caption(f"Other participants: {', '.join(other_participants)}")
                            
                            # Display WebRTC peer component
                            webrtc_peer_component(
                                signaling_url=signaling_url,
                                room_id=room_id,
                                user_id=participant_id,
                                key=f"webrtc-peer-{room_id}-{participant_id}"
                            )
                        else:
                            st.warning("⚠️ Room ID and Participant ID required for P2P connection")
                    except ImportError:
                        st.warning("⚠️ **WebRTC Peer Component Not Available**")
                        st.info(f"""
                        **Other participants in room:**
                        {', '.join(other_participants)}
                        
                        **To enable peer-to-peer:**
                        1. Make sure `frontend/components/webrtc_peer.py` exists
                        2. Start signaling server: `python start_signaling_server.py`
                        3. Refresh this page
                        """)
                    except Exception as e:
                        st.error(f"❌ Error loading WebRTC component: {str(e)}")
                        st.info(f"""
                        **Other participants in room:**
                        {', '.join(other_participants)}
                        
                        **Troubleshooting:**
                        1. Check signaling server is running: `python start_signaling_server.py`
                        2. Verify signaling URL: {st.session_state.signaling_url}
                        3. Check browser console for errors
                        """)
                else:
                    st.info("📹 Waiting for other participants to join...")
            else:
                st.info("📹 Remote video will appear here when connected")
                st.caption("💡 **Note:** Peer-to-peer connection requires signaling server")
                
                # Show instructions if signaling server not running
                if st.button("ℹ️ How to Enable P2P"):
                    st.info("""
                    **To enable peer-to-peer video:**
                    
                    1. **Start Signaling Server:**
                       ```bash
                       python start_signaling_server.py
                       ```
                    
                    2. **Verify Signaling URL:**
                       - Default: `http://localhost:8080`
                       - For mobile: Use your PC's IP (e.g., `http://192.168.0.101:8080`)
                    
                    3. **Join Room:**
                       - Create/join room on both devices
                       - Remote video will appear automatically
                    
                    **See:** `START_P2P_IMPLEMENTATION.md` for detailed guide
                    """)
    else:
        # Placeholder video interface
        col_video1, col_video2 = st.columns(2)
        
        with col_video1:
            st.subheader("📹 Local Video")
            if st.session_state.call_active:
                st.warning("""
                ⚠️ **WebRTC Not Available**
                
                To enable video:
                1. Install: `pip install streamlit-webrtc`
                2. Restart Streamlit
                3. **For Mobile:** Use HTTPS (required for camera access)
                
                **Mobile Camera Access:**
                - Requires HTTPS connection
                - `navigator.mediaDevices` only works on secure contexts
                - Use `https://` URL or enable insecure content in browser
                """)
            else:
                st.info("👆 Join a room to start video")
        
        with col_video2:
            st.subheader("📹 Remote Video")
            if st.session_state.call_active:
                st.info("📹 Waiting for remote connection...")
            else:
                st.info("👆 Join a room to see remote video")

# Tab 2: Status
with tab2:
    st.header("Connection Status")
    
    # Connection status box
    if st.session_state.connected:
        st.markdown(
            '<div class="status-box status-connected">'
            '<h3>✅ Connected</h3>'
            f'<p><strong>Room:</strong> {st.session_state.room_id or "None"}</p>'
            f'<p><strong>Participant ID:</strong> {st.session_state.participant_id or "None"}</p>'
            '</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<div class="status-box status-disconnected">'
            '<h3>❌ Disconnected</h3>'
            '<p>Not connected to any room</p>'
            '</div>',
            unsafe_allow_html=True
        )
    
    st.markdown("---")
    
    # Room status
    if st.session_state.room_id:
        st.subheader("Room Information")
        
        if st.button("🔄 Refresh Room Status"):
            with st.spinner("Fetching room status..."):
                result = get_room_status(server_url, st.session_state.room_id)
                if result["success"]:
                    room_data = result["data"]
                    st.json(room_data)
                    
                    # Update participants list
                    if "participants" in room_data:
                        st.session_state.room_participants = room_data["participants"]
                else:
                    st.error(f"Failed to get room status: {result.get('error')}")
        
        # Display participants
        if st.session_state.room_participants:
            st.subheader("👥 Participants")
            for i, participant in enumerate(st.session_state.room_participants, 1):
                st.write(f"{i}. {participant}")
        else:
            st.info("No participants in room")
    
    st.markdown("---")
    
    # Server information
    st.subheader("Server Information")
    col_info1, col_info2 = st.columns(2)
    
    with col_info1:
        st.metric("Backend Server", "✅ Online" if check_server_health(server_url) else "❌ Offline")
        st.metric("Server URL", server_url)
    
    with col_info2:
        st.metric("Signaling Server", "⚠️ Check manually")
        st.metric("Signaling URL", signaling_url)

# Tab 3: Controls
with tab3:
    st.header("Call Controls")
    
    if not st.session_state.call_active:
        st.info("👆 Join a room first to access controls")
    else:
        col_control1, col_control2, col_control3 = st.columns(3)
        
        with col_control1:
            st.subheader("🎤 Audio")
            audio_muted = st.toggle("Mute Audio", value=False)
            if audio_muted:
                st.warning("🔇 Audio is muted")
            else:
                st.success("🔊 Audio is active")
        
        with col_control2:
            st.subheader("📹 Video")
            video_disabled = st.toggle("Disable Video", value=False)
            if video_disabled:
                st.warning("📹 Video is disabled")
            else:
                st.success("📹 Video is active")
        
        with col_control3:
            st.subheader("⚙️ Settings")
            video_quality = st.selectbox(
                "Video Quality",
                ["Low (360p)", "Medium (720p)", "High (1080p)"],
                index=1
            )
            st.caption(f"Selected: {video_quality}")
        
        st.markdown("---")
        
        # Advanced controls
        with st.expander("🔧 Advanced Controls"):
            col_adv1, col_adv2 = st.columns(2)
            
            with col_adv1:
                st.write("**Codec Settings**")
                video_codec = st.selectbox("Video Codec", ["VP8", "VP9", "H.264"], index=0)
                audio_codec = st.selectbox("Audio Codec", ["Opus", "PCM"], index=0)
            
            with col_adv2:
                st.write("**Network Settings**")
                enable_adaptive = st.checkbox("Adaptive Bitrate", value=True)
                enable_fec = st.checkbox("Forward Error Correction", value=False)
        
        # Apply settings
        if st.button("💾 Apply Settings", type="primary"):
            st.success("✅ Settings applied!")
            st.session_state.connection_stats.update({
                "video_codec": video_codec,
                "audio_codec": audio_codec,
                "video_quality": video_quality,
                "adaptive_bitrate": enable_adaptive,
                "fec_enabled": enable_fec
            })

# Tab 4: Metrics
with tab4:
    st.header("Performance Metrics")
    
    if not st.session_state.call_active:
        st.info("👆 Join a call to see metrics")
    else:
        # Simulated metrics (in real implementation, get from backend)
        col_metric1, col_metric2, col_metric3, col_metric4 = st.columns(4)
        
        with col_metric1:
            st.metric("📊 Frame Rate", "30 FPS", "0")
            st.metric("📡 Bitrate", "2.0 Mbps", "0")
        
        with col_metric2:
            st.metric("⏱️ Latency", "45 ms", "-5 ms")
            st.metric("📦 Packet Loss", "0.1%", "0%")
        
        with col_metric3:
            st.metric("🎥 Resolution", "1280x720", "0")
            st.metric("🔊 Audio Level", "-12 dB", "0")
        
        with col_metric4:
            st.metric("📈 CPU Usage", "15%", "0%")
            st.metric("💾 Memory", "1.2 GB", "0")
        
        st.markdown("---")
        
        # Connection stats
        st.subheader("Connection Statistics")
        if st.session_state.connection_stats:
            st.json(st.session_state.connection_stats)
        else:
            st.info("No connection statistics available")
        
        # Refresh metrics
        if st.button("🔄 Refresh Metrics"):
            st.rerun()

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>📹 Video Calling App - Live Testing Interface</p>
        <p>For PC to Mobile testing | Streamlit Frontend</p>
    </div>
    """,
    unsafe_allow_html=True
)


