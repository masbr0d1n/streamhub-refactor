"""
Stream processor - orchestrates video downloading and streaming.
Follows Single Responsibility Principle - only handles orchestration.
"""
import time
import threading
from typing import List, Optional
from core.downloader import YtDlpSource
from core.streamer import FFmpegStreamer
from core.interfaces import Logger
from config.settings import ConfigLoader


class StreamProcessor:
    """Orchestrates video download and streaming pipeline."""
    
    def __init__(
        self,
        downloader: YtDlpSource,
        streamer: FFmpegStreamer,
        logger: Optional[Logger] = None
    ):
        self.downloader = downloader
        self.streamer = streamer
        self.logger = logger
        self._active_streams = []
        self._stop_event = threading.Event()
    
    def process_single(self, url: str, destination: str) -> bool:
        """
        Process a single video URL.
        
        Args:
            url: Video URL
            destination: Streaming destination
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if self.logger:
                self.logger.info(f"Processing URL: {url}")
            
            # Start downloader
            yt_process = self.downloader.get_stream(url)
            
            # Start streamer
            ffmpeg_process = self.streamer.process_stream(
                yt_process.stdout,
                destination
            )
            
            # Store references
            stream = {
                'url': url,
                'yt_process': yt_process,
                'ffmpeg_process': ffmpeg_process,
                'start_time': time.time()
            }
            self._active_streams.append(stream)
            
            if self.logger:
                self.logger.info(f"Stream started: {url}")
            
            return True
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Failed to process {url}", e)
            return False
    
    def process_batch(
        self,
        urls: List[str],
        destination: str,
        parallel: bool = True
    ) -> dict:
        """
        Process multiple video URLs.
        
        Args:
            urls: List of video URLs
            destination: Streaming destination
            parallel: Process in parallel or sequentially
            
        Returns:
            Dictionary with success/failure counts
        """
        results = {'success': 0, 'failed': 0, 'total': len(urls)}
        
        if parallel:
            # Process in parallel using threads
            threads = []
            for url in urls:
                if self._stop_event.is_set():
                    break
                
                thread = threading.Thread(
                    target=lambda u=url: self._process_and_count(u, destination, results)
                )
                thread.start()
                threads.append(thread)
            
            # Wait for all threads
            for thread in threads:
                thread.join()
        else:
            # Process sequentially
            for url in urls:
                if self._stop_event.is_set():
                    break
                
                if self.process_single(url, destination):
                    results['success'] += 1
                else:
                    results['failed'] += 1
        
        return results
    
    def _process_and_count(self, url: str, destination: str, results: dict) -> None:
        """Helper for parallel processing with result counting."""
        if self.process_single(url, destination):
            results['success'] += 1
        else:
            results['failed'] += 1
    
    def stop_all(self) -> None:
        """Stop all active streams."""
        self._stop_event.set()
        
        for stream in self._active_streams:
            try:
                if 'yt_process' in stream:
                    stream['yt_process'].terminate()
                if 'ffmpeg_process' in stream:
                    stream['ffmpeg_process'].terminate()
            except Exception as e:
                if self.logger:
                    self.logger.error(f"Error stopping stream", e)
        
        self._active_streams.clear()
    
    def get_active_streams_count(self) -> int:
        """Get count of active streams."""
        return len(self._active_streams)
    
    def wait_for_completion(self, timeout: Optional[float] = None) -> None:
        """
        Wait for all streams to complete.
        
        Args:
            timeout: Maximum time to wait in seconds
        """
        start_time = time.time()
        
        while self._active_streams:
            if timeout and (time.time() - start_time) > timeout:
                break
            
            # Clean up finished streams
            self._cleanup_finished_streams()
            time.sleep(1)
    
    def _cleanup_finished_streams(self) -> None:
        """Remove finished streams from active list."""
        active = []
        
        for stream in self._active_streams:
            yt_finished = stream['yt_process'].poll() is not None
            ffmpeg_finished = stream['ffmpeg_process'].poll() is not None
            
            if not (yt_finished and ffmpeg_finished):
                active.append(stream)
            elif self.logger:
                duration = time.time() - stream['start_time']
                self.logger.info(
                    f"Stream completed: {stream['url']} "
                    f"(duration: {duration:.1f}s)"
                )
        
        self._active_streams = active
