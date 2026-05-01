# ==============================================================================
# SERVER UTILITIES & SECURITY
# Rate limiting, validation, authentication, and helper functions
# ==============================================================================

"""
Server Utilities Module:
- RateLimiter: Prevent signaling abuse
- SDPValidator: Validate WebRTC offers/answers
- AuthManager: Token generation & validation
- ConnectionManager: Lifecycle management
- Helper utilities for production operations

Architecture:
- Token-based authentication with JWT
- Per-user and per-socket rate limiting
- SDP format validation for WebRTC
- Connection tracking and cleanup
"""

import hmac
import hashlib
import json
import logging
import re
import time
from typing import Dict, Optional, Tuple
from dataclasses import dataclass
from collections import deque
from enum import Enum

logger = logging.getLogger(__name__)

# ==============================================================================
# RATE LIMITER
# ==============================================================================

class RateLimiter:
    """
    Token bucket rate limiter to prevent abuse.
    
    Features:
    - Per-user rate limiting
    - Per-socket rate limiting
    - Configurable limits
    - Sliding window tracking
    """
    
    def __init__(self, max_per_second: int = 100, window_seconds: int = 1):
        """
        Initialize rate limiter.
        
        Args:
            max_per_second: Max messages per second per user
            window_seconds: Time window in seconds
        """
        self.max_per_second = max_per_second
        self.window_seconds = window_seconds
        
        # Track message timestamps per user
        self.user_counters: Dict[str, deque] = {}  # user_id -> deque of timestamps
        
        logger.info(f"Rate limiter initialized: {max_per_second} msgs/sec")
    
    def is_allowed(self, user_id: str) -> bool:
        """
        Check if message is allowed for user.
        
        Uses sliding window algorithm:
        1. Remove old timestamps (> window_seconds ago)
        2. If count < max, allow and add timestamp
        3. Else, reject
        
        Args:
            user_id: User to check
        
        Returns:
            True if message allowed, False if rate limited
        """
        current_time = time.time()
        
        # Initialize if first message from user
        if user_id not in self.user_counters:
            self.user_counters[user_id] = deque()
        
        timestamps = self.user_counters[user_id]
        
        # Remove timestamps older than window
        window_start = current_time - self.window_seconds
        while timestamps and timestamps[0] < window_start:
            timestamps.popleft()
        
        # Check if within limit
        if len(timestamps) < self.max_per_second:
            timestamps.append(current_time)
            return True
        else:
            logger.warning(f"Rate limit exceeded for user {user_id}")
            return False
    
    def reset_user(self, user_id: str) -> None:
        """Reset rate limit for user (e.g., on disconnect)"""
        if user_id in self.user_counters:
            del self.user_counters[user_id]
    
    def get_stats(self) -> Dict:
        """Get rate limiter statistics"""
        return {
            'tracked_users': len(self.user_counters),
            'max_per_second': self.max_per_second,
            'window_seconds': self.window_seconds
        }

# ==============================================================================
# SDP VALIDATOR
# ==============================================================================

