# 05 - OpenAI TTS Service Layer

## Overview
This phase implements the core OpenAI Text-to-Speech API integration. This includes the API client setup, request/response handling, retry logic with exponential backoff for transient failures, and proper error categorization according to PRD requirements.

**Reference:** PRD Section 3 (FR-3, FR-5) - OpenAI TTS Request and Error Handling requirements

## Prerequisites
- Configuration & Settings completed (02-configuration-settings.md)
- Data Models & Validation completed (03-data-models-validation.md)
- Logging Infrastructure completed (04-logging-infrastructure.md)
- `openai` package installed
- `tenacity` package installed (optional - client has built-in retries)
- OpenAI API key available for testing

## Implementation Tasks

### OpenAI Client Setup
- [ ] Create `app/tts_cli/tts.py` with imports: `openai`, `logging`
- [ ] Import `settings` from `tts_cli.settings`
- [ ] Import `TTSRequest` from `tts_cli.schemas`
- [ ] Import logging functions from `tts_cli.logging`
- [ ] Initialize OpenAI client using one of these approaches:
  ```python
  # Option 1: Explicit API key from settings
  client = openai.OpenAI(api_key=settings.openai_api_key)
  
  # Option 2: Let client auto-read from OPENAI_API_KEY env var
  client = openai.OpenAI()  # Automatically reads OPENAI_API_KEY
  ```
- [ ] Reference: Client class is `openai._client.OpenAI` (see `app/.venv/Lib/site-packages/openai/_client.py:84`)
- [ ] Note: Client automatically reads `OPENAI_API_KEY` from environment if `api_key` not provided (see `openai._client.OpenAI.__init__:134-139`)
- [ ] Add error handling: Client raises `openai.OpenAIError` if API key is missing during initialization

**Expected Outcome:** OpenAI client is configured and ready to make API calls.

### Core TTS Generation Function
- [ ] Create function `generate_speech_bytes(request: TTSRequest) -> bytes`
- [ ] Function signature matches PRD specification exactly
- [ ] Access speech API via: `client.audio.speech.create(...)`
  - Reference: `openai.resources.audio.Audio.speech` property (see `app/.venv/Lib/site-packages/openai/resources/audio/audio.py:44-46`)
  - Reference: `openai.resources.audio.speech.Speech.create()` method (see `app/.venv/Lib/site-packages/openai/resources/audio/speech.py:48-121`)
- [ ] Call API with exact parameters:
  ```python
  response = client.audio.speech.create(
      input=request.input_text,  # str, max 4096 chars
      model=request.model,        # "tts-1", "tts-1-hd", or "gpt-4o-mini-tts"
      voice=request.voice,        # "alloy", "ash", "ballad", "coral", "echo", "sage", "shimmer", "verse", "marin", "cedar"
      response_format="mp3"       # Optional: "mp3" (default), "opus", "aac", "flac", "wav", "pcm"
  )
  ```
- [ ] Response type: `HttpxBinaryResponseContent` (see `openai._legacy_response.HttpxBinaryResponseContent`)
- [ ] Convert response to bytes: `bytes(response)` or `response.content`
- [ ] Add logging: call `log_request_start(request)` before API call

**Expected Outcome:** Function can generate speech bytes from a validated `TTSRequest`.

### Retry Logic Implementation

**Note:** The OpenAI client has built-in retry logic (see `openai._base_client.SyncAPIClient._should_retry` in `app/.venv/Lib/site-packages/openai/_base_client.py:750-785`):
- Default: `DEFAULT_MAX_RETRIES = 2` (see `openai._constants.DEFAULT_MAX_RETRIES`)
- Exponential backoff: `INITIAL_RETRY_DELAY = 0.5s`, `MAX_RETRY_DELAY = 8.0s` (see `openai._constants`)
- Automatically retries on: 408 (timeout), 409 (conflict), 429 (rate limit), 500+ (server errors)
- Does NOT retry on: 400, 401, 403, 404

