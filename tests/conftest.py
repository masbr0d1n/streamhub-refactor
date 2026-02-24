"""
Pytest configuration and shared fixtures.
"""
import os
import sys
import tempfile
import pytest
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def sample_urls():
    """Sample YouTube URLs for testing."""
    return [
        "https://www.youtube.com/watch?v=6BWFR_Xg7_c",
        "https://www.youtube.com/watch?v=YLslsZuEaNE",
        "https://youtu.be/dQw4w9WgXcQ"
    ]


@pytest.fixture
def sample_urls_file(temp_dir, sample_urls):
    """Create a JSON file with sample URLs."""
    import json
    urls_file = os.path.join(temp_dir, "youtube-uhd.json")
    with open(urls_file, 'w') as f:
        json.dump(sample_urls, f)
    return urls_file


@pytest.fixture
def mock_subprocess():
    """Mock subprocess module."""
    with patch('subprocess.Popen') as mock:
        yield mock


@pytest.fixture
def mock_subprocess_run():
    """Mock subprocess.run for validation tests."""
    mock_process = Mock()
    mock_process.returncode = 0
    mock_process.stdout = b"yt-dlp 2023.10.13"

    with patch('subprocess.run', return_value=mock_process) as mock:
        yield mock


@pytest.fixture
def mock_logger():
    """Mock logger instance."""
    logger = Mock()
    logger.info = Mock()
    logger.error = Mock()
    logger.debug = Mock()
    logger.warning = Mock()
    return logger


@pytest.fixture
def mock_youtube_process():
    """Mock YouTube download process."""
    process = Mock()
    process.stdout = Mock()
    process.poll = Mock(return_value=None)
    process.terminate = Mock()
    process.kill = Mock()
    return process


@pytest.fixture
def mock_ffmpeg_process():
    """Mock FFmpeg process."""
    process = Mock()
    process.poll = Mock(return_value=None)
    process.terminate = Mock()
    process.kill = Mock()
    return process


@pytest.fixture
def stream_config():
    """Create stream configuration for testing."""
    from config.settings import StreamConfig
    
    return StreamConfig(
        destination="udp://127.0.0.1:9999",
        video_codec="libx264",
        audio_codec="libmp3lame",
        video_bitrate="3M",
        audio_bitrate="128k",
        output_format="mpegts",
        preset="ultrafast",
        tune="zerolatency"
    )


@pytest.fixture
def filter_config():
    """Create filter configuration for testing."""
    from config.settings import FilterConfig
    
    return FilterConfig(
        scale="1280:-1",
        format="yuv420p",
        keyint="24"
    )


@pytest.fixture
def ytdlp_config():
    """Create yt-dlp configuration for testing."""
    from config.settings import YtDlpConfig
    
    return YtDlpConfig(
        binary_path="/usr/bin/yt-dlp",
        video_format="22",
        stream_id="test_stream"
    )


@pytest.fixture
def mock_logo_file(temp_dir):
    """Create a mock logo file."""
    logo_path = os.path.join(temp_dir, "logo.png")
    # Create empty file
    Path(logo_path).touch()
    return logo_path


@pytest.fixture
def sample_video_id():
    """Sample YouTube video ID."""
    return "6BWFR_Xg7_c"


@pytest.fixture
def invalid_urls():
    """Invalid URLs for validation tests."""
    return [
        "not-a-url",
        "htp://invalid.com",
        "",
        "ftp://example.com/file"
    ]


@pytest.fixture
def mock_zmq_context():
    """Mock ZMQ context."""
    with patch('zmq.Context') as mock:
        context = Mock()
        mock.return_value = context
        yield context


@pytest.fixture
def env_vars(monkeypatch):
    """Set environment variables for testing."""
    monkeypatch.setenv("STREAM_DESTINATION", "udp://127.0.0.1:9999")
    monkeypatch.setenv("VIDEO_CODEC", "libx264")
    monkeypatch.setenv("AUDIO_CODEC", "libmp3lame")
    monkeypatch.setenv("VIDEO_BITRATE", "3M")
    monkeypatch.setenv("AUDIO_BITRATE", "128k")
    monkeypatch.setenv("YTDL_PATH", "/usr/bin/yt-dlp")
    monkeypatch.setenv("VIDEO_FORMAT", "22")
    monkeypatch.setenv("STREAM_ID", "test")


@pytest.fixture(autouse=True)
def reset_config():
    """Reset configuration before each test."""
    # Clear any cached config
    yield
    # Cleanup after test if needed


# Test markers helper
def pytest_configure(config):
    """Configure custom pytest markers."""
    config.addinivalue_line("markers", "unit: Unit tests")
    config.addinivalue_line("markers", "integration: Integration tests")
    config.addinivalue_line("markers", "slow: Slow tests")
    config.addinivalue_line("markers", "youtube: Tests requiring YouTube access")
    config.addinivalue_line("markers", "ffmpeg: Tests requiring FFmpeg")
    config.addinivalue_line("markers", "zmq: Tests requiring ZMQ")
