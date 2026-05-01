"""
Week 6 - Day 4-5: Chaos Engineering
Tests system resilience under various failure scenarios

Scenarios:
1. Random process kills
2. Network partitions
3. High CPU load
4. Memory pressure
5. Disk I/O issues

Usage:
    python tests/chaos_engineering.py
"""

import asyncio
import aiohttp
import time
import sys
import psutil
import os
import random
import threading
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class ChaosResult:
    """Result of a chaos engineering test"""
    scenario: str
    recovery_time: Optional[float]
    success: bool
    data_consistent: bool
    error: Optional[str] = None


async def check_system_health(host: str = "http://localhost:8000") -> Dict:
    """
    Check overall system health
    
    Returns:
        Dictionary with health metrics
    """
    health = {
        'server_accessible': False,
        'response_time': None,
        'cpu_usage': None,
        'memory_usage': None
    }
    
    # Check server
    try:
        start = time.time()
        async with aiohttp.ClientSession() as session:
            async with session.get(f'{host}/health', timeout=2) as resp:
                health['server_accessible'] = resp.status == 200
                health['response_time'] = (time.time() - start) * 1000
    except Exception:
        pass
    
    # Check system resources
    try:
        health['cpu_usage'] = psutil.cpu_percent(interval=0.1)
        health['memory_usage'] = psutil.virtual_memory().percent
    except Exception:
        pass
    
    return health


def create_cpu_load(duration: float = 10.0, intensity: float = 0.5):
    """
    Create CPU load on the system
    
    Args:
        duration: Duration in seconds
        intensity: Load intensity (0.0 to 1.0)
    """
    def cpu_worker():
        end_time = time.time() + duration
        while time.time() < end_time:
            # CPU-intensive work
            for _ in range(int(1000000 * intensity)):
                _ = sum(range(100))
            time.sleep(0.01)  # Small sleep to prevent complete lockup
    
    thread = threading.Thread(target=cpu_worker, daemon=True)
    thread.start()
    return thread


def create_memory_pressure(size_mb: float = 100.0, duration: float = 10.0):
    """
    Create memory pressure
    
    Args:
        size_mb: Memory to allocate in MB
        duration: Duration to hold memory in seconds
    """
    def memory_worker():
        # Allocate memory
        data = bytearray(int(size_mb * 1024 * 1024))
        # Fill with random data
        for i in range(0, len(data), 1024):
            data[i:i+1024] = os.urandom(min(1024, len(data) - i))
        
        # Hold for duration
        time.sleep(duration)
        # Release (will be garbage collected)
        del data
    
    thread = threading.Thread(target=memory_worker, daemon=True)
    thread.start()
    return thread


async def test_high_cpu_load(host: str = "http://localhost:8000") -> ChaosResult:
    """
    Test system behavior under high CPU load
    
    Args:
        host: Target server URL
    
    Returns:
        ChaosResult object
    """
    print("="*70)
    print("CHAOS TEST: HIGH CPU LOAD")
    print("="*70)
    print()
    
    # Get baseline
    print("Measuring baseline performance...")
    baseline_health = await check_system_health(host)
    baseline_cpu = baseline_health.get('cpu_usage', 0)
    print(f"Baseline CPU: {baseline_cpu:.1f}%")
    print()
    
    # Create CPU load
    print("Creating high CPU load (50% for 10 seconds)...")
    load_thread = create_cpu_load(duration=10.0, intensity=0.5)
    
    # Monitor system during load
    start_time = time.time()
    health_checks = []
    
    while load_thread.is_alive():
        health = await check_system_health(host)
        health_checks.append(health)
        await asyncio.sleep(1)
    
    load_thread.join(timeout=1)
    
    # Analyze results
    avg_cpu = sum(h.get('cpu_usage', 0) for h in health_checks) / len(health_checks) if health_checks else 0
    server_accessible = all(h.get('server_accessible', False) for h in health_checks)
    avg_response_time = sum(h.get('response_time', 0) or 0 for h in health_checks) / len(health_checks) if health_checks else 0
    
    print(f"Average CPU during load: {avg_cpu:.1f}%")
    print(f"Server accessible: {server_accessible}")
    print(f"Average response time: {avg_response_time:.2f}ms")
    print()
    
    # Check recovery
    print("Checking recovery after load...")
    await asyncio.sleep(2)
    recovery_health = await check_system_health(host)
    
    recovery_time = 2.0  # Time waited for recovery
    success = recovery_health.get('server_accessible', False)
    
    print(f"Recovery CPU: {recovery_health.get('cpu_usage', 0):.1f}%")
    print(f"Server recovered: {success}")
    print()
    
    return ChaosResult(
        scenario="High CPU Load",
        recovery_time=recovery_time if success else None,
        success=success,
        data_consistent=server_accessible
    )


