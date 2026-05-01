# 🚀 IMMEDIATE ACTION PLAN - Load Testing & Performance Validation
## 🐍 Python-Only Approach (No External Tools Needed!)

**Priority**: CRITICAL  
**Timeline**: Next 4-6 weeks  
**Goal**: Validate your system under real load and measure actual performance  
**Tools**: **100% Python** - Locust, pytest, pytest-benchmark, profiling tools

---

## 🎯 WHY PYTHON-ONLY APPROACH?

### ✅ **Advantages**

1. **Already Installed**: 
   - ✅ Locust is in your `requirements.txt`
   - ✅ pytest is already installed
   - ✅ pytest-benchmark is already installed
   - ✅ No additional setup needed!

2. **No Setup Time**: 
   - ❌ No need to install k6 (requires Node.js)
   - ❌ No need to install JMeter (Java-based, complex setup)
   - ✅ Start testing immediately!

3. **Familiar & Customizable**: 
   - ✅ All Python code - easy to understand and modify
   - ✅ Integrates with your existing Python codebase
   - ✅ Can use any Python library (aiohttp, asyncio, etc.)

4. **Powerful & Scalable**: 
   - ✅ Locust can handle 1000+ concurrent users
   - ✅ Distributed testing support (multiple machines)
   - ✅ Web UI for real-time monitoring
   - ✅ CSV/JSON export for analysis

5. **Integrated Testing**: 
   - ✅ pytest-benchmark for performance benchmarks
   - ✅ cProfile for CPU profiling
   - ✅ memory_profiler for memory analysis
   - ✅ All in one Python ecosystem

### 📊 **Tool Comparison**

| Feature | k6 | JMeter | **Locust (Python)** |
|---------|----|----|---------------------|
| Setup Time | Medium | High | ✅ **Low (Already installed)** |
| Learning Curve | Medium | High | ✅ **Low (Python)** |
| Customization | JavaScript | Java/Groovy | ✅ **Python (Easy)** |
| Web UI | ❌ | ✅ | ✅ **Yes** |
| Distributed | ✅ | ✅ | ✅ **Yes** |
| Integration | Medium | Medium | ✅ **Excellent (pytest)** |

**Verdict**: Python-only approach is **faster, easier, and more integrated** with your existing codebase!

---

## 📋 WEEK 0: Pre-Setup & Container Verification
### ⚠️ **CRITICAL: Do This BEFORE Week 1!**

**Goal**: Ensure all containers are running and services are healthy before starting load tests

---

### Day 1: Start Docker Containers

#### Step 1: Verify Docker is Running

```bash
# Check Docker is installed and running
docker --version
docker-compose --version

# Check Docker daemon is running
docker ps
```

#### Step 2: Build and Start Containers

```bash
# Navigate to project directory
cd C:\Users\RITAM JASH\Scalable_Video_Calling_App

# Build Docker images (first time only, or after code changes)
docker-compose build

# Start all services
docker-compose up -d

# Check container status
docker-compose ps
```

**Expected Output**:
```
NAME                      STATUS              PORTS
video-calling-app         Up (healthy)        0.0.0.0:8000->8000/tcp, 0.0.0.0:8888->8888/tcp
video-calling-redis       Up (healthy)        6379/tcp
video-calling-postgres    Up (healthy)        0.0.0.0:5432->5432/tcp
```

#### Step 3: View Container Logs

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f app
docker-compose logs -f redis
docker-compose logs -f postgres

# Check for errors
docker-compose logs app | grep -i error
docker-compose logs app | grep -i exception
```

---

### Day 2: Verify Services Are Running Properly

#### Step 1: Health Check Script

**Create**: `scripts/verify_services.py`

```python
"""
Service Verification Script
Checks that all services are running and healthy
"""
import asyncio
import aiohttp
import sys
from datetime import datetime

