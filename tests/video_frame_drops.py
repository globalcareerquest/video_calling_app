"""
Week 4 - Day 4: Frame Drop Tracking
Tracks frame drops during video transmission

Target: < 1% frame drop rate @ 30fps

Usage:
    python tests/video_frame_drops.py
"""

import time
import random
import sys
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class FrameInfo:
    """Information about a video frame"""
    frame_id: int
    timestamp: float
    received: bool = False


class FrameDropTracker:
    """
    Track frame drops during video transmission
    
    Tracks expected vs received frames and calculates drop rates
    """
    
    def __init__(self, target_fps: float = 30.0):
        """
        Initialize frame drop tracker
        
        Args:
            target_fps: Target frames per second (default: 30)
        """
        self.expected_frames = 0
        self.received_frames = 0
        self.dropped_frames: List[int] = []
        self.frame_history: List[FrameInfo] = []
        self.target_fps = target_fps
        self.start_time: Optional[float] = None
        self.last_frame_time: Optional[float] = None
    
    def start_tracking(self):
        """Start tracking frames"""
        self.start_time = time.time()
        self.last_frame_time = self.start_time
        self.expected_frames = 0
        self.received_frames = 0
        self.dropped_frames = []
        self.frame_history = []
    
    def track_frame(self, frame_id: int, timestamp: Optional[float] = None):
        """
        Track a received frame
        
        Args:
            frame_id: Frame identifier (should be sequential)
            timestamp: Timestamp when frame was received (default: current time)
        """
        if timestamp is None:
            timestamp = time.time()
        
        if self.start_time is None:
            self.start_tracking()
        
        self.received_frames += 1
        
        # Check if frame was dropped
        if frame_id != self.expected_frames:
            # Frames were dropped
            for missing_id in range(self.expected_frames, frame_id):
                self.dropped_frames.append(missing_id)
        
        # Record frame info
        frame_info = FrameInfo(
            frame_id=frame_id,
            timestamp=timestamp,
            received=True
        )
        self.frame_history.append(frame_info)
        
        self.expected_frames = frame_id + 1
        self.last_frame_time = timestamp
    
    def get_drop_rate(self) -> float:
        """
        Calculate frame drop rate as percentage
        
        Returns:
            Drop rate percentage (0.0 to 100.0)
        """
        if self.expected_frames == 0:
            return 0.0
        
        return (len(self.dropped_frames) / self.expected_frames) * 100
    
    def get_received_rate(self) -> float:
        """
        Calculate frame received rate as percentage
        
        Returns:
            Received rate percentage (0.0 to 100.0)
        """
        if self.expected_frames == 0:
            return 100.0
        
        return (self.received_frames / self.expected_frames) * 100
    
    def get_actual_fps(self) -> float:
        """
        Calculate actual frames per second
        
        Returns:
            Actual FPS (0.0 if no frames received)
        """
        if self.start_time is None or self.last_frame_time is None:
            return 0.0
        
        elapsed = self.last_frame_time - self.start_time
        if elapsed <= 0:
            return 0.0
        
        return self.received_frames / elapsed
    
    def get_statistics(self) -> Dict:
        """
        Get comprehensive statistics
        
        Returns:
            Dictionary with statistics
        """
        return {
            'expected_frames': self.expected_frames,
            'received_frames': self.received_frames,
            'dropped_frames': len(self.dropped_frames),
            'drop_rate_percent': self.get_drop_rate(),
            'received_rate_percent': self.get_received_rate(),
            'target_fps': self.target_fps,
            'actual_fps': self.get_actual_fps(),
            'dropped_frame_ids': self.dropped_frames[:10]  # First 10 for display
        }


