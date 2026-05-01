"""
Week 6 - Run All Failover & Recovery Tests
Test runner for Week 6 validation

Usage:
    python scripts/run_week6_tests.py
"""

import subprocess
import sys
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
            capture_output=False,
            text=True
        )
        
        if result.returncode == 0:
            print(f"\n[PASS] {description} - COMPLETED")
        else:
            print(f"\n[WARN] {description} - COMPLETED WITH WARNINGS (exit code: {result.returncode})")
        
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"\n[ERROR] {description} - TIMEOUT (exceeded {timeout}s)")
        return False
    except Exception as e:
        print(f"\n[ERROR] {description} - ERROR: {e}")
        return False


def main():
    """Run all Week 6 tests"""
    print("="*70)
    print("WEEK 6 - FAILOVER & RECOVERY TESTING")
    print("="*70)
    print()
    
    tests_dir = Path(__file__).parent.parent / "tests"
    
    results = {}
    
    # Test 1: Network Drop Recovery
    print("\n" + "="*70)
    print("TEST 1: NETWORK DROP RECOVERY")
    print("="*70)
    print()
    
    network_drop_script = tests_dir / "failover_network_drop.py"
    if network_drop_script.exists():
        success = run_test(
            str(network_drop_script),
            "Network Drop Recovery (target: < 2s)",
            timeout=120
        )
        results['network_drop'] = success
    else:
        print("[ERROR] Network drop test script not found")
        results['network_drop'] = False
    
    # Test 2: Process Failure
    print("\n" + "="*70)
    print("TEST 2: PROCESS FAILURE")
    print("="*70)
    print()
    
    process_failure_script = tests_dir / "failover_process_failure.py"
    if process_failure_script.exists():
        success = run_test(
            str(process_failure_script),
            "Process Failure Recovery",
            timeout=60
        )
        results['process_failure'] = success
    else:
        print("[ERROR] Process failure test script not found")
        results['process_failure'] = False
    
    # Test 3: Chaos Engineering
    print("\n" + "="*70)
    print("TEST 3: CHAOS ENGINEERING")
    print("="*70)
    print()
    
    chaos_script = tests_dir / "chaos_engineering.py"
    if chaos_script.exists():
        success = run_test(
            str(chaos_script),
            "Chaos Engineering (CPU, Memory, Network)",
            timeout=180
        )
        results['chaos'] = success
    else:
        print("[ERROR] Chaos engineering test script not found")
        results['chaos'] = False
    
    # Summary
    print("\n" + "="*70)
    print("WEEK 6 TEST SUMMARY")
    print("="*70)
    
    for test_name, success in results.items():
        status = "[PASS]" if success else "[FAIL]"
        print(f"{test_name.replace('_', ' ').title():<30} {status}")
    
    all_passed = all(results.values())
    
    print("="*70)
    if all_passed:
        print("\n[PASS] ALL WEEK 6 TESTS COMPLETED")
    else:
        print("\n[WARN] SOME TESTS HAD ISSUES - Check output above")
    print("="*70)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())


