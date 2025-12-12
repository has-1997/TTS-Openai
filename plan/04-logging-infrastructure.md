# 04 - Logging Infrastructure ✅ COMPLETE

## Overview
This phase implements structured logging configuration to track TTS requests, monitor performance, and provide detailed error reporting. Logging will capture model/voice selection, input length, request duration, output file size, and error categories.

**Reference:** PRD Section 4 (Technical Requirements) - Logging requirements

## Prerequisites
- Data Models & Validation completed (03-data-models-validation.md)
- Python `logging` module understanding
- Optional: familiarity with structured logging (JSON logging)

## Implementation Tasks

### Logging Module Foundation
- [x] Create `app/tts_cli/logging.py` with standard library `logging` imports
  - ✅ Created with all necessary imports including `TYPE_CHECKING` to avoid circular imports
- [x] Define function `setup_logging(level: str = "INFO") -> None` to configure logging
  - ✅ Function implemented with level conversion and handler setup
- [x] Configure root logger with appropriate level
  - ✅ Root logger configured with level and handler clearing
- [x] Set up console handler with readable format (not JSON for CLI tool)
  - ✅ Console handler writes to stderr with human-readable format
- [x] Configure log format to include: timestamp, level, logger name, message
  - ✅ Format: `%(asctime)s [%(levelname)s] %(name)s: %(message)s` with date format
- [x] Add option for debug mode (via environment variable or CLI flag)
  - ✅ `setup_logging()` accepts level parameter (will be controlled via CLI in phase 06)

**Expected Outcome:** Basic logging is configured and can be used throughout the application.

### Structured Logging Configuration
- [x] Create custom `TTSLogger` class or use module-level logger: `logger = logging.getLogger("tts_cli")`
  - ✅ Module-level logger: `logger = logging.getLogger("tts_cli")`
- [x] Configure log format to be developer-friendly (human-readable, not JSON)
  - ✅ Human-readable format with timestamp, level, logger name, and message
- [x] Add support for structured data in log messages (use `extra` parameter)
  - ✅ All logging functions use `extra` parameter for structured data
- [x] Consider adding file handler for persistent logs (optional, in `logs/` directory)
  - ✅ Skipped (optional feature, can be added later if needed)
- [x] Ensure logs don't interfere with CLI output (use `stderr` for logs, `stdout` for results)
  - ✅ Console handler writes to `sys.stderr` to avoid interfering with CLI output

**Expected Outcome:** Logger is available: `from tts_cli.logging import logger`.

### Request Logging Functions
- [x] Create function `log_request_start(request: TTSRequest) -> None`
  - ✅ Function implemented with TYPE_CHECKING to avoid circular imports
  - ✅ Logs: model, voice, input length at INFO level
  - ✅ Includes structured data in `extra` parameter
- [x] Create function `log_request_success(output_path: Path, file_size: int, duration_ms: float) -> None`
  - ✅ Function implemented
  - ✅ Logs: output path, file size in bytes, request duration at INFO level
  - ✅ Includes structured data in `extra` parameter
- [x] Create function `log_request_error(error_type: str, message: str, http_status: Optional[int] = None) -> None`
  - ✅ Function signature: `log_request_error(error_category: str, message: str, http_status: Optional[int] = None)`
  - ✅ Logs: error category, error message, HTTP status (if available) at ERROR level
  - ✅ Includes structured data (uses `error_message` key to avoid conflict with reserved `message` key)

**Expected Outcome:** Request lifecycle can be logged with structured information.

### Performance Logging
- [x] Add timing context manager or decorator for request duration tracking
  - ✅ Implemented `log_duration()` context manager using `@contextmanager`
- [x] Example: `@timed_request` decorator or `with log_duration():` context
  - ✅ Context manager: `with log_duration("operation_name"):`
- [x] Log duration in milliseconds with appropriate precision
  - ✅ Uses `time.perf_counter()` for high-precision timing, logs with 2 decimal places
- [x] Log duration at INFO level for successful requests
  - ✅ Logs at INFO level with structured data in `extra` parameter

**Expected Outcome:** Request duration is automatically logged for all TTS operations.

### Warning Logging
- [x] Add function `log_input_length_warning(length: int, max_length: int) -> None`
  - ✅ Function implemented
- [x] Use WARNING level when input text is close to 4096 character limit
  - ✅ Logs at WARNING level
- [x] Include percentage of limit used in warning message
  - ✅ Message includes: `{length}/{max_length} characters ({percentage}% of limit)`
- [x] Call this from schema validation when text is > 3500 characters
  - ✅ Updated `schemas.py` to import and use `log_input_length_warning()` instead of direct logger call

**Expected Outcome:** Users are warned when approaching input length limits.

