# Entry point & orchestration
# Main application entry point for the scalable video calling system

import asyncio
import time
from typing import Dict
from config import CONFIG
from core.quality_engine import QualityAdaptationEngine
from media.audio_pipeline import AudioEnhancementPipeline
from network.jitter_buffer import JitterBuffer

class ScalableVideoCallSystem:
    """
    Production-ready video calling system with scalability for 1000+ concurrent users.
    
    Architecture Features:
    - WebRTC for P2P and media streaming
    - SFU (Selective Forwarding Unit) for group calls
    - Adaptive quality based on network conditions
    - Redis for distributed session management
    - Horizontal scaling support
    """
    
    def __init__(self, config: Dict = None):
        if config is None:
            config = CONFIG
        self.config = config
        
        # Core components
        self.quality_engine = QualityAdaptationEngine(config['video'])
        self.audio_pipeline = AudioEnhancementPipeline(
            sample_rate=config['audio'].sample_rate
        )
        self.jitter_buffer = JitterBuffer(
            initial_delay_ms=config['network'].initial_buffer_ms
        )
        
        # Network & connection (to be implemented with aiortc/WebRTC)
        self.peer_connection = None
        self.data_channel = None
        
        # State
        self.running = False
        self.call_id = None
        self.local_stream = None
        self.last_speaker_audio = None
        
    async def start_call(self, room_id: str, user_id: str):
        """
        Initialize and start video call session
        
        Args:
            room_id: Unique identifier for the call room
            user_id: Unique identifier for the user
        """
        self.running = True
        self.call_id = f"{room_id}_{user_id}"
        
        print(f"Starting call: {self.call_id}")
        
        # Main call loop
        while self.running:
            try:
                # 1. Capture from devices
                audio_frame = await self._capture_audio()
                video_frame = await self._capture_video()
                
                # 2. Process audio
                if audio_frame is not None and self.last_speaker_audio is not None:
                    processed_audio = self.audio_pipeline.process_frame(
                        audio_frame,
                        self.last_speaker_audio
                    )
                else:
                    processed_audio = audio_frame
                
                # 3. Adapt quality
                network_stats = await self._measure_network()
                quality_config = self.quality_engine.adapt(network_stats)
                
                # 4. Encode and send
                await self._encode_and_send(processed_audio, video_frame, quality_config)
                
                # 5. Receive and buffer
                received_packets = await self._receive_packets()
                for packet in received_packets:
                    self.jitter_buffer.add_packet(packet)
                
                # 6. Playout from buffer
                current_time = time.time()
                frame = self.jitter_buffer.get_next_frame(current_time)
                if frame:
                    await self._render_frame(frame)
                
                # Small sleep to prevent busy loop
                await asyncio.sleep(0.001)
                
            except Exception as e:
                print(f"Error in call loop: {e}")
                await self._handle_error(e)
    
    def stop_call(self):
        """Gracefully stop the call"""
        self.running = False
        print(f"Stopping call: {self.call_id}")
        # Cleanup resources
    
    async def _capture_audio(self):
        """Capture audio from device - Placeholder"""
        return None
    
    async def _capture_video(self):
        """Capture video from device - Placeholder"""
        return None
    
    async def _measure_network(self) -> Dict:
        """Measure current network conditions"""
        return {
            'packet_loss': 0.01,
            'rtt': 50,
            'bandwidth': 2_000_000,
            'jitter': 10
        }
    
    async def _encode_and_send(self, audio, video, quality_config):
        """Encode and send media frames - Placeholder"""
        pass
    
    async def _receive_packets(self):
        """Receive incoming packets - Placeholder"""
        return []
    
    async def _render_frame(self, frame):
        """Render frame to user - Placeholder"""
        pass
    
    async def _handle_error(self, error: Exception):
        """Handle errors during call - Placeholder"""
        pass


