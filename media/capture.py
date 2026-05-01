# ==============================================================================
# DEVICE CAPTURE LAYER - PRODUCTION IMPLEMENTATION
# Audio and video device capture with enumeration and abstraction
# ==============================================================================

"""
Device capture layer providing:
- Audio device enumeration and selection
- Video device enumeration and selection
- Custom audio/video track implementations
- Graceful fallback to test patterns
- Device lifecycle management
"""

import asyncio
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

# aiortc imports (optional - for WebRTC functionality)
try:
    from aiortc import MediaStreamTrack, AudioStreamTrack, VideoStreamTrack
    import av
    from av import AudioFrame, VideoFrame
    AIORTC_AVAILABLE = True
except ImportError:
    AIORTC_AVAILABLE = False
    # Create dummy classes for type hints
    class MediaStreamTrack: pass
    class AudioStreamTrack: pass
    class VideoStreamTrack: pass
    class AudioFrame: pass
    class VideoFrame: pass

import numpy as np

logger = logging.getLogger(__name__)

# ==============================================================================
# DATA STRUCTURES
# ==============================================================================

@dataclass
class AudioDevice:
    """Audio device information"""
    index: int
    name: str
    channels: int
    sample_rate: int
    
    def __str__(self) -> str:
        return f"{self.index}: {self.name} ({self.channels}ch, {self.sample_rate}Hz)"

@dataclass
class VideoDevice:
    """Video device information"""
    index: int
    name: str
    width: int
    height: int
    fps: int
    
    def __str__(self) -> str:
        return f"{self.index}: {self.name} ({self.width}x{self.height}@{self.fps}fps)"

# ==============================================================================
# DEVICE ENUMERATION
# ==============================================================================

class DeviceEnumerator:
    """Enumerate available audio and video devices"""
    
    @staticmethod
    def get_audio_devices() -> List[AudioDevice]:
        """Get available audio input devices"""
        devices = []
        try:
            import pyaudio
            p = pyaudio.PyAudio()
            
            for i in range(p.get_device_count()):
                info = p.get_device_info_by_index(i)
                
                # Only input devices
                if info['maxInputChannels'] > 0:
                    device = AudioDevice(
                        index=i,
                        name=info['name'],
                        channels=info['maxInputChannels'],
                        sample_rate=int(info['defaultSampleRate'])
                    )
                    devices.append(device)
                    logger.debug(f"Audio device: {device}")
            
            p.terminate()
        except ImportError:
            logger.warning("PyAudio not available, using default audio device")
            devices.append(AudioDevice(0, "Default Audio Input", 2, 48000))
        except Exception as e:
            logger.error(f"Error enumerating audio devices: {e}")
            devices.append(AudioDevice(0, "Default Audio Input", 2, 48000))
        
        return devices
    
    @staticmethod
    def get_video_devices() -> List[VideoDevice]:
        """Get available video input devices"""
        devices = []
        try:
            import cv2
            
            # Try common video device indices
            for i in range(10):
                cap = cv2.VideoCapture(i)
                if cap.isOpened():
                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    fps = int(cap.get(cv2.CAP_PROP_FPS))
                    
                    device = VideoDevice(
                        index=i,
                        name=f"Camera {i}",
                        width=width,
                        height=height,
                        fps=fps if fps > 0 else 30
                    )
                    devices.append(device)
                    logger.debug(f"Video device: {device}")
                    cap.release()
        except ImportError:
            logger.warning("OpenCV not available, using test video source")
            devices.append(VideoDevice(0, "Test Pattern", 1280, 720, 30))
        except Exception as e:
            logger.error(f"Error enumerating video devices: {e}")
            devices.append(VideoDevice(0, "Test Pattern", 1280, 720, 30))
        
        return devices

# ==============================================================================
# CAPTURE MANAGER
# ==============================================================================

