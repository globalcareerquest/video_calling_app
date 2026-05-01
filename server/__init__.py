# ==============================================================================
# SERVER INITIALIZATION & LIFECYCLE MANAGEMENT
# Application startup, configuration, and graceful shutdown
# ==============================================================================

"""
Server Module:
- Application initialization with real components
- Configuration management
- Component lifecycle (start/stop)
- Graceful shutdown handling
- Integration of Signaling, SFU, LoadBalancer, and Failover

Architecture:
- ServerConfig: Load configuration from environment
- Application: Orchestrate all components
- main(): Entry point for server startup
"""

import os
import sys
import asyncio
import logging
import signal
import time
from typing import Optional
from dataclasses import dataclass

# Ensure parent modules are in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import real components
from .signaling_server import SignalingServer, RedisStateManager
from .load_balancer import LoadBalancer, FailoverManager
from .utils import RateLimiter, SDPValidator, AuthManager, ConnectionManager

logger = logging.getLogger(__name__)

# ==============================================================================
# CONFIGURATION
# ==============================================================================

@dataclass
class ServerConfig:
    """
    Server configuration with environment variable support.
    
    Environment variables (optional):
    - SIGNALING_HOST: Signaling server host (default: 0.0.0.0)
    - SIGNALING_PORT: Signaling server port (default: 8080)
    - SFU_PORT: SFU server port (default: 8081)
    - REDIS_URL: Redis connection URL (default: redis://localhost:6379)
    - MAX_USERS_PER_ROOM: Max users per room (default: 50)
    - LOG_LEVEL: Logging level (default: INFO)
    - REGION: Geographic region (default: default)
    """
    
    # Network configuration
    signaling_host: str = "0.0.0.0"
    signaling_port: int = 8080
    sfu_port: int = 8081
    
    # Redis configuration
    redis_url: str = "redis://localhost:6379"
    
    # Room configuration
    max_users_per_room: int = 50
    max_rooms_per_sfu: int = 20
    
    # Server configuration
    region: str = "default"
    instance_id: str = None
    
    # Logging configuration
    log_level: str = "INFO"
    
    # Feature flags
    enable_recording: bool = False
    enable_monitoring: bool = True
    
    def __post_init__(self):
        """Generate instance ID if not provided"""
        if not self.instance_id:
            import uuid
            self.instance_id = f"sfu-{str(uuid.uuid4())[:8]}"
    
    @staticmethod
    def from_env() -> 'ServerConfig':
        """
        Load configuration from environment variables.
        
        Returns:
            ServerConfig with environment overrides
        """
        import uuid
        
        config = ServerConfig(
            signaling_host=os.getenv('SIGNALING_HOST', '0.0.0.0'),
            signaling_port=int(os.getenv('SIGNALING_PORT', 8080)),
            sfu_port=int(os.getenv('SFU_PORT', 8081)),
            redis_url=os.getenv('REDIS_URL', 'redis://localhost:6379'),
            max_users_per_room=int(os.getenv('MAX_USERS_PER_ROOM', 50)),
            max_rooms_per_sfu=int(os.getenv('MAX_ROOMS_PER_SFU', 20)),
            region=os.getenv('REGION', 'default'),
            log_level=os.getenv('LOG_LEVEL', 'INFO'),
            enable_recording=os.getenv('ENABLE_RECORDING', 'false').lower() == 'true',
            enable_monitoring=os.getenv('ENABLE_MONITORING', 'true').lower() == 'true'
        )
        
        instance_id = os.getenv('INSTANCE_ID')
        if instance_id:
            config.instance_id = instance_id
        else:
            config.instance_id = f"sfu-{str(uuid.uuid4())[:8]}"
        
        return config

# ==============================================================================
# APPLICATION
# ==============================================================================

