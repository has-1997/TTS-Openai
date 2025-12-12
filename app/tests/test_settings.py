"""Unit tests for settings module."""

import os
import pytest
from pydantic import ValidationError

from tts_cli.settings import Settings, get_settings, SUPPORTED_VOICES, SUPPORTED_MODELS


class TestSettings:
    """Test Settings class initialization and validation."""

    def test_settings_initialization_with_valid_api_key(self, env_with_api_key):
        """Test Settings initializes with valid API key."""
        settings = Settings()
        assert settings.openai_api_key == "test-api-key-for-testing"
        assert settings.openai_api_key is not None
        assert len(settings.openai_api_key) > 0

    def test_settings_fails_with_missing_api_key(self, env_without_api_key, monkeypatch):
        """Test Settings fails when API key is missing."""
        # Temporarily disable .env file reading by patching the model_config
        from pydantic_settings import SettingsConfigDict
        
        original_model_config = Settings.model_config
        
        # Create a new config without .env file
        new_config = SettingsConfigDict(
            env_file=None,  # Don't read .env file
            env_file_encoding="utf-8",
            case_sensitive=False,
            extra="ignore",
        )
        
        monkeypatch.setattr(Settings, "model_config", new_config)
        
        try:
            with pytest.raises(ValidationError) as exc_info:
                Settings()
            
            errors = exc_info.value.errors()
            # Check that validation error mentions API key requirement
            error_messages = [str(err.get("msg", "")) for err in errors]
            assert any("OPENAI_API_KEY" in msg or "api_key" in msg.lower() or "required" in msg.lower() for msg in error_messages)
        finally:
            # Restore original config
            monkeypatch.setattr(Settings, "model_config", original_model_config)

    def test_default_text_matches_n8n(self, env_with_api_key):
        """Test default text matches n8n exactly."""
        settings = Settings()
        n8n_text = "The quick brown fox jumped over the lazy dog."
        assert settings.default_text == n8n_text

    def test_default_voice_matches_n8n(self, env_with_api_key):
        """Test default voice matches n8n exactly."""
        settings = Settings()
        assert settings.default_voice == "alloy"

    def test_default_model_matches_n8n(self, env_with_api_key):
        """Test default model matches n8n exactly."""
        settings = Settings()
        assert settings.default_model == "tts-1"

    def test_invalid_voice_validation(self, env_with_api_key):
        """Test invalid voice raises ValidationError."""
        with pytest.raises(ValidationError):
            Settings(default_voice="invalid_voice")

    def test_invalid_model_validation(self, env_with_api_key):
        """Test invalid model raises ValidationError."""
        with pytest.raises(ValidationError):
            Settings(default_model="invalid_model")

    def test_valid_voice_validation(self, env_with_api_key):
        """Test all supported voices are valid."""
        for voice in SUPPORTED_VOICES:
            settings = Settings(default_voice=voice)
            assert settings.default_voice == voice.lower()

    def test_valid_model_validation(self, env_with_api_key):
        """Test all supported models are valid."""
        for model in SUPPORTED_MODELS:
            settings = Settings(default_model=model)
            assert settings.default_model == model

    def test_settings_singleton_pattern(self, env_with_api_key):
        """Test get_settings() returns singleton instance."""
        settings1 = get_settings()
        settings2 = get_settings()
        assert settings1 is settings2

    def test_settings_case_insensitive_voice(self, env_with_api_key):
        """Test voice validation is case-insensitive."""
        settings = Settings(default_voice="ALLOY")
        assert settings.default_voice == "alloy"

    def test_max_input_length(self, env_with_api_key):
        """Test max_input_length is set correctly."""
        settings = Settings()
        assert settings.max_input_length == 4096

