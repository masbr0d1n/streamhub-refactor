"""
Main entry point for StreamHub.
"""
import os
import sys
import signal
from typing import List, Optional

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import (
    StreamConfig, FilterConfig, YtDlpConfig, LogoConfig, ConfigLoader
)
from core.downloader import YtDlpSource
from core.streamer import FFmpegStreamer
from core.processor import StreamProcessor
from utils.logger import StandardLogger
from utils.validators import URLValidator, ConfigValidator


class StreamHub:
    """Main StreamHub application."""
    
    def __init__(
        self,
        config_file: str = "youtube-uhd.json",
        log_level: str = "INFO"
    ):
        # Setup logger
        self.logger = StandardLogger(
            name="streamhub",
            log_file=os.getenv("LOG_FILE", "streamhub.log")
        )
        
        # Load configurations
        self.stream_config = StreamConfig.from_env()
        self.filter_config = FilterConfig.from_env()
        self.ytdlp_config = YtDlpConfig.from_env()
        
        # Initialize components (Dependency Injection)
        self.downloader = YtDlpSource(self.ytdlp_config)
        self.streamer = FFmpegStreamer(
            self.stream_config,
            self.filter_config
        )
        self.processor = StreamProcessor(
            self.downloader,
            self.streamer,
            self.logger
        )
        
        # Configuration
        self.config_file = config_file
        self._running = False
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame) -> None:
        """Handle shutdown signals."""
        self.logger.warning(f"Received signal {signum}, shutting down...")
        self.stop()
    
    def load_urls(self) -> List[str]:
        """Load URLs from configuration file."""
        try:
            urls = ConfigLoader.load_urls(self.config_file)
            self.logger.info(f"Loaded {len(urls)} URLs from {self.config_file}")
            
            # Validate URLs
            validation = URLValidator.validate_urls(urls)
            
            if validation['invalid']:
                self.logger.warning(
                    f"Found {len(validation['invalid'])} invalid URLs, skipping"
                )
            
            if validation['youtube']:
                self.logger.info(
                    f"Found {len(validation['youtube'])} YouTube URLs"
                )
            
            return validation['valid']
            
        except Exception as e:
            self.logger.error("Failed to load URLs", e)
            return []
    
    def start(self) -> None:
        """Start streaming all configured URLs."""
        if self._running:
            self.logger.warning("Already running")
            return
        
        self._running = True
        self.logger.info("Starting StreamHub...")
        
        # Load URLs
        urls = self.load_urls()
        if not urls:
            self.logger.error("No valid URLs to process")
            return
        
        # Validate destination
        if not ConfigValidator.validate_destination(self.stream_config.destination):
            self.logger.error(
                f"Invalid destination: {self.stream_config.destination}"
            )
            return
        
        # Start processing
        try:
            results = self.processor.process_batch(
                urls,
                self.stream_config.destination,
                parallel=True
            )
            
            self.logger.info(
                f"Processing complete: "
                f"{results['success']}/{results['total']} succeeded"
            )
            
            if results['failed'] > 0:
                self.logger.warning(
                    f"{results['failed']} streams failed"
                )
            
        except Exception as e:
            self.logger.error("Error during streaming", e)
        finally:
            self._running = False
    
    def stop(self) -> None:
        """Stop all streaming."""
        if not self._running:
            return
        
        self.logger.info("Stopping StreamHub...")
        self.processor.stop_all()
        self._running = False


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="StreamHub - YouTube to RTMP/UDP Streamer")
    parser.add_argument(
        '--config',
        default='youtube-uhd.json',
        help='Path to JSON file with YouTube URLs'
    )
    parser.add_argument(
        '--log-level',
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Logging level'
    )
    parser.add_argument(
        '--validate-only',
        action='store_true',
        help='Only validate URLs and config, don\'t stream'
    )
    
    args = parser.parse_args()
    
    # Create app
    app = StreamHub(
        config_file=args.config,
        log_level=args.log_level
    )
    
    if args.validate_only:
        # Validation mode
        print("Validation mode:")
        urls = app.load_urls()
        print(f"✓ Valid URLs: {len(urls)}")
        print(f"✓ Destination: {app.stream_config.destination}")
        print(f"✓ yt-dlp: {'Available' if app.downloader.is_available() else 'Not found'}")
        print(f"✓ FFmpeg: {'Available' if app.streamer.is_available() else 'Not found'}")
        return
    
    # Start streaming
    try:
        app.start()
    except KeyboardInterrupt:
        app.logger.info("Interrupted by user")
        app.stop()
    except Exception as e:
        app.logger.error("Fatal error", e)
        sys.exit(1)


if __name__ == '__main__':
    main()
