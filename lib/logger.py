"""
Logging module for Stash Sorter.

Provides a configured logger instance with console and optional file output.
"""

import logging
import sys
from pathlib import Path
from typing import Optional


# Log format with timestamp, level, and message
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logger(
    name: str = "stashsorter",
    level: str = "INFO",
    log_file: Optional[str] = None,
    console: bool = True
) -> logging.Logger:
    """
    Setup and configure a logger instance.

    Args:
        name: Logger name (default: "stashsorter")
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional path to log file. If provided, logs will be written to file.
        console: Whether to output logs to console (default: True)

    Returns:
        Configured logger instance

    Example:
        >>> logger = setup_logger(level="DEBUG", log_file="app.log")
        >>> logger.info("Application started")
    """
    # Create logger
    logger = logging.getLogger(name)

    # Clear any existing handlers
    logger.handlers.clear()

    # Set log level
    log_level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(log_level)

    # Create formatter
    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    # Console handler
    if console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # File handler (optional)
    if log_file:
        log_path = Path(log_file)
        # Create parent directory if it doesn't exist
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    # Prevent propagation to root logger
    logger.propagate = False

    return logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Get a logger instance.

    If name is provided, returns a child logger with that name.
    Otherwise, returns the main stashsorter logger.

    Args:
        name: Optional logger name (will be prefixed with "stashsorter.")

    Returns:
        Logger instance

    Example:
        >>> logger = get_logger("api")
        >>> logger.info("API call started")  # Logged as "stashsorter.api"
    """
    base_logger = "stashsorter"

    if name:
        return logging.getLogger(f"{base_logger}.{name}")
    else:
        return logging.getLogger(base_logger)


def set_log_level(level: str):
    """
    Change the log level for all stashsorter loggers.

    Args:
        level: New log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)

    Example:
        >>> set_log_level("DEBUG")
    """
    log_level = getattr(logging, level.upper(), logging.INFO)
    logger = logging.getLogger("stashsorter")
    logger.setLevel(log_level)

    # Update all handlers
    for handler in logger.handlers:
        handler.setLevel(log_level)


# Initialize default logger on import
_default_logger = None


def init_logging(level: str = "INFO", log_file: Optional[str] = None):
    """
    Initialize the default logging configuration.

    This should be called once at application startup.

    Args:
        level: Logging level (default: INFO)
        log_file: Optional path to log file

    Example:
        >>> from lib.config import get_config
        >>> from lib.logger import init_logging
        >>> config = get_config()
        >>> init_logging(level=config.log_level)
    """
    global _default_logger
    _default_logger = setup_logger(
        name="stashsorter",
        level=level,
        log_file=log_file,
        console=True
    )
    return _default_logger


if __name__ == "__main__":
    # Test logging
    print("Testing logger setup...")

    # Test with different log levels
    for level in ["DEBUG", "INFO", "WARNING", "ERROR"]:
        print(f"\n--- Testing {level} level ---")
        logger = setup_logger(level=level)

        logger.debug("This is a debug message")
        logger.info("This is an info message")
        logger.warning("This is a warning message")
        logger.error("This is an error message")

    print("\n--- Testing child logger ---")
    init_logging(level="INFO")

    main_logger = get_logger()
    api_logger = get_logger("api")
    db_logger = get_logger("database")

    main_logger.info("Main logger message")
    api_logger.info("API logger message")
    db_logger.warning("Database logger warning")

    print("\nLogger test completed!")
