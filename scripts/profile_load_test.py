"""
Week 2 - Resource Monitoring Script
Monitors CPU and memory usage during load tests

Usage:
    python scripts/profile_load_test.py <PID> <duration>
    
Example:
    python scripts/profile_load_test.py 12345 300
"""

import sys
import time
import psutil
import os
import json
from datetime import datetime
from pathlib import Path

def monitor_resources(pid, duration=300, interval=1, output_file=None):
    """
    Monitor CPU and memory usage during load test
    
    Args:
        pid: Process ID to monitor
        duration: Duration in seconds
        interval: Sampling interval in seconds
        output_file: Optional file to save metrics to
    
    Returns:
        List of metrics dictionaries
    """
    try:
        process = psutil.Process(pid)
    except psutil.NoSuchProcess:
        print(f"[ERROR] Process {pid} not found")
        return []
    except psutil.AccessDenied:
        print(f"[ERROR] Access denied to process {pid}")
        return []
    
    metrics = []
    start_time = time.time()
    
    print(f"Monitoring process {pid} for {duration} seconds...")
    print(f"Sampling interval: {interval} seconds")
    print("-" * 70)
    
    try:
        while time.time() - start_time < duration:
            try:
                cpu_percent = process.cpu_percent(interval=interval)
                memory_info = process.memory_info()
                memory_mb = memory_info.rss / 1024 / 1024
                
                timestamp = datetime.now().isoformat()
                elapsed = time.time() - start_time
                
                metric = {
                    'timestamp': timestamp,
                    'elapsed_seconds': round(elapsed, 2),
                    'cpu_percent': round(cpu_percent, 2),
                    'memory_mb': round(memory_mb, 2)
                }
                metrics.append(metric)
                
                print(f"[{elapsed:6.1f}s] CPU: {cpu_percent:5.1f}%, Memory: {memory_mb:7.1f} MB")
                
            except psutil.NoSuchProcess:
                print(f"[WARNING] Process {pid} terminated")
                break
            except Exception as e:
                print(f"[WARNING] Error sampling: {e}")
                time.sleep(interval)
                continue
            
            time.sleep(interval)
    
    except KeyboardInterrupt:
        print("\n[INFO] Monitoring interrupted by user")
    
    # Calculate statistics
    if metrics:
        avg_cpu = sum(m['cpu_percent'] for m in metrics) / len(metrics)
        avg_memory = sum(m['memory_mb'] for m in metrics) / len(metrics)
        max_cpu = max(m['cpu_percent'] for m in metrics)
        max_memory = max(m['memory_mb'] for m in metrics)
        min_cpu = min(m['cpu_percent'] for m in metrics)
        min_memory = min(m['memory_mb'] for m in metrics)
        
        print("\n" + "=" * 70)
        print("RESOURCE MONITORING SUMMARY")
        print("=" * 70)
        print(f"Duration: {duration} seconds")
        print(f"Samples: {len(metrics)}")
        print()
        print("CPU Usage:")
        print(f"  Average: {avg_cpu:.1f}%")
        print(f"  Maximum: {max_cpu:.1f}%")
        print(f"  Minimum: {min_cpu:.1f}%")
        print()
        print("Memory Usage:")
        print(f"  Average: {avg_memory:.1f} MB")
        print(f"  Maximum: {max_memory:.1f} MB")
        print(f"  Minimum: {min_memory:.1f} MB")
        print("=" * 70)
        
        # Save to file if specified
        if output_file:
            output_path = Path(output_file)
            with open(output_path, 'w') as f:
                json.dump({
                    'summary': {
                        'duration': duration,
                        'samples': len(metrics),
                        'avg_cpu': round(avg_cpu, 2),
                        'max_cpu': round(max_cpu, 2),
                        'min_cpu': round(min_cpu, 2),
                        'avg_memory_mb': round(avg_memory, 2),
                        'max_memory_mb': round(max_memory, 2),
                        'min_memory_mb': round(min_memory, 2)
                    },
                    'metrics': metrics
                }, f, indent=2)
            print(f"\n[INFO] Metrics saved to: {output_file}")
    
    return metrics

def find_server_process(port=8000):
    """
    Find server process by port
    
    Args:
        port: Port number to search for
    
    Returns:
        Process ID or None
    """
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

def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python scripts/profile_load_test.py <PID> <duration> [output_file]")
        print("   or: python scripts/profile_load_test.py --port <port> <duration> [output_file]")
        print()
        print("Examples:")
        print("  python scripts/profile_load_test.py 12345 300")
        print("  python scripts/profile_load_test.py 12345 300 profile_50_users.json")
        print("  python scripts/profile_load_test.py --port 8000 300")
        sys.exit(1)
    
    # Check if using port-based detection
    if sys.argv[1] == '--port':
        if len(sys.argv) < 3:
            print("[ERROR] Port number required")
            sys.exit(1)
        port = int(sys.argv[2])
        duration = int(sys.argv[3]) if len(sys.argv) > 3 else 300
        output_file = sys.argv[4] if len(sys.argv) > 4 else None
        
        pid = find_server_process(port)
        if not pid:
            print(f"[ERROR] No process found listening on port {port}")
            print("[INFO] Make sure your server is running")
            sys.exit(1)
        print(f"[INFO] Found process {pid} on port {port}")
    else:
        pid = int(sys.argv[1])
        duration = int(sys.argv[2]) if len(sys.argv) > 2 else 300
        output_file = sys.argv[3] if len(sys.argv) > 3 else None
    
    metrics = monitor_resources(pid, duration, interval=1, output_file=output_file)
    
    if not metrics:
        sys.exit(1)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

