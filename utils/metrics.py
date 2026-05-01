"""
Phase 6: Metrics Collection & Monitoring
=========================================

Prometheus-compatible metrics collection for scalable video calling system.
Tracks per-call statistics, system performance, and provides HTTP /metrics endpoint.

Key Features:
- Per-call metrics (bitrate, latency, loss, quality)
- System-wide metrics (CPU, memory, connections, rooms)
- Prometheus format output (text exposition format)
- HTTP /metrics endpoint for scraping
- Real-time statistics aggregation
- Historical tracking and trends

Integration:
- Input: Network metrics, encoder metrics, connection state
- Output: Prometheus HTTP endpoint (/metrics)
- Scraping: Compatible with Prometheus, Grafana, DataDog

Author: Phase 6 Monitoring Layer
Date: January 2, 2026
"""

import time
import psutil
import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from collections import deque
from datetime import datetime
from enum import Enum


logger = logging.getLogger(__name__)


class MetricType(Enum):
    """Prometheus metric types."""
    COUNTER = "counter"      # Only increases
    GAUGE = "gauge"          # Can increase/decrease
    HISTOGRAM = "histogram"  # Distribution of values
    SUMMARY = "summary"      # Summary of values


@dataclass
class CallMetrics:
    """Metrics for a single call/connection."""
    call_id: str
    peer_id: str
    room_id: str
    start_time: float = field(default_factory=time.time)
    
    # Network metrics
    bitrate_bps: int = 0
    rtt_ms: float = 0.0
    jitter_ms: float = 0.0
    packet_loss_rate: float = 0.0
    
    # Quality metrics
    video_resolution: str = "1280x720"
    video_framerate: int = 30
    video_bitrate_bps: int = 0
    audio_bitrate_bps: int = 64_000
    quality_level: int = 3  # 1-5 scale
    
    # Encoder metrics
    cpu_usage_percent: float = 0.0
    encode_time_ms: float = 0.0
    
    # Connection metrics
    packets_sent: int = 0
    packets_received: int = 0
    bytes_sent: int = 0
    bytes_received: int = 0
    
    # Duration
    duration_seconds: int = 0


@dataclass
class SystemMetrics:
    """System-wide metrics."""
    timestamp: float = field(default_factory=time.time)
    
    # CPU/Memory
    cpu_percent: float = 0.0
    memory_percent: float = 0.0
    memory_mb: int = 0
    
    # Connections
    active_connections: int = 0
    active_rooms: int = 0
    active_calls: int = 0
    
    # Server
    uptime_seconds: int = 0
    loaded_instances: int = 1
    
    # Network
    total_bitrate_bps: int = 0
    avg_loss_rate: float = 0.0
    avg_rtt_ms: float = 0.0


