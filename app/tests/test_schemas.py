"""Unit tests for schemas module."""

import tempfile
from pathlib import Path

import pytest
from pydantic import ValidationError

from tts_cli.schemas import (
    TTSRequest,
    TTSResponse,
    create_request_from_cli_args,
    create_request_from_file,
)
from tts_cli.settings import settings, SUPPORTED_VOICES, SUPPORTED_MODELS


class TestTTSRequest:
    """Test TTSRequest validation."""

    def test_create_with_valid_data(self):
        """Test TTSRequest creation with valid data."""
        request = TTSRequest(
            input_text="Hello, world!",
            voice="alloy",
            model="tts-1",
        )
        assert request.input_text == "Hello, world!"
        assert request.voice == "alloy"
        assert request.model == "tts-1"

    def test_rejects_empty_input_text(self):
        """Test TTSRequest rejects empty input_text."""
        with pytest.raises(ValidationError) as exc_info:
            TTSRequest(input_text="", voice="alloy", model="tts-1")
        
        errors = exc_info.value.errors()
        assert any("empty" in str(err.get("msg", "")).lower() for err in errors)

    def test_rejects_whitespace_only_text(self):
        """Test TTSRequest rejects whitespace-only text."""
        with pytest.raises(ValidationError) as exc_info:
            TTSRequest(input_text="   \n\t  ", voice="alloy", model="tts-1")
        
        errors = exc_info.value.errors()
        assert any("empty" in str(err.get("msg", "")).lower() for err in errors)

    def test_rejects_text_over_4096_chars(self):
        """Test TTSRequest rejects text exceeding 4096 characters."""
        long_text = "x" * 4097
        with pytest.raises(ValidationError) as exc_info:
            TTSRequest(input_text=long_text, voice="alloy", model="tts-1")
        
        errors = exc_info.value.errors()
        assert any("4096" in str(err.get("msg", "")) for err in errors)

    def test_accepts_text_exactly_4096_chars(self):
        """Test TTSRequest accepts text exactly at 4096 characters."""
        exact_text = "x" * 4096
        request = TTSRequest(input_text=exact_text, voice="alloy", model="tts-1")
        assert len(request.input_text) == 4096

    def test_rejects_invalid_voice(self):
        """Test TTSRequest rejects invalid voice."""
        with pytest.raises(ValidationError) as exc_info:
            TTSRequest(input_text="Hello", voice="invalid_voice", model="tts-1")
        
        errors = exc_info.value.errors()
        assert any("voice" in str(err.get("msg", "")).lower() for err in errors)

    def test_rejects_invalid_model(self):
        """Test TTSRequest rejects invalid model."""
        with pytest.raises(ValidationError) as exc_info:
            TTSRequest(input_text="Hello", voice="alloy", model="invalid_model")
        
        errors = exc_info.value.errors()
        assert any("model" in str(err.get("msg", "")).lower() for err in errors)

    def test_case_insensitive_voice_validation(self):
        """Test voice validation is case-insensitive."""
        request = TTSRequest(input_text="Hello", voice="ALLOY", model="tts-1")
        assert request.voice == "alloy"

    def test_all_supported_voices_work(self):
        """Test all supported voices are accepted."""
        for voice in SUPPORTED_VOICES:
            request = TTSRequest(input_text="Test", voice=voice, model="tts-1")
            assert request.voice == voice.lower()

    def test_all_supported_models_work(self):
        """Test all supported models are accepted."""
        for model in SUPPORTED_MODELS:
            request = TTSRequest(input_text="Test", voice="alloy", model=model)
            assert request.model == model


class TestFactoryFunctions:
    """Test factory functions for creating TTSRequest."""

    def test_create_request_from_cli_args_with_all_args(self):
        """Test create_request_from_cli_args with all arguments."""
        request = create_request_from_cli_args(
            text="Custom text",
            voice="echo",
            model="tts-1-hd",
        )
        assert request.input_text == "Custom text"
        assert request.voice == "echo"
        assert request.model == "tts-1-hd"

    def test_create_request_from_cli_args_with_defaults(self):
        """Test create_request_from_cli_args uses defaults when None."""
        request = create_request_from_cli_args()
        assert request.input_text == settings.default_text
        assert request.voice == settings.default_voice
        assert request.model == settings.default_model

    def test_create_request_from_cli_args_partial_defaults(self):
        """Test create_request_from_cli_args with partial defaults."""
        request = create_request_from_cli_args(text="Custom", voice=None, model=None)
        assert request.input_text == "Custom"
        assert request.voice == settings.default_voice
        assert request.model == settings.default_model

    def test_create_request_from_file_preserves_unicode(self, temp_file):
        """Test create_request_from_file preserves Unicode characters."""
        unicode_text = "Hello 🌍! Café naïve 中文"
        temp_file.write_text(unicode_text, encoding="utf-8")
        
        request = create_request_from_file(temp_file)
        assert request.input_text == unicode_text

    def test_create_request_from_file_preserves_newlines(self, temp_file):
        """Test create_request_from_file preserves newlines."""
        text_with_newlines = "Line 1\nLine 2\nLine 3"
        temp_file.write_text(text_with_newlines, encoding="utf-8")
        
        request = create_request_from_file(temp_file)
        assert request.input_text == text_with_newlines
        assert "\n" in request.input_text

    def test_create_request_from_file_handles_file_not_found(self):
        """Test create_request_from_file raises FileNotFoundError for missing file."""
        nonexistent_file = Path("nonexistent_file_12345.txt")
        with pytest.raises(FileNotFoundError):
            create_request_from_file(nonexistent_file)

    def test_create_request_from_file_with_voice_override(self, temp_file):
        """Test create_request_from_file can override voice."""
        temp_file.write_text("Test", encoding="utf-8")
        request = create_request_from_file(temp_file, voice="echo")
        assert request.voice == "echo"

    def test_create_request_from_file_with_model_override(self, temp_file):
        """Test create_request_from_file can override model."""
        temp_file.write_text("Test", encoding="utf-8")
        request = create_request_from_file(temp_file, model="tts-1-hd")
        assert request.model == "tts-1-hd"


class TestTTSResponse:
    """Test TTSResponse model."""

    def test_create_valid_response(self):
        """Test TTSResponse creation with valid data."""
        response = TTSResponse(
            output_path=Path("output.mp3"),
            file_size=1024,
            duration_ms=123.5,
        )
        assert response.output_path == Path("output.mp3")
        assert response.file_size == 1024
        assert response.duration_ms == 123.5

    def test_rejects_zero_file_size(self):
        """Test TTSResponse rejects zero file size."""
        with pytest.raises(ValidationError) as exc_info:
            TTSResponse(
                output_path=Path("output.mp3"),
                file_size=0,
            )
        
        errors = exc_info.value.errors()
        assert any("greater than 0" in str(err.get("msg", "")) for err in errors)

    def test_rejects_negative_file_size(self):
        """Test TTSResponse rejects negative file size."""
        with pytest.raises(ValidationError) as exc_info:
            TTSResponse(
                output_path=Path("output.mp3"),
                file_size=-1,
            )
        
        errors = exc_info.value.errors()
        assert any("greater than 0" in str(err.get("msg", "")) for err in errors)

    def test_optional_duration_ms(self):
        """Test duration_ms is optional."""
        response = TTSResponse(
            output_path=Path("output.mp3"),
            file_size=1024,
        )
        assert response.duration_ms is None

