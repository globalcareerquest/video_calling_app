"""
Week 3 - Day 4: Latency Testing
Tests end-to-end latency under various network conditions

Usage:
    python tests/network_latency_test.py
"""

import time
import asyncio
import aiohttp
import statistics
import sys
from pathlib import Path
from typing import Optional, Tuple

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from tests.network_simulator import network_sim


async def measure_latency(num_requests: int = 50, simulated_latency_ms: float = 0, host: str = "http://localhost:8000") -> Optional[Tuple[float, float, float, float]]:
    """
    Measure round-trip latency with optional network simulation
    
    Args:
        num_requests: Number of requests to make
        simulated_latency_ms: Simulated latency in milliseconds
        host: Target server URL
    
    Returns:
        Tuple of (avg, p95, p99, stddev) or None if no successful requests
    """
    if simulated_latency_ms > 0:
        network_sim.set_latency(simulated_latency_ms)
        network_sim.set_packet_loss(0.0)  # No packet loss for latency test
        network_sim.enable()
    else:
        network_sim.disable()
    
    network_sim.reset_stats()
    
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
                        f'{host}/health',
                        timeout=10
                    )
                else:
                    resp = await session.get(f'{host}/health', timeout=10)
                await resp.read()
            end = time.time()
            return (end - start) * 1000  # Convert to ms
        except Exception as e:
            return None
    
    print(f"Measuring latency ({num_requests} requests)...")
    if simulated_latency_ms > 0:
        print(f"Simulated latency: {simulated_latency_ms}ms")
    print(f"Target: {host}/health")
    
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
        return None
    
    # Calculate statistics
    avg = statistics.mean(latencies)
    median = statistics.median(latencies)
    p95 = sorted(latencies)[int(len(latencies) * 0.95)] if len(latencies) > 0 else 0
    p99 = sorted(latencies)[int(len(latencies) * 0.99)] if len(latencies) > 0 else 0
    min_latency = min(latencies)
    max_latency = max(latencies)
    stddev = statistics.stdev(latencies) if len(latencies) > 1 else 0
    
    print(f"\n{'='*70}")
    print(f"Latency Test Results")
    if simulated_latency_ms > 0:
        print(f"Simulated Latency: {simulated_latency_ms}ms")
    print(f"{'='*70}")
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
    print(f"{'='*70}\n")
    
    return avg, p95, p99, stddev


async def run_latency_tests(host: str = "http://localhost:8000"):
    """
    Run latency tests with different network conditions
    
    Args:
        host: Target server URL
    
    Returns:
        Dictionary with all test results
    """
    print("="*70)
    print("WEEK 3 - LATENCY TESTING")
    print("="*70)
    print(f"Target Server: {host}")
    print()
    
    results = {}
    
    # Baseline (no simulation)
    print("\n" + "="*70)
    print("Baseline Latency Test (No Simulation)")
    print("="*70)
    baseline_result = await measure_latency(num_requests=50, simulated_latency_ms=0, host=host)
    if baseline_result:
        avg, p95, p99, stddev = baseline_result
        results['baseline'] = {'avg': avg, 'p95': p95, 'p99': p99, 'stddev': stddev}
    
    # With simulated latency
    latency_scenarios = [50, 100, 200]
    for latency_ms in latency_scenarios:
        print("\n" + "="*70)
        print(f"Latency Test with {latency_ms}ms Simulation")
        print("="*70)
        result = await measure_latency(num_requests=50, simulated_latency_ms=latency_ms, host=host)
        if result:
            avg, p95, p99, stddev = result
            results[f'{latency_ms}ms'] = {'avg': avg, 'p95': p95, 'p99': p99, 'stddev': stddev}
        await asyncio.sleep(2)  # Wait between tests
    
    # Summary
    print("\n" + "="*70)
    print("LATENCY TEST SUMMARY")
    print("="*70)
    print(f"{'Scenario':<15} {'Avg (ms)':<12} {'P95 (ms)':<12} {'P99 (ms)':<12}")
    print("-"*70)
    
    for test_name, stats in results.items():
        if stats['avg']:
            print(f"{test_name:<15} {stats['avg']:>8.2f}     {stats['p95']:>8.2f}     {stats['p99']:>8.2f}")
    
    print("="*70)
    print()
    
    # Assessment
    print("ASSESSMENT:")
    print("-"*70)
    
    # Check baseline latency (target: < 100ms, 70ms avg)
    if 'baseline' in results:
        baseline_avg = results['baseline']['avg']
        baseline_p95 = results['baseline']['p95']
        
        if baseline_avg < 100:
            print(f"[PASS] Baseline average latency {baseline_avg:.2f}ms < 100ms target")
        else:
            print(f"[WARN] Baseline average latency {baseline_avg:.2f}ms exceeds 100ms target")
        
        if baseline_avg < 70:
            print(f"[PASS] Baseline average latency {baseline_avg:.2f}ms < 70ms target (gold standard)")
        else:
            print(f"[WARN] Baseline average latency {baseline_avg:.2f}ms exceeds 70ms gold standard")
        
        if baseline_p95 < 100:
            print(f"[PASS] Baseline P95 latency {baseline_p95:.2f}ms < 100ms target")
        else:
            print(f"[WARN] Baseline P95 latency {baseline_p95:.2f}ms exceeds 100ms target")
    
    # Check simulated latency accuracy
    for scenario in ['50ms', '100ms', '200ms']:
        if scenario in results:
            simulated = float(scenario.replace('ms', ''))
            actual_avg = results[scenario]['avg']
            expected_min = simulated  # Should be at least the simulated latency
            expected_max = simulated + 50  # Allow some overhead
            
            if expected_min <= actual_avg <= expected_max:
                print(f"[PASS] {scenario} simulation accurate (actual: {actual_avg:.2f}ms)")
            else:
                print(f"[WARN] {scenario} simulation deviation (expected: ~{simulated}ms, actual: {actual_avg:.2f}ms)")
    
    print("="*70)
    print()
    
    return results


# Run tests
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Week 3: Latency Testing")
    parser.add_argument(
        "--host",
        type=str,
        default="http://localhost:8000",
        help="Target server URL (default: http://localhost:8000)"
    )
    parser.add_argument(
        "--requests",
        type=int,
        default=100,
        help="Number of requests per test (default: 100)"
    )
    
    args = parser.parse_args()
    
    try:
        results = asyncio.run(run_latency_tests(host=args.host))
        sys.exit(0)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

