"""Edge case tests for TTS CLI."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import typer.testing

from tts_cli.cli import app
from tts_cli.schemas import TTSRequest, create_request_from_file


class TestEdgeCases:
    """Test edge cases from PRD Section 8."""

    def test_text_file_with_unicode_characters(self, temp_file):
        """Test --text-file with Unicode characters (emojis, non-ASCII)."""
        unicode_text = "Hello 🌍! Café naïve 中文 🎉"
        temp_file.write_text(unicode_text, encoding="utf-8")
        
        request = create_request_from_file(temp_file)
        assert request.input_text == unicode_text
        assert "🌍" in request.input_text
        assert "Café" in request.input_text
        assert "中文" in request.input_text

    def test_text_file_with_newlines_and_special_chars(self, temp_file):
        """Test --text-file with newlines and special characters."""
        text_with_special = "Line 1\nLine 2\r\nLine 3\tTabbed\n\nDouble newline"
        temp_file.write_text(text_with_special, encoding="utf-8")
        
        request = create_request_from_file(temp_file)
        # File reading preserves content exactly, but \r\n might be normalized
        # Check that newlines and tabs are preserved
        assert "\n" in request.input_text
        assert "\t" in request.input_text
        # Verify content is preserved (may have line ending normalization)
        assert "Line 1" in request.input_text
        assert "Line 2" in request.input_text
        assert "Line 3" in request.input_text
        assert "Tabbed" in request.input_text

    def test_input_text_exactly_4096_chars(self):
        """Test input text exactly at 4096 characters (should pass)."""
        exact_text = "x" * 4096
        request = TTSRequest(input_text=exact_text, voice="alloy", model="tts-1")
        assert len(request.input_text) == 4096

    def test_input_text_at_4097_chars_fails(self):
        """Test input text at 4097 characters (should fail)."""
        long_text = "x" * 4097
        with pytest.raises(Exception):  # ValidationError
            TTSRequest(input_text=long_text, voice="alloy", model="tts-1")

    @patch("tts_cli.schemas.log_input_length_warning")
    def test_input_text_near_limit_warns(self, mock_warning):
        """Test input text near limit (>3500 chars) logs warning."""
        near_limit_text = "x" * 3600
        request = TTSRequest(input_text=near_limit_text, voice="alloy", model="tts-1")
        
        # Warning should be logged
        mock_warning.assert_called_once()

    @patch("tts_cli.cli.generate_speech_bytes")
    def test_output_path_creates_directories(self, mock_generate, temp_dir):
        """Test output path in non-existent directory creates directories."""
        mock_generate.return_value = b"fake mp3 data" * 100
        
        nested_path = temp_dir / "nested" / "deep" / "output.mp3"
        runner = typer.testing.CliRunner()
        result = runner.invoke(app, ["--text", "Test", "--out", str(nested_path)])
        
        assert result.exit_code == 0
        assert nested_path.exists()
        assert nested_path.parent.exists()

    def test_empty_file_as_text_file_input(self, temp_file):
        """Test empty file as --text-file input fails validation."""
        temp_file.write_text("", encoding="utf-8")
        
        with pytest.raises(Exception):  # ValidationError for empty text
            create_request_from_file(temp_file)

    @patch("tts_cli.cli.generate_speech_bytes")
    def test_very_long_file_path(self, mock_generate, temp_dir):
        """Test very long file paths."""
        mock_generate.return_value = b"fake mp3 data" * 100
        
        # Create a long path
        long_path = temp_dir / ("a" * 100) / ("b" * 100) / "output.mp3"
        runner = typer.testing.CliRunner()
        result = runner.invoke(app, ["--text", "Test", "--out", str(long_path)])
        
        # Should handle long paths (may fail on some systems, but should not crash)
        # Just verify it doesn't raise unexpected exceptions
        assert result.exit_code in [0, 2]  # Success or validation error

