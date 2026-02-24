"""
Centralized configuration management.
Uses environment variables with sensible defaults.
"""
import os
from dataclasses import dataclass
from typing import List
import json


@dataclass
class StreamConfig:
    """Streaming configuration."""
    destination: str
    video_codec: str = "libx264"
    audio_codec: str = "libmp3lame"
    video_bitrate: str = "3M"
    audio_bitrate: str = "128k"
    output_format: str = "mpegts"
    preset: str = "ultrafast"
    tune: str = "zerolatency"
    
    @classmethod
    def from_env(cls) -> "StreamConfig":
        return cls(
            destination=os.getenv("STREAM_DESTINATION", "udp://192.168.200.5:9991"),
            video_codec=os.getenv("VIDEO_CODEC", "libx264"),
            audio_codec=os.getenv("AUDIO_CODEC", "libmp3lame"),
            video_bitrate=os.getenv("VIDEO_BITRATE", "3M"),
            audio_bitrate=os.getenv("AUDIO_BITRATE", "128k"),
            output_format=os.getenv("OUTPUT_FORMAT", "mpegts"),
            preset=os.getenv("FFMPEG_PRESET", "ultrafast"),
            tune=os.getenv("FFMPEG_TUNE", "zerolatency"),
        )


@dataclass
class FilterConfig:
    """Video filter configuration."""
    scale: str = "1280:-1"
    format: str = "yuv420p"
    keyint: str = "24"
    
    @classmethod
    def from_env(cls) -> "FilterConfig":
        return cls(
            scale=os.getenv("VIDEO_SCALE", "1280:-1"),
            format=os.getenv("VIDEO_FORMAT", "yuv420p"),
            keyint=os.getenv("KEYINT", "24"),
        )


@dataclass
class LogoConfig:
    """Logo overlay configuration."""
    broadcast_logo: str = ""
    add_logo: str = ""
    ads_squeeze: str = ""
    
    @classmethod
    def from_env(cls) -> "LogoConfig":
        return cls(
            broadcast_logo=os.getenv("BROADCAST_LOGO", ""),
            add_logo=os.getenv("ADD_LOGO", ""),
            ads_squeeze=os.getenv("ADS_SQUEEZE", ""),
        )


@dataclass
class YtDlpConfig:
    """yt-dlp configuration."""
    binary_path: str = "/usr/local/bin/yt-dlp"
    video_format: str = "22"
    stream_id: str = "demotv"
    
    @classmethod
    def from_env(cls) -> "YtDlpConfig":
        return cls(
            binary_path=os.getenv("YTDL_PATH", "/usr/local/bin/yt-dlp"),
            video_format=os.getenv("VIDEO_FORMAT", "22"),
            stream_id=os.getenv("STREAM_ID", "demotv"),
        )


@dataclass
class ZmqConfig:
    """ZeroMQ configuration."""
    host: str = "127.0.0.1"
    port: int = 5555
    
    @classmethod
    def from_env(cls) -> "ZmqConfig":
        return cls(
            host=os.getenv("ZMQ_HOST", "127.0.0.1"),
            port=int(os.getenv("ZMQ_PORT", "5555")),
        )


class ConfigLoader:
    """Load configuration from JSON files."""
    
    @staticmethod
    def load_urls(file_path: str) -> List[str]:
        """Load YouTube URLs from JSON file."""
        try:
            with open(file_path, 'r') as f:
                urls = json.load(f)
            if not isinstance(urls, list):
                raise ValueError("URLs must be a list")
            return urls
        except FileNotFoundError:
            raise FileNotFoundError(f"Config file not found: {file_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in {file_path}: {e}")
