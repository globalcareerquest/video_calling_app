"""
Phase 6: Structured Logging System
===================================

Provides structured JSON logging for the scalable video calling system.
Supports multiple log levels, file/console output, and ELK stack integration.

Key Features:
- Structured JSON output for machine parsing
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Concurrent file/console logging
- Automatic log rotation
- ELK stack compatible (Elasticsearch, Logstash, Kibana)
- Contextual logging with request/session IDs
- Performance monitoring logs

Integration:
- Input: Logging events from all system components
- Output: JSON logs to file and console
- Monitoring: ELK stack for centralized log analysis

Author: Phase 6 Monitoring Layer
Date: January 2, 2026
"""

import logging
import json
import sys
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import traceback
from logging.handlers import RotatingFileHandler


class JSONFormatter(logging.Formatter):
    """
    Custom JSON formatter for structured logging.
    
    Outputs logs in JSON format for easy parsing and analysis.
    """
    
    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON.
        
        Args:
            record: LogRecord from logging system
            
        Returns:
            JSON string representation
        """
        log_data = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
        }
        
        # Add extra fields from record
        if hasattr(record, 'extra'):
            log_data.update(record.extra)
        
        # Add exception info if present
        if record.exc_info:
            log_data['exception'] = {
                'type': record.exc_info[0].__name__,
                'message': str(record.exc_info[1]),
                'traceback': traceback.format_exc(),
            }
        
        # Add custom fields from LoggerContext if available
        if hasattr(record, 'call_id'):
            log_data['call_id'] = record.call_id
        if hasattr(record, 'room_id'):
            log_data['room_id'] = record.room_id
        if hasattr(record, 'peer_id'):
            log_data['peer_id'] = record.peer_id
        if hasattr(record, 'request_id'):
            log_data['request_id'] = record.request_id
        
        return json.dumps(log_data, default=str)


class ConsoleColorFormatter(logging.Formatter):
    """
    Console formatter with color support for readability.
    
    Uses ANSI color codes for different log levels.
    """
    
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
    }
    RESET = '\033[0m'
    
    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record with colors.
        
        Args:
            record: LogRecord from logging system
            
        Returns:
            Formatted string with ANSI color codes
        """
        color = self.COLORS.get(record.levelname, self.RESET)
        timestamp = datetime.fromtimestamp(record.created).strftime('%Y-%m-%d %H:%M:%S')
        
        # Base message
        msg = f"{color}[{timestamp}] [{record.levelname:8}]{self.RESET} {record.getMessage()}"
        
        # Add location info for DEBUG
        if record.levelname == 'DEBUG':
            msg += f" ({record.module}:{record.lineno})"
        
        # Add exception if present
        if record.exc_info:
            msg += f"\n{traceback.format_exc()}"
        
        return msg


