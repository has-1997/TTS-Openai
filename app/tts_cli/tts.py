"""OpenAI TTS service layer.

Provides the core function for generating speech bytes from text using OpenAI's
Text-to-Speech API. Includes error handling, retry logic (via client), and
performance tracking.
"""

import time
from typing import Optional

from openai import OpenAI
from openai import (
    OpenAIError,
    APIError,
    BadRequestError,
    AuthenticationError,
    PermissionDeniedError,
    RateLimitError,
    InternalServerError,
    APIConnectionError,
    APITimeoutError,
)

from tts_cli.settings import settings
from tts_cli.schemas import TTSRequest
from tts_cli.logging import (
    log_request_start,
    log_request_success,
    log_request_error,
    get_error_category_from_http_status,
    VALIDATION_ERROR,
    API_ERROR,
    NETWORK_ERROR,
    AUTH_ERROR,
)

# Initialize OpenAI client with API key from settings
# Client automatically reads OPENAI_API_KEY from environment if not provided
# Client has built-in retry logic: DEFAULT_MAX_RETRIES = 2 with exponential backoff
# Reference: openai._client.OpenAI.__init__ (app/.venv/Lib/site-packages/openai/_client.py:99-139)
_client: Optional[OpenAI] = None


def _get_client() -> OpenAI:
    """Get or create the OpenAI client instance.
    
    Uses singleton pattern to avoid creating multiple clients.
    Client automatically reads OPENAI_API_KEY from environment if not provided.
    
    Returns:
        OpenAI client instance
        
    Raises:
        OpenAIError: If API key is missing (client raises during initialization)
    """
    global _client
    if _client is None:
        # Client automatically reads OPENAI_API_KEY from environment if api_key is None
        # But we'll use settings.openai_api_key for explicit configuration
        # Reference: openai._client.OpenAI.__init__ (app/.venv/Lib/site-packages/openai/_client.py:134-139)
        _client = OpenAI(api_key=settings.openai_api_key)
    return _client


