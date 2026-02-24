"""
Logger implementation.
Follows Single Responsibility Principle - only handles logging.
"""
import logging
import sys
from typing import Optional
from datetime import datetime
from core.interfaces import Logger


class StandardLogger(Logger):
    """Standard Python logging implementation."""
    
    def __init__(
        self,
        name: str = "streamhub",
        level: int = logging.INFO,
        log_file: Optional[str] = None
    ):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # File handler (optional)
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
    
    def info(self, message: str) -> None:
        """Log info message."""
        self.logger.info(message)
    
    def error(self, message: str, exception: Optional[Exception] = None) -> None:
        """Log error message."""
        if exception:
            self.logger.error(f"{message}: {str(exception)}", exc_info=True)
        else:
            self.logger.error(message)
    
    def debug(self, message: str) -> None:
        """Log debug message."""
        self.logger.debug(message)
    
    def warning(self, message: str) -> None:
        """Log warning message."""
        self.logger.warning(message)


class ContextLogger:
    """Context-aware logger that adds context to messages."""
    
    def __init__(self, logger: Logger, context: str = ""):
        self.logger = logger
        self.context = context
    
    def _add_context(self, message: str) -> str:
        """Add context prefix to message."""
        if self.context:
            return f"[{self.context}] {message}"
        return message
    
    def info(self, message: str) -> None:
        self.logger.info(self._add_context(message))
    
    def error(self, message: str, exception: Optional[Exception] = None) -> None:
        self.logger.error(self._add_context(message), exception)
    
    def debug(self, message: str) -> None:
        self.logger.debug(self._add_context(message))
    
    def warning(self, message: str) -> None:
        self.logger.warning(self._add_context(message))
