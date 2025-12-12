"""Unit tests for TTS service module."""

from unittest.mock import MagicMock, patch

import pytest
from openai import (
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    InternalServerError,
    OpenAIError,
    PermissionDeniedError,
    RateLimitError,
)

from tts_cli.schemas import TTSRequest
from tts_cli.tts import generate_speech_bytes


class TestGenerateSpeechBytes:
    """Test generate_speech_bytes function."""

    def test_successful_generation(self, mock_openai_client, mock_audio_response, valid_tts_request):
        """Test successful speech generation."""
        mock_openai_client.audio.speech.create.return_value = mock_audio_response
        
        audio_bytes = generate_speech_bytes(valid_tts_request)
        
        assert isinstance(audio_bytes, bytes)
        assert len(audio_bytes) > 0
        mock_openai_client.audio.speech.create.assert_called_once_with(
            input=valid_tts_request.input_text,
            model=valid_tts_request.model,
            voice=valid_tts_request.voice,
            response_format="mp3",
        )

    def test_handles_bad_request_error(self, mock_openai_client, valid_tts_request):
        """Test handles 400 BadRequestError (fail fast)."""
        from httpx import Response, Request
        
        mock_response = MagicMock(spec=Response)
        mock_response.status_code = 400
        mock_response.request = MagicMock(spec=Request)
        mock_response.headers = {}  # Add headers attribute
        
        mock_openai_client.audio.speech.create.side_effect = BadRequestError(
            message="Invalid request",
            response=mock_response,
            body={"error": {"message": "Invalid input"}},
        )
        
        with pytest.raises(BadRequestError):
            generate_speech_bytes(valid_tts_request)

    def test_handles_authentication_error(self, mock_openai_client, valid_tts_request):
        """Test handles 401 AuthenticationError (fail fast)."""
        from httpx import Response
        
        mock_response = MagicMock(spec=Response)
        mock_response.status_code = 401
        mock_response.headers = {}
        mock_response.request = MagicMock()
        
        mock_openai_client.audio.speech.create.side_effect = AuthenticationError(
            message="Invalid API key",
            response=mock_response,
            body={"error": {"message": "Invalid API key"}},
        )
        
        with pytest.raises(AuthenticationError):
            generate_speech_bytes(valid_tts_request)

    def test_handles_permission_denied_error(self, mock_openai_client, valid_tts_request):
        """Test handles 403 PermissionDeniedError (fail fast)."""
        from httpx import Response
        
        mock_response = MagicMock(spec=Response)
        mock_response.status_code = 403
        mock_response.headers = {}
        mock_response.request = MagicMock()
        
        mock_openai_client.audio.speech.create.side_effect = PermissionDeniedError(
            message="Permission denied",
            response=mock_response,
            body={"error": {"message": "Permission denied"}},
        )
        
        with pytest.raises(PermissionDeniedError):
            generate_speech_bytes(valid_tts_request)

    def test_handles_rate_limit_error(self, mock_openai_client, valid_tts_request):
        """Test handles 429 RateLimitError (client retries automatically)."""
        from httpx import Response
        
        mock_response = MagicMock(spec=Response)
        mock_response.status_code = 429
        mock_response.headers = {}
        mock_response.request = MagicMock()
        
        mock_openai_client.audio.speech.create.side_effect = RateLimitError(
            message="Rate limit exceeded",
            response=mock_response,
            body={"error": {"message": "Rate limit exceeded"}},
        )
        
        with pytest.raises(RateLimitError):
            generate_speech_bytes(valid_tts_request)

    def test_handles_internal_server_error(self, mock_openai_client, valid_tts_request):
        """Test handles 5xx InternalServerError (client retries automatically)."""
        from httpx import Response
        
        mock_response = MagicMock(spec=Response)
        mock_response.status_code = 500
        mock_response.headers = {}
        mock_response.request = MagicMock()
        
        mock_openai_client.audio.speech.create.side_effect = InternalServerError(
            message="Internal server error",
            response=mock_response,
            body={"error": {"message": "Internal server error"}},
        )
        
        with pytest.raises(InternalServerError):
            generate_speech_bytes(valid_tts_request)

    def test_handles_api_connection_error(self, mock_openai_client, valid_tts_request):
        """Test handles APIConnectionError (client retries automatically)."""
        mock_openai_client.audio.speech.create.side_effect = APIConnectionError(
            message="Connection error",
            request=MagicMock(),
        )
        
        with pytest.raises(APIConnectionError):
            generate_speech_bytes(valid_tts_request)

    def test_handles_api_timeout_error(self, mock_openai_client, valid_tts_request):
        """Test handles APITimeoutError (client retries automatically)."""
        mock_openai_client.audio.speech.create.side_effect = APITimeoutError(
            request=MagicMock(),
        )
        
        with pytest.raises(APITimeoutError):
            generate_speech_bytes(valid_tts_request)

    def test_rejects_empty_response(self, mock_openai_client, valid_tts_request):
        """Test rejects empty audio response."""
        empty_response = MagicMock()
        empty_response.content = b""
        mock_openai_client.audio.speech.create.return_value = empty_response
        
        with pytest.raises(ValueError, match="empty"):
            generate_speech_bytes(valid_tts_request)

    def test_validates_response_is_binary(self, mock_openai_client, valid_tts_request):
        """Test validates response is binary data."""
        # Valid MP3 response
        mp3_response = MagicMock()
        mp3_response.content = b"\xFF\xFB\x90\x00" + b"fake mp3 data" * 100
        mock_openai_client.audio.speech.create.return_value = mp3_response
        
        audio_bytes = generate_speech_bytes(valid_tts_request)
        assert isinstance(audio_bytes, bytes)
        assert len(audio_bytes) > 0

    @patch("tts_cli.tts.log_request_start")
    @patch("tts_cli.tts.log_request_success")
    def test_logs_request_start_and_success(
        self, mock_log_success, mock_log_start, mock_openai_client, mock_audio_response, valid_tts_request
    ):
        """Test that request start and success are logged."""
        mock_openai_client.audio.speech.create.return_value = mock_audio_response
        
        generate_speech_bytes(valid_tts_request)
        
        mock_log_start.assert_called_once_with(valid_tts_request)
        mock_log_success.assert_called_once()