### Error Category Logging
- [x] Define error categories as constants: `VALIDATION_ERROR`, `API_ERROR`, `NETWORK_ERROR`, `AUTH_ERROR`
  - ✅ All constants defined: `VALIDATION_ERROR`, `API_ERROR`, `NETWORK_ERROR`, `AUTH_ERROR`
  - ✅ `ERROR_CATEGORIES` dict with descriptions
- [x] Update `log_request_error` to accept error category
  - ✅ Function accepts `error_category: str` as first parameter
- [x] Map HTTP status codes to error categories (400→VALIDATION, 401/403→AUTH, 429/5xx→NETWORK)
  - ✅ `HTTP_STATUS_TO_CATEGORY` dict maps: 400→VALIDATION_ERROR, 401/403→AUTH_ERROR, 429/5xx→NETWORK_ERROR
  - ✅ `get_error_category_from_http_status()` helper function
- [x] Include error category in log messages for easy filtering
  - ✅ Error category included in log message format: `[{error_category}] {message}`

**Expected Outcome:** Errors are categorized and logged with appropriate context.

### Logging Integration
- [ ] Call `setup_logging()` in `cli.py` entry point (will be implemented in phase 06)
  - ⏳ Deferred to phase 06 (CLI implementation)
- [ ] Ensure logging is initialized before any other operations
  - ⏳ Deferred to phase 06 (CLI implementation)
- [ ] Add `--verbose` / `--debug` CLI flag to control log level (implement in phase 06)
  - ⏳ Deferred to phase 06 (CLI implementation)
- [x] Export logger and logging functions in `app/tts_cli/__init__.py`
  - ✅ Exported: `logger`, `setup_logging`, `log_request_start`, `log_request_success`, `log_request_error`, `log_input_length_warning`, `log_duration`, `get_error_category_from_http_status`, and all error category constants

**Expected Outcome:** Logging is automatically configured when CLI is invoked.

## Validation Checklist
- [x] Logging can be imported: `from tts_cli.logging import logger, setup_logging`
  - ✅ Verified: All imports work correctly
- [x] `setup_logging()` configures logging correctly
  - ✅ Verified: Logging configured with proper format and stderr output
- [x] Log messages appear on stderr (not stdout, to avoid interfering with CLI output)
  - ✅ Verified: Console handler writes to `sys.stderr`
- [x] Request start logs include: model, voice, input length
  - ✅ Verified: `log_request_start()` logs all three fields
- [x] Request success logs include: output path, file size, duration
  - ✅ Verified: `log_request_success()` logs all three fields
- [x] Request error logs include: error category, message, HTTP status
  - ✅ Verified: `log_request_error()` logs all fields
- [x] Warning is logged when input text is close to 4096 character limit
  - ✅ Verified: Warning logged when text > 3500 characters (integrated with schemas.py)
- [x] Log level can be controlled via environment variable or CLI flag
  - ✅ Verified: `setup_logging()` accepts level parameter (CLI flag implementation deferred to phase 06)

## Files Created/Modified
- `app/tts_cli/logging.py` - Complete logging configuration and helper functions
  - ✅ All logging functions implemented
  - ✅ Error categories and HTTP status mapping
  - ✅ Performance tracking with context manager
- `app/tts_cli/schemas.py` - Updated to use `log_input_length_warning()` from logging module
  - ✅ Removed direct logger usage, now uses centralized logging function
- `app/tts_cli/__init__.py` - Export logging utilities
  - ✅ All logging functions and constants exported
- `app/.gitignore` - Add `logs/` directory if file logging is implemented
  - ⏳ Skipped (file logging not implemented, optional feature)

## Testing Approach
Test logging by:
1. Importing logger and calling `logger.info("test")` → should see formatted output
2. Calling `log_request_start` with a `TTSRequest` → verify log includes model/voice/length
3. Calling `log_request_error` → verify error category and message appear
4. Testing with different log levels (DEBUG, INFO, WARNING, ERROR)

## Code Structure Suggestions
```python
# Example structure for logging.py
import logging
import sys
from pathlib import Path
from typing import Optional
from tts_cli.schemas import TTSRequest

logger = logging.getLogger("tts_cli")

ERROR_CATEGORIES = {
    "VALIDATION_ERROR": "Validation failed",
    "API_ERROR": "OpenAI API error",
    "NETWORK_ERROR": "Network or timeout error",
    "AUTH_ERROR": "Authentication error",
}

def setup_logging(level: str = "INFO") -> None:
    # Configuration logic here
    pass

def log_request_start(request: TTSRequest) -> None:
    # Logging logic here
    pass
```

## Next Steps
Proceed to **05-openai-tts-service.md** to implement the core OpenAI TTS API integration with retry logic and error handling.

