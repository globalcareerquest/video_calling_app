"""
Analyze Locust CSV Results
Parses and displays statistics from Locust CSV output files

Usage:
    python scripts/analyze_locust_results.py results_week1_first_test_stats.csv
"""

import csv
import sys
import argparse
from pathlib import Path
from typing import Dict, List, Optional

def analyze_locust_csv(csv_file: str) -> Optional[Dict]:
    """
    Analyze Locust CSV results file
    
    Args:
        csv_file: Path to Locust stats CSV file
    
    Returns:
        Dictionary with analysis results, or None if error
    """
    csv_path = Path(csv_file)
    if not csv_path.exists():
        print(f"[ERROR] File not found: {csv_file}")
        return None
    
    results = {
        'aggregated': {},
        'endpoints': []
    }
    
    try:
        with open(csv_path, 'r') as f:
            reader = csv.DictReader(f)
            data = [row for row in reader if row.get('Type')]  # Filter out empty rows
        
        # Find aggregated stats
        for row in data:
            if row.get('Type') == 'Aggregated':
                results['aggregated'] = {
                    'total_requests': int(row.get('Request Count', 0)),
                    'failures': int(row.get('Failure Count', 0)),
                    'failure_rate': float(row.get('Failure Count', 0)) / float(row.get('Request Count', 1)) * 100 if int(row.get('Request Count', 0)) > 0 else 0,
                    'avg_response_time': float(row.get('Average Response Time', 0)),
                    'min_response_time': float(row.get('Min Response Time', 0)),
                    'max_response_time': float(row.get('Max Response Time', 0)),
                    'median_response_time': float(row.get('Median Response Time', 0)),
                    'p95': float(row.get('95%', 0)),
                    'p99': float(row.get('99%', 0)),
                    'requests_per_sec': float(row.get('Requests/s', 0)),
                    'avg_content_length': float(row.get('Average Content Length', 0)),
                    'total_content_length': int(row.get('Total Content Length', 0))
                }
                break
        
        # Get endpoint-specific stats
        for row in data:
            if row.get('Type') == 'Request' and row.get('Name'):
                results['endpoints'].append({
                    'name': row.get('Name'),
                    'requests': int(row.get('Request Count', 0)),
                    'failures': int(row.get('Failure Count', 0)),
                    'avg_response_time': float(row.get('Average Response Time', 0)),
                    'min_response_time': float(row.get('Min Response Time', 0)),
                    'max_response_time': float(row.get('Max Response Time', 0)),
                    'median_response_time': float(row.get('Median Response Time', 0)),
                    'p95': float(row.get('95%', 0)),
                    'p99': float(row.get('99%', 0)),
                    'requests_per_sec': float(row.get('Requests/s', 0))
                })
        
        return results
        
    except Exception as e:
        print(f"[ERROR] Parsing CSV: {e}")
        return None

def print_analysis(results: Dict):
    """Print formatted analysis results"""
    if not results or not results.get('aggregated'):
        print("[ERROR] No data to analyze")
        return
    
    agg = results['aggregated']
    
    print("=" * 70)
    print("LOCUST TEST RESULTS ANALYSIS")
    print("=" * 70)
    print()
    
    # Overall Statistics
    print("[OVERALL STATISTICS]")
    print("-" * 70)
    print(f"Total Requests:        {agg['total_requests']:,}")
    print(f"Failures:              {agg['failures']:,}")
    print(f"Failure Rate:          {agg['failure_rate']:.2f}%")
    print(f"Success Rate:          {100 - agg['failure_rate']:.2f}%")
    print(f"Requests/Second:       {agg['requests_per_sec']:.2f}")
    print()
    
    # Response Time Statistics
    print("[RESPONSE TIME STATISTICS]")
    print("-" * 70)
    print(f"Average:               {agg['avg_response_time']:.2f} ms")
    print(f"Median:                {agg['median_response_time']:.2f} ms")
    print(f"Min:                   {agg['min_response_time']:.2f} ms")
    print(f"Max:                   {agg['max_response_time']:.2f} ms")
    print(f"95th Percentile:       {agg['p95']:.2f} ms")
    print(f"99th Percentile:       {agg['p99']:.2f} ms")
    print()
    
    # Performance Assessment
    print("[PERFORMANCE ASSESSMENT]")
    print("-" * 70)
    
    # Check failure rate
    if agg['failure_rate'] < 1.0:
        print("[OK] Failure Rate: EXCELLENT (< 1%)")
    elif agg['failure_rate'] < 5.0:
        print("[WARN] Failure Rate: ACCEPTABLE (< 5%)")
    else:
        print("[FAIL] Failure Rate: NEEDS IMPROVEMENT (> 5%)")
    
    # Check p95 latency
    if agg['p95'] < 200:
        print("[OK] P95 Latency: EXCELLENT (< 200ms)")
    elif agg['p95'] < 500:
        print("[WARN] P95 Latency: ACCEPTABLE (< 500ms)")
    else:
        print("[FAIL] P95 Latency: NEEDS IMPROVEMENT (> 500ms)")
    
    # Check throughput
    if agg['requests_per_sec'] > 100:
        print("[OK] Throughput: EXCELLENT (> 100 req/s)")
    elif agg['requests_per_sec'] > 50:
        print("[WARN] Throughput: ACCEPTABLE (> 50 req/s)")
    else:
        print("[FAIL] Throughput: NEEDS IMPROVEMENT (< 50 req/s)")
    
    print()
    
    # Endpoint Breakdown
    if results.get('endpoints'):
        print("[ENDPOINT BREAKDOWN]")
        print("-" * 70)
        print(f"{'Endpoint':<40} {'Requests':<12} {'Avg (ms)':<12} {'P95 (ms)':<12}")
        print("-" * 70)
        
        # Sort by request count (descending)
        sorted_endpoints = sorted(
            results['endpoints'],
            key=lambda x: x['requests'],
            reverse=True
        )
        
        for endpoint in sorted_endpoints[:10]:  # Top 10
            print(
                f"{endpoint['name']:<40} "
                f"{endpoint['requests']:<12,} "
                f"{endpoint['avg_response_time']:<12.2f} "
                f"{endpoint['p95']:<12.2f}"
            )
        
        if len(sorted_endpoints) > 10:
            print(f"\n... and {len(sorted_endpoints) - 10} more endpoints")
        
        print()
    
    print("=" * 70)

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Analyze Locust CSV results",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "csv_file",
        type=str,
        help="Path to Locust stats CSV file (e.g., results_week1_first_test_stats.csv)"
    )
    
    args = parser.parse_args()
    
    # Analyze results
    results = analyze_locust_csv(args.csv_file)
    
    if results:
        print_analysis(results)
        return 0
    else:
        return 1

if __name__ == "__main__":
    sys.exit(main())

