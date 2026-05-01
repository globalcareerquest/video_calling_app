"""
Test Flask app creation to debug route registration issue
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

# In-memory storage
rooms = {}
room_participants = {}

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'}), 200

@app.route('/')
def root():
    return jsonify({'message': 'Test server'}), 200

@app.route('/api/rooms', methods=['POST'])
def create_room():
    data = request.get_json() or {}
    room_id = data.get('room_id', 'test')
    rooms[room_id] = {'room_id': room_id}
    return jsonify({'success': True, 'room_id': room_id}), 201

@app.route('/api/rooms', methods=['GET'])
def list_rooms():
    return jsonify({'success': True, 'rooms': list(rooms.keys())}), 200

if __name__ == '__main__':
    print("="*70)
    print("TEST FLASK APP - Checking Routes")
    print("="*70)
    print("\nRegistered Routes:")
    for rule in app.url_map.iter_rules():
        print(f"  {', '.join(rule.methods):20} {rule.rule}")
    
    print("\n" + "="*70)
    print("Starting test server on port 8001...")
    print("="*70)
    app.run(host='0.0.0.0', port=8001, debug=True)


