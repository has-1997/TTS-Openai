"""Pytest configuration and shared fixtures for tts_cli tests."""

import os
import tempfile
from pathlib import Path
from typing import Generator
from unittest.mock import MagicMock, patch

import pytest

from tts_cli.schemas import TTSRequest


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def temp_file(temp_dir: Path) -> Generator[Path, None, None]:
    """Create a temporary file for testing."""
    test_file = temp_dir / "test.txt"
    yield test_file


@pytest.fixture
def sample_text() -> str:
    """Sample text for testing."""
    return "Hello, world! This is a test."


@pytest.fixture
def sample_text_unicode() -> str:
    """Sample text with Unicode characters."""
    return "Hello 🌍! Café naïve 中文"


@pytest.fixture
def sample_text_with_newlines() -> str:
    """Sample text with newlines."""
    return "Line 1\nLine 2\nLine 3"


@pytest.fixture
def valid_tts_request() -> TTSRequest:
    """Create a valid TTSRequest for testing."""
    return TTSRequest(
        input_text="Hello, world!",
        voice="alloy",
        model="tts-1",
    )


@pytest.fixture
def mock_openai_client():
    """Mock OpenAI client for testing."""
    with patch("tts_cli.tts._get_client") as mock_get_client:
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        yield mock_client


@pytest.fixture
def mock_audio_response():
    """Mock OpenAI audio response (binary MP3 data)."""
    # MP3 file magic bytes: FF FB (or ID3 tag)
    mock_mp3_data = b"\xFF\xFB\x90\x00" + b"fake mp3 data" * 100
    mock_response = MagicMock()
    mock_response.content = mock_mp3_data
    return mock_response


@pytest.fixture
def mock_settings(monkeypatch):
    """Mock settings for testing."""
    with patch("tts_cli.settings.settings") as mock_settings:
        mock_settings.openai_api_key = "test-api-key"
        mock_settings.default_text = "The quick brown fox jumped over the lazy dog."
        mock_settings.default_voice = "alloy"
        mock_settings.default_model = "tts-1"
        mock_settings.max_input_length = 4096
        yield mock_settings


@pytest.fixture
def env_with_api_key(monkeypatch):
    """Set OPENAI_API_KEY in environment for testing."""
    monkeypatch.setenv("OPENAI_API_KEY", "test-api-key-for-testing")
    yield
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)


@pytest.fixture
def env_without_api_key(monkeypatch):
    """Remove OPENAI_API_KEY from environment for testing."""
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    yield


@pytest.fixture(autouse=True)
def reset_settings_singleton():
    """Reset settings singleton before each test."""
    import tts_cli.settings
    
    # Clear the singleton
    tts_cli.settings._settings_instance = None
    
    yield
    
    # Clean up after test
    tts_cli.settings._settings_instance = None