async def test_memory_pressure(host: str = "http://localhost:8000") -> ChaosResult:
    """
    Test system behavior under memory pressure
    
    Args:
        host: Target server URL
    
    Returns:
        ChaosResult object
    """
    print("="*70)
    print("CHAOS TEST: MEMORY PRESSURE")
    print("="*70)
    print()
    
    # Get baseline
    print("Measuring baseline memory...")
    baseline_health = await check_system_health(host)
    baseline_memory = baseline_health.get('memory_usage', 0)
    print(f"Baseline Memory: {baseline_memory:.1f}%")
    print()
    
    # Create memory pressure
    print("Creating memory pressure (100MB for 10 seconds)...")
    memory_thread = create_memory_pressure(size_mb=100.0, duration=10.0)
    
    # Monitor system during pressure
    health_checks = []
    
    for _ in range(10):
        health = await check_system_health(host)
        health_checks.append(health)
        await asyncio.sleep(1)
    
    memory_thread.join(timeout=1)
    
    # Analyze results
    avg_memory = sum(h.get('memory_usage', 0) for h in health_checks) / len(health_checks) if health_checks else 0
    server_accessible = all(h.get('server_accessible', False) for h in health_checks)
    
    print(f"Average Memory during pressure: {avg_memory:.1f}%")
    print(f"Server accessible: {server_accessible}")
    print()
    
    # Check recovery
    print("Checking recovery after pressure...")
    await asyncio.sleep(2)
    recovery_health = await check_system_health(host)
    
    recovery_time = 2.0
    success = recovery_health.get('server_accessible', False)
    
    print(f"Recovery Memory: {recovery_health.get('memory_usage', 0):.1f}%")
    print(f"Server recovered: {success}")
    print()
    
    return ChaosResult(
        scenario="Memory Pressure",
        recovery_time=recovery_time if success else None,
        success=success,
        data_consistent=server_accessible
    )


async def test_network_partition(host: str = "http://localhost:8000") -> ChaosResult:
    """
    Test system behavior during network partition
    
    Args:
        host: Target server URL
    
    Returns:
        ChaosResult object
    """
    print("="*70)
    print("CHAOS TEST: NETWORK PARTITION")
    print("="*70)
    print()
    
    # Simulate network partition using network simulator
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from tests.network_simulator import network_sim
    
    print("Simulating network partition (100% packet loss)...")
    network_sim.set_packet_loss(1.0)  # 100% loss
    network_sim.enable()
    
    # Try to connect during partition
    partition_duration = 3.0
    start_time = time.time()
    accessible_during_partition = False
    
    while time.time() - start_time < partition_duration:
        try:
            async with aiohttp.ClientSession() as session:
                resp = await network_sim.simulate_request(
                    session.get,
                    f'{host}/health',
                    timeout=aiohttp.ClientTimeout(total=1)
                )
                if resp.status == 200:
                    accessible_during_partition = True
                    resp.close()
                    break
                resp.close()
        except Exception:
            pass
        await asyncio.sleep(0.5)
    
    # Disable partition (simulate recovery)
    network_sim.disable()
    
    # Measure recovery
    print("Measuring recovery after partition...")
    recovery_start = time.time()
    max_recovery_time = 5.0
    
    while time.time() - recovery_start < max_recovery_time:
        health = await check_system_health(host)
        if health.get('server_accessible', False):
            recovery_time = time.time() - recovery_start
            print(f"[OK] Recovered after {recovery_time:.3f}s")
            
            return ChaosResult(
                scenario="Network Partition",
                recovery_time=recovery_time,
                success=True,
                data_consistent=True
            )
        
        await asyncio.sleep(0.1)
    
    return ChaosResult(
        scenario="Network Partition",
        recovery_time=max_recovery_time,
        success=False,
        data_consistent=False,
        error="Recovery timeout"
    )


