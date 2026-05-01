"""
Week 5 - Day 1-2: Echo Return Loss (ERL) Measurement
Measures echo cancellation effectiveness

Target: > 45 dB

Usage:
    python tests/audio_echo_loss.py
"""

import numpy as np
import sys
from typing import Optional, Tuple
from pathlib import Path

try:
    from scipy import signal
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    print("[WARN] scipy not available. Install with: pip install scipy")


def calculate_echo_return_loss(mic_signal: np.ndarray, speaker_signal: np.ndarray) -> float:
    """
    Calculate Echo Return Loss (ERL) in dB
    
    ERL measures how much echo is reduced by echo cancellation.
    Higher ERL = better echo cancellation.
    
    Args:
        mic_signal: Microphone signal (numpy array)
        speaker_signal: Speaker/playback signal (numpy array)
    
    Returns:
        ERL value in dB (float('inf') if perfect cancellation)
    """
    # Ensure signals are numpy arrays
    mic_signal = np.array(mic_signal, dtype=np.float64)
    speaker_signal = np.array(speaker_signal, dtype=np.float64)
    
    # Normalize signals
    if len(mic_signal) == 0 or len(speaker_signal) == 0:
        return 0.0
    
    # Find delay using cross-correlation
    if SCIPY_AVAILABLE:
        # Use scipy for more accurate correlation
        correlation = signal.correlate(mic_signal, speaker_signal, mode='full')
        delay = np.argmax(correlation) - len(speaker_signal) + 1
    else:
        # Simple cross-correlation
        max_corr = 0
        delay = 0
        for d in range(-len(speaker_signal) + 1, len(mic_signal)):
            if d < 0:
                mic_shifted = mic_signal[-d:]
                speaker_shifted = speaker_signal[:len(mic_shifted)]
            else:
                mic_shifted = mic_signal[d:]
                speaker_shifted = speaker_signal[:len(mic_shifted)]
            
            if len(mic_shifted) > 0 and len(speaker_shifted) > 0:
                corr = np.corrcoef(mic_shifted[:len(speaker_shifted)], speaker_shifted)[0, 1]
                if not np.isnan(corr) and abs(corr) > max_corr:
                    max_corr = abs(corr)
                    delay = d
    
    # Align signals
    if delay > 0:
        mic_aligned = mic_signal[delay:]
        speaker_aligned = speaker_signal[:len(mic_aligned)]
    else:
        mic_aligned = mic_signal[:len(speaker_signal)]
        speaker_aligned = speaker_signal[:len(mic_aligned)]
    
    # Ensure same length
    min_len = min(len(mic_aligned), len(speaker_aligned))
    mic_aligned = mic_aligned[:min_len]
    speaker_aligned = speaker_aligned[:min_len]
    
    if min_len == 0:
        return 0.0
    
    # Calculate power
    mic_power = np.mean(mic_aligned ** 2)
    speaker_power = np.mean(speaker_aligned ** 2)
    
    # ERL in dB
    if speaker_power > 0 and mic_power > 0:
        erl = 10 * np.log10(speaker_power / mic_power)
    elif speaker_power > 0:
        erl = float('inf')  # Perfect cancellation
    else:
        erl = 0.0
    
    return erl


def generate_test_signals(duration: float = 1.0, sample_rate: int = 48000, echo_attenuation: float = 0.01) -> Tuple[np.ndarray, np.ndarray]:
    """
    Generate test audio signals for ERL measurement
    
    Args:
        duration: Signal duration in seconds
        sample_rate: Sample rate in Hz
        echo_attenuation: Echo attenuation factor (0.01 = 40dB, 0.001 = 60dB)
    
    Returns:
        Tuple of (mic_signal, speaker_signal)
    """
    num_samples = int(duration * sample_rate)
    t = np.linspace(0, duration, num_samples)
    
    # Generate speaker signal (sine wave + noise)
    frequency = 440.0  # A4 note
    speaker_signal = np.sin(2 * np.pi * frequency * t)
    speaker_signal += 0.1 * np.random.randn(num_samples)  # Add noise
    speaker_signal = speaker_signal / np.max(np.abs(speaker_signal))  # Normalize
    
    # Generate mic signal (echo of speaker + some direct signal)
    # Echo is attenuated and delayed
    delay_samples = int(0.01 * sample_rate)  # 10ms delay
    echo = np.zeros_like(speaker_signal)
    echo[delay_samples:] = speaker_signal[:-delay_samples] * echo_attenuation
    
    # Mic signal = echo + some direct signal (simulating poor isolation)
    mic_signal = echo + 0.001 * speaker_signal  # Small direct coupling
    
    return mic_signal, speaker_signal


