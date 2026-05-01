"""
Week 3 - Day 5: Connection Success Rate Testing
Tests connection success rate and reconnection capabilities

Usage:
    python tests/network_connection_test.py
"""

import asyncio
import aiohttp
import time
import sys
from pathlib import Path
from typing import Dict, List, Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))


async def test_connection_attempt(host: str = "http://localhost:8000", timeout: int = 5) -> Dict:
    """
    Attempt a single connection
    
    Args:
        host: Target server URL
        timeout: Connection timeout in seconds
    
    Returns:
        Dictionary with connection attempt results
    """
    start_time = time.time()
    success = False
    error_type = None
    error_message = None
    response_time = None
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f'{host}/health', timeout=timeout) as resp:
                response_time = time.time() - start_time
                if resp.status == 200:
                    success = True
                else:
                    error_type = f"HTTP_{resp.status}"
                    error_message = f"HTTP {resp.status}"
    except asyncio.TimeoutError:
        response_time = time.time() - start_time
        error_type = "Timeout"
        error_message = f"Connection timeout after {timeout}s"
    except aiohttp.ClientError as e:
        response_time = time.time() - start_time
        error_type = "ClientError"
        error_message = str(e)
    except Exception as e:
        response_time = time.time() - start_time
        error_type = type(e).__name__
        error_message = str(e)
    
    return {
        'success': success,
        'error_type': error_type,
        'error_message': error_message,
        'response_time': response_time * 1000 if response_time else None  # Convert to ms
    }


async def test_connection_success_rate(num_attempts: int = 50, host: str = "http://localhost:8000", timeout: int = 5) -> Dict:
    """
    Test connection success rate with multiple attempts
    
    Args:
        num_attempts: Number of connection attempts
        host: Target server URL
        timeout: Connection timeout in seconds
    
    Returns:
        Dictionary with test results
    """
    print("="*70)
    print("WEEK 3 - CONNECTION SUCCESS RATE TEST")
    print("="*70)
    print(f"Target Server: {host}")
    print(f"Number of Attempts: {num_attempts}")
    print(f"Timeout: {timeout} seconds")
    print()
    
    results = []
    success_count = 0
    failure_count = 0
    error_types = {}
    response_times = []
    
    print(f"Making {num_attempts} connection attempts...")
    
    for i in range(num_attempts):
        result = await test_connection_attempt(host, timeout)
        results.append(result)
        
        if result['success']:
            success_count += 1
            if result['response_time']:
                response_times.append(result['response_time'])
        else:
            failure_count += 1
            error_type = result['error_type'] or 'Unknown'
            error_types[error_type] = error_types.get(error_type, 0) + 1
        
        if (i + 1) % 10 == 0:
            print(f"  Completed {i + 1}/{num_attempts} attempts... (Success: {success_count}, Failed: {failure_count})")
        
        # Small delay between attempts
        await asyncio.sleep(0.1)
    
    success_rate = (success_count / num_attempts * 100) if num_attempts > 0 else 0
    failure_rate = (failure_count / num_attempts * 100) if num_attempts > 0 else 0
    
    # Calculate response time statistics
    avg_response_time = None
    min_response_time = None
    max_response_time = None
    p95_response_time = None
    
    if response_times:
        import statistics
        avg_response_time = statistics.mean(response_times)
        min_response_time = min(response_times)
        max_response_time = max(response_times)
        sorted_times = sorted(response_times)
        p95_response_time = sorted_times[int(len(sorted_times) * 0.95)] if len(sorted_times) > 0 else None
    
    print(f"\n{'='*70}")
    print("CONNECTION SUCCESS RATE RESULTS")
    print(f"{'='*70}")
    print(f"Total Attempts: {num_attempts}")
    print(f"Successful: {success_count}")
    print(f"Failed: {failure_count}")
    print(f"Success Rate: {success_rate:.2f}%")
    print(f"Failure Rate: {failure_rate:.2f}%")
    
    if response_times:
        print(f"\nResponse Time Statistics (successful connections):")
        print(f"  Average: {avg_response_time:.2f}ms")
        print(f"  Min: {min_response_time:.2f}ms")
        print(f"  Max: {max_response_time:.2f}ms")
        if p95_response_time:
            print(f"  P95: {p95_response_time:.2f}ms")
    
    if error_types:
        print(f"\nFailure Reasons:")
        for error_type, count in sorted(error_types.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / failure_count * 100) if failure_count > 0 else 0
            print(f"  {error_type}: {count} ({percentage:.1f}%)")
    
    print(f"{'='*70}\n")
    
    # Assessment
    print("ASSESSMENT:")
    print("-"*70)
    
    target_success_rate = 99.9
    
    if success_rate >= target_success_rate:
        print(f"[PASS] Connection success rate {success_rate:.2f}% meets {target_success_rate}% target")
    else:
        print(f"[WARN] Connection success rate {success_rate:.2f}% below {target_success_rate}% target")
        print(f"   Difference: {target_success_rate - success_rate:.2f}%")
    
    if success_rate >= 99.0:
        print(f"[PASS] Connection success rate {success_rate:.2f}% is excellent (>= 99%)")
    elif success_rate >= 95.0:
        print(f"[WARN] Connection success rate {success_rate:.2f}% is acceptable but could be improved")
    else:
        print(f"[FAIL] Connection success rate {success_rate:.2f}% is below acceptable threshold (95%)")
    
    print("="*70)
    print()
    
    return {
        'num_attempts': num_attempts,
        'success_count': success_count,
        'failure_count': failure_count,
        'success_rate': success_rate,
        'failure_rate': failure_rate,
        'error_types': error_types,
        'response_times': {
            'avg': avg_response_time,
            'min': min_response_time,
            'max': max_response_time,
            'p95': p95_response_time
        },
        'results': results
    }