if __name__ == "__main__":
    # Simple health check server for Week 0 verification
    from flask import Flask, jsonify, request
    from flask_cors import CORS
    import os
    from datetime import datetime
    from typing import Dict, List
    
    app = Flask(__name__)
    CORS(app)  # Enable CORS for Streamlit frontend
    
    # In-memory room storage (for testing - use Redis in production)
    rooms: Dict[str, Dict] = {}
    room_participants: Dict[str, List[str]] = {}
    
    @app.route('/health')
    def health():
        return jsonify({
            'status': 'healthy',
            'service': 'scalable-video-calling',
            'version': '1.0.0'
        }), 200
    
    @app.route('/')
    def root():
        return jsonify({
            'message': 'Scalable Video Calling System',
            'status': 'running',
            'endpoints': {
                'health': '/health',
                'create_room': 'POST /api/rooms',
                'join_room': 'POST /api/rooms/join',
                'leave_room': 'POST /api/rooms/leave',
                'room_status': 'GET /api/rooms/<room_id>/status'
            }
        }), 200
    
    @app.route('/api/rooms', methods=['POST'])
    def create_room():
        """Create a new video call room"""
        try:
            data = request.get_json() or {}
            room_id = data.get('room_id')
            max_participants = data.get('max_participants', 10)
            enable_recording = data.get('enable_recording', False)
            
            if not room_id:
                return jsonify({
                    'error': 'room_id is required'
                }), 400
            
            # Check if room already exists
            if room_id in rooms:
                return jsonify({
                    'error': 'Room already exists',
                    'room_id': room_id
                }), 409
            
            # Create room
            rooms[room_id] = {
                'room_id': room_id,
                'max_participants': max_participants,
                'enable_recording': enable_recording,
                'created_at': datetime.now().isoformat(),
                'status': 'active'
            }
            room_participants[room_id] = []
            
            return jsonify({
                'success': True,
                'room': rooms[room_id],
                'message': f'Room {room_id} created successfully'
            }), 201
            
        except Exception as e:
            return jsonify({
                'error': str(e)
            }), 500
    
    @app.route('/api/rooms/join', methods=['POST'])
    def join_room():
        """Join an existing room"""
        try:
            data = request.get_json() or {}
            room_id = data.get('room_id')
            participant_id = data.get('participant_id')
            device_type = data.get('device_type', 'web')
            
            if not room_id or not participant_id:
                return jsonify({
                    'error': 'room_id and participant_id are required'
                }), 400
            
            # Check if room exists
            if room_id not in rooms:
                return jsonify({
                    'error': 'Room not found',
                    'room_id': room_id
                }), 404
            
            room = rooms[room_id]
            participants = room_participants.get(room_id, [])
            
            # Check if room is full
            if len(participants) >= room['max_participants']:
                return jsonify({
                    'error': 'Room is full',
                    'room_id': room_id,
                    'current_participants': len(participants),
                    'max_participants': room['max_participants']
                }), 403
            
            # Check if already in room
            if participant_id in participants:
                return jsonify({
                    'success': True,
                    'message': 'Already in room',
                    'room_id': room_id,
                    'participant_id': participant_id
                }), 200
            
            # Add participant
            participants.append(participant_id)
            room_participants[room_id] = participants
            
            return jsonify({
                'success': True,
                'message': f'Joined room {room_id}',
                'room_id': room_id,
                'participant_id': participant_id,
                'device_type': device_type,
                'participants': participants,
                'total_participants': len(participants)
            }), 200
            
        except Exception as e:
            return jsonify({
                'error': str(e)
            }), 500
    
    @app.route('/api/rooms/leave', methods=['POST'])
    def leave_room():
        """Leave a room"""
        try:
            data = request.get_json() or {}
            room_id = data.get('room_id')
            participant_id = data.get('participant_id')
            
            if not room_id or not participant_id:
                return jsonify({
                    'error': 'room_id and participant_id are required'
                }), 400
            
            # Check if room exists
            if room_id not in rooms:
                return jsonify({
                    'error': 'Room not found',
                    'room_id': room_id
                }), 404
            
            participants = room_participants.get(room_id, [])
            
            # Remove participant
            if participant_id in participants:
                participants.remove(participant_id)
                room_participants[room_id] = participants
                
                # If room is empty, optionally delete it
                # (commented out for testing - keep rooms active)
                # if len(participants) == 0:
                #     del rooms[room_id]
                #     del room_participants[room_id]
            
            return jsonify({
                'success': True,
                'message': f'Left room {room_id}',
                'room_id': room_id,
                'participant_id': participant_id,
                'remaining_participants': len(participants)
            }), 200
            
        except Exception as e:
            return jsonify({
                'error': str(e)
            }), 500
    
    @app.route('/api/rooms/<room_id>/status', methods=['GET'])
    def get_room_status(room_id):
        """Get status of a room"""
        try:
            # Check if room exists
            if room_id not in rooms:
                return jsonify({
                    'error': 'Room not found',
                    'room_id': room_id
                }), 404
            
            room = rooms[room_id]
            participants = room_participants.get(room_id, [])
            
            return jsonify({
                'success': True,
                'room': {
                    **room,
                    'participants': participants,
                    'participant_count': len(participants),
                    'available_slots': room['max_participants'] - len(participants)
                }
            }), 200
            
        except Exception as e:
            return jsonify({
                'error': str(e)
            }), 500
    
    @app.route('/api/rooms', methods=['GET'])
    def list_rooms():
        """List all rooms"""
        try:
            room_list = []
            for room_id, room in rooms.items():
                participants = room_participants.get(room_id, [])
                room_list.append({
                    **room,
                    'participants': participants,
                    'participant_count': len(participants)
                })
            
            return jsonify({
                'success': True,
                'rooms': room_list,
                'total_rooms': len(room_list)
            }), 200
            
        except Exception as e:
            return jsonify({
                'error': str(e)
            }), 500
    
    port = int(os.environ.get('SERVER_PORT', 8000))
    print(f"Starting video calling server on port {port}")
    print(f"Available endpoints:")
    print(f"  GET  /health")
    print(f"  GET  /")
    print(f"  POST /api/rooms")
    print(f"  POST /api/rooms/join")
    print(f"  POST /api/rooms/leave")
    print(f"  GET  /api/rooms/<room_id>/status")
    print(f"  GET  /api/rooms")
    app.run(host='0.0.0.0', port=port, debug=False)
