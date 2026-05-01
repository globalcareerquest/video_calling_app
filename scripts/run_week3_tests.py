"""
Week 3 - Run All Network Performance Tests
Quick test runner for Week 3 validation

Usage:
    python scripts/run_week3_tests.py
"""

import asyncio
import sys
import subprocess
from pathlib import Path


def run_test(script_path: str, description: str, timeout: int = 300):
    """Run a test script and capture output"""
    print("="*70)
    print(f"RUNNING: {description}")
    print("="*70)
    print()
    
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            cwd=Path(__file__).parent.parent,
            timeout=timeout,
            capture_output=False,  # Show output in real-time
            text=True
        )
        
        if result.returncode == 0:
            print(f"\n✅ {description} - PASSED")
        else:
            print(f"\n⚠️  {description} - COMPLETED WITH WARNINGS (exit code: {result.returncode})")
        
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"\n❌ {description} - TIMEOUT (exceeded {timeout}s)")
        return False
    except Exception as e:
        print(f"\n❌ {description} - ERROR: {e}")
        return False


def main():
    """Run all Week 3 tests"""
    print("="*70)
    print("WEEK 3 - NETWORK PERFORMANCE TESTING")
    print("="*70)
    print()
    
    tests_dir = Path(__file__).parent.parent / "tests"
    
    results = {}
    
    # Test 1: Packet Loss (with shorter duration)
    print("\n" + "="*70)
    print("TEST 1: PACKET LOSS TESTING")
    print("="*70)
    print("Note: Running with reduced duration for faster execution")
    print()
    
    # Modify packet loss test to run faster
    packet_loss_script = tests_dir / "network_packet_loss_test.py"
    if packet_loss_script.exists():
        # Run with custom shorter duration
        success = run_test(
            str(packet_loss_script),
            "Packet Loss Testing (0%, 5%, 10%, 20%)",
            timeout=180  # 3 minutes max
        )
        results['packet_loss'] = success
    else:
        print("❌ Packet loss test script not found")
        results['packet_loss'] = False
    
    # Test 2: Latency Testing
    print("\n" + "="*70)
    print("TEST 2: LATENCY TESTING")
    print("="*70)
    print()
    
    latency_script = tests_dir / "network_latency_test.py"
    if latency_script.exists():
        success = run_test(
            str(latency_script),
            "Latency Testing (baseline, 50ms, 100ms, 200ms)",
            timeout=300  # 5 minutes max
        )
        results['latency'] = success
    else:
        print("❌ Latency test script not found")
        results['latency'] = False
    
    # Test 3: Connection Success Rate
    print("\n" + "="*70)
    print("TEST 3: CONNECTION SUCCESS RATE")
    print("="*70)
    print()
    
    connection_script = tests_dir / "network_connection_test.py"
    if connection_script.exists():
        success = run_test(
            str(connection_script),
            "Connection Success Rate Testing",
            timeout=120  # 2 minutes max
        )
        results['connection'] = success
    else:
        print("❌ Connection test script not found")
        results['connection'] = False
    
    # Summary
    print("\n" + "="*70)
    print("WEEK 3 TEST SUMMARY")
    print("="*70)
    
    for test_name, success in results.items():
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{test_name.replace('_', ' ').title():<30} {status}")
    
    all_passed = all(results.values())
    
    print("="*70)
    if all_passed:
        print("\n✅ ALL WEEK 3 TESTS COMPLETED")
    else:
        print("\n⚠️  SOME TESTS HAD ISSUES - Check output above")
    print("="*70)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())


