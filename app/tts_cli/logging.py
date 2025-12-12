"""Logging infrastructure for TTS CLI.

Provides structured logging for request tracking, performance monitoring,
and error reporting. All logs go to stderr to avoid interfering with CLI output.
"""

import logging
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from tts_cli.schemas import TTSRequest

# Module-level logger
logger = logging.getLogger("tts_cli")

# Error categories for structured error logging
VALIDATION_ERROR = "VALIDATION_ERROR"
API_ERROR = "API_ERROR"
NETWORK_ERROR = "NETWORK_ERROR"
AUTH_ERROR = "AUTH_ERROR"

# Error category descriptions
ERROR_CATEGORIES = {
    VALIDATION_ERROR: "Validation failed",
    API_ERROR: "OpenAI API error",
    NETWORK_ERROR: "Network or timeout error",
    AUTH_ERROR: "Authentication error",
}

# HTTP status code to error category mapping
HTTP_STATUS_TO_CATEGORY = {
    400: VALIDATION_ERROR,
    401: AUTH_ERROR,
    403: AUTH_ERROR,
    404: API_ERROR,
    429: NETWORK_ERROR,
    500: NETWORK_ERROR,
    502: NETWORK_ERROR,
    503: NETWORK_ERROR,
    504: NETWORK_ERROR,
}


def setup_logging(level: str = "INFO") -> None:
    """Configure logging for the TTS CLI application.
    
    Sets up console handler with human-readable format, ensuring logs
    go to stderr to avoid interfering with CLI output (stdout).
    
    Args:
        level: Log level string (DEBUG, INFO, WARNING, ERROR, CRITICAL).
               Defaults to "INFO".
    
    Example:
        >>> setup_logging("DEBUG")
        >>> logger.debug("Debug message")
    """
    # Convert string level to logging level constant
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)
    
    # Remove existing handlers to avoid duplicates
    root_logger.handlers.clear()
    
    # Create console handler that writes to stderr
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(numeric_level)
    
    # Create formatter with timestamp, level, logger name, and message
    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console_handler.setFormatter(formatter)
    
    # Add handler to root logger
    root_logger.addHandler(console_handler)
    
    # Set our module logger level
    logger.setLevel(numeric_level)


def log_request_start(request: "TTSRequest") -> None:
    """Log the start of a TTS request with structured information.
    
    Logs model, voice, and input text length at INFO level.
    
    Args:
        request: The TTSRequest object containing request parameters.
    
    Example:
        >>> request = TTSRequest(input_text="Hello", voice="alloy", model="tts-1")
        >>> log_request_start(request)
    """
    logger.info(
        "Starting TTS request",
        extra={
            "model": request.model,
            "voice": request.voice,
            "input_length": len(request.input_text),
        },
    )
    # Also log in human-readable format
    logger.info(
        f"TTS request: model={request.model}, voice={request.voice}, "
        f"input_length={len(request.input_text)} chars"
    )


def log_request_success(
    output_path: Path, file_size: int, duration_ms: float
) -> None:
    """Log successful completion of a TTS request.
    
    Logs output path, file size, and request duration at INFO level.
    
    Args:
        output_path: Path to the generated audio file.
        file_size: Size of the generated file in bytes.
        duration_ms: Duration of the request in milliseconds.
    
    Example:
        >>> log_request_success(Path("output.mp3"), 1024, 123.5)
    """
    logger.info(
        "TTS request completed successfully",
        extra={
            "output_path": str(output_path),
            "file_size": file_size,
            "duration_ms": duration_ms,
        },
    )
    # Also log in human-readable format
    logger.info(
        f"Generated audio: {output_path} ({file_size} bytes, {duration_ms:.2f}ms)"
    )


def log_request_error(
    error_category: str,
    message: str,
    http_status: Optional[int] = None,
) -> None:
    """Log an error that occurred during TTS request processing.
    
    Logs error category, message, and optional HTTP status at ERROR level.
    
    Args:
        error_category: One of the error category constants (VALIDATION_ERROR,
                        API_ERROR, NETWORK_ERROR, AUTH_ERROR).
        message: Human-readable error message.
        http_status: Optional HTTP status code if error came from API.
    
    Example:
        >>> log_request_error(API_ERROR, "Invalid API key", http_status=401)
    """
    extra_data = {
        "error_category": error_category,
        "error_message": message,  # Use error_message instead of message (reserved key)
    }
    if http_status is not None:
        extra_data["http_status"] = http_status
    
    logger.error(
        f"[{error_category}] {message}",
        extra=extra_data,
    )
    
    # Also log HTTP status if available
    if http_status is not None:
        logger.error(f"HTTP status: {http_status}")


def log_input_length_warning(length: int, max_length: int) -> None:
    """Log a warning when input text is close to the character limit.
    
    Logs at WARNING level with percentage of limit used.
    
    Args:
        length: Current input text length.
        max_length: Maximum allowed length (4096).
    
    Example:
        >>> log_input_length_warning(3600, 4096)
    """
    percentage = (length * 100) // max_length
    logger.warning(
        f"Input text is close to limit: {length}/{max_length} characters "
        f"({percentage}% of limit)",
        extra={
            "input_length": length,
            "max_length": max_length,
            "percentage": percentage,
        },
    )


@contextmanager
def log_duration(operation_name: str = "operation"):
    """Context manager for timing operations and logging duration.
    
    Measures the duration of a code block and logs it at INFO level.
    
    Args:
        operation_name: Name of the operation being timed (for logging).
    
    Yields:
        None
    
    Example:
        >>> with log_duration("TTS generation"):
        ...     # Perform TTS operation
        ...     pass
    """
    start_time = time.perf_counter()
    try:
        yield
    finally:
        duration_ms = (time.perf_counter() - start_time) * 1000
        logger.info(
            f"{operation_name} completed in {duration_ms:.2f}ms",
            extra={
                "operation": operation_name,
                "duration_ms": duration_ms,
            },
        )


def get_error_category_from_http_status(http_status: int) -> str:
    """Map HTTP status code to error category.
    
    Args:
        http_status: HTTP status code from API response.
    
    Returns:
        Error category string (VALIDATION_ERROR, API_ERROR, NETWORK_ERROR, AUTH_ERROR).
    
    Example:
        >>> get_error_category_from_http_status(429)
        'NETWORK_ERROR'
    """
    return HTTP_STATUS_TO_CATEGORY.get(http_status, API_ERROR)