class CaptureManager:
    """Manage audio and video capture from devices"""
    
    def __init__(self):
        self.audio_device_index: int = 0
        self.video_device_index: int = 0
        
        self.audio_track: Optional[AudioStreamTrack] = None
        self.video_track: Optional[VideoStreamTrack] = None
        
        self.audio_running: bool = False
        self.video_running: bool = False
        
        logger.info("CaptureManager initialized")
    
    def list_audio_devices(self) -> List[AudioDevice]:
        """List all available audio devices"""
        return DeviceEnumerator.get_audio_devices()
    
    def list_video_devices(self) -> List[VideoDevice]:
        """List all available video devices"""
        return DeviceEnumerator.get_video_devices()
    
    def set_audio_device(self, index: int) -> bool:
        """Set audio input device by index"""
        devices = self.list_audio_devices()
        if 0 <= index < len(devices):
            self.audio_device_index = index
            logger.info(f"Audio device set to: {devices[index]}")
            return True
        else:
            logger.warning(f"Invalid audio device index: {index}")
            return False
    
    def set_video_device(self, index: int) -> bool:
        """Set video input device by index"""
        devices = self.list_video_devices()
        if 0 <= index < len(devices):
            self.video_device_index = index
            logger.info(f"Video device set to: {devices[index]}")
            return True
        else:
            logger.warning(f"Invalid video device index: {index}")
            return False
    
    async def start_audio_capture(self) -> AudioStreamTrack:
        """Start audio capture from configured device"""
        if self.audio_running:
            logger.warning("Audio capture already running")
            return self.audio_track
        
        try:
            self.audio_track = AudioCaptureTrack(self.audio_device_index)
            self.audio_running = True
            logger.info(f"Started audio capture from device {self.audio_device_index}")
            return self.audio_track
        except Exception as e:
            logger.error(f"Failed to start audio capture: {e}")
            raise
    
    async def start_video_capture(self) -> VideoStreamTrack:
        """Start video capture from configured device"""
        if self.video_running:
            logger.warning("Video capture already running")
            return self.video_track
        
        try:
            self.video_track = VideoCaptureTrack(self.video_device_index)
            self.video_running = True
            logger.info(f"Started video capture from device {self.video_device_index}")
            return self.video_track
        except Exception as e:
            logger.error(f"Failed to start video capture: {e}")
            raise
    
    async def stop_audio_capture(self):
        """Stop audio capture"""
        if self.audio_track:
            self.audio_track.stop()
            self.audio_running = False
            logger.info("Stopped audio capture")
    
    async def stop_video_capture(self):
        """Stop video capture"""
        if self.video_track:
            self.video_track.stop()
            self.video_running = False
            logger.info("Stopped video capture")
    
    async def stop_all(self):
        """Stop all capture"""
        await self.stop_audio_capture()
        await self.stop_video_capture()

# ==============================================================================
# CUSTOM CAPTURE TRACKS
# ==============================================================================

class AudioCaptureTrack(AudioStreamTrack):
    """Custom audio track for device capture"""
    
    def __init__(self, device_index: int = 0):
        super().__init__()
        self.device_index = device_index
        self.sample_rate = 48000
        self.channels = 2
        self.samples_per_frame = int(self.sample_rate * 0.020)  # 20ms
        self.frame_count = 0
        
        # Try to initialize PyAudio
        self.audio_source = None
        try:
            import pyaudio
            p = pyaudio.PyAudio()
            device_info = p.get_device_info_by_index(device_index)
            self.sample_rate = int(device_info['defaultSampleRate'])
            self.channels = int(device_info['maxInputChannels'])
            self.samples_per_frame = int(self.sample_rate * 0.020)
            
            self.audio_source = p.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=self.samples_per_frame
            )
            logger.info(f"Opened audio device {device_index}")
        except ImportError:
            logger.warning("PyAudio not available, using silence")
        except Exception as e:
            logger.warning(f"Failed to open audio device: {e}, using silence")
    
    async def recv(self) -> AudioFrame:
        """Receive audio frame"""
        try:
            if self.audio_source:
                data = self.audio_source.read(self.samples_per_frame, exception_on_overflow=False)
                samples = np.frombuffer(data, dtype=np.int16).reshape((self.samples_per_frame, self.channels))
            else:
                # Generate silence
                samples = np.zeros((self.samples_per_frame, self.channels), dtype=np.int16)
            
            layout = "stereo" if self.channels == 2 else "mono"
            frame = AudioFrame.from_ndarray(samples, format="s16", layout=layout)
            frame.sample_rate = self.sample_rate
            
            self.frame_count += 1
            return frame
        except Exception as e:
            logger.error(f"Error reading audio frame: {e}")
            # Return silence on error
            samples = np.zeros((self.samples_per_frame, self.channels), dtype=np.int16)
            frame = AudioFrame.from_ndarray(samples, format="s16", layout="stereo")
            frame.sample_rate = self.sample_rate
            return frame
    
    def stop(self):
        """Stop audio capture"""
        if self.audio_source:
            self.audio_source.stop_stream()
            self.audio_source.close()
            logger.info("Stopped audio source")

