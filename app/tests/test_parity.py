"""PRD parity validation tests.

Tests that verify the implementation matches n8n workflow behavior exactly.
Reference: PRD Section 7 (Success Criteria)
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import typer.testing

from tts_cli.cli import app
from tts_cli.schemas import create_request_from_cli_args
from tts_cli.settings import settings


class TestPRDParity:
    """Test PRD parity requirements."""

    @pytest.mark.parity
    def test_parity_1_defaults_match_n8n_exactly(self):
        """Parity Test 1: Defaults match n8n exactly."""
        request = create_request_from_cli_args()
        
        # Verify default text matches n8n
        n8n_text = "The quick brown fox jumped over the lazy dog."
        assert request.input_text == n8n_text, f"Expected '{n8n_text}', got '{request.input_text}'"
        
        # Verify voice is alloy
        assert request.voice == "alloy", f"Expected 'alloy', got '{request.voice}'"
        
        # Verify model is tts-1
        assert request.model == "tts-1", f"Expected 'tts-1', got '{request.model}'"

    @pytest.mark.parity
    @patch("tts_cli.cli.generate_speech_bytes")
    def test_parity_1_creates_mp3_with_defaults(self, mock_generate, temp_dir):
        """Parity Test 1: Running with no args creates MP3 using defaults."""
        mock_generate.return_value = b"\xFF\xFB" + b"fake mp3 data" * 100
        
        runner = typer.testing.CliRunner()
        output_file = temp_dir / "speech.mp3"
        result = runner.invoke(app, ["--out", str(output_file)])
        
        assert result.exit_code == 0
        assert output_file.exists()
        assert output_file.stat().st_size > 0
        
        # Verify request used defaults
        call_args = mock_generate.call_args[0][0]
        assert call_args.input_text == "The quick brown fox jumped over the lazy dog."
        assert call_args.voice == "alloy"
        assert call_args.model == "tts-1"

    @pytest.mark.parity
    @patch("tts_cli.tts._get_client")
    def test_parity_2_api_request_matches_n8n(self, mock_get_client, valid_tts_request):
        """Parity Test 2: Request hits API with same fields as n8n."""
        from tts_cli.tts import generate_speech_bytes
        
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = b"\xFF\xFB" + b"fake mp3 data" * 100
        mock_client.audio.speech.create.return_value = mock_response
        mock_get_client.return_value = mock_client
        
        # Use n8n defaults
        request = create_request_from_cli_args()
        generate_speech_bytes(request)
        
        # Verify API call was made with correct parameters
        mock_client.audio.speech.create.assert_called_once()
        call_kwargs = mock_client.audio.speech.create.call_args[1]
        
        assert call_kwargs["input"] == "The quick brown fox jumped over the lazy dog."
        assert call_kwargs["model"] == "tts-1"
        assert call_kwargs["voice"] == "alloy"
        assert call_kwargs["response_format"] == "mp3"

    @pytest.mark.parity
    @patch("tts_cli.cli.generate_speech_bytes")
    def test_parity_3_output_is_non_empty_binary_mp3(self, mock_generate, temp_dir):
        """Parity Test 3: Output is non-empty binary MP3 written to expected path."""
        # Create realistic MP3 data (with magic bytes)
        mp3_data = b"\xFF\xFB\x90\x00" + b"fake mp3 audio data" * 200
        mock_generate.return_value = mp3_data
        
        runner = typer.testing.CliRunner()
        output_file = temp_dir / "test_output.mp3"
        result = runner.invoke(app, ["--text", "Test", "--out", str(output_file)])
        
        assert result.exit_code == 0
        assert output_file.exists()
        assert output_file.stat().st_size > 0
        
        # Verify file content matches what was generated
        file_content = output_file.read_bytes()
        assert file_content == mp3_data
        assert file_content.startswith(b"\xFF\xFB")  # MP3 magic bytes

    @pytest.mark.parity
    def test_parity_4_invalid_input_fails_before_api_call(self):
        """Parity Test 4: Invalid input (>4096 chars) fails before API call."""
        long_text = "x" * 4097
        
        # This should fail validation before any API call
        with pytest.raises(Exception):  # ValidationError
            create_request_from_cli_args(text=long_text)
        
        # Verify no API call would be made (by checking request creation fails)
        # If we get here, validation worked correctly

    @pytest.mark.parity
    def test_parity_4_invalid_input_exit_code_2(self, temp_dir):
        """Parity Test 4: Invalid input returns exit code 2."""
        runner = typer.testing.CliRunner()
        output_file = temp_dir / "output.mp3"
        long_text = "x" * 4097
        
        result = runner.invoke(app, ["--text", long_text, "--out", str(output_file)])
        
        assert result.exit_code == 2
        # Error messages go to stderr, check both stdout and stderr
        output = result.stdout + (result.stderr or "")
        assert "ERROR" in output or "error" in output.lower() or "exceeds" in output.lower()

