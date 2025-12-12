"""Data models and validation for TTS CLI.

Provides Pydantic models for request validation, ensuring type safety
and OpenAI API constraint compliance (4096 character limit, valid voices/models).
"""

from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field, field_validator, ValidationError
from tts_cli.settings import settings, SUPPORTED_VOICES, SUPPORTED_MODELS
from tts_cli.logging import log_input_length_warning


class TTSRequest(BaseModel):
    """Request model for Text-to-Speech generation.
    
    Validates input text, voice, and model according to OpenAI API constraints.
    All fields are required and validated before API calls.
    
    Attributes:
        input_text: The text to convert to speech (max 4096 characters)
        voice: The voice to use for TTS (must be a supported OpenAI voice)
        model: The TTS model to use (must be a supported OpenAI model)
    """

    input_text: str = Field(
        ...,
        description="Text to convert to speech. Maximum length is 4096 characters.",
    )

    voice: str = Field(
        ...,
        description="Voice to use for TTS. Must be one of the supported OpenAI voices.",
    )

    model: str = Field(
        ...,
        description="TTS model to use. Must be one of: tts-1, tts-1-hd, or gpt-4o-mini-tts.",
    )

    @field_validator("input_text")
    @classmethod
    def validate_input_text(cls, v: str) -> str:
        """Validate input text is non-empty and within length limit.
        
        Args:
            v: The input text to validate
            
        Returns:
            The validated input text (stripped of leading/trailing whitespace)
            
        Raises:
            ValueError: If text is empty or exceeds 4096 character limit
        """
        # Strip whitespace but preserve internal whitespace/newlines
        v_stripped = v.strip()
        
        # Check if empty after stripping
        if not v_stripped:
            raise ValueError("Input text cannot be empty")
        
        # Check length limit
        max_length = settings.max_input_length
        if len(v_stripped) > max_length:
            raise ValueError(
                f"Input text exceeds {max_length} character limit. "
                f"Got {len(v_stripped)} characters."
            )
        
        # Warn if close to limit (PRD requirement: warn if close to limit)
        warning_threshold = 3500  # Warn if > 3500 characters
        if len(v_stripped) > warning_threshold:
            log_input_length_warning(len(v_stripped), max_length)
        
        return v_stripped

    @field_validator("voice")
    @classmethod
    def validate_voice(cls, v: str) -> str:
        """Validate voice is a supported OpenAI voice.
        
        Args:
            v: The voice value to validate
            
        Returns:
            The validated voice (normalized to lowercase)
            
        Raises:
            ValueError: If the voice is not in the supported list
        """
        # Normalize to lowercase for case-insensitive validation
        v_lower = v.lower().strip()
        
        if v_lower not in SUPPORTED_VOICES:
            raise ValueError(
                f"Invalid voice '{v}'. Supported voices are: {', '.join(SUPPORTED_VOICES)}"
            )
        
        return v_lower

    @field_validator("model")
    @classmethod
    def validate_model(cls, v: str) -> str:
        """Validate model is a supported OpenAI TTS model.
        
        Args:
            v: The model value to validate
            
        Returns:
            The validated model
            
        Raises:
            ValueError: If the model is not in the supported list
        """
        v_stripped = v.strip()
        
        if v_stripped not in SUPPORTED_MODELS:
            raise ValueError(
                f"Invalid model '{v}'. Supported models are: {', '.join(SUPPORTED_MODELS)}"
            )
        
        return v_stripped


def create_request_from_cli_args(
    text: str | None = None,
    voice: str | None = None,
    model: str | None = None,
) -> TTSRequest:
    """Create a TTSRequest from CLI arguments with defaults from settings.
    
    Uses settings defaults for any None arguments. All validations are applied
    via Pydantic when creating the TTSRequest instance.
    
    Args:
        text: Input text (uses settings.default_text if None)
        voice: Voice to use (uses settings.default_voice if None)
        model: Model to use (uses settings.default_model if None)
        
    Returns:
        Validated TTSRequest instance
        
    Raises:
        ValidationError: If any validation fails (empty text, invalid voice/model, etc.)
    """
    return TTSRequest(
        input_text=text if text is not None else settings.default_text,
        voice=voice if voice is not None else settings.default_voice,
        model=model if model is not None else settings.default_model,
    )


def create_request_from_file(
    text_file: Path,
    voice: str | None = None,
    model: str | None = None,
) -> TTSRequest:
    """Create a TTSRequest from a text file with Unicode/newline preservation.
    
    Reads file content and preserves Unicode characters and newlines exactly
    as specified in PRD. Uses settings defaults for voice/model if not provided.
    
    Args:
        text_file: Path to text file to read
        voice: Voice to use (uses settings.default_voice if None)
        model: Model to use (uses settings.default_model if None)
        
    Returns:
        Validated TTSRequest instance
        
    Raises:
        FileNotFoundError: If the file does not exist
        ValidationError: If file content or voice/model validation fails
    """
    if not text_file.exists():
        raise FileNotFoundError(f"Text file not found: {text_file}")
    
    try:
        # Read file with UTF-8 encoding, preserving Unicode and newlines exactly
        # PRD requirement: preserve Unicode/newlines exactly (don't strip unless user opts in)
        file_content = text_file.read_text(encoding="utf-8")
    except UnicodeDecodeError as e:
        raise ValueError(f"Failed to read file as UTF-8: {e}") from e
    except Exception as e:
        raise ValueError(f"Error reading file {text_file}: {e}") from e
    
    return TTSRequest(
        input_text=file_content,  # Preserve exactly, validation will strip leading/trailing whitespace
        voice=voice if voice is not None else settings.default_voice,
        model=model if model is not None else settings.default_model,
    )


class TTSResponse(BaseModel):
    """Response model for TTS generation results.
    
    Provides structured output for successful TTS operations, including
    file path, size, and optional duration information.
    
    Attributes:
        output_path: Path to the generated audio file
        file_size: Size of the generated file in bytes
        duration_ms: Optional duration of the request in milliseconds
    """

    output_path: Path = Field(
        ...,
        description="Path to the generated audio file",
    )

    file_size: int = Field(
        ...,
        description="Size of the generated file in bytes",
    )

    duration_ms: Optional[float] = Field(
        default=None,
        description="Duration of the TTS request in milliseconds (optional)",
    )

    @field_validator("file_size")
    @classmethod
    def validate_file_size(cls, v: int) -> int:
        """Validate that file size is greater than 0.
        
        Args:
            v: The file size to validate
            
        Returns:
            The validated file size
            
        Raises:
            ValueError: If file size is 0 or negative
        """
        if v <= 0:
            raise ValueError(f"File size must be greater than 0, got {v} bytes")
        return v


# Custom Exception Classes for Error Handling

class TTSError(Exception):
    """Base exception for TTS CLI errors.
    
    All TTS-related exceptions inherit from this base class.
    """
    pass


class TTSValidationError(TTSError):
    """Raised when input validation fails.
    
    Used for validation errors like empty text, invalid voice/model, etc.
    Maps to exit code 2 per PRD.
    """
    exit_code: int = 2
    
    def __init__(self, message: str, *args: object) -> None:
        super().__init__(message, *args)
        self.message = message


class TTSConfigError(TTSError):
    """Raised when configuration errors occur.
    
    Used for missing API keys, invalid configuration, etc.
    Maps to exit code 2 per PRD.
    """
    exit_code: int = 2
    
    def __init__(self, message: str, *args: object) -> None:
        super().__init__(message, *args)
        self.message = message