class SDPValidator:
    """
    Validates WebRTC offer/answer SDP format.
    
    Features:
    - Format validation
    - Codec detection
    - ICE candidate validation
    - Security checks
    """
    
    # SDP line patterns
    SDP_VERSION_PATTERN = re.compile(r'^v=\d+$')
    SDP_ORIGIN_PATTERN = re.compile(r'^o=.+$')
    SDP_SESSION_PATTERN = re.compile(r'^s=.+$')
    SDP_TIMING_PATTERN = re.compile(r'^t=\d+ \d+$')
    SDP_CONNECTION_PATTERN = re.compile(r'^c=IN\s+(IP4|IP6)\s+.+$')
    SDP_MEDIA_PATTERN = re.compile(r'^m=(audio|video)\s+\d+\s+.+$')
    
    ICE_CANDIDATE_PATTERN = re.compile(r'^candidate:.+$')
    
    @staticmethod
    def validate_offer(sdp: str) -> Tuple[bool, Optional[str]]:
        """
        Validate WebRTC offer SDP.
        
        Args:
            sdp: Offer SDP string
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not sdp or not isinstance(sdp, str):
            return False, "SDP is empty or not a string"
        
        if len(sdp) > 100000:
            return False, "SDP too large (>100KB)"
        
        lines = sdp.split('\n')
        
        if len(lines) < 5:
            return False, "SDP too short"
        
        # Check essential lines
        has_version = False
        has_origin = False
        has_session = False
        has_timing = False
        has_media = False
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if SDPValidator.SDP_VERSION_PATTERN.match(line):
                has_version = True
            elif SDPValidator.SDP_ORIGIN_PATTERN.match(line):
                has_origin = True
            elif SDPValidator.SDP_SESSION_PATTERN.match(line):
                has_session = True
            elif SDPValidator.SDP_TIMING_PATTERN.match(line):
                has_timing = True
            elif SDPValidator.SDP_MEDIA_PATTERN.match(line):
                has_media = True
        
        if not has_version:
            return False, "Missing v= line"
        if not has_origin:
            return False, "Missing o= line"
        if not has_session:
            return False, "Missing s= line"
        if not has_timing:
            return False, "Missing t= line"
        if not has_media:
            return False, "No media lines (m=)"
        
        return True, None
    
    @staticmethod
    def validate_answer(sdp: str) -> Tuple[bool, Optional[str]]:
        """Validate WebRTC answer SDP (same as offer)"""
        return SDPValidator.validate_offer(sdp)
    
    @staticmethod
    def validate_ice_candidate(candidate: str) -> Tuple[bool, Optional[str]]:
        """
        Validate ICE candidate.
        
        Args:
            candidate: ICE candidate string
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not candidate or not isinstance(candidate, str):
            return False, "Candidate is empty or not a string"
        
        if len(candidate) > 2000:
            return False, "Candidate too large"
        
        if not SDPValidator.ICE_CANDIDATE_PATTERN.match(candidate):
            return False, "Invalid candidate format"
        
        return True, None
    
    @staticmethod
    def extract_codecs(sdp: str) -> Dict[str, list]:
        """
        Extract audio and video codecs from SDP.
        
        Args:
            sdp: SDP string
        
        Returns:
            Dict with 'audio' and 'video' codec lists
        """
        codecs = {'audio': [], 'video': []}
        
        lines = sdp.split('\n')
        current_media = None
        
        for line in lines:
            line = line.strip()
            
            # Check for media lines
            if line.startswith('m=audio'):
                current_media = 'audio'
            elif line.startswith('m=video'):
                current_media = 'video'
            elif line.startswith('a=rtpmap:') and current_media:
                # Extract codec name
                parts = line.split(' ')
                if len(parts) >= 2:
                    codec = parts[1].split('/')[0]
                    if codec not in codecs[current_media]:
                        codecs[current_media].append(codec)
        
        return codecs

# ==============================================================================
# AUTHENTICATION MANAGER
# ==============================================================================

class AuthManager:
    """
    Manages authentication tokens for clients.
    
    Features:
    - JWT-like token generation
    - Token validation
    - Expiration checking
    - HMAC signing for integrity
    """
    
    def __init__(self, secret_key: str, token_lifetime: int = 86400):
        """
        Initialize auth manager.
        
        Args:
            secret_key: Secret key for signing tokens
            token_lifetime: Token lifetime in seconds (default: 24 hours)
        """
        self.secret_key = secret_key
        self.token_lifetime = token_lifetime
        
        logger.info(f"Auth manager initialized (token lifetime: {token_lifetime}s)")
    
    def generate_token(self, user_id: str, room_id: str = None) -> str:
        """
        Generate authentication token for user.
        
        Token format: base64(user_id | room_id | iat | exp | signature)
        
        Args:
            user_id: User ID
            room_id: Optional room ID
        
        Returns:
            Token string
        """
        import base64
        
        current_time = int(time.time())
        exp_time = current_time + self.token_lifetime
        
        # Create token payload
        payload = {
            'user_id': user_id,
            'room_id': room_id,
            'iat': current_time,
            'exp': exp_time
        }
        
        # Serialize payload
        payload_json = json.dumps(payload, sort_keys=True)
        
        # Sign with HMAC
        signature = hmac.new(
            self.secret_key.encode(),
            payload_json.encode(),
            hashlib.sha256
        ).digest()
        
        # Combine payload and signature
        token_bytes = payload_json.encode() + b'.' + signature
        
        # Encode as base64
        token = base64.b64encode(token_bytes).decode('utf-8')
        
        logger.debug(f"Generated token for user {user_id}")
        return token
    
    def validate_token(self, token: str) -> Tuple[bool, Optional[Dict]]:
        """
        Validate authentication token.
        
        Args:
            token: Token to validate
        
        Returns:
            Tuple of (is_valid, token_data)
        """
        import base64
        
        try:
            # Decode base64
            token_bytes = base64.b64decode(token)
            
            # Split payload and signature
            parts = token_bytes.rsplit(b'.', 1)
            if len(parts) != 2:
                return False, None
            
            payload_bytes, signature = parts
            
            # Verify signature
            expected_signature = hmac.new(
                self.secret_key.encode(),
                payload_bytes,
                hashlib.sha256
            ).digest()
            
            if not hmac.compare_digest(signature, expected_signature):
                logger.warning(f"Token signature mismatch")
                return False, None
            
            # Parse payload
            payload = json.loads(payload_bytes.decode('utf-8'))
            
            # Check expiration
            if payload['exp'] < time.time():
                logger.warning(f"Token expired for user {payload['user_id']}")
                return False, None
            
            return True, payload
            
        except Exception as e:
            logger.warning(f"Token validation error: {e}")
            return False, None
    
    def refresh_token(self, token: str) -> Optional[str]:
        """
        Refresh a valid token with new expiration.
        
        Args:
            token: Current token
        
        Returns:
            New token or None if invalid
        """
        is_valid, data = self.validate_token(token)
        if not is_valid:
            return None
        
        return self.generate_token(data['user_id'], data.get('room_id'))

