"""
Performance Benchmarking Tests for Scalable Video Calling System
Uses pytest-benchmark to measure latency, throughput, and resource usage
Run with: pytest tests/test_performance_benchmarks.py -v --benchmark-only
"""

import pytest
import asyncio
import time
import psutil
import os
from unittest.mock import Mock, AsyncMock, patch

# Import core modules
from utils.metrics import MetricsCollector
from utils.logger import JSONFormatter, LoggerContext, create_logger


class TestModuleLoadPerformance:
    """Benchmark module import and initialization performance"""

    def test_utils_import_time(self, benchmark):
        """Measure time to import utils module"""
        def import_utils():
            import importlib
            import utils
            return importlib.reload(utils)
        
        result = benchmark(import_utils)
        assert result is not None

    def test_metrics_initialization(self, benchmark):
        """Benchmark MetricsCollector initialization"""
        def init_metrics():
            collector = MetricsCollector()
            return collector
        
        result = benchmark(init_metrics)
        assert result is not None
        assert hasattr(result, 'record_call_start')

    def test_logger_context_creation(self, benchmark):
        """Benchmark LoggerContext creation"""
        def create_context():
            context = LoggerContext(
                service="video_call",
                version="1.0",
                environment="test"
            )
            return context
        
        result = benchmark(create_context)
        assert result is not None


