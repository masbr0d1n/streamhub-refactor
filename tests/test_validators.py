"""
Unit tests for validator utilities.
"""
import os
import pytest
from pathlib import Path
from utils.validators import URLValidator, ConfigValidator, StreamValidator


class TestURLValidator:
    """Test URL validation."""
    
    def test_is_valid_url_valid(self):
        """Test validation of valid URLs."""
        assert URLValidator.is_valid_url("https://www.youtube.com/watch?v=123")
        assert URLValidator.is_valid_url("http://example.com")
        assert URLValidator.is_valid_url("https://youtu.be/dQw4w9WgXcQ")
    
    def test_is_valid_url_invalid(self):
        """Test validation of invalid URLs."""
        assert not URLValidator.is_valid_url("not-a-url")
        assert not URLValidator.is_valid_url("htp://invalid.com")  # Typo in scheme
        assert not URLValidator.is_valid_url("")
        assert not URLValidator.is_valid_url("no-schema.com")  # No scheme
        assert not URLValidator.is_valid_url("://")  # Only separator
        assert not URLValidator.is_valid_url("http://")  # No netloc
    
    def test_is_youtube_url_valid(self):
        """Test validation of YouTube URLs."""
        assert URLValidator.is_youtube_url("https://www.youtube.com/watch?v=6BWFR_Xg7_c")
        assert URLValidator.is_youtube_url("https://youtu.be/dQw4w9WgXcQ")
        assert URLValidator.is_youtube_url("https://www.youtube.com/shorts/abc123")
    
    def test_is_youtube_url_invalid(self):
        """Test rejection of non-YouTube URLs."""
        assert not URLValidator.is_youtube_url("https://vimeo.com/123")
        assert not URLValidator.is_youtube_url("https://example.com")
        assert not URLValidator.is_youtube_url("not-a-url")
    
    def test_validate_urls_mixed(self):
        """Test validation of mixed URL list."""
        urls = [
            "https://www.youtube.com/watch?v=6BWFR_Xg7_c",
            "https://youtu.be/dQw4w9WgXcQ",
            "not-a-url",
            "https://vimeo.com/123",
            "http://example.com",
            "htp://invalid.com",
            ""  # Empty string
        ]
        
        result = URLValidator.validate_urls(urls)
        
        # 4 valid URLs (2 YouTube + vimeo + example.com)
        assert len(result['valid']) == 4
        # 3 invalid (not-a-url, htp://, empty)
        assert len(result['invalid']) == 3
        # 2 YouTube URLs
        assert len(result['youtube']) == 2
    
    def test_validate_urls_all_valid(self, sample_urls):
        """Test validation of all valid URLs."""
        result = URLValidator.validate_urls(sample_urls)
        
        assert len(result['valid']) == len(sample_urls)
        assert len(result['invalid']) == 0
        assert len(result['youtube']) == len(sample_urls)
    
    def test_validate_urls_all_invalid(self):
        """Test validation of all invalid URLs."""
        invalid_urls = [
            "not-a-url",
            "htp://invalid.com",  # Typo in scheme
            "",  # Empty string
            "no-schema.com",  # No scheme
            "://",  # Only scheme separator
        ]
        
        result = URLValidator.validate_urls(invalid_urls)
        
        assert len(result['valid']) == 0
        assert len(result['invalid']) == len(invalid_urls)
        assert len(result['youtube']) == 0
    
    def test_extract_video_id_standard(self):
        """Test extraction of video ID from standard YouTube URL."""
        url = "https://www.youtube.com/watch?v=6BWFR_Xg7_c"
        video_id = URLValidator.extract_video_id(url)
        
        assert video_id == "6BWFR_Xg7_c"
    
    def test_extract_video_id_short(self):
        """Test extraction of video ID from youtu.be URL."""
        url = "https://youtu.be/dQw4w9WgXcQ"
        video_id = URLValidator.extract_video_id(url)
        
        assert video_id == "dQw4w9WgXcQ"
    
    def test_extract_video_id_shorts(self):
        """Test extraction of video ID from YouTube Shorts."""
        url = "https://www.youtube.com/shorts/abc123xyz"
        video_id = URLValidator.extract_video_id(url)
        
        assert video_id == "abc123xyz"
    
    def test_extract_video_id_invalid(self):
        """Test extraction from invalid URL."""
        url = "https://example.com/video"
        video_id = URLValidator.extract_video_id(url)
        
        assert video_id is None


