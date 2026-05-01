"""
Phase 5: Network Bandwidth Estimator
====================================

Implements Google Congestion Control (GCC) algorithm for real-time bandwidth estimation.
Monitors network conditions and provides REMB (Receiver Estimated Maximum Bitrate) feedback
to adapt video quality in real-time.

Key Features:
- GCC-based bandwidth estimation (IETF draft)
- REMB feedback for bitrate adaptation
- Probing detection (increase bandwidth estimates during probes)
- Delay-based congestion detection (TRENDLINE model)
- Loss-based congestion detection
- RTT and jitter calculation
- Network state estimation (uplink/downlink quality)

Integration:
- Input: RTP packets with timestamps, feedback reports
- Output: Bitrate recommendations to quality_engine.py
- Updates: Real-time network state (RTT, jitter, loss, bandwidth)

Author: Phase 5 Network Management Layer
Date: January 2, 2026
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from collections import deque
from enum import Enum
import time
import logging
from datetime import datetime


logger = logging.getLogger(__name__)


class CongestionState(Enum):
    """Network congestion states based on GCC algorithm."""
    NORMAL = "normal"           # No congestion detected
    PROBING = "probing"         # Actively probing for more bandwidth
    CONGESTION = "congestion"   # Congestion detected, reduce bitrate
    RECOVERY = "recovery"       # Recovering from congestion


@dataclass
class NetworkMetrics:
    """Real-time network performance metrics."""
    timestamp: float = field(default_factory=time.time)
    rtt_ms: float = 0.0                  # Round-trip time in milliseconds
    jitter_ms: float = 0.0               # Jitter in milliseconds
    packet_loss_rate: float = 0.0        # Loss rate 0.0-1.0
    available_bandwidth_bps: int = 0     # Estimated available bandwidth
    estimated_bitrate_bps: int = 0       # REMB recommended bitrate
    congestion_state: CongestionState = CongestionState.NORMAL
    packets_received: int = 0
    packets_lost: int = 0
    bytes_received: int = 0


@dataclass
class RTPPacketInfo:
    """Parsed RTP packet information."""
    timestamp: int              # RTP timestamp
    receive_time: float         # Reception time (seconds)
    payload_size: int           # Payload bytes (not including RTP header)
    sequence_number: int        # RTP sequence number
    ssrc: int                   # Synchronization source
    send_time: Optional[float] = None  # Inferred send time if available


@dataclass
class REMBFeedback:
    """REMB (Receiver Estimated Maximum Bitrate) feedback report."""
    timestamp: float = field(default_factory=time.time)
    estimated_bitrate_bps: int = 0      # REMB bitrate in bps
    fraction_loss: int = 0               # Fraction of packets lost (0-256)
    round_trip_time: int = 0             # Round trip time in milliseconds
    ssrc_list: List[int] = field(default_factory=list)  # SSRCs in feedback


class DelayBasedBwe:
    """
    Delay-Based Bandwidth Estimation (TRENDLINE model)
    
    Uses inter-arrival time variation to detect congestion without explicit loss.
    Part of Google Congestion Control (GCC) algorithm.
    """
    
    def __init__(self, window_size: int = 20):
        """
        Initialize delay-based estimator.
        
        Args:
            window_size: Number of packets to analyze for delay trends
        """
        self.window_size = window_size
        self.delay_samples: deque = deque(maxlen=window_size)
        self.arrival_times: deque = deque(maxlen=window_size)
        self.threshold_gain = 4.0
        self.max_bandwidth_bps = 10_000_000  # 10 Mbps max
        self.last_update = time.time()
    
    def add_sample(self, receive_time: float, send_time: Optional[float] = None) -> Tuple[float, CongestionState]:
        """
        Add a packet arrival sample to estimate delay trend.
        
        Args:
            receive_time: Reception time (seconds)
            send_time: Transmission time (seconds), if available
            
        Returns:
            (estimated_bandwidth_bps, congestion_state)
        """
        self.arrival_times.append(receive_time)
        
        # Calculate inter-arrival time delay
        if len(self.arrival_times) >= 2:
            inter_arrival_delay = self.arrival_times[-1] - self.arrival_times[-2]
            self.delay_samples.append(inter_arrival_delay)
        
        # Need enough samples for trend analysis
        if len(self.delay_samples) < self.window_size:
            return self.max_bandwidth_bps, CongestionState.NORMAL
        
        # Linear regression to detect increasing delays (congestion)
        trend = self._calculate_trend()
        
        # Estimate available bandwidth
        if trend > self.threshold_gain:
            # Increasing delays = congestion
            state = CongestionState.CONGESTION
            # Estimate bandwidth based on delay accumulation
            estimated_bw = int(self.max_bandwidth_bps * (1.0 - min(trend / 10.0, 0.5)))
        elif trend < -self.threshold_gain:
            # Decreasing delays = probing working
            state = CongestionState.PROBING
            estimated_bw = int(self.max_bandwidth_bps * 0.95)
        else:
            # Stable delays
            state = CongestionState.NORMAL
            estimated_bw = int(self.max_bandwidth_bps * 0.85)
        
        return estimated_bw, state
    
    def _calculate_trend(self) -> float:
        """
        Calculate linear trend of delay samples.
        Positive trend = increasing delays (congestion).
        Negative trend = decreasing delays (no congestion).
        """
        if len(self.delay_samples) < 2:
            return 0.0
        
        samples = list(self.delay_samples)
        n = len(samples)
        x = list(range(n))
        
        # Simple linear regression
        x_mean = sum(x) / n
        y_mean = sum(samples) / n
        
        numerator = sum((x[i] - x_mean) * (samples[i] - y_mean) for i in range(n))
        denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            return 0.0
        
        slope = numerator / denominator
        return slope * 1000  # Scale to milliseconds


class LossBasedBwe:
    """
    Loss-Based Bandwidth Estimation
    
    Reduces bandwidth estimate based on packet loss rate.
    When loss is detected, bitrate is reduced proportionally.
    """
    
    def __init__(self):
        self.loss_window: deque = deque(maxlen=100)  # Last 100 packets
        self.loss_threshold = 0.02  # 2% loss triggers reduction
        self.backoff_factor = 0.9   # Reduce by 10%
        self.recovery_factor = 1.02 # Increase by 2% when loss clears
    
    def add_loss_sample(self, packets_lost: int, packets_total: int) -> Tuple[float, CongestionState]:
        """
        Update loss rate and estimate bandwidth impact.
        
        Args:
            packets_lost: Number of lost packets
            packets_total: Total packets in sample window
            
        Returns:
            (loss_multiplier, congestion_state)
        """
        loss_rate = packets_lost / packets_total if packets_total > 0 else 0.0
        self.loss_window.append(loss_rate)
        
        avg_loss = sum(self.loss_window) / len(self.loss_window) if self.loss_window else 0.0
        
        if avg_loss > self.loss_threshold:
            # High loss - reduce bitrate
            multiplier = self.backoff_factor
            state = CongestionState.CONGESTION
        elif avg_loss < self.loss_threshold * 0.5:
            # Low loss - can probe for more bandwidth
            multiplier = self.recovery_factor
            state = CongestionState.RECOVERY
        else:
            # Moderate loss - maintain current bitrate
            multiplier = 1.0
            state = CongestionState.NORMAL
        
        return multiplier, state


class ProbeManager:
    """
    Manages bandwidth probing - controlled bitrate increases to find bandwidth ceiling.
    
    Probes are done periodically when network is stable to test for more capacity.
    """
    
    def __init__(self, probe_interval: float = 5.0, max_bitrate_bps: int = 10_000_000):
        """
        Initialize probe manager.
        
        Args:
            probe_interval: Seconds between probes (when stable)
            max_bitrate_bps: Maximum bitrate to probe up to
        """
        self.probe_interval = probe_interval
        self.max_bitrate_bps = max_bitrate_bps
        self.last_probe_time = time.time()
        self.probe_active = False
        self.probe_bitrate = 0
        self.probe_history: deque = deque(maxlen=10)
    
    def should_probe(self, current_congestion_state: CongestionState, 
                     current_bitrate_bps: int) -> bool:
        """
        Determine if now is a good time to probe for more bandwidth.
        
        Args:
            current_congestion_state: Current network state
            current_bitrate_bps: Current sending bitrate
            
        Returns:
            True if probe should be attempted
        """
        now = time.time()
        
        # Only probe when stable and not currently probing
        if self.probe_active or current_congestion_state != CongestionState.NORMAL:
            return False
        
        # Probe periodically (every N seconds)
        if (now - self.last_probe_time) < self.probe_interval:
            return False
        
        # Don't probe if already near max
        if current_bitrate_bps > self.max_bitrate_bps * 0.95:
            return False
        
        return True
    
    def start_probe(self, current_bitrate_bps: int) -> int:
        """
        Start a probe by requesting 10% bitrate increase.
        
        Args:
            current_bitrate_bps: Current sending bitrate
            
        Returns:
            Probe bitrate to attempt
        """
        self.probe_active = True
        self.last_probe_time = time.time()
        self.probe_bitrate = min(int(current_bitrate_bps * 1.1), self.max_bitrate_bps)
        return self.probe_bitrate
    
    def end_probe(self, success: bool) -> None:
        """
        End current probe and record result.
        
        Args:
            success: Whether probe was successful (no congestion resulted)
        """
        self.probe_active = False
        self.probe_history.append({
            'timestamp': time.time(),
            'bitrate': self.probe_bitrate,
            'success': success
        })


class BandwidthEstimator:
    """
    Main bandwidth estimator combining multiple algorithms.
    
    Implements Google Congestion Control (GCC) for REMB-based bitrate adaptation.
    Monitors RTT, jitter, packet loss, and delays to estimate available bandwidth
    and send REMB feedback to senders.
    """
    
    def __init__(self, min_bitrate_bps: int = 250_000, 
                 start_bitrate_bps: int = 1_000_000,
                 max_bitrate_bps: int = 10_000_000):
        """
        Initialize bandwidth estimator.
        
        Args:
            min_bitrate_bps: Minimum recommended bitrate (250 kbps)
            start_bitrate_bps: Initial bitrate (1 Mbps)
            max_bitrate_bps: Maximum recommended bitrate (10 Mbps)
        """
        # Configuration
        self.min_bitrate_bps = min_bitrate_bps
        self.start_bitrate_bps = start_bitrate_bps
        self.max_bitrate_bps = max_bitrate_bps
        
        # Current state
        self.current_bitrate_bps = start_bitrate_bps
        self.congestion_state = CongestionState.NORMAL
        
        # Component estimators
        self.delay_bwe = DelayBasedBwe()
        self.loss_bwe = LossBasedBwe()
        self.probe_manager = ProbeManager(max_bitrate_bps=max_bitrate_bps)
        
        # Network metrics tracking
        self.metrics = NetworkMetrics()
        self.rtt_samples: deque = deque(maxlen=100)
        self.jitter_samples: deque = deque(maxlen=100)
        self.packets_received = 0
        self.packets_lost = 0
        
        # REMB feedback
        self.last_remb_time = time.time()
        self.remb_interval = 0.5  # Send REMB every 500ms
        
        logger.info(f"BandwidthEstimator initialized: {start_bitrate_bps} bps")
    
    def on_packet_received(self, packet: RTPPacketInfo) -> Optional[REMBFeedback]:
        """
        Process received RTP packet and update metrics.
        
        Args:
            packet: RTP packet information
            
        Returns:
            REMB feedback if interval elapsed, else None
        """
        self.packets_received += 1
        self.metrics.packets_received += 1
        
        # Update delay-based estimation
        estimated_bw, delay_state = self.delay_bwe.add_sample(
            packet.receive_time,
            packet.send_time
        )
        
        # Check if should send REMB feedback
        now = time.time()
        if (now - self.last_remb_time) >= self.remb_interval:
            remb = self._create_remb_feedback()
            self.last_remb_time = now
            return remb
        
        return None
    
    def on_rtcp_feedback(self, feedback: REMBFeedback) -> None:
        """
        Process RTCP feedback (REMB or loss reports).
        
        Args:
            feedback: REMB feedback report
        """
        # Update RTT if available
        if feedback.round_trip_time > 0:
            self.rtt_samples.append(feedback.round_trip_time)
            self.metrics.rtt_ms = sum(self.rtt_samples) / len(self.rtt_samples)
        
        # Update loss if available
        if feedback.fraction_loss > 0:
            loss_rate = feedback.fraction_loss / 256.0
            self.packets_lost = int(self.packets_received * loss_rate)
            self.metrics.packet_loss_rate = loss_rate
            
            # Update loss-based estimation
            multiplier, loss_state = self.loss_bwe.add_loss_sample(
                self.packets_lost,
                self.packets_received
            )
            
            # Apply multiplier to bitrate
            self._update_bitrate(multiplier, loss_state)
    
    def get_metrics(self) -> NetworkMetrics:
        """
        Get current network metrics.
        
        Returns:
            Current NetworkMetrics snapshot
        """
        self.metrics.timestamp = time.time()
        self.metrics.estimated_bitrate_bps = self.current_bitrate_bps
        self.metrics.available_bandwidth_bps = int(self.current_bitrate_bps * 1.2)
        self.metrics.congestion_state = self.congestion_state
        
        # Calculate jitter
        if len(self.rtt_samples) >= 2:
            rtt_mean = sum(self.rtt_samples) / len(self.rtt_samples)
            rtt_variance = sum((x - rtt_mean) ** 2 for x in self.rtt_samples) / len(self.rtt_samples)
            self.metrics.jitter_ms = rtt_variance ** 0.5
        
        return self.metrics
    
    def _create_remb_feedback(self) -> REMBFeedback:
        """
        Create REMB feedback report based on current estimates.
        
        Returns:
            REMBFeedback report to send to sender
        """
        # Calculate fraction loss (0-256 scale)
        loss_rate = self.metrics.packet_loss_rate
        fraction_loss = int(loss_rate * 256)
        
        feedback = REMBFeedback(
            timestamp=time.time(),
            estimated_bitrate_bps=self.current_bitrate_bps,
            fraction_loss=fraction_loss,
            round_trip_time=int(self.metrics.rtt_ms),
            ssrc_list=[]
        )
        
        logger.debug(f"REMB: {self.current_bitrate_bps} bps, loss={loss_rate:.1%}, rtt={self.metrics.rtt_ms:.1f}ms")
        return feedback
    
    def _update_bitrate(self, multiplier: float, new_state: CongestionState) -> None:
        """
        Update bitrate estimate based on congestion state and multiplier.
        
        Args:
            multiplier: Factor to apply (0.9 for backoff, 1.02 for recovery)
            new_state: New congestion state
        """
        old_bitrate = self.current_bitrate_bps
        
        # Apply multiplier
        self.current_bitrate_bps = int(self.current_bitrate_bps * multiplier)
        
        # Clamp to min/max
        self.current_bitrate_bps = max(self.min_bitrate_bps, 
                                       min(self.current_bitrate_bps, self.max_bitrate_bps))
        
        # Update state
        self.congestion_state = new_state
        
        if self.current_bitrate_bps != old_bitrate:
            logger.info(f"Bitrate update: {old_bitrate} -> {self.current_bitrate_bps} bps ({new_state.value})")
    
    def estimate_bandwidth(self) -> int:
        """
        Get current bandwidth estimate.
        
        Returns:
            Estimated available bandwidth in bps
        """
        # Bandwidth = current send bitrate with 20% headroom
        return int(self.current_bitrate_bps * 1.2)
    
    def is_congested(self) -> bool:
        """
        Check if network is currently congested.
        
        Returns:
            True if congestion detected
        """
        return self.congestion_state == CongestionState.CONGESTION
    
    def should_increase_bitrate(self) -> bool:
        """
        Check if bitrate can be increased.
        
        Returns:
            True if network stable and has capacity
        """
        return (self.congestion_state == CongestionState.NORMAL and 
                self.current_bitrate_bps < self.max_bitrate_bps)
    
    def get_remb_feedback(self) -> REMBFeedback:
        """
        Get latest REMB feedback to send to sender.
        
        Returns:
            Latest REMB feedback report
        """
        return self._create_remb_feedback()


class NetworkStateMonitor:
    """
    Monitors overall network state and provides recommendations to application.
    
    Integrates bandwidth estimator with quality engine for seamless adaptation.
    """
    
    def __init__(self, bandwidth_estimator: BandwidthEstimator):
        """
        Initialize network state monitor.
        
        Args:
            bandwidth_estimator: BandwidthEstimator instance
        """
        self.estimator = bandwidth_estimator
        self.state_history: deque = deque(maxlen=100)
        self.last_recommendation_time = time.time()
        self.recommendation_interval = 1.0  # Update every 1 second
    
    def get_state(self) -> NetworkMetrics:
        """
        Get current network state.
        
        Returns:
            Current NetworkMetrics
        """
        metrics = self.estimator.get_metrics()
        self.state_history.append(metrics)
        return metrics
    
    def get_quality_recommendation(self) -> Dict[str, any]:
        """
        Get recommendation for quality settings based on network state.
        
        Returns:
            Dict with quality parameters:
            - target_bitrate_bps: Recommended bitrate
            - max_bitrate_bps: Maximum bitrate to use
            - min_bitrate_bps: Minimum bitrate to use
            - preferred_resolution: Recommended video resolution (e.g., "1280x720")
            - framerate: Recommended framerate (e.g., 30)
            - audio_bitrate_bps: Recommended audio bitrate
            - adapt_aggressively: Whether to quickly adjust quality
        """
        metrics = self.get_state()
        
        recommendation = {
            'timestamp': time.time(),
            'target_bitrate_bps': metrics.estimated_bitrate_bps,
            'max_bitrate_bps': int(metrics.estimated_bitrate_bps * 1.2),
            'min_bitrate_bps': 250_000,
            'adapt_aggressively': metrics.congestion_state == CongestionState.CONGESTION,
            'packet_loss_rate': metrics.packet_loss_rate,
            'rtt_ms': metrics.rtt_ms,
        }
        
        # Recommend resolution based on bitrate
        if metrics.estimated_bitrate_bps < 500_000:
            recommendation['preferred_resolution'] = "640x480"
            recommendation['framerate'] = 24
            recommendation['audio_bitrate_bps'] = 32_000
        elif metrics.estimated_bitrate_bps < 1_500_000:
            recommendation['preferred_resolution'] = "1280x720"
            recommendation['framerate'] = 30
            recommendation['audio_bitrate_bps'] = 64_000
        else:
            recommendation['preferred_resolution'] = "1920x1080"
            recommendation['framerate'] = 60
            recommendation['audio_bitrate_bps'] = 128_000
        
        logger.debug(f"Quality recommendation: {metrics.estimated_bitrate_bps} bps -> {recommendation['preferred_resolution']}")
        
        return recommendation
    
    def log_network_state(self) -> None:
        """Log current network state for debugging."""
        metrics = self.get_state()
        logger.info(
            f"Network State: {metrics.congestion_state.value} | "
            f"Bitrate: {metrics.estimated_bitrate_bps:,} bps | "
            f"RTT: {metrics.rtt_ms:.1f}ms | "
            f"Loss: {metrics.packet_loss_rate:.1%} | "
            f"Jitter: {metrics.jitter_ms:.1f}ms"
        )