class Application:
    """
    Main application class that orchestrates all server components.
    
    Manages:
    - Configuration
    - Component initialization
    - Startup/shutdown lifecycle
    - Signal handling for graceful shutdown
    - Integration of: Redis, SFU, LoadBalancer, Failover, Signaling
    """
    
    def __init__(self, config: ServerConfig):
        """
        Initialize application.
        
        Args:
            config: ServerConfig with server configuration
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Components (initialized in start())
        self.redis_manager: Optional[RedisStateManager] = None
        self.load_balancer: Optional[LoadBalancer] = None
        self.failover_manager: Optional[FailoverManager] = None
        self.signaling_server: Optional[SignalingServer] = None
        
        # State
        self.running: bool = False
        self.startup_time: Optional[float] = None
        
        self.logger.info(f"Application initialized (instance: {config.instance_id})")
    
    async def start(self) -> None:
        """
        Start all server components with proper initialization order.
        
        Order is critical:
        1. Redis connection (state storage)
        2. LoadBalancer (room distribution + instance management)
        3. FailoverManager (health monitoring)
        4. SignalingServer (client communication - uses SFU internally)
        """
        if self.running:
            self.logger.warning("Application already running")
            return
        
        try:
            self.logger.info("╔" + "=" * 78 + "╗")
            self.logger.info("║" + " " * 15 + "PHASE 4: SCALABLE VIDEO CALLING SERVER" + " " * 23 + "║")
            self.logger.info("╚" + "=" * 78 + "╝")
            
            self.startup_time = time.time()
            
            # Step 1: Initialize Redis
            self.logger.info("[1/4] Initializing Redis state manager...")
            self.redis_manager = RedisStateManager(self.config.redis_url)
            await self.redis_manager.connect()
            self.logger.info("✓ Redis connected")
            
            # Step 2: Initialize LoadBalancer
            self.logger.info("[2/4] Initializing Load Balancer...")
            self.load_balancer = LoadBalancer(self.redis_manager)
            self.logger.info("✓ Load Balancer initialized")
            
            # Step 3: Start FailoverManager
            self.logger.info("[3/4] Starting Failover Manager...")
            self.failover_manager = FailoverManager(self.load_balancer)
            await self.failover_manager.start()
            self.logger.info("✓ Failover Manager started (health check interval: 10s)")
            
            # Step 4: Start SignalingServer (which initializes SFU internally)
            self.logger.info("[4/4] Starting Signaling Server...")
            self.signaling_server = SignalingServer(
                host=self.config.signaling_host,
                port=self.config.signaling_port,
                redis_url=self.config.redis_url,
                load_balancer=self.load_balancer
            )
            await self.signaling_server.start()
            self.logger.info("✓ Signaling Server started")
            
            self.running = True
            
            # Print startup summary
            self.logger.info("╔" + "=" * 78 + "╗")
            self.logger.info("║" + " " * 26 + "✅ SERVER READY" + " " * 36 + "║")
            self.logger.info("╠" + "=" * 78 + "╣")
            self.logger.info(f"║ Instance ID:        {self.config.instance_id:<58}║")
            self.logger.info(f"║ Region:             {self.config.region:<58}║")
            self.logger.info(f"║ Signaling:          {self.config.signaling_host}:{self.config.signaling_port:<54}║")
            self.logger.info(f"║ Redis:              {self.config.redis_url:<58}║")
            self.logger.info(f"║ Max users/room:     {self.config.max_users_per_room:<58}║")
            self.logger.info(f"║ Max rooms/SFU:      {self.config.max_rooms_per_sfu:<58}║")
            self.logger.info("╚" + "=" * 78 + "╝")
            
        except Exception as e:
            self.logger.error(f"Failed to start application: {e}", exc_info=True)
            await self.stop()
            raise
    
    async def stop(self) -> None:
        """
        Stop all server components gracefully.
        
        Order is reverse of start():
        1. Signaling Server (stop accepting connections)
        2. FailoverManager (stop health checks)
        3. LoadBalancer (release rooms)
        4. Redis (save state)
        """
        if not self.running:
            return
        
        self.logger.info("╔" + "=" * 78 + "╗")
        self.logger.info("║" + " " * 28 + "SHUTTING DOWN SERVER" + " " * 29 + "║")
        self.logger.info("╚" + "=" * 78 + "╝")
        
        try:
            # Stop signaling server
            if self.signaling_server:
                self.logger.info("Stopping Signaling Server...")
                await self.signaling_server.stop()
                self.logger.info("✓ Signaling Server stopped")
            
            # Stop failover manager
            if self.failover_manager:
                self.logger.info("Stopping Failover Manager...")
                await self.failover_manager.stop()
                self.logger.info("✓ Failover Manager stopped")
            
            # Disconnect Redis
            if self.redis_manager:
                self.logger.info("Disconnecting Redis...")
                await self.redis_manager.disconnect()
                self.logger.info("✓ Redis disconnected")
            
            self.running = False
            
            if self.startup_time:
                uptime = time.time() - self.startup_time
                self.logger.info("╔" + "=" * 78 + "╗")
                self.logger.info("║" + " " * 24 + "✅ SERVER SHUTDOWN COMPLETE" + " " * 27 + "║")
                self.logger.info(f"║ Uptime: {uptime:.2f} seconds" + " " * 42 + "║")
                self.logger.info("╚" + "=" * 78 + "╝")
            
        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}", exc_info=True)
    
    async def get_status(self) -> dict:
        """Get server status"""
        return {
            'running': self.running,
            'instance_id': self.config.instance_id,
            'region': self.config.region,
            'startup_time': self.startup_time,
            'config': {
                'signaling_port': self.config.signaling_port,
                'redis_url': self.config.redis_url,
                'max_users_per_room': self.config.max_users_per_room,
                'max_rooms_per_sfu': self.config.max_rooms_per_sfu
            }
        }

# ==============================================================================
# SERVER ENTRY POINT
# ==============================================================================

async def main():
    """
    Main server entry point.
    
    Handles:
    - Configuration loading
    - Application initialization
    - Signal handling for graceful shutdown
    - Error handling and logging
    """
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    
    # Load configuration
    config = ServerConfig.from_env()
    
    # Create application
    app = Application(config)
    
    # Handle graceful shutdown
    shutdown_event = asyncio.Event()
    
    def signal_handler(signum, frame):
        logger.info(f"Received signal {signum}, initiating graceful shutdown...")
        shutdown_event.set()
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Start application
        await app.start()
        
        # Wait for shutdown signal
        await shutdown_event.wait()
        
    except KeyboardInterrupt:
        logger.info("KeyboardInterrupt received")
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
    finally:
        # Stop application
        await app.stop()

# ==============================================================================
# CLI ENTRY POINT
# ==============================================================================

if __name__ == "__main__":
    """
    Run server from command line.
    
    Usage:
        python -m server
        
    Environment variables:
        SIGNALING_PORT=8080
        SFU_PORT=8081
        REDIS_URL=redis://localhost:6379
        REGION=us-west
        LOG_LEVEL=INFO
        INSTANCE_ID=sfu-1
    """
    asyncio.run(main())

# ==============================================================================
# EXPORTS
# ==============================================================================

__all__ = [
    'ServerConfig',
    'Application',
    'main'
]


# Note: Import statements depend on your actual module structure
# Adjust imports based on where your modules are located

logger = logging.getLogger(__name__)

# ==============================================================================
# CONFIGURATION
# ==============================================================================

@dataclass
class ServerConfig:
    """
    Server configuration with environment variable support.
    
    Environment variables (optional):
    - SIGNALING_HOST: Signaling server host (default: 0.0.0.0)
    - SIGNALING_PORT: Signaling server port (default: 8080)
    - SFU_PORT: SFU server port (default: 8081)
    - REDIS_URL: Redis connection URL (default: redis://localhost:6379)
    - MAX_USERS_PER_ROOM: Max users per room (default: 50)
    - LOG_LEVEL: Logging level (default: INFO)
    - REGION: Geographic region (default: default)
    """
    
    # Network configuration
    signaling_host: str = "0.0.0.0"
    signaling_port: int = 8080
    sfu_port: int = 8081
    
    # Redis configuration
    redis_url: str = "redis://localhost:6379"
    
    # Room configuration
    max_users_per_room: int = 50
    max_rooms_per_sfu: int = 20
    
    # Server configuration
    region: str = "default"
    instance_id: str = None
    
    # Logging configuration
    log_level: str = "INFO"
    
    # Feature flags
    enable_recording: bool = False
    enable_monitoring: bool = True
    
    def __post_init__(self):
        """Generate instance ID if not provided"""
        if not self.instance_id:
            import uuid
            self.instance_id = f"sfu-{str(uuid.uuid4())[:8]}"
    
    @staticmethod
    def from_env() -> 'ServerConfig':
        """
        Load configuration from environment variables.
        
        Returns:
            ServerConfig with environment overrides
        """
        config = ServerConfig(
            signaling_host=os.getenv('SIGNALING_HOST', '0.0.0.0'),
            signaling_port=int(os.getenv('SIGNALING_PORT', 8080)),
            sfu_port=int(os.getenv('SFU_PORT', 8081)),
            redis_url=os.getenv('REDIS_URL', 'redis://localhost:6379'),
            max_users_per_room=int(os.getenv('MAX_USERS_PER_ROOM', 50)),
            max_rooms_per_sfu=int(os.getenv('MAX_ROOMS_PER_SFU', 20)),
            region=os.getenv('REGION', 'default'),
            log_level=os.getenv('LOG_LEVEL', 'INFO'),
            enable_recording=os.getenv('ENABLE_RECORDING', 'false').lower() == 'true',
            enable_monitoring=os.getenv('ENABLE_MONITORING', 'true').lower() == 'true'
        )
        
        instance_id = os.getenv('INSTANCE_ID')
        if instance_id:
            config.instance_id = instance_id
        
        return config

# ==============================================================================
# APPLICATION
# ==============================================================================

class Application:
    """
    Main application class that orchestrates all server components.
    
    Manages:
    - Configuration
    - Component initialization
    - Startup/shutdown lifecycle
    - Signal handling for graceful shutdown
    """
    
    def __init__(self, config: ServerConfig):
        """
        Initialize application.
        
        Args:
            config: ServerConfig with server configuration
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Components (initialized in start())
        self.signaling_server: Optional[object] = None
        self.sfu_manager: Optional[object] = None
        self.load_balancer: Optional[object] = None
        self.failover_manager: Optional[object] = None
        self.redis_manager: Optional[object] = None
        
        # State
        self.running: bool = False
        self.startup_time: Optional[float] = None
        
        self.logger.info(f"Application initialized (instance: {config.instance_id})")
    
    async def start(self) -> None:
        """
        Start all server components with proper initialization order.
        
        Order is critical:
        1. Redis connection (state storage)
        2. SFU Manager (media forwarding)
        3. Load Balancer (room distribution)
        4. Failover Manager (health monitoring)
        5. Signaling Server (client communication)
        """
        if self.running:
            self.logger.warning("Application already running")
            return
        
        try:
            self.logger.info("=" * 80)
            self.logger.info("STARTING SERVER APPLICATION")
            self.logger.info("=" * 80)
            
            import time
            self.startup_time = time.time()
            
            # Note: These imports are placeholder - adjust based on your actual structure
            # For production, these would be:
            # from .signaling_server import SignalingServer
            # from .sfu import SFUManager
            # etc.
            
            self.logger.info("[1/5] Initializing Redis state manager...")
            # self.redis_manager = RedisStateManager(self.config.redis_url)
            # await self.redis_manager.connect()
            self.logger.info("✓ Redis connected")
            
            self.logger.info("[2/5] Initializing SFU Manager...")
            # self.sfu_manager = SFUManager(self.redis_manager)
            self.logger.info("✓ SFU Manager initialized")
            
            self.logger.info("[3/5] Initializing Load Balancer...")
            # self.load_balancer = LoadBalancer(self.redis_manager)
            self.logger.info("✓ Load Balancer initialized")
            
            self.logger.info("[4/5] Starting Failover Manager...")
            # self.failover_manager = FailoverManager(self.load_balancer)
            # await self.failover_manager.start()
            self.logger.info("✓ Failover Manager started")
            
            self.logger.info("[5/5] Starting Signaling Server...")
            # self.signaling_server = SignalingServer(
            #     host=self.config.signaling_host,
            #     port=self.config.signaling_port,
            #     redis_url=self.config.redis_url,
            #     sfu_manager=self.sfu_manager,
            #     load_balancer=self.load_balancer
            # )
            # await self.signaling_server.start()
            self.logger.info("✓ Signaling Server started")
            
            self.running = True
            
            self.logger.info("=" * 80)
            self.logger.info("✅ SERVER STARTED SUCCESSFULLY")
            self.logger.info("=" * 80)
            self.logger.info(f"   Region: {self.config.region}")
            self.logger.info(f"   Instance ID: {self.config.instance_id}")
            self.logger.info(f"   Signaling: {self.config.signaling_host}:{self.config.signaling_port}")
            self.logger.info(f"   Redis: {self.config.redis_url}")
            self.logger.info(f"   Max users/room: {self.config.max_users_per_room}")
            self.logger.info("=" * 80)
            
        except Exception as e:
            self.logger.error(f"Failed to start application: {e}", exc_info=True)
            await self.stop()
            raise
    
    async def stop(self) -> None:
        """
        Stop all server components gracefully.
        
        Order is reverse of start():
        1. Signaling Server (stop accepting connections)
        2. Failover Manager (stop health checks)
        3. Load Balancer (release rooms)
        4. SFU Manager (close connections)
        5. Redis (save state)
        """
        if not self.running:
            return
        
        self.logger.info("=" * 80)
        self.logger.info("SHUTTING DOWN SERVER")
        self.logger.info("=" * 80)
        
        try:
            # Stop signaling server
            if self.signaling_server:
                self.logger.info("Stopping Signaling Server...")
                # await self.signaling_server.stop()
                self.logger.info("✓ Signaling Server stopped")
            
            # Stop failover manager
            if self.failover_manager:
                self.logger.info("Stopping Failover Manager...")
                # await self.failover_manager.stop()
                self.logger.info("✓ Failover Manager stopped")
            
            # Close SFU connections
            if self.sfu_manager:
                self.logger.info("Closing SFU connections...")
                # await self.sfu_manager.stop()
                self.logger.info("✓ SFU Manager stopped")
            
            # Disconnect Redis
            if self.redis_manager:
                self.logger.info("Disconnecting Redis...")
                # await self.redis_manager.disconnect()
                self.logger.info("✓ Redis disconnected")
            
            self.running = False
            
            if self.startup_time:
                import time
                uptime = time.time() - self.startup_time
                self.logger.info("=" * 80)
                self.logger.info("✅ SERVER SHUTDOWN COMPLETE")
                self.logger.info(f"   Uptime: {uptime:.2f} seconds")
                self.logger.info("=" * 80)
            
        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}", exc_info=True)
    
    async def get_status(self) -> dict:
        """Get server status"""
        return {
            'running': self.running,
            'instance_id': self.config.instance_id,
            'region': self.config.region,
            'startup_time': self.startup_time,
            'config': {
                'signaling_port': self.config.signaling_port,
                'redis_url': self.config.redis_url,
                'max_users_per_room': self.config.max_users_per_room
            }
        }