class LoggerContext:
    """
    Context manager for associating metadata with log records.
    
    Automatically adds call_id, room_id, etc. to all logs within context.
    """
    
    # Thread-local storage for context
    _context: Dict[str, Any] = {}
    
    def __init__(self, **kwargs):
        """
        Initialize logger context with metadata.
        
        Args:
            **kwargs: Key-value pairs to add to log records
                    (call_id, room_id, peer_id, request_id, etc.)
        """
        self.context_data = kwargs
    
    def __enter__(self):
        """Enter context and activate metadata."""
        # Store current context to restore on exit
        self.previous_context = LoggerContext._context.copy()
        LoggerContext._context.update(self.context_data)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context and restore previous metadata."""
        LoggerContext._context = self.previous_context
        return False
    
    @staticmethod
    def add_to_record(record: logging.LogRecord) -> None:
        """
        Add context data to log record.
        
        Args:
            record: LogRecord to augment
        """
        for key, value in LoggerContext._context.items():
            setattr(record, key, value)


class ContextFilter(logging.Filter):
    """
    Logging filter to add context information to records.
    """
    
    def filter(self, record: logging.LogRecord) -> bool:
        """
        Add context data to record.
        
        Args:
            record: LogRecord to filter
            
        Returns:
            Always True to allow log
        """
        LoggerContext.add_to_record(record)
        return True


class Logger:
    """
    Main logger for the application.
    
    Provides structured logging with file and console output.
    """
    
    def __init__(self, name: str = "scalable-video-calling", 
                 log_file: str = "logs/system.log",
                 log_level: str = "INFO"):
        """
        Initialize logger.
        
        Args:
            name: Logger name
            log_file: Path to log file
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        self.name = name
        self.log_file = Path(log_file)
        self.log_level = getattr(logging, log_level.upper(), logging.INFO)
        
        # Create logs directory
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Create logger
        self.logger = logging.getLogger(name)
        self.logger.setLevel(self.log_level)
        self.logger.handlers.clear()  # Remove any existing handlers
        
        # Add context filter
        self.logger.addFilter(ContextFilter())
        
        # File handler (JSON format)
        file_handler = RotatingFileHandler(
            self.log_file,
            maxBytes=10_000_000,  # 10 MB
            backupCount=5
        )
        file_handler.setLevel(self.log_level)
        file_handler.setFormatter(JSONFormatter())
        self.logger.addHandler(file_handler)
        
        # Console handler (colored format)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(self.log_level)
        console_handler.setFormatter(ConsoleColorFormatter())
        self.logger.addHandler(console_handler)
    
    def debug(self, message: str, **kwargs) -> None:
        """
        Log debug message.
        
        Args:
            message: Log message
            **kwargs: Additional context data
        """
        record = self.logger.makeRecord(
            self.logger.name, logging.DEBUG, '', 0,
            message, (), None
        )
        for key, value in kwargs.items():
            setattr(record, key, value)
        self.logger.handle(record)
    
    def info(self, message: str, **kwargs) -> None:
        """
        Log info message.
        
        Args:
            message: Log message
            **kwargs: Additional context data
        """
        record = self.logger.makeRecord(
            self.logger.name, logging.INFO, '', 0,
            message, (), None
        )
        for key, value in kwargs.items():
            setattr(record, key, value)
        self.logger.handle(record)
    
    def warning(self, message: str, **kwargs) -> None:
        """
        Log warning message.
        
        Args:
            message: Log message
            **kwargs: Additional context data
        """
        record = self.logger.makeRecord(
            self.logger.name, logging.WARNING, '', 0,
            message, (), None
        )
        for key, value in kwargs.items():
            setattr(record, key, value)
        self.logger.handle(record)
    
    def error(self, message: str, exc_info: bool = False, **kwargs) -> None:
        """
        Log error message.
        
        Args:
            message: Log message
            exc_info: Whether to include exception traceback
            **kwargs: Additional context data
        """
        record = self.logger.makeRecord(
            self.logger.name, logging.ERROR, '', 0,
            message, (), None
        )
        if exc_info:
            record.exc_info = sys.exc_info()
        for key, value in kwargs.items():
            setattr(record, key, value)
        self.logger.handle(record)
    
    def critical(self, message: str, exc_info: bool = False, **kwargs) -> None:
        """
        Log critical message.
        
        Args:
            message: Log message
            exc_info: Whether to include exception traceback
            **kwargs: Additional context data
        """
        record = self.logger.makeRecord(
            self.logger.name, logging.CRITICAL, '', 0,
            message, (), None
        )
        if exc_info:
            record.exc_info = sys.exc_info()
        for key, value in kwargs.items():
            setattr(record, key, value)
        self.logger.handle(record)
    
    def get_context(self, **kwargs) -> LoggerContext:
        """
        Create a context manager for structured logging.
        
        Args:
            **kwargs: Context data (call_id, room_id, etc.)
            
        Returns:
            LoggerContext manager
        """
        return LoggerContext(**kwargs)


# Global logger instance (singleton pattern)
_global_logger: Optional[Logger] = None


def get_logger(name: str = "scalable-video-calling") -> Logger:
    """
    Get global logger instance.
    
    Args:
        name: Logger name
        
    Returns:
        Global Logger instance
    """
    global _global_logger
    if _global_logger is None:
        _global_logger = Logger(name)
    return _global_logger


def set_logger(logger: Logger) -> None:
    """
    Set global logger instance.
    
    Args:
        logger: Logger to use globally
    """
    global _global_logger
    _global_logger = logger


def create_logger(name: str, log_file: str = "logs/system.log", 
                  log_level: str = "INFO") -> Logger:
    """
    Factory function to create new logger instance.
    
    Args:
        name: Logger name
        log_file: Path to log file
        log_level: Logging level
        
    Returns:
        New Logger instance
    """
    return Logger(name, log_file, log_level)
