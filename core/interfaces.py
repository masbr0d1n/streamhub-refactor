"""
Abstract interfaces for dependency inversion.
"""
from abc import ABC, abstractmethod
from typing import Optional
from subprocess import Popen


class VideoSource(ABC):
    """Abstract video source (can be YouTube, local file, stream, etc.)."""
    
    @abstractmethod
    def get_stream(self, url: str) -> Popen:
        """Get video stream as subprocess."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if source is available."""
        pass


class VideoProcessor(ABC):
    """Abstract video processor (FFmpeg, etc.)."""
    
    @abstractmethod
    def process_stream(self, input_pipe, destination: str) -> Popen:
        """Process video stream and output to destination."""
        pass
    
    @abstractmethod
    def apply_filters(self, filters: dict) -> None:
        """Apply video filters."""
        pass


class MessageBroker(ABC):
    """Abstract message broker (ZMQ, Redis, etc.)."""
    
    @abstractmethod
    def connect(self) -> None:
        """Connect to broker."""
        pass
    
    @abstractmethod
    def send(self, message: str) -> None:
        """Send message."""
        pass
    
    @abstractmethod
    def receive(self) -> str:
        """Receive message."""
        pass
    
    @abstractmethod
    def disconnect(self) -> None:
        """Disconnect from broker."""
        pass


class Filter(ABC):
    """Abstract video filter."""
    
    @abstractmethod
    def build_filter_string(self) -> str:
        """Build FFmpeg filter string."""
        pass
    
    @abstractmethod
    def validate(self) -> bool:
        """Validate filter configuration."""
        pass


class Logger(ABC):
    """Abstract logger."""
    
    @abstractmethod
    def info(self, message: str) -> None:
        """Log info message."""
        pass
    
    @abstractmethod
    def error(self, message: str, exception: Optional[Exception] = None) -> None:
        """Log error message."""
        pass
    
    @abstractmethod
    def debug(self, message: str) -> None:
        """Log debug message."""
        pass
    
    @abstractmethod
    def warning(self, message: str) -> None:
        """Log warning message."""
        pass
