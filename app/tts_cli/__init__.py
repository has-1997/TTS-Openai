"""Text-to-Speech CLI tool using OpenAI TTS API.

A Python CLI tool that generates MP3 voice narration from text using OpenAI's
Text-to-Speech API, providing n8n workflow parity for automation pipelines.
"""

from tts_cli.settings import settings, get_settings
from tts_cli.schemas import (
    TTSRequest,
    TTSResponse,
    create_request_from_cli_args,
    create_request_from_file,
    TTSError,
    TTSValidationError,
    TTSConfigError,
)
from tts_cli.logging import (
    logger,
    setup_logging,
    log_request_start,
    log_request_success,
    log_request_error,
    log_input_length_warning,
    log_duration,
    get_error_category_from_http_status,
    VALIDATION_ERROR,
    API_ERROR,
    NETWORK_ERROR,
    AUTH_ERROR,
)
from tts_cli.tts import generate_speech_bytes

__version__ = "0.1.0"
__author__ = "TTS-Openai Project"

__all__ = [
    "settings",
    "get_settings",
    "TTSRequest",
    "TTSResponse",
    "create_request_from_cli_args",
    "create_request_from_file",
    "TTSError",
    "TTSValidationError",
    "TTSConfigError",
    "logger",
    "setup_logging",
    "log_request_start",
    "log_request_success",
    "log_request_error",
    "log_input_length_warning",
    "log_duration",
    "get_error_category_from_http_status",
    "VALIDATION_ERROR",
    "API_ERROR",
    "NETWORK_ERROR",
    "AUTH_ERROR",
    "generate_speech_bytes",
]

