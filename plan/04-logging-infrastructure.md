# 04 - Logging Infrastructure

## Overview
This phase implements structured logging configuration to track TTS requests, monitor performance, and provide detailed error reporting. Logging will capture model/voice selection, input length, request duration, output file size, and error categories.

**Reference:** PRD Section 4 (Technical Requirements) - Logging requirements

## Prerequisites
- Data Models & Validation completed (03-data-models-validation.md)
- Python `logging` module understanding
- Optional: familiarity with structured logging (JSON logging)

## Implementation Tasks

### Logging Module Foundation
- [ ] Create `app/tts_cli/logging.py` with standard library `logging` imports
- [ ] Define function `setup_logging(level: str = "INFO") -> None` to configure logging
- [ ] Configure root logger with appropriate level
- [ ] Set up console handler with readable format (not JSON for CLI tool)
- [ ] Configure log format to include: timestamp, level, logger name, message
- [ ] Add option for debug mode (via environment variable or CLI flag)

**Expected Outcome:** Basic logging is configured and can be used throughout the application.

### Structured Logging Configuration
- [ ] Create custom `TTSLogger` class or use module-level logger: `logger = logging.getLogger("tts_cli")`
- [ ] Configure log format to be developer-friendly (human-readable, not JSON)
- [ ] Add support for structured data in log messages (use `extra` parameter)
- [ ] Consider adding file handler for persistent logs (optional, in `logs/` directory)
- [ ] Ensure logs don't interfere with CLI output (use `stderr` for logs, `stdout` for results)

**Expected Outcome:** Logger is available: `from tts_cli.logging import logger`.

### Request Logging Functions
- [ ] Create function `log_request_start(request: TTSRequest) -> None`
  - Log: model, voice, input length
  - Use appropriate log level (INFO)
- [ ] Create function `log_request_success(output_path: Path, file_size: int, duration_ms: float) -> None`
  - Log: output path, file size in bytes, request duration
  - Use INFO level
- [ ] Create function `log_request_error(error_type: str, message: str, http_status: Optional[int] = None) -> None`
  - Log: error category, error message, HTTP status (if available)
  - Use ERROR level
  - Include structured data for error categorization

**Expected Outcome:** Request lifecycle can be logged with structured information.

### Performance Logging
- [ ] Add timing context manager or decorator for request duration tracking
- [ ] Example: `@timed_request` decorator or `with log_duration():` context
- [ ] Log duration in milliseconds with appropriate precision
- [ ] Log duration at INFO level for successful requests

**Expected Outcome:** Request duration is automatically logged for all TTS operations.

### Warning Logging
- [ ] Add function `log_input_length_warning(length: int, max_length: int) -> None`
- [ ] Use WARNING level when input text is close to 4096 character limit
- [ ] Include percentage of limit used in warning message
- [ ] Call this from schema validation when text is > 3500 characters

**Expected Outcome:** Users are warned when approaching input length limits.

### Error Category Logging
- [ ] Define error categories as constants: `VALIDATION_ERROR`, `API_ERROR`, `NETWORK_ERROR`, `AUTH_ERROR`
- [ ] Update `log_request_error` to accept error category
- [ ] Map HTTP status codes to error categories (400→VALIDATION, 401/403→AUTH, 429/5xx→NETWORK)
- [ ] Include error category in log messages for easy filtering

**Expected Outcome:** Errors are categorized and logged with appropriate context.

### Logging Integration
- [ ] Call `setup_logging()` in `cli.py` entry point (will be implemented in phase 06)
- [ ] Ensure logging is initialized before any other operations
- [ ] Add `--verbose` / `--debug` CLI flag to control log level (implement in phase 06)
- [ ] Export logger and logging functions in `app/tts_cli/__init__.py`

**Expected Outcome:** Logging is automatically configured when CLI is invoked.

## Validation Checklist
- [ ] Logging can be imported: `from tts_cli.logging import logger, setup_logging`
- [ ] `setup_logging()` configures logging correctly
- [ ] Log messages appear on stderr (not stdout, to avoid interfering with CLI output)
- [ ] Request start logs include: model, voice, input length
- [ ] Request success logs include: output path, file size, duration
- [ ] Request error logs include: error category, message, HTTP status
- [ ] Warning is logged when input text is close to 4096 character limit
- [ ] Log level can be controlled via environment variable or CLI flag

## Files Created/Modified
- `app/tts_cli/logging.py` - Complete logging configuration and helper functions
- `app/tts_cli/__init__.py` - Export logging utilities
- `app/.gitignore` - Add `logs/` directory if file logging is implemented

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

