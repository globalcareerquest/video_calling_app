"""
Week 6 - Day 1-2: Network Drop Testing
Tests recovery from network drops and disconnections

Target: Recovery time < 2s

Usage:
    python tests/failover_network_drop.py
"""

import asyncio
import aiohttp
import time
import sys
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from tests.network_simulator import network_sim


@dataclass
class RecoveryResult:
    """Result of a recovery test"""
    attempt: int
    recovery_time: float
    success: bool
    error: Optional[str] = None


async def test_connection_recovery(host: str = "http://localhost:8000", timeout: int = 5) -> bool:
    """
    Test if connection can be recovered
    
    Args:
        host: Target server URL
        timeout: Connection timeout in seconds
    
    Returns:
        True if connection successful, False otherwise
    """
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f'{host}/health', timeout=timeout) as resp:
                return resp.status == 200
    except Exception:
        return False


async def test_network_drop_recovery(
    host: str = "http://localhost:8000",
    num_attempts: int = 10,
    drop_duration: float = 2.0
) -> List[RecoveryResult]:
    """
    Test recovery from network drops
    
    Simulates network drops by temporarily disabling network simulation,
    then tests recovery.
    
    Args:
        host: Target server URL
        num_attempts: Number of drop/recovery cycles
        drop_duration: Duration to simulate network drop in seconds
    
    Returns:
        List of RecoveryResult objects
    """
    print("="*70)
    print("WEEK 6 - NETWORK DROP RECOVERY TEST")
    print("="*70)
    print()
    print(f"Target Server: {host}")
    print(f"Number of Attempts: {num_attempts}")
    print(f"Drop Duration: {drop_duration} seconds")
    print()
    
    recovery_results: List[RecoveryResult] = []
    
    # First, verify server is accessible
    print("Verifying server is accessible...")
    if not await test_connection_recovery(host):
        print(f"[ERROR] Server is not accessible at {host}")
        print("Please start the server first: python main.py")
        return recovery_results
    
    print("[OK] Server is accessible")
    print()
    
    print("Testing network drop recovery...")
    print("-"*70)
    
    for i in range(num_attempts):
        print(f"Attempt {i + 1}/{num_attempts}...")
        
        # Simulate network drop by using network simulator with high packet loss
        network_sim.set_packet_loss(1.0)  # 100% packet loss (simulated drop)
        network_sim.set_latency(0)
        network_sim.enable()
        
        # Wait for drop duration
        await asyncio.sleep(drop_duration)
        
        # Disable network simulation (simulate recovery)
        network_sim.disable()
        
        # Measure recovery time
        start_time = time.time()
        max_recovery_time = 10.0  # Maximum time to wait for recovery
        recovery_time = None
        success = False
        error = None
        
        while time.time() - start_time < max_recovery_time:
            try:
                if await test_connection_recovery(host, timeout=1):
                    recovery_time = time.time() - start_time
                    success = True
                    break
            except Exception as e:
                error = str(e)
            
            await asyncio.sleep(0.1)  # Check every 100ms
        
        if recovery_time is None:
            recovery_time = max_recovery_time
            error = "Recovery timeout"
        
        result = RecoveryResult(
            attempt=i + 1,
            recovery_time=recovery_time,
            success=success,
            error=error
        )
        recovery_results.append(result)
        
        status = "[OK]" if success else "[FAIL]"
        print(f"  {status} Recovery time: {recovery_time:.3f}s")
        
        # Wait between attempts
        await asyncio.sleep(1)
    
    # Analysis
    print()
    print("="*70)
    print("RECOVERY TEST RESULTS")
    print("="*70)
    
    successful_recoveries = [r for r in recovery_results if r.success]
    failed_recoveries = [r for r in recovery_results if not r.success]
    
    print(f"Total Attempts: {num_attempts}")
    print(f"Successful: {len(successful_recoveries)}")
    print(f"Failed: {len(failed_recoveries)}")
    
    if successful_recoveries:
        recovery_times = [r.recovery_time for r in successful_recoveries]
        avg_recovery = sum(recovery_times) / len(recovery_times)
        min_recovery = min(recovery_times)
        max_recovery = max(recovery_times)
        
        print()
        print("Recovery Time Statistics:")
        print(f"  Average: {avg_recovery:.3f}s")
        print(f"  Minimum: {min_recovery:.3f}s")
        print(f"  Maximum: {max_recovery:.3f}s")
    
    if failed_recoveries:
        print()
        print("Failed Recoveries:")
        for r in failed_recoveries:
            print(f"  Attempt {r.attempt}: {r.error or 'Unknown error'}")
    
    print()
    print("="*70)
    print("ASSESSMENT")
    print("="*70)
    
    target_recovery_time = 2.0  # Target: < 2s
    
    if successful_recoveries:
        avg_recovery = sum(r.recovery_time for r in successful_recoveries) / len(successful_recoveries)
        
        if avg_recovery < target_recovery_time:
            print(f"[PASS] Average recovery time {avg_recovery:.3f}s < {target_recovery_time}s target")
        else:
            print(f"[WARN] Average recovery time {avg_recovery:.3f}s >= {target_recovery_time}s target")
        
        success_rate = len(successful_recoveries) / num_attempts * 100
        if success_rate >= 90:
            print(f"[PASS] Recovery success rate {success_rate:.1f}% >= 90%")
        else:
            print(f"[WARN] Recovery success rate {success_rate:.1f}% < 90%")
    else:
        print("[FAIL] No successful recoveries")
    
    print("="*70)
    print()
    
    return recovery_results


