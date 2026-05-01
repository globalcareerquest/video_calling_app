# Audio processing (AEC, NS, AGC)
# Handles acoustic echo cancellation, noise suppression, and automatic gain control

import numpy as np
from scipy import signal
from typing import Tuple

class AudioEnhancementPipeline:
    """
    Combines Acoustic Echo Cancellation (AEC), Noise Suppression (NS),
    and Automatic Gain Control (AGC) in an efficient pipeline.
    
    Algorithms:
    - AEC: NLMS (Normalized Least Mean Squares) adaptive filter
    - NS: Spectral subtraction with Wiener filtering
    - AGC: Dynamic range compression with attack/release
    """
    
    def __init__(self, sample_rate: int = 48000, frame_size: int = 960):
        self.sample_rate = sample_rate
        self.frame_size = frame_size
        
        # AEC setup
        self.aec_filter_length = 2048
        self.aec_weights = np.zeros(self.aec_filter_length)
        self.aec_step_size = 0.1
        self.reference_buffer = np.zeros(self.aec_filter_length)
        
        # NS setup (Spectral subtraction)
        self.fft_size = 1024
        self.noise_profile = None
        self.noise_frames_for_profile = 10
        self.noise_frame_count = 0
        self.alpha = 2.0  # Over-subtraction factor
        self.beta = 0.02  # Spectral floor
        
        # AGC setup
        self.target_level = 0.3  # Target RMS level
        self.current_gain = 1.0
        self.attack_time = 0.005  # 5ms
        self.release_time = 0.1   # 100ms
        self.attack_coef = np.exp(-1.0 / (self.sample_rate * self.attack_time))
        self.release_coef = np.exp(-1.0 / (self.sample_rate * self.release_time))
        
    def process_frame(self, mic_signal: np.ndarray, 
                     speaker_signal: np.ndarray) -> np.ndarray:
        """
        Process audio frame through complete pipeline.
        
        Args:
            mic_signal: Microphone captured audio
            speaker_signal: Speaker playback (for echo cancellation)
        
        Returns:
            Processed audio ready for transmission
        """
        # 1. Acoustic Echo Cancellation
        echo_cancelled = self._acoustic_echo_cancellation(
            mic_signal, speaker_signal
        )
        
        # 2. Noise Suppression
        noise_suppressed = self._noise_suppression(echo_cancelled)
        
        # 3. Automatic Gain Control
        gain_controlled = self._automatic_gain_control(noise_suppressed)
        
        return gain_controlled
    
    def _acoustic_echo_cancellation(self, mic: np.ndarray, 
                                   ref: np.ndarray) -> np.ndarray:
        """
        NLMS adaptive filter for echo cancellation.
        
        Algorithm:
        1. Predict echo using adaptive filter
        2. Subtract predicted echo from microphone signal
        3. Update filter weights based on error
        """
        # Update reference buffer (circular)
        self.reference_buffer = np.roll(self.reference_buffer, -len(ref))
        self.reference_buffer[-len(ref):] = ref
        
        output = np.zeros_like(mic)
        
        for i in range(len(mic)):
            # Predict echo
            ref_segment = self.reference_buffer[-(i+self.aec_filter_length):-i] if i > 0 else self.reference_buffer
            predicted_echo = np.dot(self.aec_weights, ref_segment)
            
            # Calculate error (desired - predicted)
            error = mic[i] - predicted_echo
            output[i] = error
            
            # NLMS weight update
            normalization = np.dot(ref_segment, ref_segment) + 1e-6
            self.aec_weights += (self.aec_step_size * error * ref_segment) / normalization
        
        return output
    
    def _noise_suppression(self, signal_in: np.ndarray) -> np.ndarray:
        """
        Spectral subtraction with Wiener filtering.
        
        Algorithm:
        1. Convert to frequency domain (FFT)
        2. Estimate noise spectrum from initial frames
        3. Subtract noise spectrum with over-subtraction
        4. Apply spectral floor to avoid musical noise
        5. Convert back to time domain (IFFT)
        """
        # Apply window
        window = np.hanning(len(signal_in))
        windowed = signal_in * window
        
        # FFT
        spectrum = np.fft.rfft(windowed, n=self.fft_size)
        magnitude = np.abs(spectrum)
        phase = np.angle(spectrum)
        
        # Build or update noise profile
        if self.noise_frame_count < self.noise_frames_for_profile:
            if self.noise_profile is None:
                self.noise_profile = magnitude
            else:
                self.noise_profile = (self.noise_profile * self.noise_frame_count + magnitude) / (self.noise_frame_count + 1)
            self.noise_frame_count += 1
        
        # Spectral subtraction
        if self.noise_profile is not None:
            # Over-subtraction
            suppressed_magnitude = magnitude - self.alpha * self.noise_profile
            
            # Apply spectral floor
            suppressed_magnitude = np.maximum(
                suppressed_magnitude, 
                self.beta * magnitude
            )
        else:
            suppressed_magnitude = magnitude
        
        # Reconstruct signal
        clean_spectrum = suppressed_magnitude * np.exp(1j * phase)
        clean_signal = np.fft.irfft(clean_spectrum, n=self.fft_size)
        
        return clean_signal[:len(signal_in)]
    
    def _automatic_gain_control(self, signal_in: np.ndarray) -> np.ndarray:
        """
        Dynamic range compression with smooth gain adjustment.
        
        Algorithm:
        1. Calculate RMS level
        2. Compare with target level
        3. Adjust gain with attack/release time constants
        4. Apply gain to signal
        """
        output = np.zeros_like(signal_in)
        
        for i in range(len(signal_in)):
            # Calculate instantaneous level
            level = abs(signal_in[i])
            
            # Calculate desired gain
            if level > 1e-6:
                desired_gain = self.target_level / level
            else:
                desired_gain = 1.0
            
            # Smooth gain adjustment
            if desired_gain < self.current_gain:
                # Attack (fast decrease)
                self.current_gain = self.attack_coef * self.current_gain + \
                                  (1 - self.attack_coef) * desired_gain
            else:
                # Release (slow increase)
                self.current_gain = self.release_coef * self.current_gain + \
                                  (1 - self.release_coef) * desired_gain
            
            # Limit gain range
            self.current_gain = np.clip(self.current_gain, 0.1, 10.0)
            
            # Apply gain
            output[i] = signal_in[i] * self.current_gain
        
        return output