class TestConfigValidator:
    """Test configuration validation."""
    
    def test_validate_file_path_exists(self, temp_dir):
        """Test validation of existing file."""
        test_file = os.path.join(temp_dir, "test.txt")
        Path(test_file).touch()
        
        assert ConfigValidator.validate_file_path(test_file, must_exist=True)
    
    def test_validate_file_path_not_exists(self):
        """Test validation of non-existent file."""
        assert not ConfigValidator.validate_file_path("/nonexistent/file.txt", must_exist=True)
        assert ConfigValidator.validate_file_path("/nonexistent/file.txt", must_exist=False)
    
    def test_validate_destination_valid(self):
        """Test validation of valid destinations."""
        assert ConfigValidator.validate_destination("rtmp://example.com/live")
        assert ConfigValidator.validate_destination("udp://192.168.1.1:9999")
        assert ConfigValidator.validate_destination("tcp://localhost:5555")
        assert ConfigValidator.validate_destination("http://example.com/stream")
        assert ConfigValidator.validate_destination("file:///path/to/file")
    
    def test_validate_destination_invalid(self):
        """Test validation of invalid destinations."""
        assert not ConfigValidator.validate_destination("ftp://example.com/file")
        assert not ConfigValidator.validate_destination("not-a-url")
        assert not ConfigValidator.validate_destination("")
    
    def test_validate_port_valid(self):
        """Test validation of valid ports."""
        assert ConfigValidator.validate_port(1)
        assert ConfigValidator.validate_port(80)
        assert ConfigValidator.validate_port(443)
        assert ConfigValidator.validate_port(65535)
    
    def test_validate_port_invalid(self):
        """Test validation of invalid ports."""
        assert not ConfigValidator.validate_port(0)
        assert not ConfigValidator.validate_port(-1)
        assert not ConfigValidator.validate_port(65536)
        assert not ConfigValidator.validate_port(100000)
    
    def test_validate_bitrate_valid(self):
        """Test validation of valid bitrates."""
        assert ConfigValidator.validate_bitrate("3M")
        assert ConfigValidator.validate_bitrate("128k")
        assert ConfigValidator.validate_bitrate("5M")
        assert ConfigValidator.validate_bitrate("192k")
        assert ConfigValidator.validate_bitrate("1000")  # No suffix
    
    def test_validate_bitrate_invalid(self):
        """Test validation of invalid bitrates."""
        assert not ConfigValidator.validate_bitrate("invalid")
        assert not ConfigValidator.validate_bitrate("")
        assert not ConfigValidator.validate_bitrate("M")  # No number
        assert not ConfigValidator.validate_bitrate("100X")  # Invalid suffix


class TestStreamValidator:
    """Test stream configuration validation."""
    
    def test_validate_codec_valid(self):
        """Test validation of valid video codecs."""
        assert StreamValidator.validate_codec("libx264")
        assert StreamValidator.validate_codec("libx265")
        assert StreamValidator.validate_codec("libvpx-vp9")
        assert StreamValidator.validate_codec("libaom-av1")
        assert StreamValidator.validate_codec("mpeg4")
    
    def test_validate_codec_invalid(self):
        """Test validation of invalid video codecs."""
        assert not StreamValidator.validate_codec("invalid")
        assert not StreamValidator.validate_codec("")
        assert not StreamValidator.validate_codec("h264")  # Should be libx264
    
    def test_validate_audio_codec_valid(self):
        """Test validation of valid audio codecs."""
        assert StreamValidator.validate_audio_codec("aac")
        assert StreamValidator.validate_audio_codec("libmp3lame")
        assert StreamValidator.validate_audio_codec("libopus")
        assert StreamValidator.validate_audio_codec("libvorbis")
        assert StreamValidator.validate_audio_codec("ac3")
    
    def test_validate_audio_codec_invalid(self):
        """Test validation of invalid audio codecs."""
        assert not StreamValidator.validate_audio_codec("invalid")
        assert not StreamValidator.validate_audio_codec("")
        assert not StreamValidator.validate_audio_codec("mp3")  # Should be libmp3lame
    
    def test_validate_preset_valid(self):
        """Test validation of valid FFmpeg presets."""
        assert StreamValidator.validate_preset("ultrafast")
        assert StreamValidator.validate_preset("superfast")
        assert StreamValidator.validate_preset("veryfast")
        assert StreamValidator.validate_preset("faster")
        assert StreamValidator.validate_preset("fast")
        assert StreamValidator.validate_preset("medium")
        assert StreamValidator.validate_preset("slow")
        assert StreamValidator.validate_preset("slower")
        assert StreamValidator.validate_preset("veryslow")
    
    def test_validate_preset_invalid(self):
        """Test validation of invalid FFmpeg presets."""
        assert not StreamValidator.validate_preset("invalid")
        assert not StreamValidator.validate_preset("")
        assert not StreamValidator.validate_preset("fastest")
