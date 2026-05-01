"""
Week 3 - Day 3: Packet Loss Testing
Tests connection resilience under various packet loss conditions

Usage:
    python tests/network_packet_loss_test.py
"""

import asyncio
import aiohttp
import time
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from tests.network_simulator import network_sim


async def test_connection_with_loss(loss_rate: int, duration: int = 20, host: str = "http://localhost:8000"):
    """
    Test connection with simulated packet loss
    
    Args:
        loss_rate: Packet loss percentage (0-100)
        duration: Test duration in seconds
        host: Target server URL
    
    Returns:
        Dictionary with test results
    """
    # Configure network simulator
    network_sim.set_packet_loss(loss_rate / 100.0)  # Convert percentage to rate
    network_sim.set_latency(0)  # No additional latency
    network_sim.enable()
    network_sim.reset_stats()
    
    start_time = time.time()
    success_count = 0
    failure_count = 0
    total_requests = 0
    error_types = {}
    
    async def make_request():
        """Make a request through network simulator"""
        try:
            async with aiohttp.ClientSession() as session:
                resp = await network_sim.simulate_request(
                    session.get,
                    f'{host}/health',
                    timeout=5
                )
                return resp
        except ConnectionError as e:
            # Expected packet loss
            return None
        except Exception as e:
            # Other errors
            error_type = type(e).__name__
            error_types[error_type] = error_types.get(error_type, 0) + 1
            return None
    
    print(f"Testing with {loss_rate}% packet loss for {duration} seconds...")
    print(f"Target: {host}/health")
    
    while time.time() - start_time < duration:
        try:
            total_requests += 1
            resp = await make_request()
            if resp and resp.status == 200:
                success_count += 1
            else:
                failure_count += 1
        except Exception as e:
            failure_count += 1
            error_type = type(e).__name__
            error_types[error_type] = error_types.get(error_type, 0) + 1
        
        # Rate limit: 0.5 requests per second for faster testing
        await asyncio.sleep(0.5)
    
    elapsed_time = time.time() - start_time
    success_rate = (success_count / total_requests * 100) if total_requests > 0 else 0
    actual_loss_rate = (failure_count / total_requests * 100) if total_requests > 0 else 0
    
    stats = network_sim.get_stats()
    
    print(f"\n{'='*70}")
    print(f"Packet Loss Test Results - {loss_rate}% Loss")
    print(f"{'='*70}")
    print(f"Test Duration: {elapsed_time:.1f} seconds")
    print(f"Configured Loss Rate: {loss_rate}%")
    print(f"Total Requests: {total_requests}")
    print(f"Successful: {success_count}")
    print(f"Failed (lost): {failure_count}")
    print(f"Success Rate: {success_rate:.2f}%")
    print(f"Actual Loss Rate: {actual_loss_rate:.2f}%")
    print(f"Expected Success Rate: {100 - loss_rate:.2f}%")
    
    if error_types:
        print(f"\nError Types:")
        for error_type, count in error_types.items():
            print(f"  {error_type}: {count}")
    
    print(f"{'='*70}\n")
    
    return {
        'loss_rate': loss_rate,
        'total_requests': total_requests,
        'success_count': success_count,
        'failure_count': failure_count,
        'success_rate': success_rate,
        'actual_loss_rate': actual_loss_rate,
        'expected_success_rate': 100 - loss_rate,
        'error_types': error_types,
        'duration': elapsed_time
    }


async def run_all_tests(host: str = "http://localhost:8000"):
    """
    Run tests with different loss rates
    
    Args:
        host: Target server URL
    
    Returns:
        Dictionary with all test results
    """
    print("="*70)
    print("WEEK 3 - PACKET LOSS TESTING")
    print("="*70)
    print(f"Target Server: {host}")
    print()
    
    results = {}
    test_scenarios = [0, 5, 10, 20]
    
    for loss in test_scenarios:
        print(f"\n{'='*70}")
        print(f"Testing with {loss}% packet loss...")
        print(f"{'='*70}")
        # Use shorter duration for faster testing
        duration = 30 if loss == 0 else 20  # Baseline longer, others shorter
        result = await test_connection_with_loss(loss, duration=duration, host=host)
        results[loss] = result
        await asyncio.sleep(2)  # Wait between tests
    
    # Summary
    print("\n" + "="*70)
    print("PACKET LOSS TEST SUMMARY")
    print("="*70)
    print(f"{'Loss Rate':<12} {'Success Rate':<15} {'Expected':<15} {'Difference':<15}")
    print("-"*70)
    
    for loss_rate in test_scenarios:
        result = results[loss_rate]
        expected = result['expected_success_rate']
        actual = result['success_rate']
        diff = actual - expected
        print(f"{loss_rate:>3}%        {actual:>6.2f}%        {expected:>6.2f}%        {diff:>+6.2f}%")
    
    print("="*70)
    print()
    
    # Assessment
    print("ASSESSMENT:")
    print("-"*70)
    
    # Check if system handles 20% loss (target: transparent recovery)
    if 20 in results:
        success_20 = results[20]['success_rate']
        if success_20 >= 80:  # At least 80% success with 20% loss
            print("[PASS] System handles 20% packet loss (target: transparent recovery)")
        else:
            print(f"[WARN] System success rate {success_20:.2f}% with 20% loss (target: >80%)")
    
    # Check baseline (0% loss)
    if 0 in results:
        success_0 = results[0]['success_rate']
        if success_0 >= 99.9:
            print("[PASS] Baseline connection success rate meets 99.9% target")
        else:
            print(f"[WARN] Baseline success rate {success_0:.2f}% (target: 99.9%)")
    
    print("="*70)
    print()
    
    return results


# Run tests
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Week 3: Packet Loss Testing")
    parser.add_argument(
        "--host",
        type=str,
        default="http://localhost:8000",
        help="Target server URL (default: http://localhost:8000)"
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=60,
        help="Test duration per scenario in seconds (default: 60)"
    )
    
    args = parser.parse_args()
    
    # Override duration in test function if needed
    # For now, using default 60 seconds
    
    try:
        results = asyncio.run(run_all_tests(host=args.host))
        sys.exit(0)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

