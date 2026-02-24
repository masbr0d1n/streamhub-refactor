"""
Migrated streaming logic from original multi.py.
Combines all features: logo overlay, animation, filters, etc.
"""
import os
from typing import List, Optional
from config.settings import (
    StreamConfig, FilterConfig, YtDlpConfig, LogoConfig, ConfigLoader
)
from core.downloader import YtDlpSource
from core.streamer import FFmpegStreamer
from core.processor import StreamProcessor
from filters.video_filters import (
    FilterChain, ScaleFilter, FormatFilter, 
    LogoOverlayFilter, AnimatedLogoFilter
)
from utils.logger import StandardLogger


class LegacyStreamMigrator:
    """
    Migrates original multi.py functionality to new SOLID architecture.
    Preserves all features while improving structure.
    """
    
    def __init__(
        self,
        config_file: str = "youtube-uhd.json",
        enable_logo: bool = True,
        enable_animation: bool = True
    ):
        # Configuration
        self.stream_config = StreamConfig.from_env()
        self.filter_config = FilterConfig.from_env()
        self.ytdlp_config = YtDlpConfig.from_env()
        self.logo_config = LogoConfig.from_env()
        
        # Feature flags
        self.enable_logo = enable_logo
        self.enable_animation = enable_animation
        
        # Logger
        self.logger = StandardLogger(
            name="streamhub-legacy",
            log_file=os.getenv("LOG_FILE", "streamhub.log")
        )
        
        # Initialize components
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
        
        # Config file
        self.config_file = config_file
    
    def _build_legacy_filter_complex(self) -> Optional[str]:
        """
        Build the complex filter from original multi.py.
        Includes animated logo overlay with squeeze effect.
        """
        if not self.enable_logo:
            return None
        
        # Check if logo files exist
        if not self.logo_config.broadcast_logo:
            self.logger.warning("No broadcast logo configured")
            return None
        
        if not os.path.exists(self.logo_config.broadcast_logo):
            self.logger.warning(
                f"Logo file not found: {self.logo_config.broadcast_logo}"
            )
            return None
        
        if self.enable_animation:
            # Use animated filter (from original code)
            try:
                animated_filter = AnimatedLogoFilter(
                    logo_path=self.logo_config.broadcast_logo,
                    x="main_w*0",
                    y="main_h*0"
                )
                return animated_filter.build_filter_string()
            except Exception as e:
                self.logger.error("Failed to build animated filter", e)
                return None
        else:
            # Use simple static overlay
            try:
                logo_filter = LogoOverlayFilter(
                    logo_path=self.logo_config.broadcast_logo,
                    x=10,
                    y=10
                )
                return logo_filter.build_filter_string()
            except Exception as e:
                self.logger.error("Failed to build logo filter", e)
                return None
    
    def _apply_legacy_settings(self) -> None:
        """Apply settings from original multi.py."""
        # Original keyint setting
        keyint_filter = f"keyint={self.filter_config.keyint}:min-keyint={self.filter_config.keyint}:no-scenecut"
        
        # Apply basic scale + format filter
        scale_filter = f"scale={self.filter_config.scale}"
        format_filter = f"format={self.filter_config.format}"
        
        # Combine filters
        base_filter = f"{scale_filter},{format_filter},{keyint_filter}"
        
        # Add logo filter if enabled
        logo_filter = self._build_legacy_filter_complex()
        if logo_filter:
            full_filter = f"{base_filter},{logo_filter}"
            self.streamer.apply_filters({"complex": full_filter})
        else:
            self.streamer.apply_filters({"base": base_filter})
        
        self.logger.debug(f"Applied filter: {base_filter}")
    
    def load_urls(self) -> List[str]:
        """Load YouTube URLs from JSON file."""
        try:
            urls = ConfigLoader.load_urls(self.config_file)
            self.logger.info(f"Loaded {len(urls)} URLs from {self.config_file}")
            return urls
        except Exception as e:
            self.logger.error(f"Failed to load {self.config_file}", e)
            return []
    
    def start_streaming(self) -> None:
        """
        Start streaming with legacy behavior.
        Replicates original multi.py process() function.
        """
        self.logger.info("Starting legacy streaming mode...")
        
        # Apply legacy settings
        self._apply_legacy_settings()
        
        # Load URLs
        urls = self.load_urls()
        if not urls:
            self.logger.error("No URLs to process")
            return
        
        # Log configuration
        self.logger.info(f"Destination: {self.stream_config.destination}")
        self.logger.info(f"Video codec: {self.stream_config.video_codec}")
        self.logger.info(f"Audio codec: {self.stream_config.audio_codec}")
        self.logger.info(f"Video bitrate: {self.stream_config.video_bitrate}")
        self.logger.info(f"Audio bitrate: {self.stream_config.audio_bitrate}")
        
        # Start processing (parallel like original)
        try:
            results = self.processor.process_batch(
                urls,
                self.stream_config.destination,
                parallel=True
            )
            
            # Report results
            self.logger.info(
                f"Streaming complete: "
                f"{results['success']}/{results['total']} succeeded, "
                f"{results['failed']} failed"
            )
            
            # Wait for completion
            self.logger.info("Waiting for streams to finish...")
            self.processor.wait_for_completion(timeout=3600)  # 1 hour max
            
        except KeyboardInterrupt:
            self.logger.warning("Interrupted by user")
            self.processor.stop_all()
        except Exception as e:
            self.logger.error("Streaming error", e)
            self.processor.stop_all()
    
    def run_single(self, url: str) -> bool:
        """
        Stream a single URL (useful for testing).
        
        Args:
            url: YouTube URL to stream
            
        Returns:
            True if successful
        """
        self.logger.info(f"Streaming single URL: {url}")
        
        # Apply legacy settings
        self._apply_legacy_settings()
        
        # Process single URL
        return self.processor.process_single(
            url,
            self.stream_config.destination
        )


def main():
    """Main entry point - exact replacement for original multi.py."""
    import sys
    
    # Create migrator with legacy features
    migrator = LegacyStreamMigrator(
        config_file="youtube-uhd.json",
        enable_logo=True,
        enable_animation=True
    )
    
    # Start streaming
    try:
        migrator.start_streaming()
    except Exception as e:
        migrator.logger.error("Fatal error", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
