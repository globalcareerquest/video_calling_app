# ==============================================================================
# AUDIO-VIDEO SYNCHRONIZATION - PRODUCTION IMPLEMENTATION
# Lip-sync correction and temporal synchronization
# ==============================================================================

"""
Audio-video synchronization module providing:
- Timestamp tracking for both audio and video
- Sync offset detection and correction
- Drift rate monitoring
- Playout delay calculation
- Lip-sync correction algorithms
"""

import logging
import time
from typing import Dict, Tuple, Optional
from dataclasses import dataclass, field
from collections import deque

logger = logging.getLogger(__name__)

# ==============================================================================
# DATA STRUCTURES
# ==============================================================================

@dataclass
class SyncMetrics:
    """Audio-video synchronization metrics"""
    current_offset_ms: float = 0.0  # Current A-V offset in ms
    average_offset_ms: float = 0.0  # Average offset over window
    drift_rate_ppm: float = 0.0  # Drift rate in parts per million
    audio_delay_ms: float = 0.0  # Audio playout delay
    video_delay_ms: float = 0.0  # Video playout delay
    sync_status: str = "synced"  # synced, drifting, out_of_sync
    
    def __str__(self) -> str:
        return (f"Offset: {self.current_offset_ms:.1f}ms, "
                f"Drift: {self.drift_rate_ppm:.1f}ppm, "
                f"Status: {self.sync_status}")

# ==============================================================================
# SYNC CONTROLLER
# ==============================================================================

class SyncController:
    """Audio-video synchronization manager"""
    
    def __init__(self, sync_tolerance_ms: float = 100.0):
        self.sync_tolerance_ms = sync_tolerance_ms
        
        # Timestamp tracking
        self.audio_ts: float = 0.0
        self.video_ts: float = 0.0
        self.audio_ts_start: float = time.time()
        self.video_ts_start: float = time.time()
        
        # Offset calculation
        self.last_offset_ms: float = 0.0
        self.offset_history: deque = deque(maxlen=100)  # 100-sample window
        
        # Drift tracking
        self.drift_history: deque = deque(maxlen=100)
        
        # Playout delays
        self.audio_playout_delay_ms: float = 0.0
        self.video_playout_delay_ms: float = 0.0
        
        # Update count
        self.update_count = 0
        
        logger.info(f"SyncController initialized with {sync_tolerance_ms}ms tolerance")
    
    def update_audio_timestamp(self, timestamp: float):
        """Update audio timestamp"""
        self.audio_ts = timestamp
        self._recalculate_offset()
    
    def update_video_timestamp(self, timestamp: float):
        """Update video timestamp"""
        self.video_ts = timestamp
        self._recalculate_offset()
    
    def _recalculate_offset(self):
        """Recalculate audio-video offset"""
        # Offset: positive means video is ahead, negative means audio is ahead
        offset_ms = (self.video_ts - self.audio_ts) * 1000.0
        
        self.last_offset_ms = offset_ms
        self.offset_history.append(offset_ms)
        self.update_count += 1
        
        # Detect drift
        if len(self.offset_history) > 1:
            self._detect_drift()
    
    def _detect_drift(self):
        """Detect and measure drift rate"""
        if len(self.offset_history) < 10:
            return
        
        # Calculate drift rate from linear regression over history
        history_list = list(self.offset_history)
        n = len(history_list)
        
        if n < 2:
            return
        
        # Simple drift: difference between oldest and newest divided by sample count
        drift_ms = history_list[-1] - history_list[0]
        drift_rate_ppm = (drift_ms / (n - 1)) * 1e6  # Convert to ppm
        
        self.drift_history.append(drift_rate_ppm)
    
    def get_sync_offset(self) -> float:
        """Get current sync offset in milliseconds"""
        return self.last_offset_ms
    
    def get_sync_metrics(self) -> SyncMetrics:
        """Get comprehensive sync metrics"""
        current_offset = self.last_offset_ms
        
        # Average offset
        avg_offset = 0.0
        if self.offset_history:
            avg_offset = sum(self.offset_history) / len(self.offset_history)
        
        # Drift rate
        drift_rate = 0.0
        if self.drift_history:
            drift_rate = sum(self.drift_history) / len(self.drift_history)
        
        # Sync status
        offset_abs = abs(current_offset)
        if offset_abs < 50:
            sync_status = "synced"
        elif offset_abs < self.sync_tolerance_ms:
            sync_status = "acceptable"
        else:
            sync_status = "out_of_sync"
        
        return SyncMetrics(
            current_offset_ms=current_offset,
            average_offset_ms=avg_offset,
            drift_rate_ppm=drift_rate,
            audio_delay_ms=self.audio_playout_delay_ms,
            video_delay_ms=self.video_playout_delay_ms,
            sync_status=sync_status
        )
    
    def calculate_playout_delay(self, underrun_rate: float = 0.0) -> Tuple[float, float]:
        """
        Calculate optimal playout delays for audio and video.
        
        Args:
            underrun_rate: Buffer underrun rate (0.0 to 1.0)
        
        Returns:
            Tuple of (audio_delay_ms, video_delay_ms)
        """
        # Base delay to compensate for sync offset
        base_delay = abs(self.last_offset_ms)
        
        # Additional delay for underrun protection
        underrun_delay = underrun_rate * 100  # Up to 100ms
        
        # Total delay
        total_delay = base_delay + underrun_delay
        
        # Distribute delays: audio gets more delay if video is ahead
        if self.last_offset_ms > 0:  # Video ahead
            self.audio_playout_delay_ms = total_delay
            self.video_playout_delay_ms = 0.0
        else:  # Audio ahead
            self.audio_playout_delay_ms = 0.0
            self.video_playout_delay_ms = total_delay
        
        return self.audio_playout_delay_ms, self.video_playout_delay_ms
    
    def correct_lip_sync(self, stream_type: str) -> float:
        """
        Calculate lip-sync correction for specified stream.
        
        Args:
            stream_type: 'audio' or 'video'
        
        Returns:
            Correction value in milliseconds
        """
        offset = self.last_offset_ms
        
        if stream_type == 'audio':
            # If video is ahead, slow down audio (add delay)
            return max(0, offset)
        elif stream_type == 'video':
            # If audio is ahead, slow down video (add delay)
            return max(0, -offset)
        
        return 0.0
    
    def is_in_sync(self, tolerance_ms: float = 100.0) -> bool:
        """Check if streams are in sync within tolerance"""
        return abs(self.last_offset_ms) <= tolerance_ms
    
    def is_drifting(self, threshold_ppm: float = 100.0) -> bool:
        """Check if drift rate exceeds threshold"""
        if not self.drift_history:
            return False
        
        avg_drift = sum(self.drift_history) / len(self.drift_history)
        return abs(avg_drift) > threshold_ppm
    
    def reset_sync(self):
        """Reset sync tracking"""
        self.audio_ts = 0.0
        self.video_ts = 0.0
        self.last_offset_ms = 0.0
        self.offset_history.clear()
        self.drift_history.clear()
        self.update_count = 0
        logger.info("Sync controller reset")
    
    def get_statistics(self) -> Dict:
        """Get sync statistics"""
        metrics = self.get_sync_metrics()
        return {
            'offset_ms': metrics.current_offset_ms,
            'average_offset_ms': metrics.average_offset_ms,
            'drift_rate_ppm': metrics.drift_rate_ppm,
            'audio_delay_ms': metrics.audio_delay_ms,
            'video_delay_ms': metrics.video_delay_ms,
            'sync_status': metrics.sync_status,
            'updates': self.update_count
        }