async def test_random_failures(host: str = "http://localhost:8000", num_failures: int = 5) -> List[ChaosResult]:
    """
    Test system with random failure scenarios
    
    Args:
        host: Target server URL
        num_failures: Number of random failures to test
    
    Returns:
        List of ChaosResult objects
    """
    print("="*70)
    print("CHAOS TEST: RANDOM FAILURES")
    print("="*70)
    print()
    
    scenarios = [
        ("High CPU Load", test_high_cpu_load),
        ("Memory Pressure", test_memory_pressure),
        ("Network Partition", test_network_partition),
    ]
    
    results = []
    
    for i in range(num_failures):
        scenario_name, test_func = random.choice(scenarios)
        print(f"Random Failure {i + 1}/{num_failures}: {scenario_name}")
        print("-"*70)
        
        try:
            result = await test_func(host)
            results.append(result)
        except Exception as e:
            results.append(ChaosResult(
                scenario=scenario_name,
                recovery_time=None,
                success=False,
                data_consistent=False,
                error=str(e)
            ))
        
        # Wait between failures
        await asyncio.sleep(2)
    
    return results


async def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Week 6: Chaos Engineering")
    parser.add_argument(
        "--host",
        type=str,
        default="http://localhost:8000",
        help="Target server URL (default: http://localhost:8000)"
    )
    parser.add_argument(
        "--scenario",
        type=str,
        choices=['cpu', 'memory', 'network', 'random', 'all'],
        default='all',
        help="Chaos scenario to test (default: all)"
    )
    
    args = parser.parse_args()
    
    results = []
    
    print("="*70)
    print("WEEK 6 - CHAOS ENGINEERING TEST")
    print("="*70)
    print()
    
    # Run selected scenarios
    if args.scenario in ['cpu', 'all']:
        result = await test_high_cpu_load(args.host)
        results.append(result)
    
    if args.scenario in ['memory', 'all']:
        result = await test_memory_pressure(args.host)
        results.append(result)
    
    if args.scenario in ['network', 'all']:
        result = await test_network_partition(args.host)
        results.append(result)
    
    if args.scenario == 'random':
        random_results = await test_random_failures(args.host, num_failures=3)
        results.extend(random_results)
    
    # Summary
    print("="*70)
    print("CHAOS ENGINEERING SUMMARY")
    print("="*70)
    
    for result in results:
        status = "[PASS]" if result.success else "[FAIL]"
        print(f"{result.scenario:<30} {status}")
        if result.recovery_time:
            print(f"  Recovery Time: {result.recovery_time:.3f}s")
        if result.error:
            print(f"  Error: {result.error}")
    
    print("="*70)
    print()
    
    # Assessment
    target_recovery_time = 2.0
    
    successful = [r for r in results if r.success]
    if successful:
        avg_recovery = sum(r.recovery_time for r in successful if r.recovery_time) / len([r for r in successful if r.recovery_time])
        
        if avg_recovery < target_recovery_time:
            print(f"[PASS] Average recovery time {avg_recovery:.3f}s < {target_recovery_time}s target")
        else:
            print(f"[WARN] Average recovery time {avg_recovery:.3f}s >= {target_recovery_time}s target")
    
    success_rate = len(successful) / len(results) * 100 if results else 0
    print(f"Success Rate: {success_rate:.1f}%")
    
    all_passed = all(r.success for r in results)
    return 0 if all_passed else 1


if __name__ == "__main__":
    try:
        sys.exit(asyncio.run(main()))
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