async def test_connection_stability(host: str = "http://localhost:8000", duration: float = 30.0):
    """
    Test connection stability over time
    
    Args:
        host: Target server URL
        duration: Test duration in seconds
    """
    print("="*70)
    print("CONNECTION STABILITY TEST")
    print("="*70)
    print(f"Testing connection stability for {duration} seconds...")
    print()
    
    start_time = time.time()
    successful_checks = 0
    failed_checks = 0
    check_interval = 1.0  # Check every second
    
    while time.time() - start_time < duration:
        if await test_connection_recovery(host, timeout=2):
            successful_checks += 1
        else:
            failed_checks += 1
        
        await asyncio.sleep(check_interval)
    
    total_checks = successful_checks + failed_checks
    stability_rate = (successful_checks / total_checks * 100) if total_checks > 0 else 0
    
    print(f"Total Checks: {total_checks}")
    print(f"Successful: {successful_checks}")
    print(f"Failed: {failed_checks}")
    print(f"Stability Rate: {stability_rate:.2f}%")
    print()
    
    return stability_rate


async def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Week 6: Network Drop Recovery Testing")
    parser.add_argument(
        "--host",
        type=str,
        default="http://localhost:8000",
        help="Target server URL (default: http://localhost:8000)"
    )
    parser.add_argument(
        "--attempts",
        type=int,
        default=10,
        help="Number of drop/recovery attempts (default: 10)"
    )
    parser.add_argument(
        "--drop-duration",
        type=float,
        default=2.0,
        help="Network drop duration in seconds (default: 2.0)"
    )
    parser.add_argument(
        "--stability",
        action="store_true",
        help="Also run connection stability test"
    )
    
    args = parser.parse_args()
    
    # Test network drop recovery
    results = await test_network_drop_recovery(
        host=args.host,
        num_attempts=args.attempts,
        drop_duration=args.drop_duration
    )
    
    # Test connection stability if requested
    if args.stability:
        print()
        await test_connection_stability(host=args.host, duration=30.0)
    
    # Return success if most recoveries succeeded
    successful = sum(1 for r in results if r.success)
    return 0 if successful >= len(results) * 0.8 else 1  # 80% success rate required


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