**Options:**
1. **Use client's built-in retries** (recommended for most cases):
   - Client handles retries automatically
   - Configure via `max_retries` parameter: `OpenAI(max_retries=3)`
   - Retry behavior is logged automatically by client

2. **Add additional retry logic with tenacity** (optional, for custom strategies):
   - [ ] Import `tenacity` retry decorators and strategies
   - [ ] Define custom retry strategy if needed (e.g., more retries, different backoff)
   - [ ] Apply `@retry` decorator to `generate_speech_bytes` with appropriate conditions
   - [ ] Configure retry to NOT retry on: 400 (validation), 401/403 (auth errors)
   - [ ] Add logging for each retry attempt (use tenacity's `before_sleep` callback)

**Recommendation:** Start with client's built-in retries. Only add `tenacity` if you need custom retry behavior beyond the default.

**Expected Outcome:** Transient failures (429, 5xx, timeouts) are automatically retried with backoff.

### Error Handling & Categorization

**OpenAI SDK Exception Types** (see `app/.venv/Lib/site-packages/openai/_exceptions.py`):
- [ ] Import exception types: `from openai import OpenAIError, APIError, BadRequestError, AuthenticationError, PermissionDeniedError, RateLimitError, InternalServerError, APIConnectionError, APITimeoutError`
- [ ] Catch specific exceptions and categorize:
  - `BadRequestError` (400) → Validation error (fail fast, exit code 2)
    - Reference: `openai._exceptions.BadRequestError` (status_code: Literal[400])
  - `AuthenticationError` (401) → Auth error (fail fast, no retry, exit code 3)
    - Reference: `openai._exceptions.AuthenticationError` (status_code: Literal[401])
  - `PermissionDeniedError` (403) → Auth error (fail fast, no retry, exit code 3)
    - Reference: `openai._exceptions.PermissionDeniedError` (status_code: Literal[403])
  - `RateLimitError` (429) → Rate limit (client retries automatically, exit code 4 if exhausted)
    - Reference: `openai._exceptions.RateLimitError` (status_code: Literal[429])
  - `InternalServerError` (5xx) → Server error (client retries automatically, exit code 4 if exhausted)
    - Reference: `openai._exceptions.InternalServerError` (inherits from `APIStatusError`)
  - `APIConnectionError` → Network error (client retries automatically, exit code 4 if exhausted)
    - Reference: `openai._exceptions.APIConnectionError`
  - `APITimeoutError` → Timeout error (client retries automatically, exit code 4 if exhausted)
    - Reference: `openai._exceptions.APITimeoutError` (inherits from `APIConnectionError`)
- [ ] Access error details:
  - `error.status_code` - HTTP status code (for `APIStatusError` subclasses)
  - `error.message` - Error message
  - `error.body` - Response body (may contain JSON error details)
  - `error.request` - Original request object
- [ ] Use `log_request_error()` for all error cases with appropriate category
- [ ] Extract error message from `error.body` if it's a dict (handle JSON error payloads)
- [ ] Raise custom exceptions or return error codes for CLI handling

**Expected Outcome:** All API errors are properly categorized, logged, and handled according to PRD requirements.

### Response Validation
- [ ] Verify response is binary data (not JSON error)
- [ ] Check response is non-empty (length > 0)
- [ ] Validate response looks like MP3 (optional: check magic bytes `FF FB` or `49 44 33`)
- [ ] Log warning if response seems invalid but don't fail (be lenient)

**Expected Outcome:** Response is validated to ensure it's valid audio data.

### Performance Tracking
- [ ] Add timing around API call using `time.time()` or `time.perf_counter()`
- [ ] Calculate request duration in milliseconds
- [ ] Log duration using `log_request_success()` after successful generation
- [ ] Include duration in return value or log it separately

**Expected Outcome:** Request duration is tracked and logged for performance monitoring.

### Function Documentation
- [ ] Add comprehensive docstring to `generate_speech_bytes()`:
  - Description of function purpose
  - Parameters with types
  - Return value description
  - Exceptions that may be raised
  - Example usage
- [ ] Add type hints for all function parameters and return values
- [ ] Document retry behavior and error handling in docstring

**Expected Outcome:** Function is well-documented for future maintainers.

## Validation Checklist
- [ ] `generate_speech_bytes()` can be imported and called
- [ ] Function successfully generates MP3 bytes with valid request
- [ ] Missing API key raises clear error (fail fast)
- [ ] Invalid request (400) fails fast without retry
- [ ] Auth errors (401/403) fail fast without retry
- [ ] Rate limit (429) triggers retry with backoff
- [ ] Server errors (5xx) trigger retry with backoff
- [ ] Network timeouts trigger retry with backoff
- [ ] Retries are logged with attempt numbers
- [ ] Error messages are extracted from API responses
- [ ] Request duration is logged after successful calls
- [ ] Response is validated as binary audio data

## Files Created/Modified
- `app/tts_cli/tts.py` - Complete TTS service with OpenAI integration
- `app/tts_cli/__init__.py` - Export `generate_speech_bytes` function

## Testing Approach
Test the TTS service by:
1. **Happy path:** Call with valid request → verify bytes returned, verify MP3 format
2. **Missing API key:** Unset `OPENAI_API_KEY` → verify clear error message
3. **Invalid request:** Use invalid voice/model → verify 400 error handling
4. **Rate limit simulation:** Use mock to simulate 429 → verify retry behavior
5. **Network error:** Disconnect network → verify retry and eventual failure
6. **Timeout:** Use short timeout → verify retry behavior

**Note:** For testing, consider using `pytest` with `responses` or `httpx` mocking to avoid actual API calls during development.

## Code Structure Suggestions
```python
# Example structure for tts.py
from openai import OpenAI
from openai import (
    OpenAIError,
    BadRequestError,
    AuthenticationError,
    PermissionDeniedError,
    RateLimitError,
    InternalServerError,
    APIConnectionError,
    APITimeoutError,
)
import time
from tts_cli.settings import settings
from tts_cli.schemas import TTSRequest
from tts_cli.logging import log_request_start, log_request_success, log_request_error

# Client with built-in retries (default: 2 retries)
# Can configure: OpenAI(api_key=..., max_retries=3)
client = OpenAI(api_key=settings.openai_api_key)

def generate_speech_bytes(request: TTSRequest) -> bytes:
    """Generate speech bytes from TTS request.
    
    Uses OpenAI client.audio.speech.create() which has built-in retry logic.
    Reference: openai.resources.audio.speech.Speech.create()
    """
    log_request_start(request)
    start_time = time.perf_counter()
    
    try:
        # API call: client.audio.speech.create(...)
        # Returns: HttpxBinaryResponseContent (binary audio)
        response = client.audio.speech.create(
            input=request.input_text,
            model=request.model,
            voice=request.voice,
            response_format="mp3",  # Optional, defaults to mp3
        )
        
        # Convert to bytes
        audio_bytes = bytes(response)
        
        duration_ms = (time.perf_counter() - start_time) * 1000
        log_request_success(None, len(audio_bytes), duration_ms)
        
        return audio_bytes
        
    except BadRequestError as e:
        # 400 - Validation error, no retry
        log_request_error("VALIDATION_ERROR", str(e), e.status_code)
        raise
    except (AuthenticationError, PermissionDeniedError) as e:
        # 401/403 - Auth error, no retry
        log_request_error("AUTH_ERROR", str(e), e.status_code)
        raise
    except (RateLimitError, InternalServerError, APIConnectionError, APITimeoutError) as e:
        # 429, 5xx, network errors - client retries automatically
        # If retries exhausted, log and re-raise
        status = getattr(e, 'status_code', None)
        log_request_error("API_ERROR", str(e), status)
        raise
    except OpenAIError as e:
        # Catch-all for other OpenAI errors
        log_request_error("API_ERROR", str(e), None)
        raise
```

## Next Steps
Proceed to **06-cli-interface-orchestration.md** to implement the Typer-based CLI that ties all components together.

