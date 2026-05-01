"""
Week 2 - Compare Test Results
Compares results from 10, 50, and 100 user tests

Usage:
    python scripts/compare_week2_results.py
"""

import csv
import json
import sys
from pathlib import Path
from typing import Dict, Optional

def load_locust_stats(csv_file: str) -> Optional[Dict]:
    """Load Locust statistics from CSV file"""
    csv_path = Path(csv_file)
    if not csv_path.exists():
        return None
    
    try:
        with open(csv_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('Type') == 'Aggregated':
                    return {
                        'total_requests': int(row.get('Request Count', 0)),
                        'failures': int(row.get('Failure Count', 0)),
                        'failure_rate': float(row.get('Failure Count', 0)) / float(row.get('Request Count', 1)) * 100 if int(row.get('Request Count', 0)) > 0 else 0,
                        'avg_response_time': float(row.get('Average Response Time', 0)),
                        'median_response_time': float(row.get('Median Response Time', 0)),
                        'min_response_time': float(row.get('Min Response Time', 0)),
                        'max_response_time': float(row.get('Max Response Time', 0)),
                        'p95': float(row.get('95%', 0)),
                        'p99': float(row.get('99%', 0)),
                        'requests_per_sec': float(row.get('Requests/s', 0))
                    }
    except Exception as e:
        print(f"[ERROR] Failed to load {csv_file}: {e}")
        return None
    
    return None

def load_resource_profile(json_file: str) -> Optional[Dict]:
    """Load resource profile from JSON file"""
    json_path = Path(json_file)
    if not json_path.exists():
        return None
    
    try:
        with open(json_path, 'r') as f:
            data = json.load(f)
            return data.get('summary', {})
    except Exception as e:
        print(f"[ERROR] Failed to load {json_file}: {e}")
        return None

def main():
    """Main entry point"""
    print("=" * 70)
    print("WEEK 2 - TEST RESULTS COMPARISON")
    print("=" * 70)
    print()
    
    # Load results
    results = {}
    
    # 10 users (Week 1)
    week1_stats = load_locust_stats("results_week1_first_test_stats.csv")
    if week1_stats:
        results['10_users'] = {'locust': week1_stats}
    
    # 50 users (Week 2)
    week2_50_stats = load_locust_stats("results_50_users_stats.csv")
    week2_50_resources = load_resource_profile("profile_50_users.json")
    if week2_50_stats or week2_50_resources:
        results['50_users'] = {
            'locust': week2_50_stats,
            'resources': week2_50_resources
        }
    
    # 100 users (Week 2)
    week2_100_stats = load_locust_stats("results_100_users_stats.csv")
    week2_100_resources = load_resource_profile("profile_100_users.json")
    if week2_100_stats or week2_100_resources:
        results['100_users'] = {
            'locust': week2_100_stats,
            'resources': week2_100_resources
        }
    
    if not results:
        print("[ERROR] No test results found")
        print()
        print("Expected files:")
        print("  - results_week1_first_test_stats.csv (10 users)")
        print("  - results_50_users_stats.csv (50 users)")
        print("  - results_100_users_stats.csv (100 users)")
        print("  - profile_50_users.json (50 users resources)")
        print("  - profile_100_users.json (100 users resources)")
        return 1
    
    # Print comparison
    print("LOAD TEST RESULTS COMPARISON")
    print("-" * 70)
    print()
    
    if '10_users' in results and results['10_users'].get('locust'):
        stats = results['10_users']['locust']
        print("10 Users (Week 1):")
        print(f"  Requests: {stats['total_requests']:,}")
        print(f"  Failures: {stats['failures']:,} ({stats['failure_rate']:.2f}%)")
        print(f"  Avg Response: {stats['avg_response_time']:.2f} ms")
        print(f"  P95: {stats['p95']:.2f} ms")
        print(f"  Requests/sec: {stats['requests_per_sec']:.2f}")
        print()
    
    if '50_users' in results:
        if results['50_users'].get('locust'):
            stats = results['50_users']['locust']
            print("50 Users (Week 2):")
            print(f"  Requests: {stats['total_requests']:,}")
            print(f"  Failures: {stats['failures']:,} ({stats['failure_rate']:.2f}%)")
            print(f"  Avg Response: {stats['avg_response_time']:.2f} ms")
            print(f"  P95: {stats['p95']:.2f} ms")
            print(f"  Requests/sec: {stats['requests_per_sec']:.2f}")
        
        if results['50_users'].get('resources'):
            res = results['50_users']['resources']
            print("  Resources:")
            print(f"    Avg CPU: {res.get('avg_cpu', 0):.1f}%")
            print(f"    Max CPU: {res.get('max_cpu', 0):.1f}%")
            print(f"    Avg Memory: {res.get('avg_memory_mb', 0):.1f} MB")
            print(f"    Max Memory: {res.get('max_memory_mb', 0):.1f} MB")
        print()
    
    if '100_users' in results:
        if results['100_users'].get('locust'):
            stats = results['100_users']['locust']
            print("100 Users (Week 2):")
            print(f"  Requests: {stats['total_requests']:,}")
            print(f"  Failures: {stats['failures']:,} ({stats['failure_rate']:.2f}%)")
            print(f"  Avg Response: {stats['avg_response_time']:.2f} ms")
            print(f"  P95: {stats['p95']:.2f} ms")
            print(f"  Requests/sec: {stats['requests_per_sec']:.2f}")
        
        if results['100_users'].get('resources'):
            res = results['100_users']['resources']
            print("  Resources:")
            print(f"    Avg CPU: {res.get('avg_cpu', 0):.1f}%")
            print(f"    Max CPU: {res.get('max_cpu', 0):.1f}%")
            print(f"    Avg Memory: {res.get('avg_memory_mb', 0):.1f} MB")
            print(f"    Max Memory: {res.get('max_memory_mb', 0):.1f} MB")
        print()
    
    # Scaling analysis
    print("SCALING ANALYSIS")
    print("-" * 70)
    
    if '10_users' in results and '50_users' in results:
        if results['10_users'].get('locust') and results['50_users'].get('locust'):
            stats10 = results['10_users']['locust']
            stats50 = results['50_users']['locust']
            
            req_ratio = stats50['total_requests'] / stats10['total_requests'] if stats10['total_requests'] > 0 else 0
            rps_ratio = stats50['requests_per_sec'] / stats10['requests_per_sec'] if stats10['requests_per_sec'] > 0 else 0
            
            print("10 → 50 Users:")
            print(f"  Request scaling: {req_ratio:.2f}x (expected: ~5x)")
            print(f"  Throughput scaling: {rps_ratio:.2f}x (expected: ~5x)")
            print()
    
    if '50_users' in results and '100_users' in results:
        if results['50_users'].get('locust') and results['100_users'].get('locust'):
            stats50 = results['50_users']['locust']
            stats100 = results['100_users']['locust']
            
            req_ratio = stats100['total_requests'] / stats50['total_requests'] if stats50['total_requests'] > 0 else 0
            rps_ratio = stats100['requests_per_sec'] / stats50['requests_per_sec'] if stats50['requests_per_sec'] > 0 else 0
            
            print("50 → 100 Users:")
            print(f"  Request scaling: {req_ratio:.2f}x (expected: ~2x)")
            print(f"  Throughput scaling: {rps_ratio:.2f}x (expected: ~2x)")
            print()
    
    print("=" * 70)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())


