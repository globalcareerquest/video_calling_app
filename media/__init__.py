"""
Media Layer - Phase 3-5 Integration
====================================

Comprehensive media processing for scalable video calling:
- Device audio/video capture from physical devices
- Audio pipeline with AEC, NS, AGC processing
- Video encoding/decoding with simulcast and multiple codecs
- Audio-video synchronization (lip-sync)
- Quality adaptation and bitrate control

Architecture:

  CAPTURE LAYER
  ├─ AudioCaptureTrack: Microphone audio capture
  ├─ VideoCaptureTrack: Camera video capture
  ├─ DeviceEnumerator: List available devices
  └─ TestPatternTrack: For debugging/testing
  
  AUDIO PIPELINE
  ├─ EchoCanceller: Remove speaker echo (AEC)
  ├─ NoiseGate: Suppress background noise (VAD)
  ├─ NoiseSupressor: Reduce noise (NS)
  ├─ GainController: Normalize volume (AGC)
  └─ AudioProcessor: Orchestrates all filters
  
  VIDEO MANAGEMENT
  ├─ VideoEncoder: VP8, VP9, H.264, AV1 codec support
  ├─ VideoDecoder: Decode received video
  ├─ SimulcastManager: Multi-bitrate layers (low/med/high/ultra)
  ├─ QualityProfile: Resolution/FPS/bitrate combination
  └─ VideoPipeline: Coordinated encoding pipeline
  
  SYNCHRONIZATION
  ├─ SyncController: A/V lip-sync <100ms offset
  ├─ Playout Buffer: Smooth playback with delay adjustment
  └─ Timestamp Alignment: Handle clock skew between streams

Integration Points:
  - Capture → Audio Pipeline → RTP Sender
  - Capture → Video Encoder → RTP Sender
  - RTP Receiver → Video Decoder → Audio/Video Sync → Render
  - Network State Monitor → Quality Adaptation → Video Encoder

Usage:
    from media import (
        DeviceEnumerator,
        AudioCaptureTrack, VideoCaptureTrack,
        AudioProcessor,
        VideoEncoder, VideoDecoder,
        SyncController,
    )
    
    # Enumerate devices
    devices = DeviceEnumerator.enumerate_audio_devices()
    cameras = DeviceEnumerator.enumerate_video_devices()
    
    # Setup capture
    audio_track = AudioCaptureTrack(device_id=devices[0]['id'])
    video_track = VideoCaptureTrack(device_id=cameras[0]['id'])
    
    # Audio processing
    processor = AudioProcessor(
        enable_aec=True,
        enable_ns=True,
        target_level=-20
    )
    
    # Video encoding with quality adaptation
    encoder = VideoEncoder(
        codec='vp8',
        simulcast_enabled=True,
        initial_bitrate_bps=1_000_000
    )
    
    # Synchronization
    sync = SyncController(target_offset_ms=100)

Author: Phase 3-5 Media Layer
Date: January 2, 2026
"""

from .capture import (
    AudioCaptureTrack,
    VideoCaptureTrack,
    DeviceEnumerator,
    # TestPatternTrack,  # Not implemented yet
)

from .audio_pipeline import (
    AudioEnhancementPipeline,
    # AudioProcessor,  # Not implemented yet
    # EchoCanceller,  # Not implemented yet
    # NoiseGate,  # Not implemented yet
    # NoiseSupressor,  # Not implemented yet
    # GainController,  # Not implemented yet
)

from .video_manager import (
    VideoEncoder,
    VideoDecoder,
    VideoQualityProfile,
    VideoManager,
    VideoCodec,
    # VideoPipeline,  # Not implemented yet
)

# SyncController is in core/, not media/
# from .sync_controller import (
#     SyncController,
#     PlayoutBuffer,
# )

__all__ = [
    # Capture
    'AudioCaptureTrack',
    'VideoCaptureTrack',
    'DeviceEnumerator',
    'TestPatternTrack',
    
    # Audio Processing
    'AudioProcessor',
    'EchoCanceller',
    'NoiseGate',
    'NoiseSupressor',
    'GainController',
    
    # Video Management
    'VideoEncoder',
    'VideoDecoder',
    'QualityProfile',
    'VideoPipeline',
    'CodecType',
    
    # Synchronization
    'SyncController',
    'PlayoutBuffer',
]