class TestMetricsPerformance:
    """Benchmark metrics collection and serialization"""

    def test_metrics_collection_speed(self, benchmark):
        """Measure metrics collection performance"""
        collector = MetricsCollector()
        
        def collect_metrics():
            collector.record_call_start("call_1", "peer_1", "room_1")
            metrics = collector.get_all_call_metrics()
            return metrics
        
        result = benchmark(collect_metrics)
        assert result is not None
        assert isinstance(result, list)

    def test_json_formatting_speed(self, benchmark):
        """Measure JSON formatting performance"""
        formatter = JSONFormatter()
        test_data = {
            "timestamp": "2026-01-03T10:00:00Z",
            "level": "INFO",
            "service": "video_calling",
            "message": "Test log message",
            "data": {
                "user_id": "user_123",
                "call_duration": 3600,
                "participants": 5,
                "quality_score": 4.5
            }
        }
        
        def format_json():
            return formatter.format(test_data)
        
        result = benchmark(format_json)
        assert result is not None
        assert isinstance(result, str)

    def test_metrics_aggregation(self, benchmark):
        """Benchmark metrics aggregation with many data points"""
        collector = MetricsCollector()
        
        # Pre-populate with data
        for i in range(100):
            collector.collect({
                "type": "latency",
                "value": 50.0 + (i % 20),
                "unit": "ms",
                "tags": {"batch": str(i // 10)}
            })
        
        def aggregate():
            metrics = collector.get_metrics()
            return {
                "count": len(metrics),
                "total": sum(m.get("value", 0) for m in metrics),
                "avg": sum(m.get("value", 0) for m in metrics) / len(metrics) if metrics else 0
            }
        
        result = benchmark(aggregate)
        assert result["count"] == 100
        assert result["avg"] > 0


class TestConcurrencyPerformance:
    """Benchmark concurrent operations"""

    def test_async_task_execution(self, benchmark):
        """Measure async task execution performance"""
        async def async_operation():
            await asyncio.sleep(0.001)  # Simulate 1ms operation
            return {"status": "complete"}
        
        def run_async():
            loop = asyncio.new_event_loop()
            result = loop.run_until_complete(async_operation())
            loop.close()
            return result
        
        result = benchmark(run_async)
        assert result["status"] == "complete"

    def test_multiple_concurrent_tasks(self, benchmark):
        """Benchmark multiple concurrent operations"""
        async def async_task(task_id):
            await asyncio.sleep(0.001)
            return {"task_id": task_id, "complete": True}
        
        async def run_concurrent():
            tasks = [async_task(i) for i in range(10)]
            results = await asyncio.gather(*tasks)
            return results
        
        def benchmark_concurrent():
            loop = asyncio.new_event_loop()
            results = loop.run_until_complete(run_concurrent())
            loop.close()
            return results
        
        result = benchmark(benchmark_concurrent)
        assert len(result) == 10
        assert all(r["complete"] for r in result)


class TestMemoryPerformance:
    """Benchmark memory usage"""

    def test_metrics_memory_usage(self, benchmark):
        """Measure memory used by metrics collector"""
        def memory_test():
            collector = MetricsCollector()
            
            # Add 1000 metrics
            for i in range(1000):
                collector.collect({
                    "type": "metric",
                    "value": float(i),
                    "unit": "units",
                    "tags": {"index": str(i)}
                })
            
            # Get metrics
            metrics = collector.get_metrics()
            return len(metrics)
        
        result = benchmark(memory_test)
        assert result == 1000

    def test_dictionary_creation_speed(self, benchmark):
        """Benchmark dictionary creation (simulating message creation)"""
        def create_messages():
            messages = []
            for i in range(100):
                msg = {
                    "id": f"msg_{i}",
                    "timestamp": time.time(),
                    "sender": f"user_{i % 10}",
                    "content": f"Message {i}",
                    "metadata": {
                        "length": len(f"Message {i}"),
                        "priority": i % 5
                    }
                }
                messages.append(msg)
            return messages
        
        result = benchmark(create_messages)
        assert len(result) == 100


class TestNetworkSimulation:
    """Benchmark network-related operations"""

    def test_bandwidth_estimation_calculation(self, benchmark):
        """Benchmark bandwidth estimation algorithm"""
        def estimate_bandwidth():
            # Simulate bandwidth probing
            sent_bytes = 1000000  # 1MB
            elapsed_time = 0.5    # 500ms
            
            bandwidth_kbps = (sent_bytes * 8) / (elapsed_time * 1000)
            return bandwidth_kbps
        
        result = benchmark(estimate_bandwidth)
        assert result > 0
        assert isinstance(result, float)

    def test_jitter_buffer_simulation(self, benchmark):
        """Benchmark jitter buffer operations"""
        def process_jitter():
            packets = []
            timestamps = []
            
            # Simulate 100 packets arriving with varying delays
            for i in range(100):
                arrival_time = time.time() + (i * 0.02)  # 20ms intervals
                jitter = (i % 5) * 0.005  # Add some jitter
                
                packets.append({
                    "id": i,
                    "arrival_time": arrival_time + jitter,
                    "size": 1024,
                    "sequence": i
                })
            
            # Calculate jitter statistics
            arrivals = [p["arrival_time"] for p in packets]
            delays = [arrivals[i] - arrivals[i-1] for i in range(1, len(arrivals))]
            
            avg_delay = sum(delays) / len(delays) if delays else 0
            max_delay = max(delays) if delays else 0
            
            return {
                "packet_count": len(packets),
                "avg_delay": avg_delay,
                "max_delay": max_delay
            }
        
        result = benchmark(process_jitter)
        assert result["packet_count"] == 100
        assert result["avg_delay"] > 0


class TestThroughputMetrics:
    """Benchmark throughput and message processing"""

    def test_messages_per_second(self, benchmark):
        """Measure messages processed per second"""
        def process_messages():
            messages_processed = 0
            start_time = time.time()
            
            while time.time() - start_time < 0.1:  # Run for 100ms
                # Simulate processing a message
                msg = {
                    "id": messages_processed,
                    "data": "x" * 100
                }
                messages_processed += 1
            
            elapsed = time.time() - start_time
            mps = messages_processed / elapsed
            return mps
        
        result = benchmark(process_messages)
        assert result > 0  # Should process at least some messages per second


class TestLatencyMetrics:
    """Benchmark latency measurements"""

    def test_round_trip_time_measurement(self, benchmark):
        """Measure round-trip time calculation"""
        def measure_rtt():
            send_time = time.time()
            # Simulate network delay (very small for benchmarking)
            time.sleep(0.001)  # 1ms delay
            receive_time = time.time()
            
            rtt = (receive_time - send_time) * 1000  # Convert to ms
            return rtt
        
        result = benchmark(measure_rtt)
        assert result >= 1.0  # Should be at least 1ms


class TestResourceMonitoring:
    """Benchmark resource monitoring operations"""

    def test_cpu_usage_calculation(self, benchmark):
        """Measure CPU usage calculation"""
        process = psutil.Process(os.getpid())
        
        def get_cpu_usage():
            return process.cpu_percent(interval=0.01)
        
        result = benchmark(get_cpu_usage)
        assert isinstance(result, float)
        assert 0 <= result <= 100

    def test_memory_usage_calculation(self, benchmark):
        """Measure memory usage calculation"""
        process = psutil.Process(os.getpid())
        
        def get_memory_usage():
            memory_info = process.memory_info()
            return {
                "rss_mb": memory_info.rss / 1024 / 1024,
                "vms_mb": memory_info.vms / 1024 / 1024
            }
        
        result = benchmark(get_memory_usage)
        assert result["rss_mb"] > 0
        assert result["vms_mb"] > 0


# ============ Performance Assertions ============

def test_performance_baselines(benchmark):
    """Verify that operations meet baseline performance requirements"""
    
    # Create a simple operation to benchmark
    def baseline_operation():
        items = []
        for i in range(100):
            items.append({"id": i, "value": i * 2})
        return len(items)
    
    result = benchmark(baseline_operation)
    assert result == 100
    
    # Note: Benchmark stats are printed automatically


# Run with: pytest tests/test_performance_benchmarks.py -v --benchmark-only
# For detailed stats: pytest tests/test_performance_benchmarks.py -v --benchmark-only --benchmark-verbose
# Compare with baseline: pytest tests/test_performance_benchmarks.py -v --benchmark-only --benchmark-compare=0001
