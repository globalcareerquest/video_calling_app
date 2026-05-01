# Adaptive quality control
# Manages video and audio quality based on network conditions

import time
from collections import deque
from typing import Dict, Optional

class QualityAdaptationEngine:
    """
    Implements Additive Increase Multiplicative Decrease (AIMD) algorithm
    for smooth quality adaptation based on network conditions.
    
    Algorithm:
    - Slowly increase quality when network is stable (additive)
    - Quickly decrease quality when packet loss detected (multiplicative)
    - Hysteresis to prevent quality oscillation
    """
    
    def __init__(self, config):
        self.config = config
        self.current_quality = 'medium'
        self.quality_levels = ['low', 'medium', 'high', 'ultra']
        self.quality_index = 1
        
        # AIMD parameters
        self.increase_interval = 5.0  # seconds
        self.decrease_factor = 0.5
        self.last_increase_time = time.time()
        
        # Metrics tracking
        self.packet_loss_history = deque(maxlen=10)
        self.rtt_history = deque(maxlen=20)
        self.bandwidth_history = deque(maxlen=15)
        
        # Hysteresis thresholds
        self.upgrade_threshold = 0.02  # <2% packet loss
        self.downgrade_threshold = 0.05  # >5% packet loss
        self.stable_periods_needed = 3
        self.stable_count = 0
        
    def adapt(self, stats: Dict) -> Dict:
        """
        Adaptive quality decision based on network statistics.
        
        Args:
            stats: {
                'packet_loss': float,  # 0.0 to 1.0
                'rtt': float,          # milliseconds
                'bandwidth': int,      # bits per second
                'jitter': float        # milliseconds
            }
        
        Returns:
            Quality parameters for encoding
        """
        # Update history
        self.packet_loss_history.append(stats.get('packet_loss', 0))
        self.rtt_history.append(stats.get('rtt', 0))
        self.bandwidth_history.append(stats.get('bandwidth', 0))
        
        # Calculate moving averages
        avg_loss = sum(self.packet_loss_history) / len(self.packet_loss_history)
        avg_rtt = sum(self.rtt_history) / len(self.rtt_history)
        avg_bandwidth = sum(self.bandwidth_history) / len(self.bandwidth_history)
        
        # Decision logic
        current_bitrate = self.config.bitrates[self.current_quality]
        
        # MULTIPLICATIVE DECREASE - Fast reaction to problems
        if avg_loss > self.downgrade_threshold or avg_bandwidth < current_bitrate * 1.2:
            self._downgrade_quality()
            self.stable_count = 0
            
        # ADDITIVE INCREASE - Slow, careful improvement
        elif avg_loss < self.upgrade_threshold:
            current_time = time.time()
            if current_time - self.last_increase_time >= self.increase_interval:
                self.stable_count += 1
                if self.stable_count >= self.stable_periods_needed:
                    if avg_bandwidth > self._get_next_bitrate() * 1.5:
                        self._upgrade_quality()
                        self.stable_count = 0
                self.last_increase_time = current_time
        else:
            self.stable_count = 0
        
        return self._get_current_config()
    
    def _upgrade_quality(self):
        """Increase quality by one level"""
        if self.quality_index < len(self.quality_levels) - 1:
            self.quality_index += 1
            self.current_quality = self.quality_levels[self.quality_index]
    
    def _downgrade_quality(self):
        """Decrease quality by one or two levels depending on severity"""
        if self.quality_index > 0:
            # Aggressive downgrade if severe issues
            avg_loss = sum(self.packet_loss_history) / len(self.packet_loss_history)
            step = 2 if avg_loss > 0.15 else 1
            self.quality_index = max(0, self.quality_index - step)
            self.current_quality = self.quality_levels[self.quality_index]
    
    def _get_next_bitrate(self) -> int:
        """Get bitrate of next quality level"""
        if self.quality_index < len(self.quality_levels) - 1:
            next_quality = self.quality_levels[self.quality_index + 1]
            return self.config.bitrates[next_quality]
        return self.config.bitrates[self.current_quality] * 1.5
    
    def _get_current_config(self) -> Dict:
        """Return current quality configuration"""
        return {
            'quality': self.current_quality,
            'resolution': self.config.resolutions[self.current_quality],
            'framerate': self.config.framerates[self.current_quality],
            'bitrate': self.config.bitrates[self.current_quality]
        }