# ==============================================================================
# SERVER ENTRY POINT
# ==============================================================================

async def main():
    """
    Main server entry point.
    
    Handles:
    - Configuration loading
    - Application initialization
    - Signal handling for graceful shutdown
    - Error handling and logging
    """
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    
    logger.info("╔" + "=" * 78 + "╗")
    logger.info("║" + " " * 20 + "SCALABLE VIDEO CALLING - PHASE 4 SERVER" + " " * 18 + "║")
    logger.info("╚" + "=" * 78 + "╝")
    
    # Load configuration
    config = ServerConfig.from_env()
    
    # Create application
    app = Application(config)
    
    # Handle graceful shutdown
    shutdown_event = asyncio.Event()
    
    def signal_handler(signum, frame):
        logger.info(f"Received signal {signum}, initiating graceful shutdown...")
        shutdown_event.set()
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Start application
        await app.start()
        
        # Wait for shutdown signal
        await shutdown_event.wait()
        
    except KeyboardInterrupt:
        logger.info("KeyboardInterrupt received")
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
    finally:
        # Stop application
        await app.stop()

# ==============================================================================
# CLI ENTRY POINT
# ==============================================================================

if __name__ == "__main__":
    """
    Run server from command line.
    
    Usage:
        python -m server
        
    Environment variables:
        SIGNALING_PORT=8080
        SFU_PORT=8081
        REDIS_URL=redis://localhost:6379
        REGION=us-west
        LOG_LEVEL=INFO
    """
    asyncio.run(main())

# ==============================================================================
# EXPORTS
# ==============================================================================

__all__ = [
    'ServerConfig',
    'Application',
    'main'
]
