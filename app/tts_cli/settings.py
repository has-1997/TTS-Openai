"""Settings module for TTS CLI.

Loads environment variables and provides default configuration values
that match the n8n workflow exactly.
"""

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Supported OpenAI TTS voices (from openai.resources.audio.speech.Speech.create type hints)
SUPPORTED_VOICES = [
    "alloy",
    "ash",
    "ballad",
    "coral",
    "echo",
    "sage",
    "shimmer",
    "verse",
    "marin",
    "cedar",
]

# Supported OpenAI TTS models (from openai.types.audio.speech_model.SpeechModel)
SUPPORTED_MODELS = [
    "tts-1",
    "tts-1-hd",
    "gpt-4o-mini-tts",
]


class Settings(BaseSettings):
    """Application settings loaded from environment variables.
    
    This class manages all configuration for the TTS CLI, including
    OpenAI API credentials and default values that match the n8n workflow.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,  # Case-insensitive for cross-platform compatibility
        extra="ignore",  # Ignore extra environment variables
    )

    # OpenAI API Configuration
    openai_api_key: str = Field(
        ...,
        description="OpenAI API key for authentication. Required for TTS API calls.",
        validation_alias="OPENAI_API_KEY",
    )

    # Default Configuration Values (matching n8n workflow exactly)
    default_text: str = Field(
        default="The quick brown fox jumped over the lazy dog.",
        description="Default input text for TTS generation. Matches n8n workflow default exactly.",
    )

    default_voice: str = Field(
        default="alloy",
        description="Default voice to use for TTS. Must be one of the supported OpenAI voices.",
    )

    default_model: str = Field(
        default="tts-1",
        description="Default TTS model to use. Must be one of: tts-1, tts-1-hd, or gpt-4o-mini-tts.",
    )

    default_output_path: str = Field(
        default="speech.mp3",
        description="Default output file path for generated audio.",
    )

    default_format: str = Field(
        default="mp3",
        description="Default audio format. Supported: mp3, opus, aac, flac, wav, pcm.",
    )

    # Configuration Constraints
    max_input_length: int = Field(
        default=4096,
        description="Maximum input text length in characters (OpenAI API limit).",
    )

    @field_validator("openai_api_key")
    @classmethod
    def validate_openai_api_key(cls, v: str) -> str:
        """Validate that OpenAI API key is non-empty.
        
        Args:
            v: The API key value to validate
            
        Returns:
            The validated API key
            
        Raises:
            ValueError: If the API key is empty or whitespace-only
        """
        if not v or not v.strip():
            raise ValueError(
                "OPENAI_API_KEY is required and cannot be empty. "
                "Please set it in your environment or .env file."
            )
        return v.strip()

    @field_validator("default_voice")
    @classmethod
    def validate_default_voice(cls, v: str) -> str:
        """Validate that default voice is a supported OpenAI voice.
        
        Args:
            v: The voice value to validate
            
        Returns:
            The validated voice (normalized to lowercase)
            
        Raises:
            ValueError: If the voice is not in the supported list
        """
        v_lower = v.lower().strip()
        if v_lower not in SUPPORTED_VOICES:
            raise ValueError(
                f"Invalid voice '{v}'. Supported voices are: {', '.join(SUPPORTED_VOICES)}"
            )
        return v_lower

    @field_validator("default_model")
    @classmethod
    def validate_default_model(cls, v: str) -> str:
        """Validate that default model is a supported OpenAI TTS model.
        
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


# Settings instance management (singleton pattern)
_settings_instance: Settings | None = None


def get_settings() -> Settings:
    """Get the singleton settings instance.
    
    Creates the settings instance on first call and reuses it on subsequent calls.
    Handles validation errors during initialization.
    
    Returns:
        The singleton Settings instance
        
    Raises:
        ValueError: If settings validation fails (e.g., missing API key, invalid voice/model)
    """
    global _settings_instance
    if _settings_instance is None:
        try:
            _settings_instance = Settings()
        except Exception as e:
            raise ValueError(f"Failed to initialize settings: {e}") from e
    return _settings_instance


# Module-level settings instance (singleton)
settings = get_settings()