async def test_reconnection(num_attempts: int = 10, host: str = "http://localhost:8000") -> Dict:
    """
    Test reconnection after failures
    
    Args:
        num_attempts: Number of reconnection attempts
        host: Target server URL
    
    Returns:
        Dictionary with reconnection test results
    """
    print("="*70)
    print("RECONNECTION TEST")
    print("="*70)
    print(f"Testing reconnection after failures...")
    print()
    
    recovery_times = []
    successful_reconnections = 0
    
    for i in range(num_attempts):
        # Simulate a failure (by using wrong endpoint or timeout)
        print(f"Attempt {i + 1}/{num_attempts}: Simulating failure...")
        
        # Try to connect to a non-existent endpoint to simulate failure
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f'{host}/nonexistent', timeout=1) as resp:
                    pass  # This will fail
        except:
            pass  # Expected failure
        
        # Now try to reconnect to health endpoint
        start_time = time.time()
        success = False
        attempts = 0
        max_attempts = 5
        
        while attempts < max_attempts and not success:
            attempts += 1
            result = await test_connection_attempt(host, timeout=2)
            if result['success']:
                success = True
                recovery_time = time.time() - start_time
                recovery_times.append(recovery_time)
                successful_reconnections += 1
                print(f"  Reconnected after {recovery_time:.2f}s (attempt {attempts})")
                break
            await asyncio.sleep(0.5)  # Wait before retry
        
        if not success:
            print(f"  Failed to reconnect after {max_attempts} attempts")
        
        await asyncio.sleep(1)  # Wait between test cycles
    
    if recovery_times:
        import statistics
        avg_recovery = statistics.mean(recovery_times)
        min_recovery = min(recovery_times)
        max_recovery = max(recovery_times)
        
        print(f"\n{'='*70}")
        print("RECONNECTION TEST RESULTS")
        print(f"{'='*70}")
        print(f"Successful Reconnections: {successful_reconnections}/{num_attempts}")
        print(f"Average Recovery Time: {avg_recovery:.2f}s")
        print(f"Min Recovery Time: {min_recovery:.2f}s")
        print(f"Max Recovery Time: {max_recovery:.2f}s")
        print(f"{'='*70}\n")
        
        # Assessment
        target_recovery_time = 2.0  # Target: < 2s
        
        if avg_recovery < target_recovery_time:
            print(f"[PASS] Average recovery time {avg_recovery:.2f}s < {target_recovery_time}s target")
        else:
            print(f"[WARN] Average recovery time {avg_recovery:.2f}s exceeds {target_recovery_time}s target")
        
        return {
            'successful_reconnections': successful_reconnections,
            'total_attempts': num_attempts,
            'avg_recovery_time': avg_recovery,
            'min_recovery_time': min_recovery,
            'max_recovery_time': max_recovery,
            'recovery_times': recovery_times
        }
    else:
        print("\n⚠️  WARN: No successful reconnections recorded")
        return {
            'successful_reconnections': 0,
            'total_attempts': num_attempts
        }


async def run_all_connection_tests(host: str = "http://localhost:8000"):
    """Run all connection tests"""
    print("="*70)
    print("WEEK 3 - DAY 5: CONNECTION SUCCESS RATE TESTING")
    print("="*70)
    print()
    
    # Test 1: Connection success rate
    success_rate_results = await test_connection_success_rate(num_attempts=100, host=host)
    
    # Test 2: Reconnection
    reconnection_results = await test_reconnection(num_attempts=10, host=host)
    
    # Summary
    print("\n" + "="*70)
    print("FINAL SUMMARY")
    print("="*70)
    print(f"Connection Success Rate: {success_rate_results['success_rate']:.2f}%")
    print(f"Target: 99.9%")
    if 'avg_recovery_time' in reconnection_results:
        print(f"Average Recovery Time: {reconnection_results['avg_recovery_time']:.2f}s")
        print(f"Target: < 2.0s")
    print("="*70)
    
    return {
        'success_rate': success_rate_results,
        'reconnection': reconnection_results
    }


# Run tests
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Week 3: Connection Success Rate Testing")
    parser.add_argument(
        "--host",
        type=str,
        default="http://localhost:8000",
        help="Target server URL (default: http://localhost:8000)"
    )
    parser.add_argument(
        "--attempts",
        type=int,
        default=100,
        help="Number of connection attempts (default: 100)"
    )
    
    args = parser.parse_args()
    
    try:
        results = asyncio.run(run_all_connection_tests(host=args.host))
        sys.exit(0)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

