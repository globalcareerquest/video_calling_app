#!/usr/bin/env python3
"""
Start the WebRTC Signaling Server

This script starts the signaling server on port 8080 for peer-to-peer WebRTC connections.
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def main():
    """Start the signaling server"""
    try:
        from server.signaling_server import SignalingServer
        
        # Create signaling server
        server = SignalingServer(
            host="0.0.0.0",
            port=8080
        )
        
        # Start server
        await server.start()
        
        logger.info("=" * 60)
        logger.info("Signaling Server Started Successfully!")
        logger.info("=" * 60)
        logger.info(f"Server running on: http://0.0.0.0:8080")
        logger.info(f"WebSocket endpoint: ws://0.0.0.0:8080/socket.io/")
        logger.info("=" * 60)
        logger.info("Press Ctrl+C to stop the server")
        logger.info("=" * 60)
        
        # Keep running
        try:
            await asyncio.Event().wait()  # Wait indefinitely
        except KeyboardInterrupt:
            logger.info("\nShutting down server...")
            await server.stop()
            logger.info("Server stopped")
            
    except ImportError as e:
        logger.error(f"Failed to import signaling server: {e}")
        logger.error("Make sure all dependencies are installed:")
        logger.error("  pip install aiohttp python-socketio aioredis aiortc")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Failed to start server: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("\nServer stopped by user")
        sys.exit(0)

