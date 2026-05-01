"""
Week 2 - Performance Analysis Script
Analyzes CPU profiles, memory usage, and benchmark results

Usage:
    python scripts/analyze_performance.py [--profile <file>] [--benchmark <file>] [--memory]
"""

import json
import sys
import pstats
import cProfile
import psutil
import os
from pathlib import Path
from typing import Optional

def analyze_cpu_profile(profile_file: str):
    """
    Analyze CPU profiling data from cProfile
    
    Args:
        profile_file: Path to .prof file
    """
    profile_path = Path(profile_file)
    if not profile_path.exists():
        print(f"[ERROR] Profile file not found: {profile_file}")
        return
    
    try:
        stats = pstats.Stats(str(profile_path))
        
        print("=" * 70)
        print("CPU PROFILING ANALYSIS")
        print("=" * 70)
        print()
        
        print("Top 20 Functions by Cumulative Time:")
        print("-" * 70)
        stats.sort_stats('cumulative').print_stats(20)
        
        print("\nTop 20 Functions by Total Time:")
        print("-" * 70)
        stats.sort_stats('tottime').print_stats(20)
        
        print("=" * 70)
        
    except Exception as e:
        print(f"[ERROR] Failed to analyze profile: {e}")

def analyze_memory_usage(pid: Optional[int] = None):
    """
    Analyze current memory usage
    
    Args:
        pid: Process ID (default: current process)
    """
    if pid is None:
        pid = os.getpid()
    
    try:
        process = psutil.Process(pid)
        memory_info = process.memory_info()
        memory_percent = process.memory_percent()
        
        print("=" * 70)
        print("MEMORY USAGE ANALYSIS")
        print("=" * 70)
        print(f"Process ID: {pid}")
        print()
        print(f"RSS (Resident Set Size): {memory_info.rss / 1024 / 1024:.2f} MB")
        print(f"VMS (Virtual Memory Size): {memory_info.vms / 1024 / 1024:.2f} MB")
        print(f"Memory Percent: {memory_percent:.2f}%")
        print()
        
        # System memory
        system_memory = psutil.virtual_memory()
        print("System Memory:")
        print(f"  Total: {system_memory.total / 1024 / 1024 / 1024:.2f} GB")
        print(f"  Available: {system_memory.available / 1024 / 1024 / 1024:.2f} GB")
        print(f"  Used: {system_memory.percent:.1f}%")
        print("=" * 70)
        
    except psutil.NoSuchProcess:
        print(f"[ERROR] Process {pid} not found")
    except Exception as e:
        print(f"[ERROR] Failed to analyze memory: {e}")

def analyze_benchmark_results(json_file: str):
    """
    Analyze pytest-benchmark results
    
    Args:
        json_file: Path to benchmark JSON file
    """
    benchmark_path = Path(json_file)
    if not benchmark_path.exists():
        print(f"[ERROR] Benchmark file not found: {json_file}")
        return
    
    try:
        with open(benchmark_path, 'r') as f:
            data = json.load(f)
        
        print("=" * 70)
        print("BENCHMARK RESULTS ANALYSIS")
        print("=" * 70)
        print()
        
        if 'benchmarks' not in data:
            print("[ERROR] Invalid benchmark file format")
            return
        
        benchmarks = data['benchmarks']
        print(f"Total Benchmarks: {len(benchmarks)}")
        print()
        
        for benchmark in benchmarks:
            name = benchmark.get('name', 'Unknown')
            stats = benchmark.get('stats', {})
            
            mean = stats.get('mean', 0)
            stddev = stats.get('stddev', 0)
            min_time = stats.get('min', 0)
            max_time = stats.get('max', 0)
            median = stats.get('median', 0)
            
            print(f"Benchmark: {name}")
            print("-" * 70)
            print(f"  Mean:     {mean*1000:8.2f} ms")
            print(f"  Median:   {median*1000:8.2f} ms")
            print(f"  StdDev:   {stddev*1000:8.2f} ms")
            print(f"  Min:      {min_time*1000:8.2f} ms")
            print(f"  Max:      {max_time*1000:8.2f} ms")
            print()
        
        print("=" * 70)
        
    except json.JSONDecodeError:
        print(f"[ERROR] Invalid JSON file: {json_file}")
    except Exception as e:
        print(f"[ERROR] Failed to analyze benchmarks: {e}")

