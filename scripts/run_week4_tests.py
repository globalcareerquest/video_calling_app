"""
Week 4 - Run All Video Quality Tests
Test runner for Week 4 validation

Usage:
    python scripts/run_week4_tests.py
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
    """Run all Week 4 tests"""
    print("="*70)
    print("WEEK 4 - VIDEO QUALITY METRICS TESTING")
    print("="*70)
    print()
    
    tests_dir = Path(__file__).parent.parent / "tests"
    
    results = {}
    
    # Test 1: PSNR
    print("\n" + "="*70)
    print("TEST 1: PSNR CALCULATION")
    print("="*70)
    print()
    
    psnr_script = tests_dir / "video_quality_psnr.py"
    if psnr_script.exists():
        success = run_test(
            str(psnr_script),
            "PSNR Calculation (target: > 40 dB)",
            timeout=60
        )
        results['psnr'] = success
    else:
        print("[ERROR] PSNR test script not found")
        results['psnr'] = False
    
    # Test 2: SSIM
    print("\n" + "="*70)
    print("TEST 2: SSIM CALCULATION")
    print("="*70)
    print()
    
    ssim_script = tests_dir / "video_quality_ssim.py"
    if ssim_script.exists():
        success = run_test(
            str(ssim_script),
            "SSIM Calculation (target: > 0.95)",
            timeout=60
        )
        results['ssim'] = success
    else:
        print("[ERROR] SSIM test script not found")
        results['ssim'] = False
    
    # Test 3: Frame Drop Tracking
    print("\n" + "="*70)
    print("TEST 3: FRAME DROP TRACKING")
    print("="*70)
    print()
    
    frame_drops_script = tests_dir / "video_frame_drops.py"
    if frame_drops_script.exists():
        success = run_test(
            str(frame_drops_script),
            "Frame Drop Tracking (target: < 1% @ 30fps)",
            timeout=30
        )
        results['frame_drops'] = success
    else:
        print("[ERROR] Frame drops test script not found")
        results['frame_drops'] = False
    
    # Test 4: VMAF (Optional)
    print("\n" + "="*70)
    print("TEST 4: VMAF SETUP (OPTIONAL)")
    print("="*70)
    print()
    
    vmaf_script = tests_dir / "video_quality_vmaf.py"
    if vmaf_script.exists():
        success = run_test(
            str(vmaf_script),
            "VMAF Setup Check (optional, target: > 90/100)",
            timeout=30
        )
        results['vmaf'] = success
    else:
        print("[INFO] VMAF test script not found (optional)")
        results['vmaf'] = True  # Don't fail if optional
    
    # Summary
    print("\n" + "="*70)
    print("WEEK 4 TEST SUMMARY")
    print("="*70)
    
    for test_name, success in results.items():
        status = "[PASS]" if success else "[FAIL]"
        print(f"{test_name.replace('_', ' ').title():<30} {status}")
    
    # Core tests (excluding optional VMAF)
    core_tests = ['psnr', 'ssim', 'frame_drops']
    core_passed = all(results.get(test, False) for test in core_tests)
    
    print("="*70)
    if core_passed:
        print("\n[PASS] ALL CORE WEEK 4 TESTS COMPLETED")
    else:
        print("\n[WARN] SOME CORE TESTS HAD ISSUES - Check output above")
    print("="*70)
    
    return 0 if core_passed else 1


if __name__ == "__main__":
    sys.exit(main())


