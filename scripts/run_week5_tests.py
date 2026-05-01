"""
Week 5 - Run All Audio Quality & Codec Tests
Test runner for Week 5 validation

Usage:
    python scripts/run_week5_tests.py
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
    """Run all Week 5 tests"""
    print("="*70)
    print("WEEK 5 - AUDIO QUALITY & CODEC TESTING")
    print("="*70)
    print()
    
    tests_dir = Path(__file__).parent.parent / "tests"
    
    results = {}
    
    # Test 1: Echo Return Loss
    print("\n" + "="*70)
    print("TEST 1: ECHO RETURN LOSS")
    print("="*70)
    print()
    
    echo_loss_script = tests_dir / "audio_echo_loss.py"
    if echo_loss_script.exists():
        success = run_test(
            str(echo_loss_script),
            "Echo Return Loss Measurement (target: > 45 dB)",
            timeout=60
        )
        results['echo_loss'] = success
    else:
        print("[ERROR] Echo loss test script not found")
        results['echo_loss'] = False
    
    # Test 2: Noise Reduction
    print("\n" + "="*70)
    print("TEST 2: NOISE REDUCTION")
    print("="*70)
    print()
    
    noise_reduction_script = tests_dir / "audio_noise_reduction.py"
    if noise_reduction_script.exists():
        success = run_test(
            str(noise_reduction_script),
            "Noise Reduction Measurement (target: > 30 dB)",
            timeout=60
        )
        results['noise_reduction'] = success
    else:
        print("[ERROR] Noise reduction test script not found")
        results['noise_reduction'] = False
    
    # Test 3: Codec Validation
    print("\n" + "="*70)
    print("TEST 3: CODEC VALIDATION")
    print("="*70)
    print()
    
    codec_script = tests_dir / "codec_validation.py"
    if codec_script.exists():
        success = run_test(
            str(codec_script),
            "Codec Validation (VP8, VP9, H.264, Opus)",
            timeout=120
        )
        results['codec_validation'] = success
    else:
        print("[ERROR] Codec validation test script not found")
        results['codec_validation'] = False
    
    # Summary
    print("\n" + "="*70)
    print("WEEK 5 TEST SUMMARY")
    print("="*70)
    
    for test_name, success in results.items():
        status = "[PASS]" if success else "[FAIL]"
        print(f"{test_name.replace('_', ' ').title():<30} {status}")
    
    all_passed = all(results.values())
    
    print("="*70)
    if all_passed:
        print("\n[PASS] ALL WEEK 5 TESTS COMPLETED")
    else:
        print("\n[WARN] SOME TESTS HAD ISSUES - Check output above")
    print("="*70)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())