def generate_speech_bytes(request: TTSRequest) -> bytes:
    """Generate speech bytes from a validated TTS request.
    
    Uses OpenAI's Text-to-Speech API to convert text to audio. The client has
    built-in retry logic (DEFAULT_MAX_RETRIES = 2) with exponential backoff for
    transient failures (429, 5xx, timeouts). Validation errors (400) and auth
    errors (401/403) fail fast without retry.
    
    Args:
        request: Validated TTSRequest object containing input_text, voice, and model
        
    Returns:
        bytes: Binary audio data (MP3 format by default)
        
    Raises:
        BadRequestError: For 400 validation errors (invalid input, voice, model)
        AuthenticationError: For 401 authentication errors (invalid API key)
        PermissionDeniedError: For 403 permission errors
        RateLimitError: For 429 rate limit errors (after client retries exhausted)
        InternalServerError: For 5xx server errors (after client retries exhausted)
        APIConnectionError: For network connection errors (after client retries exhausted)
        APITimeoutError: For timeout errors (after client retries exhausted)
        OpenAIError: For other OpenAI API errors
        
    Example:
        >>> from tts_cli.schemas import TTSRequest
        >>> request = TTSRequest(input_text="Hello", voice="alloy", model="tts-1")
        >>> audio_bytes = generate_speech_bytes(request)
        >>> len(audio_bytes) > 0
        True
    """
    # Log request start
    log_request_start(request)
    
    # Start timing
    start_time = time.perf_counter()
    
    try:
        # Get OpenAI client
        client = _get_client()
        
        # Call OpenAI TTS API
        # Reference: openai.resources.audio.speech.Speech.create()
        # (app/.venv/Lib/site-packages/openai/resources/audio/speech.py:48-121)
        # Returns: HttpxBinaryResponseContent (binary audio data)
        # Reference: openai._legacy_response.HttpxBinaryResponseContent
        response = client.audio.speech.create(
            input=request.input_text,  # str, max 4096 chars (validated in TTSRequest)
            model=request.model,        # "tts-1", "tts-1-hd", or "gpt-4o-mini-tts"
            voice=request.voice,        # Supported voices: alloy, ash, ballad, coral, echo, sage, shimmer, verse, marin, cedar
            response_format="mp3",       # Optional, defaults to mp3. Supported: mp3, opus, aac, flac, wav, pcm
        )
        
        # Convert response to bytes
        # HttpxBinaryResponseContent has .content property that returns bytes
        # Reference: openai._legacy_response.HttpxBinaryResponseContent (line 393-394)
        audio_bytes = response.content
        
        # Validate response
        if len(audio_bytes) == 0:
            error_msg = "OpenAI API returned empty audio response"
            log_request_error(API_ERROR, error_msg, http_status=None)
            raise ValueError(error_msg)
        
        # Optional: Validate MP3 magic bytes (FF FB or 49 44 33)
        # Be lenient - just log warning if invalid, don't fail
        if len(audio_bytes) >= 3:
            # MP3 files typically start with FF FB (MPEG-1 Layer 3) or ID3 tag (49 44 33 = "ID3")
            magic_bytes = audio_bytes[:3]
            if magic_bytes[0] != 0xFF or (magic_bytes[1] & 0xE0) != 0xE0:
                # Check for ID3 tag
                if magic_bytes[:3] != b"ID3":
                    # Not a standard MP3 header, but be lenient
                    log_request_error(
                        API_ERROR,
                        f"Response may not be valid MP3 (magic bytes: {magic_bytes.hex()})",
                        http_status=None,
                    )
        
        # Calculate duration
        duration_ms = (time.perf_counter() - start_time) * 1000
        
        # Log success (output_path will be set by CLI layer, use placeholder for now)
        from pathlib import Path
        log_request_success(
            output_path=Path("(not yet written)"),  # Will be set by CLI layer
            file_size=len(audio_bytes),
            duration_ms=duration_ms,
        )
        
        return audio_bytes
        
    except BadRequestError as e:
        # 400 - Validation error, no retry (fail fast)
        # Reference: openai._exceptions.BadRequestError (status_code: Literal[400])
        error_msg = _extract_error_message(e)
        log_request_error(VALIDATION_ERROR, error_msg, http_status=400)
        raise
        
    except (AuthenticationError, PermissionDeniedError) as e:
        # 401/403 - Auth error, no retry (fail fast)
        # Reference: openai._exceptions.AuthenticationError (status_code: Literal[401])
        # Reference: openai._exceptions.PermissionDeniedError (status_code: Literal[403])
        error_msg = _extract_error_message(e)
        http_status = getattr(e, "status_code", None)
        log_request_error(AUTH_ERROR, error_msg, http_status=http_status)
        raise
        
    except (RateLimitError, InternalServerError, APIConnectionError, APITimeoutError) as e:
        # 429, 5xx, network errors - client retries automatically
        # If retries exhausted, log and re-raise
        # Reference: openai._exceptions.RateLimitError (status_code: Literal[429])
        # Reference: openai._exceptions.InternalServerError (inherits from APIStatusError)
        # Reference: openai._exceptions.APIConnectionError
        # Reference: openai._exceptions.APITimeoutError (inherits from APIConnectionError)
        error_msg = _extract_error_message(e)
        http_status = getattr(e, "status_code", None)
        error_category = get_error_category_from_http_status(http_status) if http_status else NETWORK_ERROR
        log_request_error(error_category, error_msg, http_status=http_status)
        raise
        
    except APIError as e:
        # Catch-all for other API errors
        # Reference: openai._exceptions.APIError (base for API errors)
        error_msg = _extract_error_message(e)
        http_status = getattr(e, "status_code", None)
        error_category = get_error_category_from_http_status(http_status) if http_status else API_ERROR
        log_request_error(error_category, error_msg, http_status=http_status)
        raise
        
    except OpenAIError as e:
        # Catch-all for other OpenAI errors (e.g., missing API key during client init)
        # Reference: openai._exceptions.OpenAIError (base exception)
        error_msg = _extract_error_message(e)
        log_request_error(API_ERROR, error_msg, http_status=None)
        raise


def _extract_error_message(error: OpenAIError) -> str:
    """Extract error message from OpenAI exception.
    
    Tries to extract a meaningful error message from the exception, checking
    error.message, error.body (if dict), and fallback to str(error).
    
    Args:
        error: OpenAI exception object
        
    Returns:
        str: Human-readable error message
    """
    # Try error.message first (most exceptions have this)
    if hasattr(error, "message") and error.message:
        return str(error.message)
    
    # Try error.body if it's a dict (JSON error payload)
    if hasattr(error, "body") and isinstance(error.body, dict):
        # Check for common error message fields
        for key in ["message", "error", "detail"]:
            if key in error.body and error.body[key]:
                return str(error.body[key])
    
    # Fallback to string representation
    return str(error)
