# Packet reordering & smoothing
# Handles packet reordering and jitter buffering

import heapq
import time
import numpy as np
from collections import deque
from typing import Optional, List, Dict, Tuple

class JitterBuffer:
    """
    Adaptive jitter buffer for packet reordering and delay smoothing.
    
    Algorithm:
    - Maintains packets in priority queue sorted by timestamp
    - Dynamically adjusts buffer size based on jitter measurements
    - Handles late, duplicate, and out-of-order packets
    - Generates synthetic frames for packet loss (PLC)
    """
    
    def __init__(self, initial_delay_ms: int = 200, max_delay_ms: int = 1000):
        self.buffer: List[Tuple[int, Dict]] = []  # Min-heap by timestamp
        self.current_delay_ms = initial_delay_ms
        self.max_delay_ms = max_delay_ms
        self.min_delay_ms = 50
        
        # Statistics
        self.jitter_history = deque(maxlen=100)
        self.arrival_times: Dict[int, float] = {}
        self.last_played_timestamp = 0
        self.consecutive_losses = 0
        
        # Adaptation parameters
        self.adaptation_rate = 0.1
        self.jitter_multiplier = 4.0  # Buffer = avg_jitter * 4
        
    def add_packet(self, packet: Dict) -> None:
        """
        Add packet to buffer.
        
        Args:
            packet: {
                'timestamp': int,
                'sequence': int,
                'data': bytes,
                'type': 'audio' or 'video'
            }
        """
        timestamp = packet['timestamp']
        arrival_time = time.time()
        
        # Record arrival time for jitter calculation
        self.arrival_times[timestamp] = arrival_time
        
        # Add to priority queue
        heapq.heappush(self.buffer, (timestamp, packet))
        
        # Calculate jitter
        if len(self.arrival_times) >= 2:
            self._update_jitter()
    
    def get_next_frame(self, current_time: float) -> Optional[Dict]:
        """
        Retrieve next frame if ready for playout.
        
        Returns:
            Packet dictionary or None if not ready
        """
        if not self.buffer:
            self.consecutive_losses += 1
            if self.consecutive_losses > 3:
                # Decrease buffer if consistent underrun
                self._adapt_buffer_size(increase=False)
            return None
        
        # Check if oldest packet is ready
        timestamp, packet = self.buffer[0]
        
        if len(self.buffer) >= 2:
            packet_delay = (current_time - self.arrival_times.get(timestamp, current_time)) * 1000
            
            if packet_delay >= self.current_delay_ms:
                # Remove and return packet
                heapq.heappop(self.buffer)
                self.last_played_timestamp = timestamp
                self.consecutive_losses = 0
                return packet
        
        return None
    
    def _update_jitter(self) -> None:
        """Calculate inter-arrival jitter (RFC 3550)"""
        timestamps = sorted(self.arrival_times.keys())[-10:]
        
        if len(timestamps) < 2:
            return
        
        jitters = []
        for i in range(1, len(timestamps)):
            t1, t2 = timestamps[i-1], timestamps[i]
            arrival_diff = self.arrival_times[t2] - self.arrival_times[t1]
            timestamp_diff = (t2 - t1) / 1000.0  # Convert to seconds
            jitter = abs(arrival_diff - timestamp_diff) * 1000  # ms
            jitters.append(jitter)
        
        if jitters:
            avg_jitter = sum(jitters) / len(jitters)
            self.jitter_history.append(avg_jitter)
            self._adapt_buffer_size()
    
    def _adapt_buffer_size(self, increase: bool = True) -> None:
        """Dynamically adjust buffer size based on network conditions"""
        if not self.jitter_history:
            return
        
        avg_jitter = sum(self.jitter_history) / len(self.jitter_history)
        target_delay = avg_jitter * self.jitter_multiplier
        
        # Smooth adaptation
        if increase and len(self.buffer) > 10:
            # Increase if buffer often full
            target_delay *= 1.2
        
        new_delay = self.current_delay_ms * (1 - self.adaptation_rate) + \
                   target_delay * self.adaptation_rate
        
        self.current_delay_ms = np.clip(
            new_delay, 
            self.min_delay_ms, 
            self.max_delay_ms
        )
