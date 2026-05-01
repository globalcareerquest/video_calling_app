"""
Week 2 - Automated Scale Testing
Runs 50 and 100 user tests with resource monitoring

Usage:
    python scripts/run_week2_tests.py [--users 50|100|both] [--duration 300] [--skip-monitoring]
"""

import subprocess
import sys
import argparse
import time
import psutil
from pathlib import Path

def check_server_running(host: str = "http://localhost:8000", timeout: int = 5) -> bool:
    """Check if the server is running"""
    try:
        import urllib.request
        import urllib.error
        req = urllib.request.Request(f"{host}/health")
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.status == 200
    except (urllib.error.URLError, urllib.error.HTTPError, Exception):
        return False

def find_server_pid(port=8000):
    """Find server process ID by port"""
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            connections = proc.net_connections()
            if connections:
                for conn in connections:
                    if conn.laddr.port == port:
                        return proc.info['pid']
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
        except Exception:
            continue
    return None

def run_load_test(users, spawn_rate, duration, host, csv_prefix, monitor_pid=None):
    """
    Run a load test with optional resource monitoring
    
    Args:
        users: Number of concurrent users
        spawn_rate: Users to spawn per second
        duration: Test duration in seconds
        host: Target server URL
        csv_prefix: Prefix for CSV output files
        monitor_pid: Optional process ID to monitor
    
    Returns:
        Exit code (0 for success)
    """
    print("=" * 70)
    print(f"WEEK 2 - SCALE TEST: {users} CONCURRENT USERS")
    print("=" * 70)
    print()
    
    # Check if server is running
    if not check_server_running(host):
        print(f"[ERROR] Server is not running at {host}")
        print("Please start the server first: python main.py")
        return 1
    
    print(f"[OK] Server is running at {host}")
    
    # Start resource monitoring if PID provided
    monitor_process = None
    if monitor_pid:
        print(f"[INFO] Starting resource monitoring for PID {monitor_pid}...")
        monitor_cmd = [
            sys.executable,
            "scripts/profile_load_test.py",
            str(monitor_pid),
            str(duration),
            f"profile_{users}_users.json"
        ]
        try:
            monitor_process = subprocess.Popen(
                monitor_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            print(f"[OK] Resource monitoring started (PID: {monitor_process.pid})")
        except Exception as e:
            print(f"[WARNING] Could not start monitoring: {e}")
    
    # Build Locust command
    locustfile = Path(__file__).parent.parent / "locustfile.py"
    if not locustfile.exists():
        print(f"[ERROR] locustfile.py not found")
        return 1
    
    cmd = [
        "locust",
        "-f", str(locustfile),
        "--host", host,
        "--users", str(users),
        "--spawn-rate", str(spawn_rate),
        "--run-time", f"{duration}s",
        "--headless",
        "--csv", csv_prefix
    ]
    
    print()
    print("Test Configuration:")
    print(f"  Users: {users}")
    print(f"  Spawn Rate: {spawn_rate} users/second")
    print(f"  Duration: {duration} seconds")
    print(f"  Target: {host}")
    print()
    print("Starting test...")
    print("=" * 70)
    print()
    
    # Run Locust
    try:
        result = subprocess.run(cmd, check=False)
        
        # Stop monitoring if running
        if monitor_process:
            print("\n[INFO] Stopping resource monitoring...")
            monitor_process.terminate()
            try:
                monitor_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                monitor_process.kill()
        
        print()
        print("=" * 70)
        print("TEST COMPLETED")
        print("=" * 70)
        print()
        print("Results saved to:")
        print(f"  - {csv_prefix}_stats.csv (statistics)")
        print(f"  - {csv_prefix}_failures.csv (failures)")
        print(f"  - {csv_prefix}_exceptions.csv (exceptions)")
        if monitor_pid:
            print(f"  - profile_{users}_users.json (resource metrics)")
        print()
        print("Analyze results:")
        print(f"  python scripts/analyze_locust_results.py {csv_prefix}_stats.csv")
        
        return result.returncode
        
    except KeyboardInterrupt:
        print("\n\n[INFO] Test interrupted by user")
        if monitor_process:
            monitor_process.terminate()
        return 130
    except FileNotFoundError:
        print("[ERROR] Locust not found. Please install: pip install locust")
        return 1
    except Exception as e:
        print(f"[ERROR] {e}")
        return 1

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Week 2: Run scale tests (50 and 100 users)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run both 50 and 100 user tests
  python scripts/run_week2_tests.py
  
  # Run only 50 user test
  python scripts/run_week2_tests.py --users 50
  
  # Run only 100 user test
  python scripts/run_week2_tests.py --users 100
  
  # Custom duration
  python scripts/run_week2_tests.py --duration 600
  
  # Skip resource monitoring
  python scripts/run_week2_tests.py --skip-monitoring
        """
    )
    
    parser.add_argument(
        "--users",
        choices=["50", "100", "both"],
        default="both",
        help="Number of users to test (default: both)"
    )
    
    parser.add_argument(
        "--duration",
        type=int,
        default=300,
        help="Test duration in seconds (default: 300)"
    )
    
    parser.add_argument(
        "--host",
        type=str,
        default="http://localhost:8000",
        help="Target server URL (default: http://localhost:8000)"
    )
    
    parser.add_argument(
        "--skip-monitoring",
        action="store_true",
        help="Skip resource monitoring"
    )
    
    parser.add_argument(
        "--pid",
        type=int,
        help="Server process ID for monitoring (auto-detected if not provided)"
    )
    
    args = parser.parse_args()
    
    # Find server PID if not provided
    monitor_pid = None
    if not args.skip_monitoring:
        if args.pid:
            monitor_pid = args.pid
        else:
            # Extract port from host
            try:
                port = int(args.host.split(":")[-1])
                monitor_pid = find_server_pid(port)
                if monitor_pid:
                    print(f"[INFO] Auto-detected server PID: {monitor_pid}")
                else:
                    print(f"[WARNING] Could not find server process on port {port}")
                    print("[INFO] Resource monitoring will be skipped")
            except:
                print("[WARNING] Could not determine port from host")
                print("[INFO] Resource monitoring will be skipped")
    
    results = {}
    
    # Run tests
    if args.users in ["50", "both"]:
        print("\n" + "=" * 70)
        print("RUNNING 50 USER TEST")
        print("=" * 70)
        exit_code = run_load_test(
            users=50,
            spawn_rate=5,
            duration=args.duration,
            host=args.host,
            csv_prefix="results_50_users",
            monitor_pid=monitor_pid
        )
        results["50_users"] = exit_code
        time.sleep(5)  # Brief pause between tests
    
    if args.users in ["100", "both"]:
        print("\n" + "=" * 70)
        print("RUNNING 100 USER TEST")
        print("=" * 70)
        exit_code = run_load_test(
            users=100,
            spawn_rate=10,
            duration=args.duration,
            host=args.host,
            csv_prefix="results_100_users",
            monitor_pid=monitor_pid
        )
        results["100_users"] = exit_code
    
    # Summary
    print("\n" + "=" * 70)
    print("WEEK 2 TEST SUMMARY")
    print("=" * 70)
    for test_name, exit_code in results.items():
        status = "[OK]" if exit_code == 0 else "[FAILED]"
        print(f"{status} {test_name}: Exit code {exit_code}")
    print("=" * 70)
    
    # Return non-zero if any test failed
    return 0 if all(ec == 0 for ec in results.values()) else 1

if __name__ == "__main__":
    sys.exit(main())

