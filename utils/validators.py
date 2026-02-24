"""
Validation utilities.
Follows Single Responsibility Principle - only handles validation.
"""
import re
from typing import List, Optional
from urllib.parse import urlparse


class URLValidator:
    """URL validation utilities."""
    
    # Valid URL schemes
    VALID_SCHEMES = {'http', 'https', 'ftp', 'rtmp', 'rtmps', 'udp', 'tcp', 'file'}
    
    # YouTube URL patterns
    YOUTUBE_PATTERNS = [
        r'https?://(?:www\.)?youtube\.com/watch\?v=[\w-]+',
        r'https?://youtu\.be/[\w-]+',
        r'https?://(?:www\.)?youtube\.com/shorts/[\w-]+',
    ]
    
    @classmethod
    def is_valid_url(cls, url: str) -> bool:
        """Check if URL is valid."""
        try:
            if not url or not isinstance(url, str):
                return False
            
            result = urlparse(url)
            
            # Must have both scheme and netloc
            if not all([result.scheme, result.netloc]):
                return False
            
            # Scheme must be valid
            if result.scheme.lower() not in cls.VALID_SCHEMES:
                return False
            
            # Netloc must have at least one dot (for http/https) or be valid for other schemes
            if result.scheme in ('http', 'https'):
                if '.' not in result.netloc:
                    return False
            
            return True
        except Exception:
            return False
    
    @classmethod
    def is_youtube_url(cls, url: str) -> bool:
        """Check if URL is a valid YouTube URL."""
        if not cls.is_valid_url(url):
            return False
        
        return any(re.match(pattern, url) for pattern in cls.YOUTUBE_PATTERNS)
    
    @classmethod
    def validate_urls(cls, urls: List[str]) -> dict:
        """
        Validate list of URLs.
        
        Returns:
            Dictionary with 'valid', 'invalid', and 'youtube' lists
        """
        result = {
            'valid': [],
            'invalid': [],
            'youtube': []
        }
        
        for url in urls:
            if cls.is_valid_url(url):
                result['valid'].append(url)
                if cls.is_youtube_url(url):
                    result['youtube'].append(url)
            else:
                result['invalid'].append(url)
        
        return result
    
    @classmethod
    def extract_video_id(cls, url: str) -> Optional[str]:
        """Extract YouTube video ID from URL."""
        patterns = [
            r'[?&]v=([^&]+)',  # Standard YouTube URL
            r'youtu\.be/([^?]+)',  # youtu.be short URL
            r'/shorts/([^?]+)',  # YouTube Shorts
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return None


class ConfigValidator:
    """Configuration validation utilities."""
    
    @staticmethod
    def validate_file_path(path: str, must_exist: bool = True) -> bool:
        """Validate file path."""
        import os
        if must_exist:
            return os.path.exists(path) and os.path.isfile(path)
        return True
    
    @staticmethod
    def validate_destination(destination: str) -> bool:
        """Validate streaming destination URL."""
        valid_prefixes = ['rtmp://', 'udp://', 'tcp://', 'http://', 'https://', 'file://']
        return any(destination.startswith(prefix) for prefix in valid_prefixes)
    
    @staticmethod
    def validate_port(port: int) -> bool:
        """Validate port number."""
        return 0 < port <= 65535
    
    @staticmethod
    def validate_bitrate(bitrate: str) -> bool:
        """Validate bitrate string (e.g., '3M', '128k')."""
        pattern = r'^\d+[MkK]?$'
        return bool(re.match(pattern, bitrate))


class StreamValidator:
    """Stream validation utilities."""
    
    @staticmethod
    def validate_codec(codec: str) -> bool:
        """Validate video codec."""
        valid_codecs = ['libx264', 'libx265', 'libvpx-vp9', 'libaom-av1', 'mpeg4']
        return codec in valid_codecs
    
    @staticmethod
    def validate_audio_codec(codec: str) -> bool:
        """Validate audio codec."""
        valid_codecs = ['aac', 'libmp3lame', 'libopus', 'libvorbis', 'ac3']
        return codec in valid_codecs
    
    @staticmethod
    def validate_preset(preset: str) -> bool:
        """Validate FFmpeg preset."""
        valid_presets = [
            'ultrafast', 'superfast', 'veryfast', 'faster', 'fast',
            'medium', 'slow', 'slower', 'veryslow'
        ]
        return preset in valid_presets
