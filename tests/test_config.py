"""
Unit tests for configuration module.
"""
import os
import pytest
import json
from pathlib import Path


class TestStreamConfig:
    """Test StreamConfig dataclass."""
    
    def test_default_values(self):
        """Test default configuration values."""
        from config.settings import StreamConfig
        
        config = StreamConfig(destination="udp://127.0.0.1:9999")
        
        assert config.destination == "udp://127.0.0.1:9999"
        assert config.video_codec == "libx264"
        assert config.audio_codec == "libmp3lame"
        assert config.video_bitrate == "3M"
        assert config.audio_bitrate == "128k"
        assert config.output_format == "mpegts"
        assert config.preset == "ultrafast"
        assert config.tune == "zerolatency"
    
    def test_custom_values(self):
        """Test custom configuration values."""
        from config.settings import StreamConfig
        
        config = StreamConfig(
            destination="rtmp://example.com/live",
            video_codec="libx265",
            video_bitrate="5M"
        )
        
        assert config.destination == "rtmp://example.com/live"
        assert config.video_codec == "libx265"
        assert config.video_bitrate == "5M"
    
    def test_from_env(self, monkeypatch):
        """Test loading configuration from environment variables."""
        from config.settings import StreamConfig
        
        monkeypatch.setenv("STREAM_DESTINATION", "udp://192.168.1.1:9999")
        monkeypatch.setenv("VIDEO_CODEC", "libx265")
        monkeypatch.setenv("VIDEO_BITRATE", "8M")
        
        config = StreamConfig.from_env()
        
        assert config.destination == "udp://192.168.1.1:9999"
        assert config.video_codec == "libx265"
        assert config.video_bitrate == "8M"


class TestFilterConfig:
    """Test FilterConfig dataclass."""
    
    def test_default_values(self):
        """Test default filter values."""
        from config.settings import FilterConfig
        
        config = FilterConfig()
        
        assert config.scale == "1280:-1"
        assert config.format == "yuv420p"
        assert config.keyint == "24"
    
    def test_from_env(self, monkeypatch):
        """Test loading filter config from environment."""
        from config.settings import FilterConfig
        
        monkeypatch.setenv("VIDEO_SCALE", "1920:1080")
        monkeypatch.setenv("KEYINT", "30")
        
        config = FilterConfig.from_env()
        
        assert config.scale == "1920:1080"
        assert config.keyint == "30"


class TestYtDlpConfig:
    """Test YtDlpConfig dataclass."""
    
    def test_default_values(self):
        """Test default yt-dlp configuration."""
        from config.settings import YtDlpConfig
        
        config = YtDlpConfig()
        
        assert config.binary_path == "/usr/local/bin/yt-dlp"
        assert config.video_format == "22"
        assert config.stream_id == "demotv"
    
    def test_from_env(self, monkeypatch):
        """Test loading yt-dlp config from environment."""
        from config.settings import YtDlpConfig
        
        monkeypatch.setenv("YTDL_PATH", "/usr/bin/yt-dlp")
        monkeypatch.setenv("VIDEO_FORMAT", "137")
        monkeypatch.setenv("STREAM_ID", "my_stream")
        
        config = YtDlpConfig.from_env()
        
        assert config.binary_path == "/usr/bin/yt-dlp"
        assert config.video_format == "137"
        assert config.stream_id == "my_stream"


class TestLogoConfig:
    """Test LogoConfig dataclass."""
    
    def test_default_values(self):
        """Test default logo configuration."""
        from config.settings import LogoConfig
        
        config = LogoConfig()
        
        assert config.broadcast_logo == ""
        assert config.add_logo == ""
        assert config.ads_squeeze == ""
    
    def test_from_env(self, monkeypatch):
        """Test loading logo config from environment."""
        from config.settings import LogoConfig
        
        monkeypatch.setenv("BROADCAST_LOGO", "/path/to/logo.png")
        monkeypatch.setenv("ADD_LOGO", "/path/to/add.png")
        
        config = LogoConfig.from_env()
        
        assert config.broadcast_logo == "/path/to/logo.png"
        assert config.add_logo == "/path/to/add.png"


class TestConfigLoader:
    """Test ConfigLoader utility."""
    
    def test_load_urls_success(self, sample_urls_file, sample_urls):
        """Test successful URL loading."""
        from config.settings import ConfigLoader
        
        urls = ConfigLoader.load_urls(sample_urls_file)
        
        assert urls == sample_urls
        assert len(urls) == 3
    
    def test_load_urls_file_not_found(self):
        """Test loading non-existent file."""
        from config.settings import ConfigLoader
        
        with pytest.raises(FileNotFoundError):
            ConfigLoader.load_urls("nonexistent.json")
    
    def test_load_urls_invalid_json(self, temp_dir):
        """Test loading invalid JSON file."""
        from config.settings import ConfigLoader
        
        invalid_file = os.path.join(temp_dir, "invalid.json")
        with open(invalid_file, 'w') as f:
            f.write("{ invalid json }")
        
        with pytest.raises(ValueError, match="Invalid JSON"):
            ConfigLoader.load_urls(invalid_file)
    
    def test_load_urls_not_a_list(self, temp_dir):
        """Test loading JSON that is not a list."""
        from config.settings import ConfigLoader
        
        not_list_file = os.path.join(temp_dir, "not_list.json")
        with open(not_list_file, 'w') as f:
            json.dump({"url": "https://youtube.com/watch?v=123"}, f)
        
        with pytest.raises(ValueError, match="must be a list"):
            ConfigLoader.load_urls(not_list_file)
    
    def test_load_urls_empty_list(self, temp_dir):
        """Test loading empty JSON list."""
        from config.settings import ConfigLoader
        
        empty_file = os.path.join(temp_dir, "empty.json")
        with open(empty_file, 'w') as f:
            json.dump([], f)
        
        urls = ConfigLoader.load_urls(empty_file)
        
        assert urls == []


class TestZmqConfig:
    """Test ZmqConfig dataclass."""
    
    def test_default_values(self):
        """Test default ZMQ configuration."""
        from config.settings import ZmqConfig
        
        config = ZmqConfig()
        
        assert config.host == "127.0.0.1"
        assert config.port == 5555
    
    def test_from_env(self, monkeypatch):
        """Test loading ZMQ config from environment."""
        from config.settings import ZmqConfig
        
        monkeypatch.setenv("ZMQ_HOST", "192.168.1.100")
        monkeypatch.setenv("ZMQ_PORT", "6666")
        
        config = ZmqConfig.from_env()
        
        assert config.host == "192.168.1.100"
        assert config.port == 6666
    
    def test_invalid_port(self, monkeypatch):
        """Test invalid port number."""
        from config.settings import ZmqConfig
        
        monkeypatch.setenv("ZMQ_PORT", "invalid")
        
        with pytest.raises(ValueError):
            ZmqConfig.from_env()