class MetricsCollector:
    """
    Collects and aggregates metrics from all calls and system.
    
    Provides methods for recording metrics and generating Prometheus output.
    """
    
    def __init__(self, app_name: str = "scalable-video-calling"):
        """
        Initialize metrics collector.
        
        Args:
            app_name: Application name for metrics prefix
        """
        self.app_name = app_name
        self.start_time = time.time()
        
        # Per-call metrics
        self.call_metrics: Dict[str, CallMetrics] = {}
        self.metric_history: Dict[str, deque] = {}  # For trends
        
        # System metrics
        self.system_metrics = SystemMetrics()
        
        # Counters for aggregation
        self.total_calls: int = 0
        self.total_dropped_calls: int = 0
        
        logger.info(f"MetricsCollector initialized for {app_name}")
    
    def record_call_start(self, call_id: str, peer_id: str, room_id: str) -> None:
        """
        Record start of a new call.
        
        Args:
            call_id: Unique call identifier
            peer_id: Peer/user identifier
            room_id: Room identifier
        """
        self.call_metrics[call_id] = CallMetrics(
            call_id=call_id,
            peer_id=peer_id,
            room_id=room_id,
        )
        self.total_calls += 1
        self.metric_history[call_id] = deque(maxlen=1000)
        logger.debug(f"Call started: {call_id}")
    
    def record_call_end(self, call_id: str) -> Optional[CallMetrics]:
        """
        Record end of call and return final metrics.
        
        Args:
            call_id: Call identifier
            
        Returns:
            Final CallMetrics snapshot
        """
        if call_id not in self.call_metrics:
            return None
        
        metrics = self.call_metrics.pop(call_id)
        metrics.duration_seconds = int(time.time() - metrics.start_time)
        
        logger.debug(f"Call ended: {call_id} (duration: {metrics.duration_seconds}s)")
        return metrics
    
    def update_call_metrics(self, call_id: str, 
                           bitrate_bps: int = None,
                           rtt_ms: float = None,
                           jitter_ms: float = None,
                           packet_loss_rate: float = None,
                           cpu_usage_percent: float = None,
                           packets_sent: int = None,
                           packets_received: int = None,
                           bytes_sent: int = None,
                           bytes_received: int = None) -> None:
        """
        Update metrics for an active call.
        
        Args:
            call_id: Call identifier
            bitrate_bps: Current bitrate
            rtt_ms: Round-trip latency
            jitter_ms: Latency variation
            packet_loss_rate: Loss rate 0.0-1.0
            cpu_usage_percent: CPU usage
            packets_sent/received: Packet counts
            bytes_sent/received: Byte counts
        """
        if call_id not in self.call_metrics:
            return
        
        m = self.call_metrics[call_id]
        
        if bitrate_bps is not None:
            m.bitrate_bps = bitrate_bps
        if rtt_ms is not None:
            m.rtt_ms = rtt_ms
        if jitter_ms is not None:
            m.jitter_ms = jitter_ms
        if packet_loss_rate is not None:
            m.packet_loss_rate = packet_loss_rate
        if cpu_usage_percent is not None:
            m.cpu_usage_percent = cpu_usage_percent
        if packets_sent is not None:
            m.packets_sent = packets_sent
        if packets_received is not None:
            m.packets_received = packets_received
        if bytes_sent is not None:
            m.bytes_sent = bytes_sent
        if bytes_received is not None:
            m.bytes_received = bytes_received
        
        # Record in history
        if call_id in self.metric_history:
            self.metric_history[call_id].append({
                'timestamp': time.time(),
                'bitrate': m.bitrate_bps,
                'rtt': m.rtt_ms,
                'loss': m.packet_loss_rate,
            })
    
    def update_system_metrics(self) -> SystemMetrics:
        """
        Update system-wide metrics from current state.
        
        Returns:
            Updated SystemMetrics
        """
        self.system_metrics.timestamp = time.time()
        
        # CPU and memory
        try:
            self.system_metrics.cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            self.system_metrics.memory_percent = memory.percent
            self.system_metrics.memory_mb = int(memory.used / 1024 / 1024)
        except Exception as e:
            logger.warning(f"Failed to collect system metrics: {e}")
        
        # Connection counts
        self.system_metrics.active_connections = len(self.call_metrics)
        self.system_metrics.active_calls = len(self.call_metrics)
        
        # Uptime
        self.system_metrics.uptime_seconds = int(time.time() - self.start_time)
        
        # Aggregate call metrics
        if self.call_metrics:
            total_bitrate = sum(m.bitrate_bps for m in self.call_metrics.values())
            avg_loss = sum(m.packet_loss_rate for m in self.call_metrics.values()) / len(self.call_metrics)
            avg_rtt = sum(m.rtt_ms for m in self.call_metrics.values()) / len(self.call_metrics)
            
            self.system_metrics.total_bitrate_bps = total_bitrate
            self.system_metrics.avg_loss_rate = avg_loss
            self.system_metrics.avg_rtt_ms = avg_rtt
        
        return self.system_metrics
    
    def get_call_metrics(self, call_id: str) -> Optional[CallMetrics]:
        """
        Get metrics for a specific call.
        
        Args:
            call_id: Call identifier
            
        Returns:
            CallMetrics or None if not found
        """
        return self.call_metrics.get(call_id)
    
    def get_all_call_metrics(self) -> List[CallMetrics]:
        """
        Get metrics for all active calls.
        
        Returns:
            List of CallMetrics
        """
        return list(self.call_metrics.values())
    
    def get_metrics_summary(self) -> Dict:
        """
        Get summary of all metrics.
        
        Returns:
            Dictionary with summary statistics
        """
        self.update_system_metrics()
        calls = self.get_all_call_metrics()
        
        return {
            'timestamp': time.time(),
            'system': {
                'cpu_percent': self.system_metrics.cpu_percent,
                'memory_mb': self.system_metrics.memory_mb,
                'active_calls': self.system_metrics.active_calls,
                'uptime_seconds': self.system_metrics.uptime_seconds,
                'total_bitrate_bps': self.system_metrics.total_bitrate_bps,
                'avg_rtt_ms': self.system_metrics.avg_rtt_ms,
                'avg_loss_rate': self.system_metrics.avg_loss_rate,
            },
            'calls': [
                {
                    'call_id': m.call_id,
                    'bitrate_bps': m.bitrate_bps,
                    'rtt_ms': m.rtt_ms,
                    'loss_rate': m.packet_loss_rate,
                    'cpu_percent': m.cpu_usage_percent,
                }
                for m in calls
            ],
            'totals': {
                'total_calls': self.total_calls,
                'dropped_calls': self.total_dropped_calls,
            }
        }
    
    def generate_prometheus_metrics(self) -> str:
        """
        Generate Prometheus format metrics for HTTP /metrics endpoint.
        
        Returns:
            Prometheus text exposition format string
        """
        self.update_system_metrics()
        calls = self.get_all_call_metrics()
        
        lines = []
        
        # HELP section
        lines.append(f"# HELP {self.app_name}_calls_total Total number of calls")
        lines.append(f"# TYPE {self.app_name}_calls_total counter")
        lines.append(f'{self.app_name}_calls_total {self.total_calls}')
        lines.append("")
        
        lines.append(f"# HELP {self.app_name}_active_calls Number of active calls")
        lines.append(f"# TYPE {self.app_name}_active_calls gauge")
        lines.append(f'{self.app_name}_active_calls {self.system_metrics.active_calls}')
        lines.append("")
        
        lines.append(f"# HELP {self.app_name}_uptime_seconds Server uptime in seconds")
        lines.append(f"# TYPE {self.app_name}_uptime_seconds counter")
        lines.append(f'{self.app_name}_uptime_seconds {self.system_metrics.uptime_seconds}')
        lines.append("")
        
        # System metrics
        lines.append(f"# HELP {self.app_name}_cpu_percent CPU usage percentage")
        lines.append(f"# TYPE {self.app_name}_cpu_percent gauge")
        lines.append(f'{self.app_name}_cpu_percent {self.system_metrics.cpu_percent}')
        lines.append("")
        
        lines.append(f"# HELP {self.app_name}_memory_mb Memory usage in MB")
        lines.append(f"# TYPE {self.app_name}_memory_mb gauge")
        lines.append(f'{self.app_name}_memory_mb {self.system_metrics.memory_mb}')
        lines.append("")
        
        lines.append(f"# HELP {self.app_name}_total_bitrate_bps Total bitrate in bps")
        lines.append(f"# TYPE {self.app_name}_total_bitrate_bps gauge")
        lines.append(f'{self.app_name}_total_bitrate_bps {self.system_metrics.total_bitrate_bps}')
        lines.append("")
        
        lines.append(f"# HELP {self.app_name}_avg_rtt_ms Average round-trip time in ms")
        lines.append(f"# TYPE {self.app_name}_avg_rtt_ms gauge")
        lines.append(f'{self.app_name}_avg_rtt_ms {self.system_metrics.avg_rtt_ms}')
        lines.append("")
        
        lines.append(f"# HELP {self.app_name}_avg_loss_rate Average packet loss rate")
        lines.append(f"# TYPE {self.app_name}_avg_loss_rate gauge")
        lines.append(f'{self.app_name}_avg_loss_rate {self.system_metrics.avg_loss_rate}')
        lines.append("")
        
        # Per-call metrics
        for i, m in enumerate(calls):
            labels = f'call_id="{m.call_id}",room_id="{m.room_id}"'
            
            lines.append(f"# HELP {self.app_name}_call_bitrate_bps Bitrate per call in bps")
            lines.append(f"# TYPE {self.app_name}_call_bitrate_bps gauge")
            lines.append(f'{self.app_name}_call_bitrate_bps{{{labels}}} {m.bitrate_bps}')
            
            lines.append(f"# HELP {self.app_name}_call_rtt_ms RTT per call in ms")
            lines.append(f"# TYPE {self.app_name}_call_rtt_ms gauge")
            lines.append(f'{self.app_name}_call_rtt_ms{{{labels}}} {m.rtt_ms}')
            
            lines.append(f"# HELP {self.app_name}_call_loss_rate Loss rate per call")
            lines.append(f"# TYPE {self.app_name}_call_loss_rate gauge")
            lines.append(f'{self.app_name}_call_loss_rate{{{labels}}} {m.packet_loss_rate}')
            
            lines.append(f"# HELP {self.app_name}_call_cpu_percent CPU usage per call")
            lines.append(f"# TYPE {self.app_name}_call_cpu_percent gauge")
            lines.append(f'{self.app_name}_call_cpu_percent{{{labels}}} {m.cpu_usage_percent}')
        
        return "\n".join(lines)


