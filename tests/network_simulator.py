"""
Week 3 - Network Simulator
Simulates network conditions: latency, packet loss, bandwidth

Usage:
    from tests.network_simulator import network_sim
    
    # Enable latency simulation
    network_sim.set_latency(100)  # 100ms
    network_sim.enable()
    
    # Use in async requests
    resp = await network_sim.simulate_request(
        session.get,
        'http://localhost:8000/health',
        timeout=5
    )
"""

import asyncio
import random
import time
from typing import Optional, Callable, Any


class NetworkSimulator:
    """Simulate network conditions: latency, packet loss, bandwidth"""
    
    def __init__(self, latency_ms: float = 0, packet_loss_rate: float = 0.0, bandwidth_mbps: Optional[float] = None):
        """
        Initialize network simulator
        
        Args:
            latency_ms: Base latency in milliseconds
            packet_loss_rate: Packet loss rate (0.0 to 1.0)
            bandwidth_mbps: Bandwidth limit in Mbps (optional)
        """
        self.latency_ms = latency_ms
        self.packet_loss_rate = packet_loss_rate
        self.bandwidth_mbps = bandwidth_mbps
        self.enabled = True
        self._request_count = 0
        self._lost_count = 0
    
    async def simulate_request(self, request_func: Callable, *args, **kwargs) -> Any:
        """
        Simulate a network request with impairments
        
        Args:
            request_func: Async function to execute (e.g., session.get)
            *args: Positional arguments for request_func
            **kwargs: Keyword arguments for request_func
        
        Returns:
            Response from request_func
        
        Raises:
            ConnectionError: If packet is lost (simulated)
        """
        if not self.enabled:
            return await request_func(*args, **kwargs)
        
        self._request_count += 1
        
        # Simulate packet loss
        if random.random() < self.packet_loss_rate:
            self._lost_count += 1
            raise ConnectionError("Packet lost (simulated)")
        
        # Simulate latency
        if self.latency_ms > 0:
            await asyncio.sleep(self.latency_ms / 1000.0)
        
        # Simulate bandwidth throttling (if needed)
        if self.bandwidth_mbps:
            # Calculate delay based on data size and bandwidth
            # This is simplified - actual implementation would track data size
            # For now, we'll add a small delay based on bandwidth
            # Assuming average request size of ~1KB
            if self.bandwidth_mbps > 0:
                delay_seconds = (8 * 1024) / (self.bandwidth_mbps * 1024 * 1024)  # 1KB in seconds
                await asyncio.sleep(delay_seconds)
        
        # Execute actual request
        return await request_func(*args, **kwargs)
    
    def set_latency(self, latency_ms: float):
        """Update latency in milliseconds"""
        self.latency_ms = max(0, latency_ms)
    
    def set_packet_loss(self, loss_rate: float):
        """
        Update packet loss rate
        
        Args:
            loss_rate: Loss rate from 0.0 to 1.0 (0% to 100%)
        """
        self.packet_loss_rate = max(0.0, min(1.0, loss_rate))
    
    def set_bandwidth(self, bandwidth_mbps: Optional[float]):
        """Update bandwidth limit in Mbps"""
        self.bandwidth_mbps = bandwidth_mbps
    
    def enable(self):
        """Enable network simulation"""
        self.enabled = True
    
    def disable(self):
        """Disable network simulation"""
        self.enabled = False
    
    def get_stats(self) -> dict:
        """Get simulation statistics"""
        return {
            'total_requests': self._request_count,
            'lost_packets': self._lost_count,
            'success_rate': ((self._request_count - self._lost_count) / self._request_count * 100) if self._request_count > 0 else 100.0,
            'actual_loss_rate': (self._lost_count / self._request_count * 100) if self._request_count > 0 else 0.0
        }
    
    def reset_stats(self):
        """Reset statistics counters"""
        self._request_count = 0
        self._lost_count = 0


# Global simulator instance
network_sim = NetworkSimulator()


