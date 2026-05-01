"""
WebRTC Signaling Client for Streamlit

This module handles WebSocket signaling for peer-to-peer WebRTC connections.
"""

import socketio
import logging
import threading
from typing import Dict, Optional, Callable
from queue import Queue

logger = logging.getLogger(__name__)

class WebRTCSignalingClient:
    """WebSocket client for WebRTC signaling"""
    
    def __init__(self, signaling_url: str = "http://localhost:8080"):
        self.signaling_url = signaling_url
        self.sio = socketio.Client()
        self.connected = False
        self.room_id: Optional[str] = None
        self.user_id: Optional[str] = None
        
        # Event handlers
        self.on_offer_callback: Optional[Callable] = None
        self.on_answer_callback: Optional[Callable] = None
        self.on_ice_candidate_callback: Optional[Callable] = None
        self.on_user_joined_callback: Optional[Callable] = None
        self.on_user_left_callback: Optional[Callable] = None
        self.on_connected_callback: Optional[Callable] = None
        self.on_error_callback: Optional[Callable] = None
        
        # Message queue for thread-safe communication
        self.message_queue = Queue()
        
        # Setup event handlers
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup Socket.IO event handlers"""
        
        @self.sio.event
        def connect():
            logger.info(f"Connected to signaling server: {self.signaling_url}")
            self.connected = True
            if self.on_connected_callback:
                self.on_connected_callback()
        
        @self.sio.event
        def disconnect():
            logger.info("Disconnected from signaling server")
            self.connected = False
        
        @self.sio.event
        def connected(data):
            logger.info(f"Signaling server confirmed connection: {data}")
        
        @self.sio.event
        def joined_room(data):
            logger.info(f"Joined room: {data}")
        
        @self.sio.event
        def user_joined(data):
            logger.info(f"User joined: {data}")
            if self.on_user_joined_callback:
                self.on_user_joined_callback(data)
        
        @self.sio.event
        def user_left(data):
            logger.info(f"User left: {data}")
            if self.on_user_left_callback:
                self.on_user_left_callback(data)
        
        @self.sio.event
        def offer(data):
            logger.info(f"Received offer from {data.get('from_user_id')}")
            if self.on_offer_callback:
                self.on_offer_callback(data)
        
        @self.sio.event
        def answer(data):
            logger.info(f"Received answer from {data.get('from_user_id')}")
            if self.on_answer_callback:
                self.on_answer_callback(data)
        
        @self.sio.event
        def ice_candidate(data):
            logger.debug(f"Received ICE candidate from {data.get('from_user_id')}")
            if self.on_ice_candidate_callback:
                self.on_ice_candidate_callback(data)
        
        @self.sio.event
        def error(data):
            error_msg = data.get('message', 'Unknown error')
            logger.error(f"Signaling error: {error_msg}")
            if self.on_error_callback:
                self.on_error_callback(error_msg)
        
        @self.sio.event
        def room_full(data):
            logger.warning(f"Room is full: {data}")
            if self.on_error_callback:
                self.on_error_callback(f"Room is full: {data.get('max_users')} users")
    
    def connect(self):
        """Connect to signaling server"""
        try:
            if not self.connected:
                self.sio.connect(self.signaling_url)
                logger.info(f"Connecting to {self.signaling_url}...")
        except Exception as e:
            logger.error(f"Failed to connect to signaling server: {e}")
            raise
    
    def disconnect(self):
        """Disconnect from signaling server"""
        try:
            if self.connected:
                if self.room_id and self.user_id:
                    self.leave_room()
                self.sio.disconnect()
                self.connected = False
                logger.info("Disconnected from signaling server")
        except Exception as e:
            logger.error(f"Error disconnecting: {e}")
    
    def join_room(self, room_id: str, user_id: str, username: str = None):
        """Join a signaling room"""
        if not self.connected:
            raise RuntimeError("Not connected to signaling server")
        
        self.room_id = room_id
        self.user_id = user_id
        
        data = {
            'room_id': room_id,
            'user_id': user_id,
            'username': username or user_id
        }
        
        self.sio.emit('join_room', data)
        logger.info(f"Joining room {room_id} as {user_id}")
    
    def leave_room(self):
        """Leave the current room"""
        if self.room_id:
            data = {'room_id': self.room_id}
            self.sio.emit('leave_room', data)
            logger.info(f"Left room {self.room_id}")
            self.room_id = None
            self.user_id = None
    
    def send_offer(self, target_user_id: str, offer: Dict):
        """Send WebRTC offer to target user"""
        if not self.room_id:
            raise RuntimeError("Not in a room")
        
        data = {
            'target_user_id': target_user_id,
            'offer': offer
        }
        
        self.sio.emit('offer', data)
        logger.info(f"Sent offer to {target_user_id}")
    
    def send_answer(self, target_user_id: str, answer: Dict):
        """Send WebRTC answer to target user"""
        if not self.room_id:
            raise RuntimeError("Not in a room")
        
        data = {
            'target_user_id': target_user_id,
            'answer': answer
        }
        
        self.sio.emit('answer', data)
        logger.info(f"Sent answer to {target_user_id}")
    
    def send_ice_candidate(self, target_user_id: str, candidate: Dict):
        """Send ICE candidate to target user"""
        if not self.room_id:
            raise RuntimeError("Not in a room")
        
        data = {
            'target_user_id': target_user_id,
            'candidate': candidate
        }
        
        self.sio.emit('ice_candidate', data)
        logger.debug(f"Sent ICE candidate to {target_user_id}")
    
    def get_room_info(self):
        """Get information about current room"""
        if not self.room_id:
            raise RuntimeError("Not in a room")
        
        data = {'room_id': self.room_id}
        self.sio.emit('get_room_info', data)
    
    def is_connected(self) -> bool:
        """Check if connected to signaling server"""
        return self.connected

