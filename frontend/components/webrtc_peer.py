"""
Custom WebRTC Peer Component for Streamlit

This component handles peer-to-peer WebRTC connections with signaling server integration.
"""

import streamlit.components.v1 as components
import json

def webrtc_peer_component(
    signaling_url: str,
    room_id: str,
    user_id: str,
    key: str = "webrtc-peer"
):
    """
    Create a WebRTC peer component that connects to signaling server
    
    Args:
        signaling_url: URL of the signaling server (e.g., "http://localhost:8080")
        room_id: Room ID to join
        user_id: User ID for this peer
        key: Unique key for the component
    
    Returns:
        Component instance
    """
    
    # HTML/JavaScript for WebRTC peer connection
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>WebRTC Peer</title>
        <script src="https://cdn.socket.io/4.5.4/socket.io.min.js"></script>
        <style>
            body {{
                margin: 0;
                padding: 0;
                font-family: Arial, sans-serif;
            }}
            #localVideo, #remoteVideo {{
                width: 100%;
                max-width: 640px;
                border-radius: 8px;
                background: #000;
            }}
            .video-container {{
                display: flex;
                flex-direction: column;
                gap: 10px;
                padding: 10px;
            }}
            .status {{
                padding: 10px;
                background: #f0f0f0;
                border-radius: 4px;
                margin: 10px 0;
            }}
            .error {{
                color: red;
                padding: 10px;
                background: #ffe0e0;
                border-radius: 4px;
            }}
            .success {{
                color: green;
                padding: 10px;
                background: #e0ffe0;
                border-radius: 4px;
            }}
        </style>
    </head>
    <body>
        <div class="video-container">
            <div class="status" id="status">Connecting to signaling server...</div>
            <div id="error" class="error" style="display:none;"></div>
            
            <div>
                <h3>Local Video</h3>
                <video id="localVideo" autoplay muted playsinline></video>
            </div>
            
            <div>
                <h3>Remote Video</h3>
                <video id="remoteVideo" autoplay playsinline></video>
            </div>
        </div>

        <script>
            const SIGNALING_URL = '{signaling_url}';
            const ROOM_ID = '{room_id}';
            const USER_ID = '{user_id}';
            
            let socket;
            let localStream;
            let remoteStream;
            let peerConnection;
            let isInitiator = false;
            
            const configuration = {{
                iceServers: [
                    {{ urls: 'stun:stun.l.google.com:19302' }},
                    {{ urls: 'stun:stun1.l.google.com:19302' }}
                ]
            }};
            
            // Initialize
            async function init() {{
                try {{
                    // Connect to signaling server
                    socket = io(SIGNALING_URL);
                    
                    socket.on('connect', () => {{
                        updateStatus('Connected to signaling server');
                        joinRoom();
                    }});
                    
                    socket.on('disconnect', () => {{
                        updateStatus('Disconnected from signaling server', 'error');
                    }});
                    
                    socket.on('joined_room', (data) => {{
                        updateStatus('Joined room: ' + ROOM_ID);
                        startLocalVideo();
                    }});
                    
            socket.on('user_joined', async (data) => {{
                const joinedUserId = data.user.user_id;
                updateStatus('User joined: ' + joinedUserId);
                
                // If we're already in the room and someone new joins, create offer
                if (localStream && !isInitiator) {{
                    isInitiator = true;
                    await createOffer(joinedUserId);
                }}
            }});
                    
                    socket.on('user_left', (data) => {{
                        updateStatus('User left: ' + data.user_id);
                        if (peerConnection) {{
                            peerConnection.close();
                            peerConnection = null;
                        }}
                    }});
                    
                    socket.on('offer', async (data) => {{
                        updateStatus('Received offer from ' + data.from_user_id);
                        await handleOffer(data.offer);
                    }});
                    
                    socket.on('answer', async (data) => {{
                        updateStatus('Received answer from ' + data.from_user_id);
                        await handleAnswer(data.answer);
                    }});
                    
                    socket.on('ice_candidate', async (data) => {{
                        await handleIceCandidate(data.candidate);
                    }});
                    
                    socket.on('error', (data) => {{
                        showError(data.message || 'Unknown error');
                    }});
                    
                }} catch (error) {{
                    showError('Initialization error: ' + error.message);
                }}
            }}
            
            function joinRoom() {{
                socket.emit('join_room', {{
                    room_id: ROOM_ID,
                    user_id: USER_ID,
                    username: USER_ID
                }});
            }}
            
            async function startLocalVideo() {{
                try {{
                    localStream = await navigator.mediaDevices.getUserMedia({{
                        video: {{
                            width: {{ ideal: 640 }},
                            height: {{ ideal: 480 }},
                            facingMode: 'user'
                        }},
                        audio: true
                    }});
                    
                    const localVideo = document.getElementById('localVideo');
                    localVideo.srcObject = localStream;
                    updateStatus('Local video started');
                }} catch (error) {{
                    showError('Failed to access camera: ' + error.message);
                }}
            }}
            
            let targetUserId = null;
            
            async function createOffer(targetUser) {{
                try {{
                    if (!targetUser) {{
                        updateStatus('No target user specified', 'error');
                        return;
                    }}
                    
                    targetUserId = targetUser;
                    peerConnection = new RTCPeerConnection(configuration);
                    
                    // Add local stream tracks
                    localStream.getTracks().forEach(track => {{
                        peerConnection.addTrack(track, localStream);
                    }});
                    
                    // Handle remote stream
                    peerConnection.ontrack = (event) => {{
                        updateStatus('Received remote stream', 'success');
                        const remoteVideo = document.getElementById('remoteVideo');
                        remoteVideo.srcObject = event.streams[0];
                    }};
                    
                    // Handle ICE candidates
                    peerConnection.onicecandidate = (event) => {{
                        if (event.candidate && targetUserId) {{
                            socket.emit('ice_candidate', {{
                                target_user_id: targetUserId,
                                candidate: {{
                                    candidate: event.candidate.candidate,
                                    sdpMid: event.candidate.sdpMid,
                                    sdpMLineIndex: event.candidate.sdpMLineIndex
                                }}
                            }});
                        }}
                    }};
                    
                    // Create offer
                    const offer = await peerConnection.createOffer();
                    await peerConnection.setLocalDescription(offer);
                    
                    // Send offer to target user
                    socket.emit('offer', {{
                        target_user_id: targetUserId,
                        offer: {{
                            type: offer.type,
                            sdp: offer.sdp
                        }}
                    }});
                    
                    updateStatus('Offer created and sent to ' + targetUserId);
                }} catch (error) {{
                    showError('Failed to create offer: ' + error.message);
                }}
            }}
            
            async function handleOffer(data) {{
                try {{
                    const offer = data.offer;
                    const fromUserId = data.from_user_id;
                    
                    if (!fromUserId) {{
                        showError('No sender user ID in offer');
                        return;
                    }}
                    
                    targetUserId = fromUserId;
                    peerConnection = new RTCPeerConnection(configuration);
                    
                    // Add local stream tracks
                    localStream.getTracks().forEach(track => {{
                        peerConnection.addTrack(track, localStream);
                    }});
                    
                    // Handle remote stream
                    peerConnection.ontrack = (event) => {{
                        updateStatus('Received remote stream', 'success');
                        const remoteVideo = document.getElementById('remoteVideo');
                        remoteVideo.srcObject = event.streams[0];
                    }};
                    
                    // Handle ICE candidates
                    peerConnection.onicecandidate = (event) => {{
                        if (event.candidate && targetUserId) {{
                            socket.emit('ice_candidate', {{
                                target_user_id: targetUserId,
                                candidate: {{
                                    candidate: event.candidate.candidate,
                                    sdpMid: event.candidate.sdpMid,
                                    sdpMLineIndex: event.candidate.sdpMLineIndex
                                }}
                            }});
                        }}
                    }};
                    
                    // Set remote description
                    await peerConnection.setRemoteDescription(new RTCSessionDescription(offer));
                    
                    // Create answer
                    const answer = await peerConnection.createAnswer();
                    await peerConnection.setLocalDescription(answer);
                    
                    // Send answer to sender
                    socket.emit('answer', {{
                        target_user_id: fromUserId,
                        answer: {{
                            type: answer.type,
                            sdp: answer.sdp
                        }}
                    }});
                    
                    updateStatus('Answer created and sent to ' + fromUserId);
                }} catch (error) {{
                    showError('Failed to handle offer: ' + error.message);
                }}
            }}
            
            async function handleAnswer(data) {{
                try {{
                    const answer = data.answer;
                    await peerConnection.setRemoteDescription(new RTCSessionDescription(answer));
                    updateStatus('Answer received and set from ' + data.from_user_id, 'success');
                }} catch (error) {{
                    showError('Failed to handle answer: ' + error.message);
                }}
            }}
            
            async function handleIceCandidate(data) {{
                try {{
                    const candidate = data.candidate;
                    if (peerConnection && candidate) {{
                        await peerConnection.addIceCandidate(new RTCIceCandidate(candidate));
                    }}
                }} catch (error) {{
                    console.error('Failed to add ICE candidate:', error);
                }}
            }}
            
            function updateStatus(message, type = 'info') {{
                const statusEl = document.getElementById('status');
                statusEl.textContent = message;
                statusEl.className = 'status ' + (type === 'error' ? 'error' : type === 'success' ? 'success' : '');
            }}
            
            function showError(message) {{
                const errorEl = document.getElementById('error');
                errorEl.textContent = message;
                errorEl.style.display = 'block';
                updateStatus(message, 'error');
            }}
            
            // Start initialization
            init();
        </script>
    </body>
    </html>
    """
    
    return components.html(html_code, height=800, key=key)

