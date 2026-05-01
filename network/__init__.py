"""
Network Layer - Phase 5 Integration
====================================

Provides network-level functionality for scalable video calling:
- Jitter buffer management
- Packet loss resilience with FEC
- Bandwidth estimation with GCC algorithm
- Congestion detection and adaptation
- Network state monitoring

Author: Phase 5 Network Management
Date: January 2, 2026
"""

from .bandwidth_estimator import (
    BandwidthEstimator,
    NetworkStateMonitor,
    CongestionState,
    NetworkMetrics,
    REMBFeedback,
    RTPPacketInfo,
    DelayBasedBwe,
    LossBasedBwe,
    ProbeManager,
)

__all__ = [
    # Bandwidth Estimation (GCC)
    'BandwidthEstimator',
    'NetworkStateMonitor',
    'CongestionState',
    'NetworkMetrics',
    'REMBFeedback',
    'RTPPacketInfo',
    'DelayBasedBwe',
    'LossBasedBwe',
    'ProbeManager',
]

