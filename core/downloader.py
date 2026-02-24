"""
yt-dlp video source implementation.
Follows Single Responsibility Principle - only handles yt-dlp operations.
"""
import subprocess
from typing import Optional
from core.interfaces import VideoSource
from config.settings import YtDlpConfig


class YtDlpSource(VideoSource):
    """YouTube video source using yt-dlp."""
    
    def __init__(self, config: Optional[YtDlpConfig] = None):
        self.config = config or YtDlpConfig.from_env()
        self._validate_binary()
    
    def _validate_binary(self) -> None:
        """Validate yt-dlp binary exists."""
        try:
            result = subprocess.run(
                [self.config.binary_path, "--version"],
                capture_output=True,
                timeout=5
            )
            if result.returncode != 0:
                raise RuntimeError(f"yt-dlp binary not found: {self.config.binary_path}")
        except FileNotFoundError:
            raise RuntimeError(f"yt-dlp binary not found: {self.config.binary_path}")
    
    def get_stream(self, url: str) -> subprocess.Popen:
        """
        Get YouTube video stream.
        
        Args:
            url: YouTube video URL
            
        Returns:
            Subprocess Popen with stdout pipe
        """
        cmd = [
            self.config.binary_path,
            '-f', self.config.video_format,
            '--prefer-ffmpeg',
            '--no-color',
            '--no-cache-dir',
            '--no-progress',
            '-o', '-',
            url,
            '--reject-title', 
            self.config.stream_id
        ]
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            return process
        except Exception as e:
            raise RuntimeError(f"Failed to start yt-dlp: {e}")
    
    def is_available(self) -> bool:
        """Check if yt-dlp is available."""
        try:
            result = subprocess.run(
                [self.config.binary_path, "--version"],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception:
            return False
    
    def get_video_info(self, url: str) -> dict:
        """Get video metadata without downloading."""
        cmd = [
            self.config.binary_path,
            '--dump-json',
            '--no-playlist',
            url
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                import json
                return json.loads(result.stdout)
            return {}
        except Exception:
            return {}