# ==============================================================================
# CONNECTION MANAGER
# ==============================================================================

@dataclass
class Connection:
    """Represents an active connection"""
    socket_id: str
    user_id: str
    room_id: Optional[str]
    created_at: float
    last_activity: float
    
    @property
    def lifetime(self) -> float:
        """Connection lifetime in seconds"""
        return time.time() - self.created_at
    
    @property
    def idle_time(self) -> float:
        """Time since last activity in seconds"""
        return time.time() - self.last_activity

class ConnectionManager:
    """
    Manages active connections and cleanup.
    
    Features:
    - Track active connections
    - Detect stale connections
    - Cleanup on timeout
    - Activity tracking
    """
    
    def __init__(self, timeout_seconds: int = 300):
        """
        Initialize connection manager.
        
        Args:
            timeout_seconds: Timeout for stale connections
        """
        self.timeout_seconds = timeout_seconds
        self.connections: Dict[str, Connection] = {}
        
        logger.info(f"Connection manager initialized (timeout: {timeout_seconds}s)")
    
    def add_connection(self, socket_id: str, user_id: str, room_id: str = None) -> Connection:
        """Add new connection"""
        current_time = time.time()
        conn = Connection(
            socket_id=socket_id,
            user_id=user_id,
            room_id=room_id,
            created_at=current_time,
            last_activity=current_time
        )
        self.connections[socket_id] = conn
        logger.debug(f"Connection added: {socket_id} (user: {user_id})")
        return conn
    
    def update_activity(self, socket_id: str) -> None:
        """Update last activity time"""
        if socket_id in self.connections:
            self.connections[socket_id].last_activity = time.time()
    
    def remove_connection(self, socket_id: str) -> Optional[Connection]:
        """Remove connection"""
        conn = self.connections.pop(socket_id, None)
        if conn:
            logger.debug(f"Connection removed: {socket_id}")
        return conn
    
    async def cleanup_stale(self) -> int:
        """
        Remove stale connections (idle > timeout).
        
        Returns:
            Number of connections cleaned up
        """
        current_time = time.time()
        stale_sockets = [
            sid for sid, conn in self.connections.items()
            if current_time - conn.last_activity > self.timeout_seconds
        ]
        
        for socket_id in stale_sockets:
            self.remove_connection(socket_id)
            logger.info(f"Cleaned up stale connection: {socket_id}")
        
        return len(stale_sockets)
    
    def get_stats(self) -> Dict:
        """Get connection statistics"""
        return {
            'active_connections': len(self.connections),
            'timeout_seconds': self.timeout_seconds,
            'connections_by_room': self._count_by_room()
        }
    
    def _count_by_room(self) -> Dict[str, int]:
        """Count connections by room"""
        counts = {}
        for conn in self.connections.values():
            if conn.room_id:
                counts[conn.room_id] = counts.get(conn.room_id, 0) + 1
        return counts

# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================

def generate_room_id() -> str:
    """Generate random room ID"""
    import uuid
    return str(uuid.uuid4())[:12]

def generate_user_id() -> str:
    """Generate random user ID"""
    import uuid
    return str(uuid.uuid4())[:12]

def is_valid_hostname(hostname: str) -> bool:
    """Check if valid hostname/IP"""
    # Simple validation - allow alphanumeric, dots, hyphens
    return bool(re.match(r'^[a-zA-Z0-9.-]+$', hostname))

def is_valid_port(port: int) -> bool:
    """Check if valid port number"""
    return 1 <= port <= 65535

# ==============================================================================
# EXPORTS
# ==============================================================================

__all__ = [
    'RateLimiter',
    'SDPValidator',
    'AuthManager',
    'Connection',
    'ConnectionManager',
    'generate_room_id',
    'generate_user_id',
    'is_valid_hostname',
    'is_valid_port'
]
