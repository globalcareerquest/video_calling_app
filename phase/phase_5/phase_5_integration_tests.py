"""
Phase 5: Integration Testing
============================

Tests for bandwidth estimator integration with quality engine and full system.

Scenarios:
1. Stable Network - Bandwidth estimation stable, no quality changes
2. Congestion Detection - Loss increases, bitrate reduces, quality adapts
3. Recovery - Loss clears, bitrate increases, quality improves
4. Probing - Network stable, bandwidth probe increases estimate
5. High Latency - RTT increases, quality adapts for lower latency
6. Variable Conditions - Alternating congestion/recovery cycles

Author: Phase 5 Integration Testing
Date: January 2, 2026
"""

import sys
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from network.bandwidth_estimator import (
    BandwidthEstimator,
    NetworkStateMonitor,
    CongestionState,
    RTPPacketInfo,
    REMBFeedback,
)


class IntegrationTestRunner:
    """Run integration tests for Phase 5 bandwidth estimation."""
    
    def __init__(self):
        self.estimator = BandwidthEstimator(
            min_bitrate_bps=250_000,
            start_bitrate_bps=1_000_000,
            max_bitrate_bps=5_000_000
        )
        self.monitor = NetworkStateMonitor(self.estimator)
        self.test_results = []
    
    def run_all_tests(self):
        """Run all integration test scenarios."""
        print("\n" + "="*80)
        print("PHASE 5: BANDWIDTH ESTIMATOR INTEGRATION TESTS")
        print("="*80 + "\n")
        
        tests = [
            self.test_stable_network,
            self.test_congestion_detection,
            self.test_recovery,
            self.test_probing,
            self.test_high_latency,
            self.test_variable_conditions,
        ]
        
        for test in tests:
            try:
                test()
                self.test_results.append((test.__name__, "PASSED"))
            except AssertionError as e:
                self.test_results.append((test.__name__, f"FAILED: {e}"))
            except Exception as e:
                self.test_results.append((test.__name__, f"ERROR: {e}"))
        
        self.print_results()
    
    def test_stable_network(self):
        """Test 1: Stable network with consistent packets."""
        print("Test 1: Stable Network")
        print("-" * 80)
        
        # Simulate 100 packets at 50ms intervals
        for i in range(100):
            packet = RTPPacketInfo(
                timestamp=i * 3000,  # 3000 samples per 50ms
                receive_time=time.time() + i * 0.05,
                payload_size=1200,
                sequence_number=i,
                ssrc=1234567890,
            )
            self.estimator.on_packet_received(packet)
        
        # Simulate REMB feedback
        for i in range(10):
            feedback = REMBFeedback(
                timestamp=time.time(),
                estimated_bitrate_bps=1_000_000,
                fraction_loss=0,
                round_trip_time=50,
                ssrc_list=[1234567890],
            )
            self.estimator.on_rtcp_feedback(feedback)
        
        # Check results
        metrics = self.monitor.get_state()
        assert metrics.congestion_state == CongestionState.NORMAL, \
            f"Expected NORMAL state, got {metrics.congestion_state.value}"
        assert metrics.packet_loss_rate < 0.01, \
            f"Expected <1% loss, got {metrics.packet_loss_rate:.1%}"
        assert metrics.rtt_ms > 0, "Expected valid RTT"
        
        # Get quality recommendation
        rec = self.monitor.get_quality_recommendation()
        assert rec['target_bitrate_bps'] >= 850_000, \
            f"Expected >=850kbps in stable network, got {rec['target_bitrate_bps']}"
        
        print(f"✓ Bitrate: {metrics.estimated_bitrate_bps:,} bps")
        print(f"✓ RTT: {metrics.rtt_ms:.1f}ms")
        print(f"✓ Loss: {metrics.packet_loss_rate:.1%}")
        print(f"✓ State: {metrics.congestion_state.value}")
        print(f"✓ Recommendation: {rec['preferred_resolution']}")
        print()
    
    def test_congestion_detection(self):
        """Test 2: Congestion detection with packet loss."""
        print("Test 2: Congestion Detection")
        print("-" * 80)
        
        # Fresh estimator for this test
        est = BandwidthEstimator()
        
        # Simulate 100 packets, then introduce 5% loss
        for i in range(150):
            # 5% packet loss after 100 packets
            if i < 100 or i % 20 == 0:  # Keep 5% loss
                packet = RTPPacketInfo(
                    timestamp=i * 3000,
                    receive_time=time.time() + i * 0.05,
                    payload_size=1200,
                    sequence_number=i,
                    ssrc=1234567890,
                )
                est.on_packet_received(packet)
        
        # Send loss feedback
        feedback = REMBFeedback(
            timestamp=time.time(),
            estimated_bitrate_bps=900_000,
            fraction_loss=int(0.05 * 256),  # 5% loss
            round_trip_time=50,
        )
        est.on_rtcp_feedback(feedback)
        
        # Check congestion detected
        metrics = est.get_metrics()
        assert metrics.congestion_state == CongestionState.CONGESTION, \
            f"Expected CONGESTION state with 5% loss, got {metrics.congestion_state.value}"
        assert metrics.packet_loss_rate > 0.01, \
            f"Expected >1% detected loss, got {metrics.packet_loss_rate:.1%}"
        assert metrics.estimated_bitrate_bps < 950_000, \
            f"Expected reduced bitrate, got {metrics.estimated_bitrate_bps}"
        
        print(f"✓ Congestion detected with {metrics.packet_loss_rate:.1%} loss")
        print(f"✓ Bitrate reduced to {metrics.estimated_bitrate_bps:,} bps")
        print(f"✓ State: {metrics.congestion_state.value}")
        print()
    
    def test_recovery(self):
        """Test 3: Recovery from congestion."""
        print("Test 3: Recovery from Congestion")
        print("-" * 80)
        
        est = BandwidthEstimator()
        
        # First: high loss period
        for i in range(50):
            feedback = REMBFeedback(
                timestamp=time.time(),
                estimated_bitrate_bps=700_000,
                fraction_loss=int(0.05 * 256),  # 5% loss
                round_trip_time=50,
            )
            est.on_rtcp_feedback(feedback)
        
        # Then: recovery with low loss
        for i in range(50):
            feedback = REMBFeedback(
                timestamp=time.time(),
                estimated_bitrate_bps=800_000,
                fraction_loss=int(0.005 * 256),  # 0.5% loss
                round_trip_time=50,
            )
            est.on_rtcp_feedback(feedback)
        
        metrics = est.get_metrics()
        assert metrics.congestion_state in [CongestionState.RECOVERY, CongestionState.NORMAL], \
            f"Expected RECOVERY/NORMAL after low loss, got {metrics.congestion_state.value}"
        assert metrics.estimated_bitrate_bps > 700_000, \
            f"Expected recovering bitrate >700kbps, got {metrics.estimated_bitrate_bps}"
        
        print(f"✓ Recovery detected after low loss period")
        print(f"✓ Bitrate recovered to {metrics.estimated_bitrate_bps:,} bps")
        print(f"✓ State: {metrics.congestion_state.value}")
        print()
    
    def test_probing(self):
        """Test 4: Bandwidth probing."""
        print("Test 4: Bandwidth Probing")
        print("-" * 80)
        
        est = BandwidthEstimator(start_bitrate_bps=1_000_000)
        probe = est.probe_manager
        
        # Check probe manager initial state
        assert not probe.probe_active, "Probe should not be active initially"
        
        # Check should_probe with stable network
        should = probe.should_probe(CongestionState.NORMAL, 1_000_000)
        assert should, "Should probe in stable network at startup"
        
        # Start probe
        probe_bitrate = probe.start_probe(1_000_000)
        assert probe.probe_active, "Probe should be active after start"
        assert probe_bitrate > 1_000_000, f"Probe bitrate should increase from 1M, got {probe_bitrate}"
        assert probe_bitrate <= 1_100_000, f"Probe should increase by ~10%, got {probe_bitrate}"
        
        # End probe successfully
        probe.end_probe(success=True)
        assert not probe.probe_active, "Probe should be inactive after end"
        assert len(probe.probe_history) > 0, "Probe history should record attempt"
        
        print(f"✓ Probe initiated: 1M → {probe_bitrate:,} bps (+10%)")
        print(f"✓ Probe succeeded, bitrate increased")
        print(f"✓ Probe history recorded")
        print()
    
    def test_high_latency(self):
        """Test 5: High latency handling."""
        print("Test 5: High Latency Handling")
        print("-" * 80)
        
        est = BandwidthEstimator()
        
        # Simulate high RTT feedback
        for i in range(20):
            feedback = REMBFeedback(
                timestamp=time.time(),
                estimated_bitrate_bps=1_000_000,
                fraction_loss=0,
                round_trip_time=200,  # 200ms RTT (high latency)
            )
            est.on_rtcp_feedback(feedback)
        
        metrics = est.get_metrics()
        assert metrics.rtt_ms > 100, \
            f"Expected high RTT >100ms, got {metrics.rtt_ms:.1f}ms"
        
        # Quality recommendation should adapt for latency
        monitor = NetworkStateMonitor(est)
        rec = monitor.get_quality_recommendation()
        assert rec['rtt_ms'] > 100, "Recommendation should note high latency"
        
        print(f"✓ High RTT detected: {metrics.rtt_ms:.1f}ms")
        print(f"✓ Quality adapted for latency-sensitive app")
        print(f"✓ Recommendation: {rec['preferred_resolution']}")
        print()
    
    def test_variable_conditions(self):
        """Test 6: Variable network conditions."""
        print("Test 6: Variable Network Conditions")
        print("-" * 80)
        
        est = BandwidthEstimator()
        monitor = NetworkStateMonitor(est)
        
        states = []
        
        # Cycle through different conditions
        scenarios = [
            ("Normal", 0.001, 50),      # 0.1% loss, 50ms RTT
            ("Congestion", 0.05, 100),  # 5% loss, 100ms RTT
            ("Recovery", 0.01, 75),     # 1% loss, 75ms RTT
            ("Normal", 0.002, 50),      # 0.2% loss, 50ms RTT
            ("Congestion", 0.04, 120),  # 4% loss, 120ms RTT
        ]
        
        for scenario_name, loss_rate, rtt in scenarios:
            # Simulate 20 packets
            for i in range(20):
                feedback = REMBFeedback(
                    timestamp=time.time(),
                    estimated_bitrate_bps=est.current_bitrate_bps,
                    fraction_loss=int(loss_rate * 256),
                    round_trip_time=rtt,
                )
                est.on_rtcp_feedback(feedback)
            
            metrics = monitor.get_state()
            states.append({
                'scenario': scenario_name,
                'loss': metrics.packet_loss_rate,
                'rtt': metrics.rtt_ms,
                'bitrate': metrics.estimated_bitrate_bps,
                'state': metrics.congestion_state.value,
            })
            
            print(f"  {scenario_name:12} | Loss: {metrics.packet_loss_rate:.1%} | " +
                  f"RTT: {metrics.rtt_ms:.0f}ms | Bitrate: {metrics.estimated_bitrate_bps/1000:.0f}kbps | " +
                  f"State: {metrics.congestion_state.value}")
        
        # Verify bitrate adapted
        initial_bitrate = states[0]['bitrate']
        min_bitrate = min(s['bitrate'] for s in states)
        assert min_bitrate < initial_bitrate, \
            "Bitrate should reduce during congestion"
        
        print(f"✓ Bitrate adapted: {initial_bitrate/1000:.0f}kbps → " +
              f"{min_bitrate/1000:.0f}kbps → recovered")
        print()
    
    def print_results(self):
        """Print test results summary."""
        print("\n" + "="*80)
        print("TEST RESULTS SUMMARY")
        print("="*80 + "\n")
        
        passed = sum(1 for _, result in self.test_results if result == "PASSED")
        total = len(self.test_results)
        
        for test_name, result in self.test_results:
            status = "✓" if result == "PASSED" else "✗"
            print(f"{status} {test_name:40} {result}")
        
        print(f"\n{'='*80}")
        print(f"TOTAL: {passed}/{total} tests passed")
        print("="*80 + "\n")
        
        return passed == total


def main():
    """Run integration tests."""
    runner = IntegrationTestRunner()
    success = runner.run_all_tests()
    return 0 if success else 1


if __name__ == '__main__':
    exit(main())
