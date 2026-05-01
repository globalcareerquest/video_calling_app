# ==============================================================================
# INTEGRATED SIGNALING & SFU SERVER - PHASE 4 PRODUCTION
# Combines: Signaling Server + Redis State Manager + SFU Manager + Security
# ==============================================================================

"""
Integrated production signaling and SFU server for scalable video calling.

Components:
1. SignalingServer - WebSocket negotiation (Socket.IO)
2. RedisStateManager - Distributed state (rooms, users, presence)
3. SFUManager - Media forwarding without transcoding
4. Security Layer - Auth, rate limiting, validation
5. LoadBalancer Integration - Multi-instance support

Architecture:
- 2 users: Direct P2P via WebRTC (signaling only)
- 3+ users: SFU-based media forwarding (signaling + SFU)
- Horizontal scaling: Multiple SFU instances + Redis coordination
"""

import asyncio
import json
import logging
import time
import uuid
from typing import Dict, Set, Optional, List, Any
from dataclasses import dataclass, field, asdict
from enum import Enum
from collections import defaultdict, deque
from datetime import datetime, timedelta

# WebSocket server
import aiohttp
from aiohttp import web
import socketio

# Redis for distributed state
import aioredis
from aioredis import Redis

# WebRTC (optional - for SFU functionality)
try:
    from aiortc import RTCPeerConnection, RTCSessionDescription, RTCIceCandidate, MediaStreamTrack
    from aiortc.contrib.media import MediaRelay
    AIORTC_AVAILABLE = True
except ImportError:
    AIORTC_AVAILABLE = False
    # Create dummy classes for type hints
    class RTCPeerConnection: pass
    class RTCSessionDescription: pass
    class RTCIceCandidate: pass
    class MediaStreamTrack: pass
    class MediaRelay: pass

# Our modules
from .utils import RateLimiter, SDPValidator, AuthManager, ConnectionManager
from .load_balancer import LoadBalancer, FailoverManager, SFUInstance

logger = logging.getLogger(__name__)

# ==============================================================================
# ENUMS & DATA MODELS
# ==============================================================================

class MessageType(Enum):
    """Signaling message types"""
    JOIN_ROOM = "join_room"
    LEAVE_ROOM = "leave_room"
    USER_JOINED = "user_joined"
    USER_LEFT = "user_left"
    OFFER = "offer"
    ANSWER = "answer"
    ICE_CANDIDATE = "ice_candidate"
    ROOM_INFO = "room_info"
    ROOM_USERS = "room_users"
    QUALITY_UPDATE = "quality_update"
    STATS_UPDATE = "stats_update"
    ERROR = "error"
    ROOM_FULL = "room_full"

@dataclass
class User:
    """User in a room"""
    user_id: str
    username: str
    socket_id: str
    room_id: str
    joined_at: float = field(default_factory=time.time)
    is_audio_enabled: bool = True
    is_video_enabled: bool = True
    connection_quality: str = "good"  # good, medium, poor
    
    def to_dict(self) -> Dict:
        return asdict(self)

@dataclass
class Room:
    """Video call room"""
    room_id: str
    name: str
    created_at: float = field(default_factory=time.time)
    max_users: int = 50
    users: Dict[str, User] = field(default_factory=dict)
    is_locked: bool = False
    sfu_instance: Optional[str] = None
    use_sfu: bool = False  # True when 3+ users
    
    def add_user(self, user: User) -> bool:
        if len(self.users) >= self.max_users:
            return False
        self.users[user.user_id] = user
        return True
    
    def remove_user(self, user_id: str) -> Optional[User]:
        return self.users.pop(user_id, None)
    
    def get_user_count(self) -> int:
        return len(self.users)
    
    def should_use_sfu(self) -> bool:
        """Determine if room should use SFU (3+ users)"""
        return self.get_user_count() >= 3
    
    def to_dict(self) -> Dict:
        return {
            'room_id': self.room_id,
            'name': self.name,
            'created_at': self.created_at,
            'max_users': self.max_users,
            'user_count': len(self.users),
            'users': [u.to_dict() for u in self.users.values()],
            'is_locked': self.is_locked,
            'sfu_instance': self.sfu_instance,
            'use_sfu': self.use_sfu
        }