class ServiceVerifier:
    def __init__(self):
        self.results = {}
    
    async def check_http_service(self, name, url, timeout=5):
        """Check HTTP service health"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=timeout) as resp:
                    status = resp.status
                    if status == 200:
                        data = await resp.json() if resp.content_type == 'application/json' else await resp.text()
                        self.results[name] = {
                            'status': '✅ HEALTHY',
                            'http_status': status,
                            'response': data
                        }
                        return True
                    else:
                        self.results[name] = {
                            'status': '❌ UNHEALTHY',
                            'http_status': status,
                            'error': f'HTTP {status}'
                        }
                        return False
        except asyncio.TimeoutError:
            self.results[name] = {
                'status': '❌ TIMEOUT',
                'error': f'Connection timeout after {timeout}s'
            }
            return False
        except Exception as e:
            self.results[name] = {
                'status': '❌ ERROR',
                'error': str(e)
            }
            return False
    
    async def check_redis(self):
        """Check Redis connection"""
        try:
            import redis
            r = redis.Redis(host='localhost', port=6379, db=0, socket_connect_timeout=5)
            r.ping()
            self.results['Redis'] = {
                'status': '✅ HEALTHY',
                'info': r.info('server')
            }
            return True
        except Exception as e:
            self.results['Redis'] = {
                'status': '❌ ERROR',
                'error': str(e)
            }
            return False
    
    async def check_postgres(self):
        """Check PostgreSQL connection"""
        try:
            import psycopg2
            conn = psycopg2.connect(
                host='localhost',
                port=5432,
                user='postgres',
                password='postgres',
                database='video_calling',
                connect_timeout=5
            )
            cursor = conn.cursor()
            cursor.execute('SELECT version();')
            version = cursor.fetchone()
            cursor.close()
            conn.close()
            self.results['PostgreSQL'] = {
                'status': '✅ HEALTHY',
                'version': version[0] if version else 'Unknown'
            }
            return True
        except ImportError:
            self.results['PostgreSQL'] = {
                'status': '⚠️ SKIPPED',
                'error': 'psycopg2 not installed (optional)'
            }
            return None
        except Exception as e:
            self.results['PostgreSQL'] = {
                'status': '❌ ERROR',
                'error': str(e)
            }
            return False
    
    async def run_all_checks(self):
        """Run all service checks"""
        print("=" * 60)
        print("SERVICE VERIFICATION")
        print("=" * 60)
        print(f"Timestamp: {datetime.now().isoformat()}\n")
        
        # Check main application
        print("Checking Main Application...")
        await self.check_http_service('Main App', 'http://localhost:8000/health')
        
        # Check metrics endpoint
        print("Checking Metrics Endpoint...")
        await self.check_http_service('Metrics', 'http://localhost:8888/metrics', timeout=5)
        
        # Check Redis
        print("Checking Redis...")
        await self.check_redis()
        
        # Check PostgreSQL (optional)
        print("Checking PostgreSQL...")
        await self.check_postgres()
        
        # Print results
        print("\n" + "=" * 60)
        print("VERIFICATION RESULTS")
        print("=" * 60)
        
        all_healthy = True
        for service, result in self.results.items():
            status = result['status']
            print(f"{service:20} {status}")
            if 'error' in result:
                print(f"  └─ Error: {result['error']}")
            if status.startswith('❌'):
                all_healthy = False
        
        print("\n" + "=" * 60)
        if all_healthy:
            print("✅ ALL SERVICES HEALTHY - Ready for Week 1!")
        else:
            print("❌ SOME SERVICES UNHEALTHY - Fix issues before proceeding")
        print("=" * 60)
        
        return all_healthy

async def main():
    verifier = ServiceVerifier()
    success = await verifier.run_all_checks()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
```

#### Step 2: Run Verification

```bash
# Install required packages (if not already installed)
pip install aiohttp redis psycopg2-binary

# Run verification script
python scripts/verify_services.py
```

**Expected Output**:
```
============================================================
SERVICE VERIFICATION
============================================================
Timestamp: 2026-01-03T10:00:00

Checking Main Application...
Checking Metrics Endpoint...
Checking Redis...
Checking PostgreSQL...

============================================================
VERIFICATION RESULTS
============================================================
Main App            ✅ HEALTHY
Metrics             ✅ HEALTHY
Redis               ✅ HEALTHY
PostgreSQL          ✅ HEALTHY

============================================================
✅ ALL SERVICES HEALTHY - Ready for Week 1!
============================================================
```

#### Step 3: Manual Health Checks

```bash
# Test main application health endpoint
curl http://localhost:8000/health
# Or in PowerShell:
Invoke-WebRequest -Uri http://localhost:8000/health

# Test metrics endpoint
curl http://localhost:8888/metrics

# Test Redis (if redis-cli is installed)
docker exec -it video-calling-redis redis-cli ping
# Should return: PONG

# Test PostgreSQL
docker exec -it video-calling-postgres psql -U postgres -d video_calling -c "SELECT version();"
```

---

### Day 3: Test Basic Functionality

#### Step 1: Test API Endpoints

**Create**: `scripts/test_basic_endpoints.py`

```python
"""
Test basic API endpoints to ensure functionality
"""
import asyncio
import aiohttp
import json

async def test_endpoints():
    """Test basic API endpoints"""
    base_url = 'http://localhost:8000'
    
    tests = [
        ('GET', '/health', None),
        ('GET', '/metrics', None),
        ('POST', '/api/rooms', {
            'room_id': 'test_room_001',
            'max_participants': 10,
            'enable_recording': False
        }),
    ]
    
    async with aiohttp.ClientSession() as session:
        for method, endpoint, data in tests:
            url = f"{base_url}{endpoint}"
            try:
                if method == 'GET':
                    async with session.get(url, timeout=5) as resp:
                        status = resp.status
                        result = await resp.text()
                        print(f"✅ {method} {endpoint}: {status}")
                        if status != 200:
                            print(f"   Response: {result[:100]}")
                elif method == 'POST':
                    async with session.post(
                        url,
                        json=data,
                        timeout=5
                    ) as resp:
                        status = resp.status
                        result = await resp.text()
                        print(f"✅ {method} {endpoint}: {status}")
                        if status not in [200, 201]:
                            print(f"   Response: {result[:100]}")
            except Exception as e:
                print(f"❌ {method} {endpoint}: ERROR - {e}")

if __name__ == "__main__":
    asyncio.run(test_endpoints())
```

**Run**:
```bash
python scripts/test_basic_endpoints.py
```

#### Step 2: Check Container Resources

```bash
# Check container resource usage
docker stats --no-stream

# Check specific container
docker stats video-calling-app --no-stream
```

**Expected**: Containers should be using minimal resources when idle.

#### Step 3: Verify Network Connectivity

```bash
# Check if containers can communicate
docker exec -it video-calling-app ping -c 3 redis
docker exec -it video-calling-app ping -c 3 postgres

# Check network
docker network inspect scalable_video_calling_app_video-calling-network
```

---

### Day 4: Performance Baseline

#### Step 1: Record Baseline Metrics

**Create**: `scripts/baseline_metrics.py`

```python
"""
Record baseline performance metrics before load testing
"""
import asyncio
import aiohttp
import time
import psutil
import os

async def get_baseline_metrics():
    """Get baseline metrics from idle system"""
    print("Collecting baseline metrics (30 seconds)...")
    
    # Get process info
    process = psutil.Process(os.getpid())
    
    # Test health endpoint response time
    latencies = []
    async with aiohttp.ClientSession() as session:
        for _ in range(10):
            start = time.time()
            async with session.get('http://localhost:8000/health', timeout=5) as resp:
                await resp.read()
            latencies.append((time.time() - start) * 1000)
            await asyncio.sleep(1)
    
    avg_latency = sum(latencies) / len(latencies)
    
    # Get system metrics
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    
    print("\n=== BASELINE METRICS ===")
    print(f"Health Endpoint Avg Latency: {avg_latency:.2f}ms")
    print(f"System CPU Usage: {cpu_percent:.1f}%")
    print(f"System Memory Usage: {memory.percent:.1f}%")
    print(f"Available Memory: {memory.available / 1024 / 1024 / 1024:.2f} GB")
    
    # Save to file
    with open('baseline_metrics.txt', 'w') as f:
        f.write(f"Baseline Metrics - {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Health Endpoint Avg Latency: {avg_latency:.2f}ms\n")
        f.write(f"System CPU Usage: {cpu_percent:.1f}%\n")
        f.write(f"System Memory Usage: {memory.percent:.1f}%\n")
        f.write(f"Available Memory: {memory.available / 1024 / 1024 / 1024:.2f} GB\n")
    
    print("\n✅ Baseline metrics saved to baseline_metrics.txt")

if __name__ == "__main__":
    asyncio.run(get_baseline_metrics())
```

**Run**:
```bash
python scripts/baseline_metrics.py
```

---

### Day 5: Final Verification Checklist

**Complete this checklist before starting Week 1**:

- [ ] **Docker containers are running**
  ```bash
  docker-compose ps
  # All containers should show "Up (healthy)"
  ```

- [ ] **Health endpoints respond**
  ```bash
  curl http://localhost:8000/health
  # Should return 200 OK
  ```

- [ ] **Redis is accessible**
  ```bash
  docker exec -it video-calling-redis redis-cli ping
  # Should return: PONG
  ```

- [ ] **PostgreSQL is accessible** (if enabled)
  ```bash
  docker exec -it video-calling-postgres psql -U postgres -c "SELECT 1;"
  # Should return: 1
  ```

- [ ] **No errors in logs**
  ```bash
  docker-compose logs app | grep -i error
  # Should be minimal or empty
  ```

- [ ] **Baseline metrics recorded**
  ```bash
  cat baseline_metrics.txt
  # Should show baseline performance
  ```

- [ ] **Network connectivity verified**
  ```bash
  python scripts/verify_services.py
  # All services should be healthy
  ```

- [ ] **API endpoints working**
  ```bash
  python scripts/test_basic_endpoints.py
  # All endpoints should return success
  ```

---

## ✅ WEEK 0 COMPLETE - Ready for Week 1!

Once all checks pass, you're ready to proceed to **Week 1: Load Testing Infrastructure Setup**.

**If any checks fail**:
1. Check container logs: `docker-compose logs <service-name>`
2. Restart containers: `docker-compose restart`
3. Rebuild if needed: `docker-compose up -d --build`
4. Check Docker resources: `docker system df`

---

## 📋 WEEK 1: Load Testing Infrastructure Setup

### Day 1-2: Verify & Install Python Tools

```bash
# 1. Verify Locust is installed (should already be in requirements.txt)
pip install locust
locust --version

# 2. Verify pytest-benchmark (should already be installed)
pip install pytest-benchmark
pytest --benchmark-only --help

# 3. Install profiling tools (if not already installed)
pip install memory-profiler psutil py-spy

# 4. Install additional testing libraries
pip install opencv-python scikit-image  # For video quality metrics
```

**Verify everything works**:
```bash
# Test Locust
locust --help

# Test pytest-benchmark
pytest tests/test_performance_benchmarks.py --benchmark-only -v
```

### Day 3-4: Enhance Locust Load Test

**Update**: `locustfile.py` (already exists, enhance it)

Add more comprehensive test scenarios:

```python
# Add to your existing locustfile.py

from locust import HttpUser, task, between, events
import json
import time

class VideoCallUser(HttpUser):
    """Enhanced video call user with comprehensive testing"""
    wait_time = between(1, 3)
    
    @task(3)
    def health_check(self):
        """Health check - most frequent"""
        with self.client.get("/health", catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Health check failed: {response.status_code}")
    
    @task(2)
    def create_room(self):
        """Create a new room"""
        room_data = {
            "room_id": f"room_{int(time.time())}_{self.environment.runner.user_count}",
            "max_participants": 10,
            "enable_recording": False
        }
        with self.client.post(
            "/api/rooms",
            json=room_data,
            catch_response=True,
            name="/api/rooms [POST]"
        ) as response:
            if response.status_code in [200, 201]:
                response.success()
            else:
                response.failure(f"Room creation failed: {response.status_code}")
    
    @task(2)
    def join_room(self):
        """Join an existing room"""
        room_data = {
            "room_id": "test_room_001",
            "participant_id": f"user_{int(time.time() * 1000) % 10000}",
            "device_type": "web"
        }
        with self.client.post(
            "/api/rooms/join",
            json=room_data,
            catch_response=True,
            name="/api/rooms/join [POST]"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Join failed: {response.status_code}")
    
    @task(1)
    def get_room_status(self):
        """Get room status"""
        with self.client.get(
            "/api/rooms/test_room_001/status",
            catch_response=True,
            name="/api/rooms/{room_id}/status [GET]"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status check failed: {response.status_code}")
    
    @task(1)
    def send_signal(self):
        """Send WebRTC signaling message"""
        signal_data = {
            "type": "offer",
            "from": f"participant_{self.environment.runner.user_count}",
            "to": "participant_2",
            "data": {"sdp": "mock_sdp_data"}
        }
        with self.client.post(
            "/api/signal",
            json=signal_data,
            catch_response=True,
            name="/api/signal [POST]"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Signal failed: {response.status_code}")
    
    @task(1)
    def get_metrics(self):
        """Retrieve performance metrics"""
        with self.client.get("/metrics", catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Metrics failed: {response.status_code}")
```

### Day 5: Run First Locust Load Test

```bash
# Terminal 1: Start your server
python main.py

# Terminal 2: Run Locust with 10 users
locust -f locustfile.py --host=http://localhost:8080 --users 10 --spawn-rate 2 --run-time 60s --headless

# Or use web UI (better for first time):
locust -f locustfile.py --host=http://localhost:8080
# Then open browser: http://localhost:8089
# Enter: 10 users, 2 spawn rate, click "Start"
```

**Capture Results**:
- Response times (shown in Locust UI)
- Request rates (RPS in Locust)
- Error rates (Failures tab)
- CPU/Memory usage (use Task Manager on Windows)

**Save results**:
```bash
# Run with CSV output
locust -f locustfile.py --host=http://localhost:8080 --users 10 --spawn-rate 2 --run-time 60s --headless --csv=results_10_users
```

---

## 📋 WEEK 2: Scale Testing (10 → 50 → 100 users)

### Day 1-2: 50 Concurrent Users Test with Profiling

**Create profiling script**: `scripts/profile_load_test.py`

```python
import subprocess
import sys
import time
import psutil
import os
from datetime import datetime

def monitor_resources(pid, duration=300, interval=1):
    """Monitor CPU and memory usage during load test"""
    process = psutil.Process(pid)
    metrics = []
    
    start_time = time.time()
    while time.time() - start_time < duration:
        cpu_percent = process.cpu_percent(interval=interval)
        memory_info = process.memory_info()
        memory_mb = memory_info.rss / 1024 / 1024
        
        metrics.append({
            'timestamp': datetime.now().isoformat(),
            'cpu_percent': cpu_percent,
            'memory_mb': memory_mb
        })
        
        print(f"CPU: {cpu_percent:.1f}%, Memory: {memory_mb:.1f} MB")
        time.sleep(interval)
    
    return metrics

if __name__ == "__main__":
    # Get server process PID
    server_pid = int(sys.argv[1]) if len(sys.argv) > 1 else os.getpid()
    duration = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    
    print(f"Monitoring process {server_pid} for {duration} seconds...")
    metrics = monitor_resources(server_pid, duration)
    
    # Calculate averages
    avg_cpu = sum(m['cpu_percent'] for m in metrics) / len(metrics)
    avg_memory = sum(m['memory_mb'] for m in metrics) / len(metrics)
    max_cpu = max(m['cpu_percent'] for m in metrics)
    max_memory = max(m['memory_mb'] for m in metrics)
    
    print(f"\n=== Results ===")
    print(f"Avg CPU: {avg_cpu:.1f}%")
    print(f"Max CPU: {max_cpu:.1f}%")
    print(f"Avg Memory: {avg_memory:.1f} MB")
    print(f"Max Memory: {max_memory:.1f} MB")
```

**Run 50-user test with profiling**:
```bash
# Terminal 1: Start server and get PID
python main.py &
SERVER_PID=$!

# Terminal 2: Start resource monitoring
python scripts/profile_load_test.py $SERVER_PID 300 > profile_50_users.txt &

# Terminal 3: Run Locust load test
locust -f locustfile.py --host=http://localhost:8080 --users 50 --spawn-rate 5 --run-time 300s --headless --csv=results_50_users

# Windows PowerShell alternative:
# Terminal 1: Start server
python main.py
# Note the process ID from Task Manager

# Terminal 2: Run monitoring (in another PowerShell)
python scripts/profile_load_test.py <PID> 300

# Terminal 3: Run Locust
locust -f locustfile.py --host=http://localhost:8080 --users 50 --spawn-rate 5 --run-time 300s --headless --csv=results_50_users
```

**Measure**:
- [ ] CPU usage (should be < 80%)
- [ ] Memory usage (should be < 2GB for 50 users)
- [ ] Response times (check Locust CSV: p95 < 500ms)
- [ ] Error rate (check Locust failures: < 1%)

### Day 3-4: 100 Concurrent Users Test

**Run 100-user test**:
```bash
# Run Locust with 100 users
locust -f locustfile.py --host=http://localhost:8080 --users 100 --spawn-rate 10 --run-time 300s --headless --csv=results_100_users

# With resource monitoring
python scripts/profile_load_test.py <SERVER_PID> 300 > profile_100_users.txt &
locust -f locustfile.py --host=http://localhost:8080 --users 100 --spawn-rate 10 --run-time 300s --headless --csv=results_100_users
```

**Analyze results**:
```python
# Script: analyze_locust_results.py
import csv
import json

def analyze_locust_csv(csv_file):
    """Analyze Locust CSV results"""
    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        data = list(reader)
    
    # Get aggregate stats
    for row in data:
        if row['Type'] == 'Aggregated':
            print(f"Total Requests: {row['Request Count']}")
            print(f"Failures: {row['Failure Count']}")
            print(f"Failure Rate: {float(row['Failure Count']) / float(row['Request Count']) * 100:.2f}%")
            print(f"Avg Response Time: {row['Average Response Time']}ms")
            print(f"Min Response Time: {row['Min Response Time']}ms")
            print(f"Max Response Time: {row['Max Response Time']}ms")
            print(f"Median Response Time: {row['Median Response Time']}ms")
            print(f"95th percentile: {row['95%']}ms")
            print(f"99th percentile: {row['99%']}ms")
            print(f"Requests/sec: {row['Requests/s']}")

# Usage
analyze_locust_csv('results_100_users_stats.csv')
```

**Compare results**:
- Compare CPU/memory vs 50 users
- Check for bottlenecks
- Identify failure points

### Day 5: Profiling Analysis with pytest-benchmark

**Use pytest-benchmark for detailed performance analysis**:

```bash
# Run performance benchmarks
pytest tests/test_performance_benchmarks.py --benchmark-only --benchmark-json=benchmark_results.json -v

# Compare with previous run
pytest tests/test_performance_benchmarks.py --benchmark-only --benchmark-compare=benchmark_results.json -v
```

**Create profiling script**: `scripts/analyze_performance.py`

```python
import json
import pstats
import cProfile
from memory_profiler import profile
import psutil
import os

def analyze_cpu_profile(profile_file):
    """Analyze CPU profiling data"""
    stats = pstats.Stats(profile_file)
    print("=== Top 20 Functions by Cumulative Time ===")
    stats.sort_stats('cumulative').print_stats(20)
    
    print("\n=== Top 20 Functions by Total Time ===")
    stats.sort_stats('tottime').print_stats(20)

def analyze_memory_usage():
    """Analyze current memory usage"""
    process = psutil.Process(os.getpid())
    memory_info = process.memory_info()
    
    print(f"=== Memory Usage ===")
    print(f"RSS (Resident Set Size): {memory_info.rss / 1024 / 1024:.2f} MB")
    print(f"VMS (Virtual Memory Size): {memory_info.vms / 1024 / 1024:.2f} MB")
    print(f"Percent: {process.memory_percent():.2f}%")

def analyze_benchmark_results(json_file):
    """Analyze pytest-benchmark results"""
    with open(json_file, 'r') as f:
        data = json.load(f)
    
    print("=== Benchmark Results ===")
    for benchmark in data['benchmarks']:
        name = benchmark['name']
        mean = benchmark['stats']['mean']
        stddev = benchmark['stats']['stddev']
        min_time = benchmark['stats']['min']
        max_time = benchmark['stats']['max']
        
        print(f"\n{name}:")
        print(f"  Mean: {mean*1000:.2f}ms")
        print(f"  StdDev: {stddev*1000:.2f}ms")
        print(f"  Min: {min_time*1000:.2f}ms")
        print(f"  Max: {max_time*1000:.2f}ms")

# Usage
if __name__ == "__main__":
    # Analyze CPU profile (if created with cProfile)
    # analyze_cpu_profile('profile_50_users.prof')
    
    # Analyze memory
    analyze_memory_usage()
    
    # Analyze benchmarks
    # analyze_benchmark_results('benchmark_results.json')
```

**Document findings**:
- [ ] Bottlenecks identified (from Locust + profiling)
- [ ] Memory leaks (if any - check memory growth over time)
- [ ] CPU hotspots (from cProfile/pstats)
- [ ] Optimization opportunities (slow endpoints, inefficient code)

---

## 📋 WEEK 3: Network Performance Testing

### Day 1-2: Python-Based Network Simulation

**Option 1: Python Network Simulation (Recommended - No External Tools)**

Create a Python-based network simulator that can inject delays and simulate packet loss:

**File**: `tests/network_simulator.py`

```python
import asyncio
import random
import time
from typing import Optional

class NetworkSimulator:
    """Simulate network conditions: latency, packet loss, bandwidth"""
    
    def __init__(self, latency_ms: float = 0, packet_loss_rate: float = 0.0, bandwidth_mbps: Optional[float] = None):
        self.latency_ms = latency_ms
        self.packet_loss_rate = packet_loss_rate
        self.bandwidth_mbps = bandwidth_mbps
        self.enabled = True
    
    async def simulate_request(self, request_func, *args, **kwargs):
        """Simulate a network request with impairments"""
        if not self.enabled:
            return await request_func(*args, **kwargs)
        
        # Simulate packet loss
        if random.random() < self.packet_loss_rate:
            raise ConnectionError("Packet lost (simulated)")
        
        # Simulate latency
        if self.latency_ms > 0:
            await asyncio.sleep(self.latency_ms / 1000.0)
        
        # Simulate bandwidth throttling (if needed)
        if self.bandwidth_mbps:
            # Calculate delay based on data size and bandwidth
            # This is simplified - actual implementation would track data size
            pass
        
        # Execute actual request
        return await request_func(*args, **kwargs)
    
    def set_latency(self, latency_ms: float):
        """Update latency"""
        self.latency_ms = latency_ms
    
    def set_packet_loss(self, loss_rate: float):
        """Update packet loss rate (0.0 to 1.0)"""
        self.packet_loss_rate = loss_rate
    
    def enable(self):
        """Enable network simulation"""
        self.enabled = True
    
    def disable(self):
        """Disable network simulation"""
        self.enabled = False

# Global simulator instance
network_sim = NetworkSimulator()
```

**Option 2: External Tool (Optional - Only if needed)**

If you need more advanced network simulation, you can optionally use:
- **Clumsy** (Windows): https://jagt.github.io/clumsy/ - Simple GUI tool
- **tc** (Linux): Built-in traffic control

But Python simulation should be sufficient for most testing needs!

### Day 3: Packet Loss Testing with Python Simulator

**Test Scenarios**:
1. 0% loss (baseline)
2. 5% loss
3. 10% loss
4. 20% loss

**Measure**:
- [ ] Connection success rate
- [ ] Audio/video quality degradation
- [ ] Recovery time
- [ ] User experience impact

**Script**: `tests/network_packet_loss_test.py`

```python
import asyncio
import aiohttp
import time
from tests.network_simulator import network_sim

async def test_connection_with_loss(loss_rate, duration=60):
    """Test connection with simulated packet loss"""
    # Configure network simulator
    network_sim.set_packet_loss(loss_rate / 100.0)  # Convert percentage to rate
    network_sim.enable()
    
    start_time = time.time()
    success_count = 0
    failure_count = 0
    total_requests = 0
    
    async def make_request():
        """Make a request through network simulator"""
        async with aiohttp.ClientSession() as session:
            return await network_sim.simulate_request(
                session.get,
                'http://localhost:8080/health',
                timeout=5
            )
    
    while time.time() - start_time < duration:
        try:
            total_requests += 1
            resp = await make_request()
            if resp.status == 200:
                success_count += 1
            else:
                failure_count += 1
        except ConnectionError as e:
            # Expected packet loss
            failure_count += 1
        except Exception as e:
            # Other errors
            failure_count += 1
            print(f"Unexpected error: {e}")
        
        await asyncio.sleep(1)
    
    success_rate = (success_count / total_requests * 100) if total_requests > 0 else 0
    actual_loss_rate = (failure_count / total_requests * 100) if total_requests > 0 else 0
    
    print(f"\n=== Packet Loss Test Results ===")
    print(f"Configured Loss Rate: {loss_rate}%")
    print(f"Total Requests: {total_requests}")
    print(f"Successful: {success_count}")
    print(f"Failed (lost): {failure_count}")
    print(f"Success Rate: {success_rate:.2f}%")
    print(f"Actual Loss Rate: {actual_loss_rate:.2f}%")
    
    return success_rate

async def run_all_tests():
    """Run tests with different loss rates"""
    results = {}
    for loss in [0, 5, 10, 20]:
        print(f"\n{'='*50}")
        print(f"Testing with {loss}% packet loss...")
        print(f"{'='*50}")
        success_rate = await test_connection_with_loss(loss, duration=60)
        results[loss] = success_rate
        await asyncio.sleep(5)  # Wait between tests
    
    print(f"\n{'='*50}")
    print("=== Summary ===")
    print(f"{'='*50}")
    for loss_rate, success_rate in results.items():
        print(f"{loss_rate}% loss: {success_rate:.2f}% success rate")
    
    return results

# Run tests
if __name__ == "__main__":
    asyncio.run(run_all_tests())
```

### Day 4: Latency Testing with Network Simulation

**Measure**:
- [ ] End-to-end latency (baseline)
- [ ] Latency with network simulation (50ms, 100ms, 200ms)
- [ ] Audio latency (if WebRTC is active)
- [ ] Video latency (if WebRTC is active)
- [ ] ICE connection time

**Script**: `tests/network_latency_test.py`

```python
import time
import asyncio
import aiohttp
import statistics
from tests.network_simulator import network_sim

async def measure_latency(num_requests=100, simulated_latency_ms=0):
    """Measure round-trip latency with optional network simulation"""
    if simulated_latency_ms > 0:
        network_sim.set_latency(simulated_latency_ms)
        network_sim.set_packet_loss(0.0)  # No packet loss for latency test
        network_sim.enable()
    else:
        network_sim.disable()
    
    latencies = []
    errors = 0
    
    async def make_request():
        """Make a request and measure latency"""
        start = time.time()
        try:
            async with aiohttp.ClientSession() as session:
                if simulated_latency_ms > 0:
                    resp = await network_sim.simulate_request(
                        session.get,
                        'http://localhost:8080/health',
                        timeout=10
                    )
                else:
                    resp = await session.get('http://localhost:8080/health', timeout=10)
                await resp.read()
            end = time.time()
            return (end - start) * 1000  # Convert to ms
        except Exception as e:
            return None
    
    print(f"Measuring latency ({num_requests} requests)...")
    for i in range(num_requests):
        latency = await make_request()
        if latency is not None:
            latencies.append(latency)
        else:
            errors += 1
        if (i + 1) % 10 == 0:
            print(f"  Completed {i + 1}/{num_requests} requests...")
    
    if not latencies:
        print("ERROR: No successful requests!")
        return None, None, None, None
    
    # Calculate statistics
    avg = statistics.mean(latencies)
    median = statistics.median(latencies)
    p95 = sorted(latencies)[int(len(latencies) * 0.95)]
    p99 = sorted(latencies)[int(len(latencies) * 0.99)]
    min_latency = min(latencies)
    max_latency = max(latencies)
    stddev = statistics.stdev(latencies) if len(latencies) > 1 else 0
    
    print(f"\n=== Latency Test Results ===")
    if simulated_latency_ms > 0:
        print(f"Simulated Latency: {simulated_latency_ms}ms")
    print(f"Total Requests: {num_requests}")
    print(f"Successful: {len(latencies)}")
    print(f"Errors: {errors}")
    print(f"\nLatency Statistics:")
    print(f"  Average: {avg:.2f}ms")
    print(f"  Median: {median:.2f}ms")
    print(f"  Min: {min_latency:.2f}ms")
    print(f"  Max: {max_latency:.2f}ms")
    print(f"  StdDev: {stddev:.2f}ms")
    print(f"  P95: {p95:.2f}ms")
    print(f"  P99: {p99:.2f}ms")
    
    return avg, p95, p99, stddev

async def run_latency_tests():
    """Run latency tests with different network conditions"""
    results = {}
    
    # Baseline (no simulation)
    print("\n" + "="*50)
    print("Baseline Latency Test (No Simulation)")
    print("="*50)
    avg, p95, p99, stddev = await measure_latency(num_requests=100, simulated_latency_ms=0)
    results['baseline'] = {'avg': avg, 'p95': p95, 'p99': p99, 'stddev': stddev}
    
    # With simulated latency
    for latency_ms in [50, 100, 200]:
        print("\n" + "="*50)
        print(f"Latency Test with {latency_ms}ms Simulation")
        print("="*50)
        avg, p95, p99, stddev = await measure_latency(num_requests=100, simulated_latency_ms=latency_ms)
        results[f'{latency_ms}ms'] = {'avg': avg, 'p95': p95, 'p99': p99, 'stddev': stddev}
        await asyncio.sleep(2)  # Wait between tests
    
    # Summary
    print("\n" + "="*50)
    print("=== Summary ===")
    print("="*50)
    for test_name, stats in results.items():
        if stats['avg']:
            print(f"{test_name:15} - Avg: {stats['avg']:6.2f}ms, P95: {stats['p95']:6.2f}ms, P99: {stats['p99']:6.2f}ms")
    
    return results

# Run tests
if __name__ == "__main__":
    asyncio.run(run_latency_tests())
```

### Day 5: Connection Success Rate

**Test**:
- [ ] 100 connection attempts
- [ ] Measure success rate
- [ ] Track failure reasons
- [ ] Test reconnection

---

## 📋 WEEK 4: Video Quality Metrics

### Day 1-2: Implement PSNR Calculation

**File**: `tests/video_quality_psnr.py`

```python
import cv2
import numpy as np

def calculate_psnr(original, compressed):
    """Calculate PSNR between two images"""
    mse = np.mean((original - compressed) ** 2)
    if mse == 0:
        return float('inf')
    max_pixel = 255.0
    psnr = 20 * np.log10(max_pixel / np.sqrt(mse))
    return psnr

# Test with sample frames
original = cv2.imread('reference_frame.png')
compressed = cv2.imread('received_frame.png')
psnr_value = calculate_psnr(original, compressed)
print(f"PSNR: {psnr_value:.2f} dB")
```

### Day 3: Implement SSIM

**File**: `tests/video_quality_ssim.py`

```python
from skimage.metrics import structural_similarity as ssim
import cv2

def calculate_ssim(img1, img2):
    """Calculate SSIM between two images"""
    # Convert to grayscale
    gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
    
    # Calculate SSIM
    score = ssim(gray1, gray2)
    return score

# Test
original = cv2.imread('reference_frame.png')
compressed = cv2.imread('received_frame.png')
ssim_value = calculate_ssim(original, compressed)
print(f"SSIM: {ssim_value:.4f}")
```

### Day 4: Frame Drop Tracking

**File**: `tests/video_frame_drops.py`

```python
class FrameDropTracker:
    def __init__(self):
        self.expected_frames = 0
        self.received_frames = 0
        self.dropped_frames = []
    
    def track_frame(self, frame_id, timestamp):
        """Track received frame"""
        self.received_frames += 1
        if frame_id != self.expected_frames:
            # Frame dropped
            self.dropped_frames.append(self.expected_frames)
        self.expected_frames = frame_id + 1
    
    def get_drop_rate(self):
        """Calculate frame drop rate"""
        if self.expected_frames == 0:
            return 0.0
        return len(self.dropped_frames) / self.expected_frames * 100

# Usage
tracker = FrameDropTracker()
# ... track frames during call ...
drop_rate = tracker.get_drop_rate()
print(f"Frame Drop Rate: {drop_rate:.2f}%")
```

### Day 5: VMAF Setup (Optional - Advanced)

**Requires ffmpeg with libvmaf**:
```bash
# Install ffmpeg with libvmaf (complex, may require compilation)
# Or use Docker image with ffmpeg + vmaf

# Calculate VMAF
ffmpeg -i reference.mp4 -i compressed.mp4 \
  -lavfi libvmaf="model_path=/path/to/vmaf/model/vmaf_v0.6.1.json" \
  -f null -
```

---

## 📋 WEEK 5: Audio Quality & Codec Testing

### Day 1-2: Echo Return Loss Measurement

**File**: `tests/audio_echo_loss.py`

```python
import numpy as np
from scipy import signal

def calculate_echo_return_loss(mic_signal, speaker_signal):
    """Calculate Echo Return Loss (ERL) in dB"""
    # Cross-correlation to find delay
    correlation = np.correlate(mic_signal, speaker_signal, mode='full')
    delay = np.argmax(correlation) - len(speaker_signal) + 1
    
    # Align signals
    if delay > 0:
        mic_aligned = mic_signal[delay:]
        speaker_aligned = speaker_signal[:len(mic_aligned)]
    else:
        mic_aligned = mic_signal[:len(speaker_signal)]
        speaker_aligned = speaker_signal
    
    # Calculate power
    mic_power = np.mean(mic_aligned ** 2)
    speaker_power = np.mean(speaker_aligned ** 2)
    
    # ERL in dB
    if speaker_power > 0:
        erl = 10 * np.log10(speaker_power / mic_power)
    else:
        erl = float('inf')
    
    return erl

# Target: ERL > 45 dB
```

### Day 3: Noise Reduction Measurement

**File**: `tests/audio_noise_reduction.py`

```python
def measure_noise_reduction(noisy_audio, clean_audio):
    """Measure noise reduction in dB"""
    # Calculate power before and after
    noisy_power = np.mean(noisy_audio ** 2)
    clean_power = np.mean(clean_audio ** 2)
    
    if clean_power > 0:
        reduction_db = 10 * np.log10(noisy_power / clean_power)
    else:
        reduction_db = float('inf')
    
    return reduction_db

# Target: > 30 dB reduction
```

### Day 4-5: Codec Validation

**Test different codecs**:
- VP8
- VP9
- H.264
- Opus (audio)

**Measure**:
- [ ] Bitrate at same quality
- [ ] CPU usage per codec
- [ ] Quality at same bitrate

---

## 📋 WEEK 6: Failover & Recovery Testing

### Day 1-2: Network Drop Testing

**Script**: `tests/failover_network_drop.py`

```python
import asyncio
import aiohttp
import time

async def test_network_drop_recovery():
    """Test recovery from network drops"""
    drop_times = []
    recovery_times = []
    
    for i in range(10):
        # Simulate network drop (kill connection)
        # ... trigger network drop ...
        
        start_time = time.time()
        
        # Try to reconnect
        while True:
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get('http://localhost:8080/health') as resp:
                        if resp.status == 200:
                            recovery_time = time.time() - start_time
                            recovery_times.append(recovery_time)
                            break
            except:
                await asyncio.sleep(0.1)
        
        await asyncio.sleep(1)
    
    avg_recovery = sum(recovery_times) / len(recovery_times)
    print(f"Average Recovery Time: {avg_recovery:.2f}s")
    print(f"Target: < 2s")
    
    return avg_recovery

asyncio.run(test_network_drop_recovery())
```

### Day 3: Process Failure Testing

**Test**:
- [ ] Kill server process
- [ ] Measure failover time
- [ ] Test room migration
- [ ] Validate no data loss

### Day 4-5: Chaos Engineering

**Scenarios**:
1. Random process kills
2. Network partitions
3. High CPU load
4. Memory pressure
5. Disk I/O issues

**Measure**:
- [ ] System recovery time
- [ ] Data consistency
- [ ] User experience impact

---

## 📊 METRICS DASHBOARD

Create a simple dashboard to track all metrics:

**File**: `monitoring/metrics_dashboard.py`

```python
import json
from datetime import datetime

class MetricsDashboard:
    def __init__(self):
        self.metrics = {
            'load_tests': [],
            'network_tests': [],
            'quality_tests': [],
            'failover_tests': []
        }
    
    def record_load_test(self, users, duration, cpu, memory, latency_p95):
        self.metrics['load_tests'].append({
            'timestamp': datetime.now().isoformat(),
            'users': users,
            'duration': duration,
            'cpu_percent': cpu,
            'memory_mb': memory,
            'latency_p95_ms': latency_p95
        })
    
    def save_report(self, filename='metrics_report.json'):
        with open(filename, 'w') as f:
            json.dump(self.metrics, f, indent=2)

# Usage
dashboard = MetricsDashboard()
dashboard.record_load_test(users=100, duration=300, cpu=65, memory=1500, latency_p95=250)
dashboard.save_report()
```

---

## ✅ SUCCESS CRITERIA

After 6 weeks, you should have:

- [ ] **Load Testing**: Tested with 100+ concurrent users
- [ ] **Performance Metrics**: CPU, memory, latency data
- [ ] **Network Testing**: Packet loss, latency, connection success rates
- [ ] **Quality Metrics**: PSNR, SSIM, frame drop rates
- [ ] **Audio Quality**: Echo loss, noise reduction measurements
- [ ] **Failover Testing**: Recovery time < 2s
- [ ] **Documentation**: Test reports with actual numbers

---

## 🎯 EXPECTED OUTCOMES

After completing this plan:

1. **You'll know** if your system can handle 100+ users
2. **You'll have** real performance data (not theoretical)
3. **You'll identify** bottlenecks and optimization opportunities
4. **You'll validate** your architecture under real conditions
5. **You'll be ready** for production deployment with confidence

---

## 📚 QUICK REFERENCE - All Python Commands

### Load Testing (Locust)

```bash
# Basic test (10 users)
locust -f locustfile.py --host=http://localhost:8080 --users 10 --spawn-rate 2 --run-time 60s --headless --csv=results

# Web UI (interactive)
locust -f locustfile.py --host=http://localhost:8080
# Then open: http://localhost:8089

# 50 users test
locust -f locustfile.py --host=http://localhost:8080 --users 50 --spawn-rate 5 --run-time 300s --headless --csv=results_50

# 100 users test
locust -f locustfile.py --host=http://localhost:8080 --users 100 --spawn-rate 10 --run-time 300s --headless --csv=results_100
```

### Performance Benchmarks (pytest-benchmark)

```bash
# Run all benchmarks
pytest tests/test_performance_benchmarks.py --benchmark-only -v

# Save results
pytest tests/test_performance_benchmarks.py --benchmark-only --benchmark-json=benchmark.json -v

# Compare with previous
pytest tests/test_performance_benchmarks.py --benchmark-only --benchmark-compare=benchmark.json -v
```

### Profiling

```bash
# CPU profiling
python -m cProfile -o profile.prof main.py

# Analyze profile
python -c "import pstats; p = pstats.Stats('profile.prof'); p.sort_stats('cumulative').print_stats(20)"

# Memory profiling
python -m memory_profiler your_script.py

# Resource monitoring
python scripts/profile_load_test.py <PID> <duration>
```

### Network Testing

```bash
# Packet loss test
python tests/network_packet_loss_test.py

# Latency test
python tests/network_latency_test.py

# Connection success rate
python tests/network_connection_test.py
```

### Quality Metrics

```bash
# Video quality (PSNR, SSIM)
python tests/video_quality_psnr.py
python tests/video_quality_ssim.py

# Audio quality
python tests/audio_echo_loss.py
python tests/audio_noise_reduction.py
```

### Failover Testing

```bash
# Network drop recovery
python tests/failover_network_drop.py

# Process failure
python tests/failover_process_kill.py
```

---

## 🎓 LEARNING RESOURCES

- **Locust Documentation**: https://docs.locust.io/
- **pytest-benchmark**: https://pytest-benchmark.readthedocs.io/
- **Python Profiling**: https://docs.python.org/3/library/profile.html
- **Memory Profiling**: https://pypi.org/project/memory-profiler/

---

**Start Date**: [Fill in]  
**Target Completion**: [Fill in + 6 weeks]  
**Status**: Ready to begin ✅  
**Approach**: 100% Python - No external tools needed! 🐍