class VideoCaptureTrack(VideoStreamTrack):
    """Custom video track for device capture"""
    
    def __init__(self, device_index: int = 0):
        super().__init__()
        self.device_index = device_index
        self.width = 1280
        self.height = 720
        self.fps = 30
        self.frame_count = 0
        self.last_frame_time = 0
        
        # Try to initialize OpenCV
        self.video_source = None
        try:
            import cv2
            self.video_source = cv2.VideoCapture(device_index)
            if self.video_source.isOpened():
                self.width = int(self.video_source.get(cv2.CAP_PROP_FRAME_WIDTH))
                self.height = int(self.video_source.get(cv2.CAP_PROP_FRAME_HEIGHT))
                self.fps = int(self.video_source.get(cv2.CAP_PROP_FPS)) or 30
                logger.info(f"Opened video device {device_index}: {self.width}x{self.height}@{self.fps}fps")
            else:
                logger.warning(f"Failed to open video device {device_index}, using test pattern")
                self.video_source = None
        except ImportError:
            logger.warning("OpenCV not available, using test pattern")
        except Exception as e:
            logger.warning(f"Failed to open video device: {e}, using test pattern")
    
    async def recv(self) -> VideoFrame:
        """Receive video frame"""
        # Control frame rate
        import time
        frame_interval = 1.0 / self.fps
        current_time = time.time()
        
        if current_time - self.last_frame_time < frame_interval:
            await asyncio.sleep(frame_interval - (current_time - self.last_frame_time))
        
        self.last_frame_time = time.time()
        
        try:
            if self.video_source:
                ret, frame = self.video_source.read()
                if ret:
                    # Convert BGR to RGB
                    frame = frame[:, :, ::-1]
                    video_frame = VideoFrame.from_ndarray(frame, format="rgb24")
                else:
                    video_frame = self._generate_test_frame()
            else:
                video_frame = self._generate_test_frame()
            
            video_frame.pts = self.frame_count
            video_frame.time_base = av.time_base
            
            self.frame_count += 1
            return video_frame
        except Exception as e:
            logger.error(f"Error reading video frame: {e}")
            return self._generate_test_frame()
    
    def _generate_test_frame(self) -> VideoFrame:
        """Generate test pattern frame"""
        img = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        bar_width = self.width // 7
        colors = [
            (255, 255, 255),  # White
            (255, 255, 0),    # Yellow
            (0, 255, 255),    # Cyan
            (0, 255, 0),      # Green
            (255, 0, 255),    # Magenta
            (255, 0, 0),      # Red
            (0, 0, 255)       # Blue
        ]
        
        for i, color in enumerate(colors):
            img[:, i*bar_width:(i+1)*bar_width] = color
        
        frame = VideoFrame.from_ndarray(img, format="rgb24")
        return frame
    
    def stop(self):
        """Stop video capture"""
        if self.video_source:
            self.video_source.release()
            logger.info("Stopped video source")
