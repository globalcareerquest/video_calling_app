"""
Utils Module - Utilities and Helper Functions
==============================================

Provides utilities for the scalable video calling system.

Exports:
- Metrics: MetricsCollector, MetricsServer, CallMetrics, SystemMetrics
- Logger: Logger, LoggerContext, get_logger, set_logger
- Configuration: (for Phase 6)

Usage:
    from utils import get_logger, get_metrics
    
    logger = get_logger()
    metrics = get_metrics()
    
    logger.info("Message")
    metrics.record_call_start("call_1", "user_1", "room_1")
"""

# Metrics exports
from .metrics import (
    MetricsCollector,
    MetricsServer,
    CallMetrics,
    SystemMetrics,
    MetricType,
    get_metrics,
    set_metrics,
    create_global_metrics,
)

# Logger exports
from .logger import (
    Logger,
    LoggerContext,
    JSONFormatter,
    ConsoleColorFormatter,
    ContextFilter,
    get_logger,
    set_logger,
    create_logger,
)

__all__ = [
    # Metrics
    'MetricsCollector',
    'MetricsServer',
    'CallMetrics',
    'SystemMetrics',
    'MetricType',
    'get_metrics',
    'set_metrics',
    'create_global_metrics',
    
    # Logger
    'Logger',
    'LoggerContext',
    'JSONFormatter',
    'ConsoleColorFormatter',
    'ContextFilter',
    'get_logger',
    'set_logger',
    'create_logger',
]
