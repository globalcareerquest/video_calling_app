# Configuration management
# Central configuration module for the video calling application

import os
from dataclasses import dataclass
from typing import Dict, List

@dataclass
class VideoConfig:
    """Video encoding configurations for different quality levels"""
    resolutions: Dict[str, tuple] = None
    framerates: Dict[str, int] = None
    bitrates: Dict[str, int] = None
    
    def __post_init__(self):
        self.resolutions = {
            'low': (320, 240),
            'medium': (640, 480),
            'high': (1280, 720),
            'ultra': (1920, 1080)
        }
        self.framerates = {
            'low': 15,
            'medium': 24,
            'high': 30,
            'ultra': 30
        }
        self.bitrates = {
            'low': 250_000,      # 250 Kbps
            'medium': 500_000,   # 500 Kbps
            'high': 1_500_000,   # 1.5 Mbps
            'ultra': 3_000_000   # 3 Mbps
        }

@dataclass
class AudioConfig:
    sample_rate: int = 48000
    channels: int = 1
    frame_duration_ms: int = 20
    bitrate: int = 32000  # 32 Kbps for Opus

@dataclass
class NetworkConfig:
    initial_buffer_ms: int = 200
    max_buffer_ms: int = 1000
    min_buffer_ms: int = 50
    fec_percentage: int = 20  # Forward Error Correction overhead
    
@dataclass
class ServerConfig:
    redis_url: str = os.getenv('REDIS_URL', 'redis://localhost:6379')
    max_users_per_room: int = 50
    max_rooms_per_server: int = 1000
    signaling_port: int = 8080
    metrics_port: int = 9090

CONFIG = {
    'video': VideoConfig(),
    'audio': AudioConfig(),
    'network': NetworkConfig(),
    'server': ServerConfig()
}
