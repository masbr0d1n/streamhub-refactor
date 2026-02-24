"""
FFmpeg video processor implementation.
Follows Single Responsibility Principle - only handles FFmpeg operations.
"""
import subprocess
from typing import Optional, Dict
from core.interfaces import VideoProcessor
from config.settings import StreamConfig, FilterConfig


class FFmpegStreamer(VideoProcessor):
    """Video stream processor using FFmpeg."""
    
    def __init__(
        self,
        stream_config: Optional[StreamConfig] = None,
        filter_config: Optional[FilterConfig] = None
    ):
        self.stream_config = stream_config or StreamConfig.from_env()
        self.filter_config = filter_config or FilterConfig.from_env()
        self._active_filters: Dict[str, str] = {}
        self._validate_ffmpeg()
    
    def _validate_ffmpeg(self) -> None:
        """Validate FFmpeg binary exists."""
        try:
            result = subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                timeout=5
            )
            if result.returncode != 0:
                raise RuntimeError("FFmpeg binary not found")
        except FileNotFoundError:
            raise RuntimeError("FFmpeg binary not found")
    
    def apply_filters(self, filters: dict) -> None:
        """
        Apply video filters.
        
        Args:
            filters: Dictionary of filter names and values
        """
        self._active_filters.update(filters)
    
    def _build_filter_complex(self) -> str:
        """Build FFmpeg filter complex string."""
        filters = []
        
        # Scale filter
        if "scale" in self._active_filters:
            filters.append(f"scale={self._active_filters['scale']}")
        else:
            filters.append(f"scale={self.filter_config.scale}")
        
        # Format filter
        if "format" in self._active_filters:
            filters.append(f"format={self._active_filters['format']}")
        else:
            filters.append(f"format={self.filter_config.format}")
        
        return ",".join(filters)
    
    def process_stream(self, input_pipe, destination: str) -> subprocess.Popen:
        """
        Process video stream and output to destination.
        
        Args:
            input_pipe: Input stream pipe (from yt-dlp)
            destination: Output destination URL
            
        Returns:
            Subprocess Popen
        """
        # Build base command
        cmd = [
            'ffmpeg',
            '-re',  # Read input at native frame rate
            '-i', '-',  # Input from stdin
        ]
        
        # Add video filters if configured
        if self._active_filters or self.filter_config.scale:
            filter_str = self._build_filter_complex()
            cmd.extend(['-vf', filter_str])
        
        # Add codec settings
        cmd.extend([
            '-vcodec', self.stream_config.video_codec,
            '-acodec', self.stream_config.audio_codec,
            '-b:v', self.stream_config.video_bitrate,
            '-b:a', self.stream_config.audio_bitrate,
            '-preset', self.stream_config.preset,
            '-tune', self.stream_config.tune,
            '-f', self.stream_config.output_format,
            destination
        ])
        
        try:
            process = subprocess.Popen(
                cmd,
                stdin=input_pipe,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            return process
        except Exception as e:
            raise RuntimeError(f"Failed to start FFmpeg: {e}")
    
    def is_available(self) -> bool:
        """Check if FFmpeg is available."""
        try:
            result = subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception:
            return False
