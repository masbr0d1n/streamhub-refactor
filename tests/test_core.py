"""
Unit tests for core modules.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from subprocess import CalledProcessError


class TestYtDlpSource:
    """Test YtDlpSource class."""
    
    def test_init_default_config(self):
        """Test initialization with default config."""
        from core.downloader import YtDlpSource
        from config.settings import YtDlpConfig
        
        config = YtDlpConfig(binary_path="/usr/bin/yt-dlp")
        with patch.object(YtDlpSource, '_validate_binary'):
            source = YtDlpSource(config)
            assert source.config.binary_path == "/usr/bin/yt-dlp"
    
    def test_validate_binary_success(self, mock_subprocess_run):
        """Test successful binary validation."""
        from core.downloader import YtDlpSource
        from config.settings import YtDlpConfig
        
        mock_subprocess_run.return_value.returncode = 0
        
        config = YtDlpConfig(binary_path="/usr/bin/yt-dlp")
        source = YtDlpSource(config)
        
        assert source.config.binary_path == "/usr/bin/yt-dlp"
    
    def test_validate_binary_failure(self):
        """Test binary validation failure."""
        from core.downloader import YtDlpSource
        from config.settings import YtDlpConfig
        
        with patch('subprocess.run') as mock_run:
            mock_run.side_effect = FileNotFoundError()
            
            config = YtDlpConfig(binary_path="/invalid/path/yt-dlp")
            
            with pytest.raises(RuntimeError, match="not found"):
                YtDlpSource(config)
    
    def test_get_stream_success(self, mock_subprocess):
        """Test successful stream retrieval."""
        from core.downloader import YtDlpSource
        from config.settings import YtDlpConfig
        
        mock_process = Mock()
        mock_process.stdout = Mock()
        mock_subprocess.return_value = mock_process
        
        config = YtDlpConfig(binary_path="/usr/bin/yt-dlp")
        with patch.object(YtDlpSource, '_validate_binary'):
            source = YtDlpSource(config)
            process = source.get_stream("https://www.youtube.com/watch?v=123")
            
            assert process == mock_process
            mock_subprocess.assert_called_once()
    
    def test_get_stream_failure(self):
        """Test stream retrieval failure."""
        from core.downloader import YtDlpSource
        from config.settings import YtDlpConfig
        
        with patch('subprocess.Popen') as mock_popen:
            mock_popen.side_effect = Exception("Download failed")
            
            config = YtDlpConfig(binary_path="/usr/bin/yt-dlp")
            with patch.object(YtDlpSource, '_validate_binary'):
                source = YtDlpSource(config)
                
                with pytest.raises(RuntimeError, match="Failed to start"):
                    source.get_stream("https://www.youtube.com/watch?v=123")
    
    def test_is_available_true(self, mock_subprocess_run):
        """Test availability check when available."""
        from core.downloader import YtDlpSource
        from config.settings import YtDlpConfig
        
        mock_subprocess_run.return_value.returncode = 0
        
        config = YtDlpConfig(binary_path="/usr/bin/yt-dlp")
        with patch.object(YtDlpSource, '_validate_binary'):
            source = YtDlpSource(config)
            assert source.is_available() is True
    
    def test_is_available_false(self):
        """Test availability check when not available."""
        from core.downloader import YtDlpSource
        from config.settings import YtDlpConfig
        
        with patch('subprocess.run') as mock_run:
            mock_run.side_effect = Exception("Not found")
            
            config = YtDlpConfig(binary_path="/usr/bin/yt-dlp")
            with patch.object(YtDlpSource, '_validate_binary'):
                source = YtDlpSource(config)
                assert source.is_available() is False


class TestFFmpegStreamer:
    """Test FFmpegStreamer class."""
    
    def test_init_default_config(self, stream_config, filter_config):
        """Test initialization with configs."""
        from core.streamer import FFmpegStreamer
        
        with patch.object(FFmpegStreamer, '_validate_ffmpeg'):
            streamer = FFmpegStreamer(stream_config, filter_config)
            assert streamer.stream_config == stream_config
            assert streamer.filter_config == filter_config
    
    def test_apply_filters(self, stream_config, filter_config):
        """Test applying filters."""
        from core.streamer import FFmpegStreamer
        
        with patch.object(FFmpegStreamer, '_validate_ffmpeg'):
            streamer = FFmpegStreamer(stream_config, filter_config)
            
            streamer.apply_filters({"custom": "scale=1920:1080"})
            assert "custom" in streamer._active_filters
            assert streamer._active_filters["custom"] == "scale=1920:1080"
    
    def test_build_filter_complex_default(self, stream_config, filter_config):
        """Test building default filter complex."""
        from core.streamer import FFmpegStreamer
        
        with patch.object(FFmpegStreamer, '_validate_ffmpeg'):
            streamer = FFmpegStreamer(stream_config, filter_config)
            filter_str = streamer._build_filter_complex()
            
            assert "scale=1280:-1" in filter_str
            assert "format=yuv420p" in filter_str
    
    def test_build_filter_complex_custom(self, stream_config, filter_config):
        """Test building custom filter complex."""
        from core.streamer import FFmpegStreamer
        
        with patch.object(FFmpegStreamer, '_validate_ffmpeg'):
            streamer = FFmpegStreamer(stream_config, filter_config)
            streamer.apply_filters({"scale": "1920:1080"})
            
            filter_str = streamer._build_filter_complex()
            assert "scale=1920:1080" in filter_str
    
    def test_process_stream_success(self, stream_config, filter_config, mock_subprocess):
        """Test successful stream processing."""
        from core.streamer import FFmpegStreamer
        
        mock_process = Mock()
        mock_subprocess.return_value = mock_process
        
        with patch.object(FFmpegStreamer, '_validate_ffmpeg'):
            streamer = FFmpegStreamer(stream_config, filter_config)
            
            stdin_pipe = Mock()
            process = streamer.process_stream(stdin_pipe, "udp://127.0.0.1:9999")
            
            assert process == mock_process
            mock_subprocess.assert_called_once()
    
    def test_process_stream_failure(self, stream_config, filter_config):
        """Test stream processing failure."""
        from core.streamer import FFmpegStreamer
        
        with patch('subprocess.Popen') as mock_popen:
            mock_popen.side_effect = Exception("FFmpeg failed")
            
            with patch.object(FFmpegStreamer, '_validate_ffmpeg'):
                streamer = FFmpegStreamer(stream_config, filter_config)
                
                with pytest.raises(RuntimeError, match="Failed to start"):
                    streamer.process_stream(Mock(), "udp://127.0.0.1:9999")


class TestStreamProcessor:
    """Test StreamProcessor class."""
    
    def test_init(self, mock_subprocess_run, mock_logger):
        """Test processor initialization."""
        from core.downloader import YtDlpSource
        from core.streamer import FFmpegStreamer
        from core.processor import StreamProcessor
        from config.settings import YtDlpConfig
        
        mock_subprocess_run.return_value.returncode = 0
        
        config = YtDlpConfig(binary_path="/usr/bin/yt-dlp")
        with patch.object(YtDlpSource, '_validate_binary'):
            downloader = YtDlpSource(config)
        
        with patch.object(FFmpegStreamer, '_validate_ffmpeg'):
            streamer = FFmpegStreamer(Mock(), Mock())
        
        processor = StreamProcessor(downloader, streamer, mock_logger)
        
        assert processor.downloader == downloader
        assert processor.streamer == streamer
        assert processor.logger == mock_logger
    
    def test_process_single_success(
        self, 
        mock_subprocess, 
        mock_logger,
        mock_youtube_process,
        mock_ffmpeg_process
    ):
        """Test successful single URL processing."""
        from core.downloader import YtDlpSource
        from core.streamer import FFmpegStreamer
        from core.processor import StreamProcessor
        from config.settings import YtDlpConfig
        
        # Mock subprocess calls
        mock_subprocess.side_effect = [mock_youtube_process, mock_ffmpeg_process]
        
        config = YtDlpConfig(binary_path="/usr/bin/yt-dlp")
        with patch.object(YtDlpSource, '_validate_binary'):
            downloader = YtDlpSource(config)
        
        with patch.object(FFmpegStreamer, '_validate_ffmpeg'):
            streamer = FFmpegStreamer(Mock(), Mock())
        
        processor = StreamProcessor(downloader, streamer, mock_logger)
        
        result = processor.process_single(
            "https://www.youtube.com/watch?v=123",
            "udp://127.0.0.1:9999"
        )
        
        assert result is True
        assert len(processor._active_streams) == 1
    
    def test_process_single_failure(self, mock_subprocess, mock_logger):
        """Test failed single URL processing."""
        from core.downloader import YtDlpSource
        from core.streamer import FFmpegStreamer
        from core.processor import StreamProcessor
        from config.settings import YtDlpConfig
        
        mock_subprocess.side_effect = Exception("Download failed")
        
        config = YtDlpConfig(binary_path="/usr/bin/yt-dlp")
        with patch.object(YtDlpSource, '_validate_binary'):
            downloader = YtDlpSource(config)
        
        with patch.object(FFmpegStreamer, '_validate_ffmpeg'):
            streamer = FFmpegStreamer(Mock(), Mock())
        
        processor = StreamProcessor(downloader, streamer, mock_logger)
        
        result = processor.process_single(
            "https://www.youtube.com/watch?v=123",
            "udp://127.0.0.1:9999"
        )
        
        assert result is False
        mock_logger.error.assert_called()
    
    def test_process_batch_parallel(
        self,
        mock_subprocess,
        mock_logger,
        mock_youtube_process,
        mock_ffmpeg_process,
        sample_urls
    ):
        """Test parallel batch processing."""
        from core.downloader import YtDlpSource
        from core.streamer import FFmpegStreamer
        from core.processor import StreamProcessor
        from config.settings import YtDlpConfig
        
        # Mock each URL processing
        mock_subprocess.side_effect = [
            mock_youtube_process, mock_ffmpeg_process,
            mock_youtube_process, mock_ffmpeg_process,
            mock_youtube_process, mock_ffmpeg_process
        ]
        
        config = YtDlpConfig(binary_path="/usr/bin/yt-dlp")
        with patch.object(YtDlpSource, '_validate_binary'):
            downloader = YtDlpSource(config)
        
        with patch.object(FFmpegStreamer, '_validate_ffmpeg'):
            streamer = FFmpegStreamer(Mock(), Mock())
        
        processor = StreamProcessor(downloader, streamer, mock_logger)
        
        results = processor.process_batch(
            sample_urls,
            "udp://127.0.0.1:9999",
            parallel=True
        )
        
        assert results['total'] == 3
        assert results['success'] == 3
        assert results['failed'] == 0
    
    def test_stop_all(
        self,
        mock_subprocess,
        mock_logger,
        mock_youtube_process,
        mock_ffmpeg_process
    ):
        """Test stopping all active streams."""
        from core.downloader import YtDlpSource
        from core.streamer import FFmpegStreamer
        from core.processor import StreamProcessor
        from config.settings import YtDlpConfig
        
        config = YtDlpConfig(binary_path="/usr/bin/yt-dlp")
        with patch.object(YtDlpSource, '_validate_binary'):
            downloader = YtDlpSource(config)
        
        with patch.object(FFmpegStreamer, '_validate_ffmpeg'):
            streamer = FFmpegStreamer(Mock(), Mock())
        
        processor = StreamProcessor(downloader, streamer, mock_logger)
        
        # Add a mock active stream
        processor._active_streams.append({
            'url': 'https://youtube.com/watch?v=123',
            'yt_process': mock_youtube_process,
            'ffmpeg_process': mock_ffmpeg_process,
            'start_time': 0
        })
        
        processor.stop_all()
        
        assert len(processor._active_streams) == 0
        mock_youtube_process.terminate.assert_called_once()
        mock_ffmpeg_process.terminate.assert_called_once()