def simulate_frame_transmission(tracker: FrameDropTracker, duration: float = 10.0, drop_probability: float = 0.01):
    """
    Simulate frame transmission with potential drops
    
    Args:
        tracker: FrameDropTracker instance
        duration: Simulation duration in seconds
        drop_probability: Probability of dropping a frame (0.0 to 1.0)
    """
    tracker.start_tracking()
    
    frame_id = 0
    start_time = time.time()
    frame_interval = 1.0 / tracker.target_fps
    
    print(f"Simulating frame transmission for {duration} seconds...")
    print(f"Target FPS: {tracker.target_fps}")
    print(f"Frame interval: {frame_interval*1000:.2f}ms")
    print(f"Drop probability: {drop_probability*100:.2f}%")
    print()
    
    while time.time() - start_time < duration:
        # Decide if frame should be dropped
        if random.random() < drop_probability:
            # Frame dropped - don't call track_frame
            frame_id += 1
        else:
            # Frame received
            tracker.track_frame(frame_id)
            frame_id += 1
        
        # Wait for next frame
        time.sleep(frame_interval)


def test_frame_drop_tracking():
    """Test frame drop tracking with simulation"""
    print("="*70)
    print("WEEK 4 - FRAME DROP TRACKING TEST")
    print("="*70)
    print()
    
    # Test 1: Low drop rate (< 1%)
    print("TEST 1: Low Drop Rate (0.5%)")
    print("-"*70)
    tracker1 = FrameDropTracker(target_fps=30.0)
    simulate_frame_transmission(tracker1, duration=5.0, drop_probability=0.005)
    stats1 = tracker1.get_statistics()
    
    print(f"Expected Frames: {stats1['expected_frames']}")
    print(f"Received Frames: {stats1['received_frames']}")
    print(f"Dropped Frames: {stats1['dropped_frames']}")
    print(f"Drop Rate: {stats1['drop_rate_percent']:.2f}%")
    print(f"Received Rate: {stats1['received_rate_percent']:.2f}%")
    print(f"Target FPS: {stats1['target_fps']}")
    print(f"Actual FPS: {stats1['actual_fps']:.2f}")
    print()
    
    # Test 2: Higher drop rate (> 1%)
    print("TEST 2: Higher Drop Rate (2%)")
    print("-"*70)
    tracker2 = FrameDropTracker(target_fps=30.0)
    simulate_frame_transmission(tracker2, duration=5.0, drop_probability=0.02)
    stats2 = tracker2.get_statistics()
    
    print(f"Expected Frames: {stats2['expected_frames']}")
    print(f"Received Frames: {stats2['received_frames']}")
    print(f"Dropped Frames: {stats2['dropped_frames']}")
    print(f"Drop Rate: {stats2['drop_rate_percent']:.2f}%")
    print(f"Received Rate: {stats2['received_rate_percent']:.2f}%")
    print(f"Target FPS: {stats2['target_fps']}")
    print(f"Actual FPS: {stats2['actual_fps']:.2f}")
    print()
    
    # Assessment
    print("="*70)
    print("ASSESSMENT")
    print("="*70)
    
    target_drop_rate = 1.0  # Target: < 1%
    
    print(f"Target Drop Rate: < {target_drop_rate}%")
    print()
    
    # Test 1 assessment
    if stats1['drop_rate_percent'] < target_drop_rate:
        print(f"[PASS] Test 1: Drop rate {stats1['drop_rate_percent']:.2f}% < {target_drop_rate}% target")
    else:
        print(f"[WARN] Test 1: Drop rate {stats1['drop_rate_percent']:.2f}% >= {target_drop_rate}% target")
    
    # Test 2 assessment (expected to fail)
    if stats2['drop_rate_percent'] < target_drop_rate:
        print(f"[PASS] Test 2: Drop rate {stats2['drop_rate_percent']:.2f}% < {target_drop_rate}% target")
    else:
        print(f"[WARN] Test 2: Drop rate {stats2['drop_rate_percent']:.2f}% >= {target_drop_rate}% target (expected)")
    
    print("="*70)
    print()
    
    return stats1['drop_rate_percent'] < target_drop_rate


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Week 4: Frame Drop Tracking")
    parser.add_argument(
        "--fps",
        type=float,
        default=30.0,
        help="Target frames per second (default: 30.0)"
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=10.0,
        help="Test duration in seconds (default: 10.0)"
    )
    parser.add_argument(
        "--drop-prob",
        type=float,
        default=0.01,
        help="Frame drop probability (0.0 to 1.0, default: 0.01)"
    )
    
    args = parser.parse_args()
    
    # Run test
    success = test_frame_drop_tracking()
    
    return 0 if success else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


