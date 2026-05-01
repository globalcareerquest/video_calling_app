# ==============================================================================
# LOAD BALANCER & FAILOVER MANAGER
# Multi-instance SFU coordination and room distribution
# ==============================================================================

"""
Load Balancer Module:
- Distributes rooms across multiple SFU instances
- Monitors instance health and load
- Handles automatic failover on instance failure
- Enables horizontal scaling to 1000+ users

Architecture:
- SFUInstance: Represents a single SFU server instance
- LoadBalancer: Selects best instance for new rooms
- FailoverManager: Detects failures and migrates rooms
"""

import asyncio
import json
import logging
import time
from typing import Dict, Optional, List, Tuple
from dataclasses import dataclass, field, asdict
from enum import Enum
from collections import defaultdict

logger = logging.getLogger(__name__)

# ==============================================================================
# DATA MODELS
# ==============================================================================

class HealthStatus(Enum):
    """Instance health status"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    FAILING = "failing"
    DEAD = "dead"

@dataclass
class InstanceMetrics:
    """Real-time metrics for SFU instance"""
    current_rooms: int = 0
    total_users: int = 0
    cpu_usage: float = 0.0  # 0-100%
    bandwidth_used: float = 0.0  # MB/s
    bandwidth_capacity: float = 100.0  # MB/s
    memory_used: float = 0.0  # MB
    memory_capacity: float = 4096.0  # MB
    avg_latency_ms: float = 0.0
    packet_loss_rate: float = 0.0  # 0-1
    connection_count: int = 0

@dataclass
class SFUInstance:
    """
    Represents a running SFU server instance.
    
    Tracks instance health, load, and status for load balancing decisions.
    """
    
    instance_id: str  # Unique identifier
    host: str  # IP address or hostname
    port: int  # Port number
    region: str = "default"  # Geographic region
    
    # Metrics
    metrics: InstanceMetrics = field(default_factory=InstanceMetrics)
    
    # Heartbeat tracking
    last_heartbeat: float = field(default_factory=time.time)
    heartbeat_interval: int = 5  # seconds
    heartbeat_timeout: int = 30  # seconds
    
    # Status
    created_at: float = field(default_factory=time.time)
    is_active: bool = True
    
    def is_healthy(self) -> bool:
        """Check if instance is healthy based on heartbeat and metrics"""
        # Check heartbeat (must be within timeout)
        if time.time() - self.last_heartbeat > self.heartbeat_timeout:
            return False
        
        # Check resource utilization
        if self.metrics.cpu_usage > 90 or self.metrics.memory_used > self.metrics.memory_capacity * 0.95:
            return False
        
        # Check network health
        if self.metrics.packet_loss_rate > 0.05:  # >5% loss
            return False
        
        return self.is_active
    
    def get_health_status(self) -> HealthStatus:
        """Get detailed health status"""
        if not self.is_active:
            return HealthStatus.DEAD
        
        time_since_heartbeat = time.time() - self.last_heartbeat
        
        if time_since_heartbeat > self.heartbeat_timeout:
            return HealthStatus.DEAD
        
        if (self.metrics.cpu_usage > 85 or 
            self.metrics.memory_used > self.metrics.memory_capacity * 0.90 or
            self.metrics.packet_loss_rate > 0.03):
            return HealthStatus.FAILING
        
        if (self.metrics.cpu_usage > 70 or 
            self.metrics.memory_used > self.metrics.memory_capacity * 0.75 or
            self.metrics.packet_loss_rate > 0.01):
            return HealthStatus.DEGRADED
        
        return HealthStatus.HEALTHY
    
    def get_load_score(self) -> float:
        """
        Calculate load score (lower = better).
        
        Considers: user count, CPU, bandwidth usage, latency
        """
        # Base score from user count (most important)
        user_score = self.metrics.total_users * 1.0
        
        # CPU usage penalty
        cpu_score = self.metrics.cpu_usage * 0.5
        
        # Bandwidth usage penalty
        bandwidth_ratio = self.metrics.bandwidth_used / self.metrics.bandwidth_capacity
        bandwidth_score = bandwidth_ratio * 0.3
        
        # Latency penalty
        latency_score = self.metrics.avg_latency_ms * 0.01
        
        # Memory penalty
        memory_ratio = self.metrics.memory_used / self.metrics.memory_capacity
        memory_score = memory_ratio * 0.2
        
        return user_score + cpu_score + bandwidth_score + latency_score + memory_score
    
    def get_available_capacity(self) -> Tuple[int, float, float]:
        """
        Calculate available capacity: (max_rooms, available_bandwidth, available_memory)
        """
        # Max ~50 users per room, instance has limited CPU
        # Estimate based on CPU usage
        max_rooms_cpu = max(1, int((100 - self.metrics.cpu_usage) / 10))
        
        # Bandwidth available
        available_bandwidth = self.metrics.bandwidth_capacity - self.metrics.bandwidth_used
        
        # Memory available
        available_memory = self.metrics.memory_capacity - self.metrics.memory_used
        
        return (max_rooms_cpu, available_bandwidth, available_memory)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'instance_id': self.instance_id,
            'host': self.host,
            'port': self.port,
            'region': self.region,
            'metrics': asdict(self.metrics),
            'health_status': self.get_health_status().value,
            'load_score': self.get_load_score(),
            'last_heartbeat': self.last_heartbeat,
            'is_active': self.is_active
        }

# ==============================================================================
# LOAD BALANCER
# ==============================================================================

class LoadBalancer:
    """
    Intelligent load balancer for distributing rooms across SFU instances.
    
    Features:
    - Round-robin with load awareness
    - Sticky sessions (users in same room go to same instance)
    - Health-aware routing (avoids failing instances)
    - Regional affinity (prefer same region)
    - Capacity planning (check available resources)
    """
    
    def __init__(self, redis_manager=None):
        """
        Initialize load balancer.
        
        Args:
            redis_manager: Redis manager for distributed state
        """
        self.redis_manager = redis_manager
        
        # Instance tracking
        self.instances: Dict[str, SFUInstance] = {}  # instance_id -> SFUInstance
        self.instance_list: List[str] = []  # ordered list of instance IDs
        self.round_robin_index: int = 0
        
        # Room assignments
        self.room_assignments: Dict[str, str] = {}  # room_id -> instance_id
        self.instance_rooms: Dict[str, set] = defaultdict(set)  # instance_id -> set of room_ids
        
        # Metrics
        self.total_decisions: int = 0
        self.failovers: int = 0
        
        logger.info("Load balancer initialized")
    
    async def register_instance(self, instance: SFUInstance) -> bool:
        """
        Register a new SFU instance.
        
        Args:
            instance: SFUInstance to register
        
        Returns:
            True if successful, False if already registered
        """
        if instance.instance_id in self.instances:
            logger.warning(f"Instance {instance.instance_id} already registered")
            return False
        
        self.instances[instance.instance_id] = instance
        self.instance_list.append(instance.instance_id)
        
        logger.info(f"Instance registered: {instance.instance_id} ({instance.host}:{instance.port})")
        
        return True
    
    async def deregister_instance(self, instance_id: str) -> bool:
        """Deregister an SFU instance (preparation for shutdown)."""
        if instance_id not in self.instances:
            return False
        
        instance = self.instances[instance_id]
        instance.is_active = False
        
        logger.info(f"Instance deregistered: {instance_id}")
        return True
    
    async def update_instance_health(self, instance_id: str, metrics: InstanceMetrics) -> None:
        """
        Update instance health metrics (called by heartbeat).
        
        Args:
            instance_id: Instance to update
            metrics: New metrics from instance
        """
        if instance_id not in self.instances:
            logger.warning(f"Unknown instance: {instance_id}")
            return
        
        instance = self.instances[instance_id]
        instance.metrics = metrics
        instance.last_heartbeat = time.time()
        
        # Log if status changed
        health_status = instance.get_health_status()
        if health_status == HealthStatus.DEGRADED:
            logger.warning(f"Instance {instance_id} DEGRADED")
        elif health_status == HealthStatus.FAILING:
            logger.error(f"Instance {instance_id} FAILING")
    
    async def select_instance(self, room_id: str, region: str = "default") -> Optional[SFUInstance]:
        """
        Select best SFU instance for a room.
        
        Strategy:
        1. If room exists, return same instance (sticky session)
        2. Get healthy instances in preferred region
        3. Check capacity before selection
        4. Use weighted load balancing (prefer least loaded)
        
        Args:
            room_id: Room ID to assign
            region: Preferred region
        
        Returns:
            Selected SFUInstance or None if no capacity
        """
        self.total_decisions += 1
        
        # Check if room already assigned
        if room_id in self.room_assignments:
            instance_id = self.room_assignments[room_id]
            instance = self.instances.get(instance_id)
            if instance and instance.is_healthy():
                return instance
            # Instance became unhealthy, reassign
            logger.warning(f"Room {room_id} reassigned (instance unhealthy)")
        
        # Get all healthy instances
        healthy_instances = [
            i for i in self.instances.values()
            if i.is_healthy() and i.is_active
        ]
        
        if not healthy_instances:
            logger.error("No healthy instances available")
            return None
        
        # Prefer instances in same region
        regional_instances = [
            i for i in healthy_instances
            if i.region == region
        ]
        
        if not regional_instances:
            regional_instances = healthy_instances
        
        # Sort by load score (prefer least loaded)
        regional_instances.sort(key=lambda i: i.get_load_score())
        
        # Select best instance
        selected = regional_instances[0]
        
        # Check capacity
        max_rooms, available_bw, available_mem = selected.get_available_capacity()
        if max_rooms <= 0:
            logger.warning(f"Instance {selected.instance_id} at capacity")
            return None
        
        # Record assignment
        self.room_assignments[room_id] = selected.instance_id
        self.instance_rooms[selected.instance_id].add(room_id)
        
        logger.debug(f"Room {room_id} assigned to {selected.instance_id}")
        
        return selected
    
    async def handle_instance_failure(self, instance_id: str) -> int:
        """
        Handle SFU instance failure by reassigning its rooms.
        
        Args:
            instance_id: Failed instance ID
        
        Returns:
            Number of rooms reassigned
        """
        logger.error(f"Handling failure of instance {instance_id}")
        
        instance = self.instances.get(instance_id)
        if not instance:
            return 0
        
        # Mark as unhealthy
        instance.is_active = False
        
        # Get all rooms on failed instance
        affected_rooms = list(self.instance_rooms[instance_id])
        logger.warning(f"Reassigning {len(affected_rooms)} rooms from {instance_id}")
        
        # Reassign each room
        reassigned_count = 0
        for room_id in affected_rooms:
            # Find new instance (exclude failed one)
            old_instance_id = self.room_assignments.pop(room_id, None)
            if old_instance_id:
                self.instance_rooms[old_instance_id].discard(room_id)
            
            # Select new instance
            new_instance = await self.select_instance(room_id)
            if new_instance:
                reassigned_count += 1
                logger.info(f"Reassigned room {room_id} to {new_instance.instance_id}")
        
        self.failovers += 1
        
        return reassigned_count
    
    def get_stats(self) -> Dict:
        """Get load balancer statistics"""
        total_rooms = sum(len(rooms) for rooms in self.instance_rooms.values())
        total_users = sum(i.metrics.total_users for i in self.instances.values())
        
        instance_stats = [i.to_dict() for i in self.instances.values()]
        
        return {
            'total_decisions': self.total_decisions,
            'total_failovers': self.failovers,
            'total_instances': len(self.instances),
            'healthy_instances': sum(1 for i in self.instances.values() if i.is_healthy()),
            'total_rooms': total_rooms,
            'total_users': total_users,
            'instances': instance_stats
        }

# ==============================================================================
# FAILOVER MANAGER
# ==============================================================================

class FailoverManager:
    """
    Monitors SFU instances and handles automatic failover.
    
    Features:
    - Background health check task
    - Automatic failure detection (missing heartbeats)
    - Automatic room migration on failure
    - Recovery detection when instance comes back online
    """
    
    def __init__(self, load_balancer: LoadBalancer):
        """
        Initialize failover manager.
        
        Args:
            load_balancer: LoadBalancer instance to manage
        """
        self.load_balancer = load_balancer
        self.check_task: Optional[asyncio.Task] = None
        self.check_interval: int = 10  # seconds
        self.running: bool = False
        
        logger.info("Failover manager initialized")
    
    async def start(self) -> None:
        """Start monitoring instances."""
        if self.running:
            logger.warning("Failover manager already running")
            return
        
        self.running = True
        self.check_task = asyncio.create_task(self._health_check_loop())
        logger.info("Failover manager started")
    
    async def stop(self) -> None:
        """Stop monitoring instances."""
        if not self.running:
            return
        
        self.running = False
        if self.check_task:
            self.check_task.cancel()
            try:
                await self.check_task
            except asyncio.CancelledError:
                pass
        
        logger.info("Failover manager stopped")
    
    async def _health_check_loop(self) -> None:
        """Background task: periodically check instance health"""
        while self.running:
            try:
                await asyncio.sleep(self.check_interval)
                await self._check_instance_health()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in health check: {e}")
    
    async def _check_instance_health(self) -> None:
        """Check health of all instances and handle failures"""
        current_time = time.time()
        
        for instance_id, instance in list(self.load_balancer.instances.items()):
            # Check for dead instances
            if instance.is_active:
                time_since_heartbeat = current_time - instance.last_heartbeat
                
                # No heartbeat in timeout period
                if time_since_heartbeat > instance.heartbeat_timeout:
                    logger.error(f"Instance {instance_id} missed heartbeat")
                    await self.load_balancer.handle_instance_failure(instance_id)
            
            # Check for recovery
            if not instance.is_active and instance.is_healthy():
                instance.is_active = True
                logger.info(f"Instance {instance_id} recovered")
    
    async def trigger_healthcheck(self) -> Dict:
        """Manually trigger health check (for testing)"""
        await self._check_instance_health()
        return self.load_balancer.get_stats()