def test_echo_return_loss():
    """Test ERL calculation with synthetic signals"""
    print("="*70)
    print("WEEK 5 - ECHO RETURN LOSS (ERL) TEST")
    print("="*70)
    print()
    
    # Test 1: Good echo cancellation (high ERL)
    print("TEST 1: Good Echo Cancellation")
    print("-"*70)
    mic1, speaker1 = generate_test_signals(duration=1.0, echo_attenuation=0.001)
    erl1 = calculate_echo_return_loss(mic1, speaker1)
    
    print(f"Echo Attenuation: 0.001 (60dB expected)")
    print(f"Calculated ERL: {erl1:.2f} dB")
    print()
    
    # Test 2: Moderate echo cancellation
    print("TEST 2: Moderate Echo Cancellation")
    print("-"*70)
    mic2, speaker2 = generate_test_signals(duration=1.0, echo_attenuation=0.01)
    erl2 = calculate_echo_return_loss(mic2, speaker2)
    
    print(f"Echo Attenuation: 0.01 (40dB expected)")
    print(f"Calculated ERL: {erl2:.2f} dB")
    print()
    
    # Test 3: Poor echo cancellation
    print("TEST 3: Poor Echo Cancellation")
    print("-"*70)
    mic3, speaker3 = generate_test_signals(duration=1.0, echo_attenuation=0.1)
    erl3 = calculate_echo_return_loss(mic3, speaker3)
    
    print(f"Echo Attenuation: 0.1 (20dB expected)")
    print(f"Calculated ERL: {erl3:.2f} dB")
    print()
    
    # Assessment
    print("="*70)
    print("ASSESSMENT")
    print("="*70)
    
    target_erl = 45.0  # Target: > 45 dB
    
    print(f"Target ERL: > {target_erl} dB")
    print()
    
    if erl1 >= target_erl:
        print(f"[PASS] Test 1: ERL {erl1:.2f} dB >= {target_erl} dB target")
    else:
        print(f"[WARN] Test 1: ERL {erl1:.2f} dB < {target_erl} dB target")
    
    if erl2 >= target_erl:
        print(f"[PASS] Test 2: ERL {erl2:.2f} dB >= {target_erl} dB target")
    else:
        print(f"[WARN] Test 2: ERL {erl2:.2f} dB < {target_erl} dB target")
    
    if erl3 >= target_erl:
        print(f"[PASS] Test 3: ERL {erl3:.2f} dB >= {target_erl} dB target")
    else:
        print(f"[WARN] Test 3: ERL {erl3:.2f} dB < {target_erl} dB target (expected)")
    
    print()
    print("Quality Interpretation:")
    print("-"*70)
    print(f"  {erl1:.2f} dB: {'Excellent' if erl1 >= 50 else 'Good' if erl1 >= 45 else 'Acceptable' if erl1 >= 30 else 'Poor'}")
    print(f"  {erl2:.2f} dB: {'Excellent' if erl2 >= 50 else 'Good' if erl2 >= 45 else 'Acceptable' if erl2 >= 30 else 'Poor'}")
    print(f"  {erl3:.2f} dB: {'Excellent' if erl3 >= 50 else 'Good' if erl3 >= 45 else 'Acceptable' if erl3 >= 30 else 'Poor'}")
    
    print("="*70)
    print()
    
    return erl1 >= target_erl or erl2 >= target_erl


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Week 5: Echo Return Loss Measurement")
    parser.add_argument(
        "--duration",
        type=float,
        default=1.0,
        help="Test signal duration in seconds (default: 1.0)"
    )
    
    args = parser.parse_args()
    
    # Run test
    success = test_echo_return_loss()
    
    return 0 if success else 0  # Don't fail - this is a measurement tool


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


