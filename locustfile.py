"""
Load testing scenarios for Scalable Video Calling System
Uses Locust to simulate concurrent users and measure performance
Run with: locust -f locustfile.py --host=http://localhost:8000
"""

from locust import HttpUser, TaskSet, task, between, events
from locust.contrib.statistics import StatsEntry
import time
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class VideoCallTasks(TaskSet):
    """Task set simulating video call user behavior"""

    @task(3)
    def health_check(self):
        """Health check endpoint - lightweight"""
        self.client.get("/health", name="/health")

    @task(2)
    def create_room(self):
        """Create a new video call room"""
        room_data = {
            "room_id": f"room_{int(time.time())}_{int(time.time() * 1000) % 1000}",
            "max_participants": 10,
            "enable_recording": False
        }
        self.client.post(
            "/api/rooms",
            json=room_data,
            name="/api/rooms",
            headers={"Content-Type": "application/json"}
        )

    @task(2)
    def join_room(self):
        """Join an existing room"""
        room_data = {
            "room_id": "test_room_001",
            "participant_id": f"user_{int(time.time() * 1000) % 10000}",
            "device_type": "web"
        }
        self.client.post(
            "/api/rooms/join",
            json=room_data,
            name="/api/rooms/join",
            headers={"Content-Type": "application/json"}
        )

    @task(1)
    def get_room_status(self):
        """Get status of a room"""
        self.client.get(
            "/api/rooms/test_room_001/status",
            name="/api/rooms/{room_id}/status"
        )

    @task(1)
    def send_signal(self):
        """Send signaling message"""
        signal_data = {
            "type": "offer",
            "from": "participant_1",
            "to": "participant_2",
            "data": {"sdp": "mock_sdp_data"}
        }
        self.client.post(
            "/api/signal",
            json=signal_data,
            name="/api/signal",
            headers={"Content-Type": "application/json"}
        )

    @task(1)
    def get_metrics(self):
        """Retrieve performance metrics"""
        self.client.get("/metrics", name="/metrics")

    @task(2)
    def bandwidth_estimate(self):
        """Estimate bandwidth (simulating WebRTC probing)"""
        probe_data = {
            "participant_id": "user_123",
            "probe_size_bytes": 1000,
            "timestamp": int(time.time() * 1000)
        }
        self.client.post(
            "/api/bandwidth/estimate",
            json=probe_data,
            name="/api/bandwidth/estimate",
            headers={"Content-Type": "application/json"}
        )

    def on_start(self):
        """Called when a user starts"""
        logger.info(f"User {self.client.env.stats} started")

    def on_stop(self):
        """Called when a user stops"""
        logger.info("User stopped")


class VideoCallUser(HttpUser):
    """Simulates a video call application user"""
    
    tasks = [VideoCallTasks]
    wait_time = between(1, 3)  # Wait 1-3 seconds between tasks


class LightLoadUser(HttpUser):
    """Simulates light load - basic health checks"""
    
    class LightTasks(TaskSet):
        @task
        def health_check(self):
            self.client.get("/health")

        @task
        def metrics(self):
            self.client.get("/metrics")

    tasks = [LightTasks]
    wait_time = between(5, 10)


class HeavyLoadUser(HttpUser):
    """Simulates heavy load - intensive operations"""
    
    class HeavyTasks(TaskSet):
        @task(5)
        def create_room(self):
            room_data = {
                "room_id": f"heavy_room_{int(time.time() * 1000)}",
                "max_participants": 50,
                "enable_recording": True
            }
            self.client.post(
                "/api/rooms",
                json=room_data,
                headers={"Content-Type": "application/json"}
            )

        @task(5)
        def bandwidth_estimate(self):
            probe_data = {
                "participant_id": f"heavy_user_{int(time.time() * 1000) % 1000}",
                "probe_size_bytes": 5000,  # Larger probes
                "timestamp": int(time.time() * 1000)
            }
            self.client.post(
                "/api/bandwidth/estimate",
                json=probe_data,
                headers={"Content-Type": "application/json"}
            )

        @task(3)
        def send_signal(self):
            signal_data = {
                "type": "answer",
                "from": f"user_{int(time.time() * 1000) % 100}",
                "to": f"user_{(int(time.time() * 1000) + 1) % 100}",
                "data": {"sdp": "mock_heavy_sdp"}
            }
            self.client.post(
                "/api/signal",
                json=signal_data,
                headers={"Content-Type": "application/json"}
            )

    tasks = [HeavyTasks]
    wait_time = between(0.5, 2)  # Faster requests for heavy load


# ============ Event Listeners for Custom Metrics ============

@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Called when test starts"""
    logger.info("=" * 70)
    logger.info("PERFORMANCE TEST STARTED")
    logger.info(f"Timestamp: {datetime.now().isoformat()}")
    logger.info("=" * 70)
    print("\n[TEST START] Load testing initiated\n")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Called when test stops - print final statistics"""
    logger.info("=" * 70)
    logger.info("PERFORMANCE TEST COMPLETED")
    logger.info(f"Timestamp: {datetime.now().isoformat()}")
    logger.info("=" * 70)
    
    # Print summary statistics
    print("\n" + "=" * 70)
    print("PERFORMANCE TEST SUMMARY")
    print("=" * 70)
    print(f"\nTotal Requests: {environment.stats.total.num_requests}")
    print(f"Total Failures: {environment.stats.total.num_failures}")
    print(f"Success Rate: {(1 - environment.stats.total.fail_ratio) * 100:.2f}%")
    print(f"\nAverage Response Time: {environment.stats.total.avg_response_time:.2f}ms")
    print(f"Median Response Time: {environment.stats.total.median_response_time:.2f}ms")
    print(f"Min Response Time: {environment.stats.total.min_response_time:.2f}ms")
    print(f"Max Response Time: {environment.stats.total.max_response_time:.2f}ms")
    print(f"\nAverage Content Size: {environment.stats.total.avg_content_length:.2f} bytes")
    print(f"Total Content Size: {environment.stats.total.total_content_length} bytes")
    print("=" * 70 + "\n")


@events.request.add_listener
def on_request(request_type, name, response_time, response_length, response, context, exception, **kwargs):
    """Called for each request - log slow responses"""
    if response_time > 1000:  # Log requests slower than 1 second
        logger.warning(f"SLOW REQUEST: {name} took {response_time}ms")


# ============ Test Scenarios ============
"""
Run different scenarios with:

1. BASELINE TEST (normal load):
   locust -f locustfile.py -u 10 -r 2 -t 60s --host=http://localhost:8000

2. STRESS TEST (heavy load):
   locust -f locustfile.py -u 100 -r 5 -t 120s --host=http://localhost:8000

3. SPIKE TEST (sudden spike):
   locust -f locustfile.py -u 500 -r 50 -t 30s --host=http://localhost:8000

4. SUSTAINED TEST (long duration):
   locust -f locustfile.py -u 50 -r 3 -t 600s --host=http://localhost:8000

5. MIXED LOAD (with web UI):
   locust -f locustfile.py --host=http://localhost:8000
   Then open: http://localhost:8089

Parameters:
  -u (users): Number of concurrent users
  -r (spawn-rate): Users to spawn per second
  -t (time): Test duration (e.g., 60s, 10m)
  --host: Target server URL
"""