# ==============================================================================
# REDIS STATE MANAGER
# ==============================================================================

class RedisStateManager:
    """Manages distributed state across multiple server instances"""
    
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis_url = redis_url
        self.redis: Optional[Redis] = None
        
        self.ROOM_PREFIX = "room:"
        self.USER_PREFIX = "user:"
        self.PRESENCE_PREFIX = "presence:"
        self.STATS_PREFIX = "stats:"
        
        self.PRESENCE_TTL = 30
        self.ROOM_TTL = 86400
    
    async def connect(self):
        """Connect to Redis"""
        self.redis = await aioredis.create_redis_pool(self.redis_url)
        logger.info("✓ Connected to Redis")
    
    async def disconnect(self):
        """Disconnect from Redis"""
        if self.redis:
            self.redis.close()
            await self.redis.wait_closed()
            logger.info("Disconnected from Redis")
    
    async def create_room(self, room: Room) -> bool:
        """Create a new room"""
        key = f"{self.ROOM_PREFIX}{room.room_id}"
        room_data = json.dumps(room.to_dict())
        result = await self.redis.set(key, room_data, expire=self.ROOM_TTL, exist='SET_IF_NOT_EXIST')
        return result is not None
    
    async def get_room(self, room_id: str) -> Optional[Room]:
        """Get room information"""
        key = f"{self.ROOM_PREFIX}{room_id}"
        data = await self.redis.get(key)
        
        if not data:
            return None
        
        room_dict = json.loads(data)
        room = Room(
            room_id=room_dict['room_id'],
            name=room_dict['name'],
            created_at=room_dict['created_at'],
            max_users=room_dict['max_users'],
            is_locked=room_dict['is_locked'],
            sfu_instance=room_dict.get('sfu_instance'),
            use_sfu=room_dict.get('use_sfu', False)
        )
        
        for user_dict in room_dict['users']:
            user = User(**user_dict)
            room.users[user.user_id] = user
        
        return room
    
    async def update_room(self, room: Room) -> bool:
        """Update room information"""
        key = f"{self.ROOM_PREFIX}{room.room_id}"
        room_data = json.dumps(room.to_dict())
        await self.redis.set(key, room_data, expire=self.ROOM_TTL)
        return True
    
    async def delete_room(self, room_id: str) -> bool:
        """Delete a room"""
        key = f"{self.ROOM_PREFIX}{room_id}"
        result = await self.redis.delete(key)
        return result > 0
    
    async def list_rooms(self) -> List[Room]:
        """List all active rooms"""
        pattern = f"{self.ROOM_PREFIX}*"
        keys = await self.redis.keys(pattern)
        
        rooms = []
        for key in keys:
            room_id = key.decode().replace(self.ROOM_PREFIX, '')
            room = await self.get_room(room_id)
            if room:
                rooms.append(room)
        
        return rooms
    
    async def set_user_presence(self, user_id: str, socket_id: str, room_id: str):
        """Set user online presence"""
        key = f"{self.PRESENCE_PREFIX}{user_id}"
        data = json.dumps({
            'user_id': user_id,
            'socket_id': socket_id,
            'room_id': room_id,
            'timestamp': time.time()
        })
        await self.redis.setex(key, self.PRESENCE_TTL, data)
    
    async def remove_user_presence(self, user_id: str):
        """Remove user presence"""
        key = f"{self.PRESENCE_PREFIX}{user_id}"
        await self.redis.delete(key)
    
    async def get_user_presence(self, user_id: str) -> Optional[Dict]:
        """Get user presence"""
        key = f"{self.PRESENCE_PREFIX}{user_id}"
        data = await self.redis.get(key)
        return json.loads(data) if data else None
    
    async def store_stats(self, room_id: str, user_id: str, stats: Dict):
        """Store user stats"""
        key = f"{self.STATS_PREFIX}{room_id}:{user_id}"
        await self.redis.setex(key, 300, json.dumps(stats))
    
    async def get_room_stats(self, room_id: str) -> Dict[str, Dict]:
        """Get stats for all users in room"""
        pattern = f"{self.STATS_PREFIX}{room_id}:*"
        keys = await self.redis.keys(pattern)
        
        stats = {}
        for key in keys:
            user_id = key.decode().split(':')[-1]
            data = await self.redis.get(key)
            if data:
                stats[user_id] = json.loads(data)
        
        return stats

