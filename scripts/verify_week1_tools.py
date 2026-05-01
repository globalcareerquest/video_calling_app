"""
Week 1 Tool Verification Script
Verifies that all required tools for load testing are installed and working
Run with: python scripts/verify_week1_tools.py
"""

import sys
import subprocess
from typing import Dict, Tuple

def check_package(package_name: str, import_name: str = None, version_flag: str = "--version") -> Tuple[bool, str]:
    """
    Check if a Python package is installed
    
    Args:
        package_name: Name of the package (for pip)
        import_name: Name to import (if different from package_name)
        version_flag: Flag to get version (--version or -V)
    
    Returns:
        Tuple of (is_installed, version_info)
    """
    if import_name is None:
        import_name = package_name.replace("-", "_")
    
    try:
        # Try to import the package
        module = __import__(import_name)
        version = getattr(module, '__version__', 'unknown')
        return True, version
    except ImportError:
        # Try to get version via command line
        try:
            result = subprocess.run(
                [sys.executable, "-m", package_name, version_flag],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return True, result.stdout.strip()
            else:
                return False, "Not installed"
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False, "Not installed"

def check_locust() -> Tuple[bool, str]:
    """Check if Locust is installed"""
    try:
        result = subprocess.run(
            ["locust", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            return True, result.stdout.strip()
        else:
            return False, "Not installed"
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False, "Not installed"

def check_pytest_benchmark() -> Tuple[bool, str]:
    """Check if pytest-benchmark is installed"""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--benchmark-only", "--help"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            # Try to get version
            installed, version = check_package("pytest-benchmark", "pytest_benchmark")
            return installed, version if installed else "Installed (version unknown)"
        else:
            return False, "Not installed"
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False, "Not installed"

def main():
    """Run all verification checks"""
    print("=" * 70)
    print("WEEK 1 TOOL VERIFICATION")
    print("=" * 70)
    print()
    
    checks: Dict[str, Tuple[bool, str]] = {}
    
    # Check Locust
    print("Checking Locust...")
    checks["Locust"] = check_locust()
    
    # Check pytest-benchmark
    print("Checking pytest-benchmark...")
    checks["pytest-benchmark"] = check_pytest_benchmark()
    
    # Check profiling tools
    print("Checking memory-profiler...")
    checks["memory-profiler"] = check_package("memory-profiler", "memory_profiler")
    
    print("Checking psutil...")
    checks["psutil"] = check_package("psutil", "psutil")
    
    print("Checking py-spy (optional)...")
    checks["py-spy"] = check_package("py-spy", "py_spy", "-V")
    
    # Check video quality tools (for future weeks)
    print("Checking opencv-python (for Week 4)...")
    checks["opencv-python"] = check_package("opencv-python", "cv2")
    
    print("Checking scikit-image (for Week 4)...")
    checks["scikit-image"] = check_package("scikit-image", "skimage")
    
    # Print results
    print()
    print("=" * 70)
    print("VERIFICATION RESULTS")
    print("=" * 70)
    print()
    
    all_installed = True
    required_tools = ["Locust", "pytest-benchmark", "memory-profiler", "psutil"]
    optional_tools = ["py-spy", "opencv-python", "scikit-image"]
    
    for tool in required_tools + optional_tools:
        is_installed, version = checks.get(tool, (False, "Not checked"))
        status = "[OK]" if is_installed else "[MISSING]"
        tool_type = "(REQUIRED)" if tool in required_tools else "(OPTIONAL)"
        
        print(f"{status} {tool:20} {tool_type:12} {version}")
        
        if tool in required_tools and not is_installed:
            all_installed = False
    
    print()
    print("=" * 70)
    
    if all_installed:
        print("[SUCCESS] ALL REQUIRED TOOLS INSTALLED - Ready for Week 1!")
        print()
        print("Next steps:")
        print("  1. Review enhanced locustfile.py")
        print("  2. Run: python scripts/run_first_load_test.py")
        print("  3. Or use Locust web UI: locust -f locustfile.py --host=http://localhost:8000")
    else:
        print("[ERROR] SOME REQUIRED TOOLS MISSING")
        print()
        print("Install missing tools with:")
        print("  pip install -r requirements.txt")
        print()
        print("Or install individually:")
        for tool in required_tools:
            if not checks.get(tool, (False, ""))[0]:
                print(f"  pip install {tool.lower()}")
    
    print("=" * 70)
    
    return 0 if all_installed else 1

if __name__ == "__main__":
    sys.exit(main())

