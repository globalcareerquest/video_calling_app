"""
Standalone API Server for Video Calling App
This file ensures routes are properly registered
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import os
from datetime import datetime
from typing import Dict, List

# Create Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for Streamlit frontend

# In-memory room storage (for testing - use Redis in production)
rooms: Dict[str, Dict] = {}
room_participants: Dict[str, List[str]] = {}


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'scalable-video-calling',
        'version': '1.0.0'
    }), 200


@app.route('/')
def root():
    """Root endpoint"""
    return jsonify({
        'message': 'Scalable Video Calling System',
        'status': 'running',
        'endpoints': {
            'health': '/health',
            'create_room': 'POST /api/rooms',
            'join_room': 'POST /api/rooms/join',
            'leave_room': 'POST /api/rooms/leave',
            'delete_room': 'DELETE /api/rooms/<room_id>',
            'room_status': 'GET /api/rooms/<room_id>/status',
            'list_rooms': 'GET /api/rooms'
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
            participants = room_participants.get(room_id, [])
            # If room is empty, delete it and allow recreation
            if len(participants) == 0:
                # Room is empty, delete it and allow recreation
                del rooms[room_id]
                if room_id in room_participants:
                    del room_participants[room_id]
                # Continue to create new room below
            else:
                # Room has participants, return error with helpful message
                return jsonify({
                    'error': 'Room already exists with participants',
                    'room_id': room_id,
                    'participants': participants,
                    'participant_count': len(participants),
                    'message': f'Room has {len(participants)} participant(s). Use "Delete Room (Force)" or "Clear All Participants" to remove them first.',
                    'suggestion': 'Click "Delete Room (Force)" button to remove the room, then create it again'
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
        
        # Auto-delete room if empty (no participants left)
        if len(participants) == 0:
            del rooms[room_id]
            del room_participants[room_id]
            return jsonify({
                'success': True,
                'message': f'Left room {room_id} and room was deleted (empty)',
                'room_id': room_id,
                'participant_id': participant_id,
                'remaining_participants': 0,
                'room_deleted': True
            }), 200
        
        return jsonify({
            'success': True,
            'message': f'Left room {room_id}',
            'room_id': room_id,
            'participant_id': participant_id,
            'remaining_participants': len(participants),
            'room_deleted': False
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


@app.route('/api/rooms/<room_id>', methods=['DELETE'])
def delete_room(room_id):
    """Delete a room (force delete)"""
    try:
        if room_id not in rooms:
            return jsonify({
                'error': 'Room not found',
                'room_id': room_id
            }), 404
        
        # Delete room and participants
        del rooms[room_id]
        if room_id in room_participants:
            del room_participants[room_id]
        
        return jsonify({
            'success': True,
            'message': f'Room {room_id} deleted successfully',
            'room_id': room_id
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


if __name__ == '__main__':
    # Verify routes are registered
    print("="*70)
    print("VIDEO CALLING API SERVER")
    print("="*70)
    print("\nRegistered Routes:")
    for rule in app.url_map.iter_rules():
        methods = ', '.join(sorted(rule.methods - {'OPTIONS', 'HEAD'}))
        print(f"  {methods:20} {rule.rule}")
    
    port = int(os.environ.get('SERVER_PORT', 8000))
    print(f"\nStarting server on port {port}...")
    print("="*70)
    app.run(host='0.0.0.0', port=port, debug=False)


