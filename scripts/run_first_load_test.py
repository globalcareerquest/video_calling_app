"""
Week 1 - Day 5: Run First Locust Load Test
This script helps you run your first load test with 10 users

Usage:
    python scripts/run_first_load_test.py

Or with custom parameters:
    python scripts/run_first_load_test.py --users 20 --spawn-rate 5 --duration 120
"""

import subprocess
import sys
import argparse
import time
import os
from pathlib import Path

def check_server_running(host: str = "http://localhost:8000", timeout: int = 5) -> bool:
    """Check if the server is running"""
    try:
        # Use urllib (built-in) instead of requests
        import urllib.request
        import urllib.error
        req = urllib.request.Request(f"{host}/health")
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.status == 200
    except (urllib.error.URLError, urllib.error.HTTPError, Exception):
        return False

def run_locust_test(
    users: int = 10,
    spawn_rate: int = 2,
    duration: str = "60s",
    host: str = "http://localhost:8000",
    headless: bool = True,
    csv_prefix: str = "results_week1_first_test"
) -> int:
    """
    Run Locust load test
    
    Args:
        users: Number of concurrent users
        spawn_rate: Users to spawn per second
        duration: Test duration (e.g., "60s", "5m")
        host: Target server URL
        headless: Run in headless mode (no web UI)
        csv_prefix: Prefix for CSV output files
    
    Returns:
        Exit code (0 for success)
    """
    print("=" * 70)
    print("WEEK 1 - FIRST LOAD TEST")
    print("=" * 70)
    print()
    
    # Check if server is running
    print(f"Checking if server is running at {host}...")
    if not check_server_running(host):
        print(f"[ERROR] Server is not running at {host}")
        print()
        print("Please start the server first:")
        print("  Terminal 1: python main.py")
        print("  Or: python -m server")
        print()
        print("Then run this script again.")
        return 1
    
    print(f"[OK] Server is running at {host}")
    print()
    
    # Build Locust command
    locustfile = Path(__file__).parent.parent / "locustfile.py"
    if not locustfile.exists():
        print(f"[ERROR] locustfile.py not found at {locustfile}")
        return 1
    
    cmd = [
        "locust",
        "-f", str(locustfile),
        "--host", host,
        "--users", str(users),
        "--spawn-rate", str(spawn_rate),
        "--run-time", duration,
    ]
    
    if headless:
        cmd.extend(["--headless"])
        cmd.extend(["--csv", csv_prefix])
        print(f"Running in HEADLESS mode...")
    else:
        print(f"Starting Locust web UI...")
        print(f"Open browser: http://localhost:8089")
        print(f"Enter: {users} users, {spawn_rate} spawn rate, click 'Start'")
    
    print()
    print("Test Configuration:")
    print(f"  Users: {users}")
    print(f"  Spawn Rate: {spawn_rate} users/second")
    print(f"  Duration: {duration}")
    print(f"  Target: {host}")
    print()
    
    if headless:
        print("Starting test...")
        print("=" * 70)
        print()
    
    # Run Locust
    try:
        result = subprocess.run(cmd, check=False)
        
        if headless:
            print()
            print("=" * 70)
            print("TEST COMPLETED")
            print("=" * 70)
            print()
            print("Results saved to:")
            print(f"  - {csv_prefix}_stats.csv (statistics)")
            print(f"  - {csv_prefix}_failures.csv (failures)")
            print(f"  - {csv_prefix}_exceptions.csv (exceptions)")
            print()
            print("View results:")
            print(f"  - Open CSV files in Excel or any spreadsheet application")
            print(f"  - Or use: python scripts/analyze_locust_results.py {csv_prefix}_stats.csv")
        
        return result.returncode
        
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        return 130
    except FileNotFoundError:
        print("[ERROR] Locust not found. Please install:")
        print("  pip install locust")
        return 1
    except Exception as e:
        print(f"[ERROR] {e}")
        return 1

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Run first Locust load test for Week 1",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run with default settings (10 users, 60 seconds)
  python scripts/run_first_load_test.py
  
  # Run with 20 users for 2 minutes
  python scripts/run_first_load_test.py --users 20 --duration 2m
  
  # Run with web UI (interactive)
  python scripts/run_first_load_test.py --web-ui
  
  # Custom test
  python scripts/run_first_load_test.py --users 50 --spawn-rate 5 --duration 300s
        """
    )
    
    parser.add_argument(
        "--users", "-u",
        type=int,
        default=10,
        help="Number of concurrent users (default: 10)"
    )
    
    parser.add_argument(
        "--spawn-rate", "-r",
        type=int,
        default=2,
        help="Users to spawn per second (default: 2)"
    )
    
    parser.add_argument(
        "--duration", "-t",
        type=str,
        default="60s",
        help="Test duration (e.g., 60s, 5m, 1h) (default: 60s)"
    )
    
    parser.add_argument(
        "--host",
        type=str,
        default="http://localhost:8000",
        help="Target server URL (default: http://localhost:8000)"
    )
    
    parser.add_argument(
        "--web-ui",
        action="store_true",
        help="Run with web UI instead of headless mode"
    )
    
    parser.add_argument(
        "--csv-prefix",
        type=str,
        default="results_week1_first_test",
        help="Prefix for CSV output files (default: results_week1_first_test)"
    )
    
    args = parser.parse_args()
    
    return run_locust_test(
        users=args.users,
        spawn_rate=args.spawn_rate,
        duration=args.duration,
        host=args.host,
        headless=not args.web_ui,
        csv_prefix=args.csv_prefix
    )

if __name__ == "__main__":
    sys.exit(main())