def analyze_resource_profile(json_file: str):
    """
    Analyze resource monitoring results from profile_load_test.py
    
    Args:
        json_file: Path to resource profile JSON file
    """
    profile_path = Path(json_file)
    if not profile_path.exists():
        print(f"[ERROR] Profile file not found: {json_file}")
        return
    
    try:
        with open(profile_path, 'r') as f:
            data = json.load(f)
        
        summary = data.get('summary', {})
        metrics = data.get('metrics', [])
        
        print("=" * 70)
        print("RESOURCE PROFILE ANALYSIS")
        print("=" * 70)
        print()
        
        if summary:
            print("Summary:")
            print(f"  Duration: {summary.get('duration', 0)} seconds")
            print(f"  Samples: {summary.get('samples', 0)}")
            print()
            print("CPU Usage:")
            print(f"  Average: {summary.get('avg_cpu', 0):.1f}%")
            print(f"  Maximum: {summary.get('max_cpu', 0):.1f}%")
            print(f"  Minimum: {summary.get('min_cpu', 0):.1f}%")
            print()
            print("Memory Usage:")
            print(f"  Average: {summary.get('avg_memory_mb', 0):.1f} MB")
            print(f"  Maximum: {summary.get('max_memory_mb', 0):.1f} MB")
            print(f"  Minimum: {summary.get('min_memory_mb', 0):.1f} MB")
            print()
        
        if metrics:
            # Find peak usage
            peak_cpu = max(m.get('cpu_percent', 0) for m in metrics)
            peak_memory = max(m.get('memory_mb', 0) for m in metrics)
            
            print("Peak Usage:")
            print(f"  CPU: {peak_cpu:.1f}%")
            print(f"  Memory: {peak_memory:.1f} MB")
            print()
        
        print("=" * 70)
        
    except json.JSONDecodeError:
        print(f"[ERROR] Invalid JSON file: {json_file}")
    except Exception as e:
        print(f"[ERROR] Failed to analyze resource profile: {e}")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Week 2: Analyze performance data",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--profile",
        type=str,
        help="CPU profile file (.prof) to analyze"
    )
    
    parser.add_argument(
        "--benchmark",
        type=str,
        help="Benchmark JSON file to analyze"
    )
    
    parser.add_argument(
        "--resource-profile",
        type=str,
        help="Resource profile JSON file to analyze"
    )
    
    parser.add_argument(
        "--memory",
        action="store_true",
        help="Analyze current memory usage"
    )
    
    parser.add_argument(
        "--pid",
        type=int,
        help="Process ID for memory analysis (default: current process)"
    )
    
    args = parser.parse_args()
    
    if not any([args.profile, args.benchmark, args.resource_profile, args.memory]):
        parser.print_help()
        print()
        print("Examples:")
        print("  python scripts/analyze_performance.py --memory")
        print("  python scripts/analyze_performance.py --profile profile.prof")
        print("  python scripts/analyze_performance.py --benchmark benchmark_results.json")
        print("  python scripts/analyze_performance.py --resource-profile profile_50_users.json")
        sys.exit(1)
    
    if args.profile:
        analyze_cpu_profile(args.profile)
        print()
    
    if args.benchmark:
        analyze_benchmark_results(args.benchmark)
        print()
    
    if args.resource_profile:
        analyze_resource_profile(args.resource_profile)
        print()
    
    if args.memory:
        analyze_memory_usage(args.pid)
        print()
    
    return 0

if __name__ == "__main__":
    import argparse
    sys.exit(main())


