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
    print("=" * 60)
    print("BASELINE METRICS COLLECTION")
    print("=" * 60)
    print("Collecting baseline metrics (30 seconds)...")
    print()
    
    # Get process info
    process = psutil.Process(os.getpid())
    
    # Test health endpoint response time
    latencies = []
    print("Testing health endpoint (10 requests)...")
    async with aiohttp.ClientSession() as session:
        for i in range(10):
            start = time.time()
            try:
                async with session.get('http://localhost:8000/health', timeout=5) as resp:
                    await resp.read()
                latencies.append((time.time() - start) * 1000)
                print(f"  Request {i+1}/10: {(time.time() - start) * 1000:.2f}ms")
            except Exception as e:
                print(f"  Request {i+1}/10: ERROR - {e}")
            await asyncio.sleep(1)
    
    if not latencies:
        print("\n❌ ERROR: No successful requests!")
        return
    
    avg_latency = sum(latencies) / len(latencies)
    min_latency = min(latencies)
    max_latency = max(latencies)
    
    # Get system metrics
    print("\nCollecting system metrics...")
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    
    print("\n" + "=" * 60)
    print("BASELINE METRICS")
    print("=" * 60)
    print(f"Health Endpoint Latency:")
    print(f"  Average: {avg_latency:.2f}ms")
    print(f"  Min: {min_latency:.2f}ms")
    print(f"  Max: {max_latency:.2f}ms")
    print(f"\nSystem Resources:")
    print(f"  CPU Usage: {cpu_percent:.1f}%")
    print(f"  Memory Usage: {memory.percent:.1f}%")
    print(f"  Available Memory: {memory.available / 1024 / 1024 / 1024:.2f} GB")
    print(f"  Total Memory: {memory.total / 1024 / 1024 / 1024:.2f} GB")
    print("=" * 60)
    
    # Save to file
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    with open('baseline_metrics.txt', 'w') as f:
        f.write(f"Baseline Metrics - {timestamp}\n")
        f.write("=" * 60 + "\n")
        f.write(f"Health Endpoint Latency:\n")
        f.write(f"  Average: {avg_latency:.2f}ms\n")
        f.write(f"  Min: {min_latency:.2f}ms\n")
        f.write(f"  Max: {max_latency:.2f}ms\n")
        f.write(f"\nSystem Resources:\n")
        f.write(f"  CPU Usage: {cpu_percent:.1f}%\n")
        f.write(f"  Memory Usage: {memory.percent:.1f}%\n")
        f.write(f"  Available Memory: {memory.available / 1024 / 1024 / 1024:.2f} GB\n")
        f.write(f"  Total Memory: {memory.total / 1024 / 1024 / 1024:.2f} GB\n")
    
    print(f"\n✅ Baseline metrics saved to baseline_metrics.txt")

if __name__ == "__main__":
    asyncio.run(get_baseline_metrics())