class MetricsServer:
    """
    Simple HTTP server for /metrics endpoint.
    
    Serves Prometheus-compatible metrics for scraping by monitoring systems.
    """
    
    def __init__(self, collector: MetricsCollector, host: str = "0.0.0.0", port: int = 8888):
        """
        Initialize metrics server.
        
        Args:
            collector: MetricsCollector instance
            host: Host to bind to
            port: Port to listen on
        """
        self.collector = collector
        self.host = host
        self.port = port
        self.running = False
        
        logger.info(f"MetricsServer initialized on {host}:{port}")
    
    def get_metrics_response(self) -> Tuple[str, Dict[str, str]]:
        """
        Get metrics response for HTTP request.
        
        Returns:
            (body, headers) tuple for HTTP response
        """
        body = self.collector.generate_prometheus_metrics()
        headers = {
            'Content-Type': 'text/plain; version=0.0.4; charset=utf-8',
        }
        return body, headers
    
    async def handle_metrics(self, request) -> Dict:
        """
        Handle HTTP GET /metrics request (for aiohttp).
        
        Args:
            request: aiohttp request object
            
        Returns:
            aiohttp Response
        """
        from aiohttp import web
        
        body, headers = self.get_metrics_response()
        return web.Response(text=body, headers=headers)


def create_global_metrics(app_name: str = "scalable-video-calling") -> MetricsCollector:
    """
    Factory function to create global metrics collector.
    
    Args:
        app_name: Application name
        
    Returns:
        MetricsCollector instance
    """
    return MetricsCollector(app_name)


# Global metrics instance (singleton pattern)
_global_metrics: Optional[MetricsCollector] = None


def get_metrics() -> MetricsCollector:
    """
    Get global metrics collector instance.
    
    Returns:
        Global MetricsCollector
    """
    global _global_metrics
    if _global_metrics is None:
        _global_metrics = create_global_metrics()
    return _global_metrics


def set_metrics(collector: MetricsCollector) -> None:
    """
    Set global metrics collector instance.
    
    Args:
        collector: MetricsCollector to use globally
    """
    global _global_metrics
    _global_metrics = collector