# ==============================================================================
# SFU MANAGER
# ==============================================================================

@dataclass
class SFUPeer:
    """Represents a peer connection in SFU"""
    user_id: str
    room_id: str
    pc: Optional[RTCPeerConnection] = None
    relay: Optional[MediaRelay] = None
    local_video_track: Optional[MediaStreamTrack] = None
    local_audio_track: Optional[MediaStreamTrack] = None
    subscribed_tracks: Dict[str, MediaStreamTrack] = field(default_factory=dict)
    receiving_quality: str = "high"

class SFUManager:
    """Selective Forwarding Unit for multi-party calls"""
    
    def __init__(self, redis_manager: RedisStateManager):
        self.redis_manager = redis_manager
        self.rooms: Dict[str, Dict[str, SFUPeer]] = defaultdict(dict)
        self.relay = MediaRelay()
        self.stats_task: Optional[asyncio.Task] = None
        logger.info("SFU Manager initialized")
    
    async def add_peer(self, room_id: str, user_id: str, offer: Dict) -> Dict:
        """Add peer to SFU and create answer"""
        try:
            peer = SFUPeer(
                user_id=user_id,
                room_id=room_id,
                relay=MediaRelay()
            )
            
            peer.pc = RTCPeerConnection()
            await self._setup_peer_handlers(peer)
            
            await peer.pc.setRemoteDescription(
                RTCSessionDescription(sdp=offer['sdp'], type=offer['type'])
            )
            
            answer = await peer.pc.createAnswer()
            await peer.pc.setLocalDescription(answer)
            
            self.rooms[room_id][user_id] = peer
            
            await self._subscribe_to_room_tracks(peer)
            
            logger.info(f"Added peer {user_id} to SFU room {room_id}")
            
            return {
                'type': peer.pc.localDescription.type,
                'sdp': peer.pc.localDescription.sdp
            }
            
        except Exception as e:
            logger.error(f"Error adding peer to SFU: {e}")
            raise
    
    async def _setup_peer_handlers(self, peer: SFUPeer):
        """Setup WebRTC event handlers for peer"""
        
        @peer.pc.on("track")
        async def on_track(track):
            logger.info(f"Received {track.kind} track from {peer.user_id}")
            
            if track.kind == "video":
                peer.local_video_track = track
            elif track.kind == "audio":
                peer.local_audio_track = track
            
            await self._forward_track_to_peers(peer, track)
            
            @track.on("ended")
            async def on_ended():
                logger.info(f"Track ended: {track.kind} from {peer.user_id}")
        
        @peer.pc.on("connectionstatechange")
        async def on_connection_state_change():
            state = peer.pc.connectionState
            logger.info(f"Peer {peer.user_id} connection state: {state}")
            
            if state == "failed" or state == "closed":
                await self.remove_peer(peer.room_id, peer.user_id)
    
    async def _forward_track_to_peers(self, sender_peer: SFUPeer, track: MediaStreamTrack):
        """Forward track from sender to all other peers in room"""
        room_id = sender_peer.room_id
        sender_id = sender_peer.user_id
        
        if room_id not in self.rooms:
            return
        
        for user_id, peer in self.rooms[room_id].items():
            if user_id == sender_id:
                continue
            
            try:
                relayed_track = self.relay.subscribe(track)
                peer.pc.addTrack(relayed_track)
                peer.subscribed_tracks[sender_id] = relayed_track
                logger.debug(f"Forwarded {track.kind} from {sender_id} to {user_id}")
            except Exception as e:
                logger.error(f"Error forwarding track: {e}")
    
    async def _subscribe_to_room_tracks(self, peer: SFUPeer):
        """Subscribe peer to all existing tracks in room"""
        room_id = peer.room_id
        user_id = peer.user_id
        
        if room_id not in self.rooms:
            return
        
        for existing_user_id, existing_peer in self.rooms[room_id].items():
            if existing_user_id == user_id:
                continue
            
            try:
                if existing_peer.local_video_track:
                    relayed_video = self.relay.subscribe(existing_peer.local_video_track)
                    peer.pc.addTrack(relayed_video)
                    peer.subscribed_tracks[f"{existing_user_id}_video"] = relayed_video
                    logger.debug(f"{user_id} subscribed to video from {existing_user_id}")
                
                if existing_peer.local_audio_track:
                    relayed_audio = self.relay.subscribe(existing_peer.local_audio_track)
                    peer.pc.addTrack(relayed_audio)
                    peer.subscribed_tracks[f"{existing_user_id}_audio"] = relayed_audio
                    logger.debug(f"{user_id} subscribed to audio from {existing_user_id}")
                    
            except Exception as e:
                logger.error(f"Error subscribing {user_id} to {existing_user_id} tracks: {e}")
    
    async def remove_peer(self, room_id: str, user_id: str):
        """Remove peer from SFU and cleanup resources"""
        if room_id not in self.rooms or user_id not in self.rooms[room_id]:
            return
        
        try:
            peer = self.rooms[room_id][user_id]
            
            if peer.pc:
                await peer.pc.close()
                logger.info(f"Closed peer connection for {user_id}")
            
            for track_id, track in peer.subscribed_tracks.items():
                try:
                    self.relay.unsubscribe(track)
                except:
                    pass
            
            del self.rooms[room_id][user_id]
            
            if len(self.rooms[room_id]) == 0:
                del self.rooms[room_id]
                logger.info(f"Deleted empty SFU room: {room_id}")
            
            logger.info(f"Removed peer {user_id} from SFU room {room_id}")
            
        except Exception as e:
            logger.error(f"Error removing peer {user_id}: {e}")
    
    async def get_sfu_info(self, room_id: str) -> Dict:
        """Get SFU endpoint information for client connection"""
        return {
            'sfu_endpoint': 'sfu.local',
            'sfu_port': 8081,
            'room_id': room_id,
            'protocol': 'webrtc',
            'features': ['simulcast', 'adaptive-bitrate', 'stats-collection'],
            'timestamp': time.time()
        }
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get stats for all peers in all rooms"""
        stats = {
            'total_rooms': len(self.rooms),
            'total_peers': sum(len(peers) for peers in self.rooms.values()),
            'rooms': {}
        }
        
        for room_id, peers in self.rooms.items():
            room_stats = {
                'peer_count': len(peers),
                'peers': {}
            }
            
            for user_id, peer in peers.items():
                try:
                    pc_stats = await peer.pc.getStats()
                    
                    peer_stats = {
                        'user_id': user_id,
                        'subscribed_tracks': len(peer.subscribed_tracks),
                        'local_video': peer.local_video_track is not None,
                        'local_audio': peer.local_audio_track is not None,
                        'connection_state': peer.pc.connectionState if peer.pc else 'closed',
                        'timestamp': time.time()
                    }
                    
                    room_stats['peers'][user_id] = peer_stats
                    
                except Exception as e:
                    logger.error(f"Error collecting stats for {user_id}: {e}")
            
            stats['rooms'][room_id] = room_stats
        
        return stats
    
    async def _collect_stats_task(self):
        """Background task to collect and report stats"""
        while True:
            try:
                await asyncio.sleep(10)
                stats = await self.get_stats()
                logger.info(f"SFU Stats - Rooms: {stats['total_rooms']}, Peers: {stats['total_peers']}")
                
            except Exception as e:
                logger.error(f"Error in stats collection task: {e}")
                await asyncio.sleep(10)
    
    async def start(self):
        """Start SFU Manager"""
        self.stats_task = asyncio.create_task(self._collect_stats_task())
        logger.info("✓ SFU Manager started")
    
    async def stop(self):
        """Stop SFU Manager"""
        if self.stats_task:
            self.stats_task.cancel()
            try:
                await self.stats_task
            except asyncio.CancelledError:
                pass
        
        for room_id, peers in list(self.rooms.items()):
            for user_id in list(peers.keys()):
                await self.remove_peer(room_id, user_id)
        
        logger.info("SFU Manager stopped")

# ==============================================================================
# SIGNALING SERVER
# ==============================================================================

class SignalingServer:
    """WebSocket-based signaling server with LoadBalancer & SFU integration"""
    
    def __init__(self,
                 host: str = "0.0.0.0",
                 port: int = 8080,
                 redis_url: str = "redis://localhost:6379",
                 load_balancer: Optional[LoadBalancer] = None):
        
        self.host = host
        self.port = port
        self.load_balancer = load_balancer
        
        # Initialize components
        self.redis_manager = RedisStateManager(redis_url)
        self.sfu_manager = SFUManager(self.redis_manager)
        
        # Security utilities
        self.rate_limiter = RateLimiter(max_per_second=100)
        self.sdp_validator = SDPValidator()
        self.auth_manager = AuthManager(secret_key=str(uuid.uuid4()))
        self.connection_manager = ConnectionManager(timeout_seconds=300)
        
        # Socket.IO server
        self.sio = socketio.AsyncServer(
            async_mode='aiohttp',
            cors_allowed_origins='*',
            logger=True,
            engineio_logger=False
        )
        
        self.app = web.Application()
        self.sio.attach(self.app)
        
        # Local state
        self.rooms: Dict[str, Room] = {}
        self.socket_to_user: Dict[str, str] = {}
        self.user_to_socket: Dict[str, str] = {}
        
        self._setup_handlers()
        logger.info(f"Signaling server initialized on {host}:{port}")
    
    def _setup_handlers(self):
        """Setup Socket.IO event handlers"""
        
        @self.sio.event
        async def connect(sid, environ):
            logger.info(f"Client connected: {sid}")
            await self.sio.emit('connected', {'socket_id': sid}, room=sid)
        
        @self.sio.event
        async def disconnect(sid):
            logger.info(f"Client disconnected: {sid}")
            await self._handle_disconnect(sid)
        
        @self.sio.event
        async def join_room(sid, data):
            await self._handle_join_room(sid, data)
        
        @self.sio.event
        async def leave_room(sid, data):
            await self._handle_leave_room(sid, data)
        
        @self.sio.event
        async def offer(sid, data):
            await self._handle_offer(sid, data)
        
        @self.sio.event
        async def answer(sid, data):
            await self._handle_answer(sid, data)
        
        @self.sio.event
        async def ice_candidate(sid, data):
            await self._handle_ice_candidate(sid, data)
        
        @self.sio.event
        async def get_room_info(sid, data):
            await self._handle_get_room_info(sid, data)
        
        @self.sio.event
        async def update_media_state(sid, data):
            await self._handle_media_state_update(sid, data)
    
    async def _handle_join_room(self, sid: str, data: Dict):
        """Handle user joining a room"""
        try:
            room_id = data.get('room_id')
            user_id = data.get('user_id')
            username = data.get('username', f"User_{user_id[:8]}")
            
            if not room_id or not user_id:
                await self._send_error(sid, "Missing room_id or user_id")
                return
            
            # Rate limit check
            if not self.rate_limiter.is_allowed(user_id):
                await self._send_error(sid, "Rate limit exceeded")
                return
            
            # Get or create room
            room = await self.redis_manager.get_room(room_id)
            if not room:
                room = Room(
                    room_id=room_id,
                    name=data.get('room_name', f"Room {room_id[:8]}"),
                    max_users=data.get('max_users', 50)
                )
                await self.redis_manager.create_room(room)
                logger.info(f"Created room: {room_id}")
            
            # Check room constraints
            if room.get_user_count() >= room.max_users:
                await self.sio.emit('room_full', {
                    'room_id': room_id,
                    'max_users': room.max_users
                }, room=sid)
                return
            
            if room.is_locked:
                await self._send_error(sid, "Room is locked")
                return
            
            # Create user
            user = User(
                user_id=user_id,
                username=username,
                socket_id=sid,
                room_id=room_id,
                is_audio_enabled=data.get('audio_enabled', True),
                is_video_enabled=data.get('video_enabled', True)
            )
            
            # Add user to room
            room.add_user(user)
            
            # Check if we need to switch to SFU mode
            if room.should_use_sfu():
                room.use_sfu = True
                
                if self.load_balancer:
                    # Select SFU instance via load balancer
                    instance = await self.load_balancer.select_instance(room_id)
                    room.sfu_instance = instance.instance_id if instance else None
            
            await self.redis_manager.update_room(room)
            
            # Update local state
            self.socket_to_user[sid] = user_id
            self.user_to_socket[user_id] = sid
            self.connection_manager.add_connection(sid, user_id, room_id)
            
            # Set presence
            await self.redis_manager.set_user_presence(user_id, sid, room_id)
            
            # Join Socket.IO room
            await self.sio.enter_room(sid, room_id)
            
            # Notify user
            await self.sio.emit('joined_room', {
                'room': room.to_dict(),
                'user': user.to_dict()
            }, room=sid)
            
            # Notify others
            await self.sio.emit('user_joined', {
                'user': user.to_dict()
            }, room=room_id, skip_sid=sid)
            
            logger.info(f"User {user_id} joined room {room_id} (SFU: {room.use_sfu})")
            
        except Exception as e:
            logger.error(f"Error in join_room: {e}")
            await self._send_error(sid, str(e))
    
    async def _handle_leave_room(self, sid: str, data: Dict):
        """Handle user leaving a room"""
        try:
            user_id = self.socket_to_user.get(sid)
            if not user_id:
                return
            
            presence = await self.redis_manager.get_user_presence(user_id)
            if not presence:
                return
            
            room_id = presence['room_id']
            room = await self.redis_manager.get_room(room_id)
            
            if room:
                user = room.remove_user(user_id)
                await self.redis_manager.update_room(room)
                
                await self.sio.emit('user_left', {
                    'user_id': user_id,
                    'username': user.username if user else 'Unknown'
                }, room=room_id)
                
                await self.sio.leave_room(sid, room_id)
                
                if room.get_user_count() == 0:
                    await self.redis_manager.delete_room(room_id)
                    logger.info(f"Deleted empty room: {room_id}")
            
            await self.redis_manager.remove_user_presence(user_id)
            self.socket_to_user.pop(sid, None)
            self.user_to_socket.pop(user_id, None)
            self.connection_manager.remove_connection(sid)
            
            if room and room.use_sfu:
                await self.sfu_manager.remove_peer(room_id, user_id)
            
            logger.info(f"User {user_id} left room {room_id}")
            
        except Exception as e:
            logger.error(f"Error in leave_room: {e}")
    
    async def _handle_disconnect(self, sid: str):
        """Handle client disconnect"""
        await self._handle_leave_room(sid, {})
    
    async def _handle_offer(self, sid: str, data: Dict):
        """Handle WebRTC offer"""
        try:
            target_user_id = data.get('target_user_id')
            offer = data.get('offer')
            
            if not target_user_id or not offer:
                await self._send_error(sid, "Missing target_user_id or offer")
                return
            
            # Validate SDP
            is_valid, error = SDPValidator.validate_offer(offer.get('sdp', ''))
            if not is_valid:
                await self._send_error(sid, f"Invalid SDP: {error}")
                return
            
            sender_user_id = self.socket_to_user.get(sid)
            target_sid = self.user_to_socket.get(target_user_id)
            
            if not target_sid:
                await self._send_error(sid, "Target user not found")
                return
            
            await self.sio.emit('offer', {
                'from_user_id': sender_user_id,
                'offer': offer
            }, room=target_sid)
            
            logger.debug(f"Forwarded offer from {sender_user_id} to {target_user_id}")
            
        except Exception as e:
            logger.error(f"Error handling offer: {e}")
            await self._send_error(sid, str(e))
    
    async def _handle_answer(self, sid: str, data: Dict):
        """Handle WebRTC answer"""
        try:
            target_user_id = data.get('target_user_id')
            answer = data.get('answer')
            
            if not target_user_id or not answer:
                await self._send_error(sid, "Missing target_user_id or answer")
                return
            
            # Validate SDP
            is_valid, error = SDPValidator.validate_answer(answer.get('sdp', ''))
            if not is_valid:
                await self._send_error(sid, f"Invalid SDP: {error}")
                return
            
            sender_user_id = self.socket_to_user.get(sid)
            target_sid = self.user_to_socket.get(target_user_id)
            
            if not target_sid:
                await self._send_error(sid, "Target user not found")
                return
            
            await self.sio.emit('answer', {
                'from_user_id': sender_user_id,
                'answer': answer
            }, room=target_sid)
            
            logger.debug(f"Forwarded answer from {sender_user_id} to {target_user_id}")
            
        except Exception as e:
            logger.error(f"Error handling answer: {e}")
            await self._send_error(sid, str(e))
    
    async def _handle_ice_candidate(self, sid: str, data: Dict):
        """Handle ICE candidate"""
        try:
            target_user_id = data.get('target_user_id')
            candidate = data.get('candidate')
            
            if not target_user_id or not candidate:
                return
            
            # Validate ICE candidate
            is_valid, error = SDPValidator.validate_ice_candidate(candidate.get('candidate', ''))
            if not is_valid:
                logger.warning(f"Invalid ICE candidate: {error}")
                return
            
            sender_user_id = self.socket_to_user.get(sid)
            target_sid = self.user_to_socket.get(target_user_id)
            
            if not target_sid:
                return
            
            await self.sio.emit('ice_candidate', {
                'from_user_id': sender_user_id,
                'candidate': candidate
            }, room=target_sid)
            
        except Exception as e:
            logger.error(f"Error handling ICE candidate: {e}")
    
    async def _handle_get_room_info(self, sid: str, data: Dict):
        """Get room information"""
        try:
            room_id = data.get('room_id')
            room = await self.redis_manager.get_room(room_id)
            
            if room:
                await self.sio.emit('room_info', room.to_dict(), room=sid)
            else:
                await self._send_error(sid, "Room not found")
                
        except Exception as e:
            logger.error(f"Error getting room info: {e}")
            await self._send_error(sid, str(e))
    
    async def _handle_media_state_update(self, sid: str, data: Dict):
        """Handle audio/video toggle"""
        try:
            user_id = self.socket_to_user.get(sid)
            if not user_id:
                return
            
            presence = await self.redis_manager.get_user_presence(user_id)
            if not presence:
                return
            
            room_id = presence['room_id']
            room = await self.redis_manager.get_room(room_id)
            
            if room and user_id in room.users:
                user = room.users[user_id]
                
                if 'audio_enabled' in data:
                    user.is_audio_enabled = data['audio_enabled']
                if 'video_enabled' in data:
                    user.is_video_enabled = data['video_enabled']
                
                await self.redis_manager.update_room(room)
                
                await self.sio.emit('media_state_changed', {
                    'user_id': user_id,
                    'audio_enabled': user.is_audio_enabled,
                    'video_enabled': user.is_video_enabled
                }, room=room_id)
                
        except Exception as e:
            logger.error(f"Error updating media state: {e}")
    
    async def _send_error(self, sid: str, message: str):
        """Send error message to client"""
        await self.sio.emit('error', {'message': message}, room=sid)
    
    async def start(self):
        """Start the signaling server"""
        await self.redis_manager.connect()
        await self.sfu_manager.start()
        
        async def health_check(request):
            return web.Response(text="OK")
        
        self.app.router.add_get('/health', health_check)
        
        runner = web.AppRunner(self.app)
        await runner.setup()
        site = web.TCPSite(runner, self.host, self.port)
        await site.start()
        
        logger.info(f"✓ Signaling Server started on {self.host}:{self.port}")
    
    async def stop(self):
        """Stop the signaling server"""
        await self.sfu_manager.stop()
        await self.redis_manager.disconnect()
        logger.info("Signaling server stopped")
