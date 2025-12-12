"""Integration tests for CLI interface."""

import subprocess
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import typer.testing

from tts_cli.cli import app


class TestCLI:
    """Test CLI interface end-to-end."""

    def test_cli_help_shows_all_options(self):
        """Test --help shows all options."""
        runner = typer.testing.CliRunner()
        result = runner.invoke(app, ["--help"])
        
        assert result.exit_code == 0
        assert "--text" in result.stdout
        assert "--text-file" in result.stdout
        assert "--voice" in result.stdout
        assert "--model" in result.stdout
        assert "--out" in result.stdout
        assert "--verbose" in result.stdout
        assert "--debug" in result.stdout
        assert "--version" in result.stdout

    def test_cli_version_flag(self):
        """Test --version shows version."""
        runner = typer.testing.CliRunner()
        result = runner.invoke(app, ["--version"])
        
        assert result.exit_code == 0
        assert "0.1.0" in result.stdout

    @patch("tts_cli.cli.generate_speech_bytes")
    def test_cli_with_no_args_uses_defaults(self, mock_generate, temp_dir):
        """Test CLI with no args uses n8n defaults."""
        # Mock successful generation
        mock_generate.return_value = b"fake mp3 data" * 100
        
        runner = typer.testing.CliRunner()
        output_file = temp_dir / "speech.mp3"
        result = runner.invoke(app, ["--out", str(output_file)])
        
        assert result.exit_code == 0
        assert "Generated:" in result.stdout
        assert output_file.exists()
        
        # Verify request used defaults
        call_args = mock_generate.call_args[0][0]
        assert call_args.input_text == "The quick brown fox jumped over the lazy dog."
        assert call_args.voice == "alloy"
        assert call_args.model == "tts-1"

    @patch("tts_cli.cli.generate_speech_bytes")
    def test_cli_with_text_argument(self, mock_generate, temp_dir):
        """Test CLI with --text argument."""
        mock_generate.return_value = b"fake mp3 data" * 100
        
        runner = typer.testing.CliRunner()
        output_file = temp_dir / "output.mp3"
        result = runner.invoke(app, ["--text", "Hello world", "--out", str(output_file)])
        
        assert result.exit_code == 0
        assert output_file.exists()
        
        call_args = mock_generate.call_args[0][0]
        assert call_args.input_text == "Hello world"

    @patch("tts_cli.cli.generate_speech_bytes")
    def test_cli_with_text_file(self, mock_generate, temp_file, temp_dir):
        """Test CLI with --text-file argument."""
        temp_file.write_text("File content", encoding="utf-8")
        mock_generate.return_value = b"fake mp3 data" * 100
        
        runner = typer.testing.CliRunner()
        output_file = temp_dir / "output.mp3"
        result = runner.invoke(app, ["--text-file", str(temp_file), "--out", str(output_file)])
        
        assert result.exit_code == 0
        assert output_file.exists()
        
        call_args = mock_generate.call_args[0][0]
        assert call_args.input_text == "File content"

    @patch("tts_cli.cli.generate_speech_bytes")
    def test_cli_text_file_overrides_text(self, mock_generate, temp_file, temp_dir):
        """Test --text-file overrides --text when both provided."""
        temp_file.write_text("File content", encoding="utf-8")
        mock_generate.return_value = b"fake mp3 data" * 100
        
        runner = typer.testing.CliRunner()
        output_file = temp_dir / "output.mp3"
        result = runner.invoke(
            app,
            ["--text", "CLI text", "--text-file", str(temp_file), "--out", str(output_file)],
        )
        
        assert result.exit_code == 0
        call_args = mock_generate.call_args[0][0]
        assert call_args.input_text == "File content"  # File content, not CLI text

    @patch("tts_cli.cli.generate_speech_bytes")
    def test_cli_with_voice_and_model_overrides(self, mock_generate, temp_dir):
        """Test CLI with --voice and --model overrides."""
        mock_generate.return_value = b"fake mp3 data" * 100
        
        runner = typer.testing.CliRunner()
        output_file = temp_dir / "output.mp3"
        result = runner.invoke(
            app,
            ["--text", "Test", "--voice", "echo", "--model", "tts-1-hd", "--out", str(output_file)],
        )
        
        assert result.exit_code == 0
        call_args = mock_generate.call_args[0][0]
        assert call_args.voice == "echo"
        assert call_args.model == "tts-1-hd"

    def test_cli_exit_code_2_on_validation_error(self, temp_dir):
        """Test CLI returns exit code 2 for validation errors."""
        runner = typer.testing.CliRunner()
        output_file = temp_dir / "output.mp3"
        # Empty text should fail validation
        result = runner.invoke(app, ["--text", "", "--out", str(output_file)])
        
        assert result.exit_code == 2
        # Error messages go to stderr, check both stdout and stderr
        output = result.stdout + (result.stderr or "")
        assert "ERROR" in output or "error" in output.lower() or "Validation" in output

    @patch("tts_cli.cli.generate_speech_bytes")
    def test_cli_exit_code_3_on_auth_error(self, mock_generate, temp_dir):
        """Test CLI returns exit code 3 for auth errors."""
        from openai import AuthenticationError
        from httpx import Response
        
        mock_response = MagicMock(spec=Response)
        mock_response.status_code = 401
        mock_response.headers = {}
        mock_response.request = MagicMock()
        
        mock_generate.side_effect = AuthenticationError(
            message="Invalid API key",
            response=mock_response,
            body={"error": {"message": "Invalid API key"}},
        )
        
        runner = typer.testing.CliRunner()
        output_file = temp_dir / "output.mp3"
        result = runner.invoke(app, ["--text", "Test", "--out", str(output_file)])
        
        assert result.exit_code == 3

    @patch("tts_cli.cli.generate_speech_bytes")
    def test_cli_exit_code_4_on_retry_exhaustion(self, mock_generate, temp_dir):
        """Test CLI returns exit code 4 for retry exhaustion."""
        from openai import RateLimitError
        from httpx import Response
        
        mock_response = MagicMock(spec=Response)
        mock_response.status_code = 429
        mock_response.headers = {}
        mock_response.request = MagicMock()
        
        mock_generate.side_effect = RateLimitError(
            message="Rate limit exceeded",
            response=mock_response,
            body={"error": {"message": "Rate limit exceeded"}},
        )
        
        runner = typer.testing.CliRunner()
        output_file = temp_dir / "output.mp3"
        result = runner.invoke(app, ["--text", "Test", "--out", str(output_file)])
        
        assert result.exit_code == 4

    def test_cli_file_not_found_exit_code_2(self, temp_dir):
        """Test CLI returns exit code 2 for file not found."""
        runner = typer.testing.CliRunner()
        output_file = temp_dir / "output.mp3"
        nonexistent_file = temp_dir / "nonexistent.txt"
        result = runner.invoke(app, ["--text-file", str(nonexistent_file), "--out", str(output_file)])
        
        assert result.exit_code == 2

