"""CLI interface for TTS CLI tool.

Provides Typer-based command-line interface that orchestrates all components:
argument parsing, validation, TTS generation, file output, and exit code management.
"""

import sys
from pathlib import Path
from typing import Optional

import typer
from pydantic import ValidationError

from tts_cli import __version__
from tts_cli.settings import settings
from tts_cli.schemas import (
    TTSRequest,
    create_request_from_cli_args,
    create_request_from_file,
    TTSValidationError,
    TTSConfigError,
)
from tts_cli.tts import generate_speech_bytes
from tts_cli.logging import (
    setup_logging,
    log_request_error,
    log_request_success,
    VALIDATION_ERROR,
    API_ERROR,
    AUTH_ERROR,
    NETWORK_ERROR,
)
from openai import (
    OpenAIError,
    BadRequestError,
    AuthenticationError,
    PermissionDeniedError,
    RateLimitError,
    InternalServerError,
    APIConnectionError,
    APITimeoutError,
)

# Create Typer app instance
app = typer.Typer(
    name="tts",
    help="Text-to-Speech CLI tool using OpenAI TTS API. Generates MP3 voice narration from text.",
    add_completion=False,
)


def _get_exit_code_for_error(error: Exception) -> int:
    """Map exception to PRD exit code.
    
    Exit codes per PRD:
    - 0: success
    - 2: validation/config errors
    - 3: OpenAI/API errors (non-retryable)
    - 4: transient failures after retries
    
    Args:
        error: Exception that occurred
        
    Returns:
        int: Exit code (2, 3, or 4)
    """
    # Validation/config errors → exit code 2
    if isinstance(error, (ValidationError, TTSValidationError, TTSConfigError, ValueError, FileNotFoundError)):
        return 2
    
    # Auth errors (non-retryable) → exit code 3
    if isinstance(error, (AuthenticationError, PermissionDeniedError)):
        return 3
    
    # Bad request (validation error from API) → exit code 2
    if isinstance(error, BadRequestError):
        return 2
    
    # Transient failures (after client retries exhausted) → exit code 4
    if isinstance(error, (RateLimitError, InternalServerError, APIConnectionError, APITimeoutError)):
        return 4
    
    # Other API errors → exit code 3 (non-retryable)
    if isinstance(error, OpenAIError):
        return 3
    
    # Default to 2 for unknown errors
    return 2


@app.command()
def main(
    text: Optional[str] = typer.Option(
        None,
        "--text",
        "-t",
        help="Input text for TTS generation. If not provided, uses default text.",
    ),
    text_file: Optional[Path] = typer.Option(
        None,
        "--text-file",
        "-f",
        help="File containing input text (overrides --text if provided). Reads as UTF-8.",
    ),
    voice: Optional[str] = typer.Option(
        None,
        "--voice",
        "-v",
        help=f"Voice to use for TTS. Default: {settings.default_voice}",
    ),
    model: Optional[str] = typer.Option(
        None,
        "--model",
        "-m",
        help=f"TTS model to use. Default: {settings.default_model}",
    ),
    out: Path = typer.Option(
        Path("speech.mp3"),
        "--out",
        "-o",
        help="Output file path for generated audio. Default: speech.mp3",
    ),
    format: Optional[str] = typer.Option(
        None,
        "--format",
        help="Audio format (mp3, opus, aac, flac, wav, pcm). Default: mp3",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        help="Enable verbose logging (INFO level)",
    ),
    debug: bool = typer.Option(
        False,
        "--debug",
        help="Enable debug logging (DEBUG level)",
    ),
    version: bool = typer.Option(
        False,
        "--version",
        help="Show version and exit",
    ),
) -> None:
    """Generate speech audio from text using OpenAI TTS API.
    
    Default behavior (no arguments): Uses n8n defaults:
    - Text: "The quick brown fox jumped over the lazy dog."
    - Voice: "alloy"
    - Model: "tts-1"
    - Output: "speech.mp3"
    """
    # Handle --version flag
    if version:
        typer.echo(f"tts-cli version {__version__}")
        raise typer.Exit(0)
    
    # Configure logging based on flags (must be done before any operations)
    if debug:
        setup_logging("DEBUG")
    elif verbose:
        setup_logging("INFO")
    else:
        setup_logging("WARNING")  # Only show warnings/errors by default
    
    # Step 1: Handle input text (--text-file overrides --text)
        if text_file is not None:
            # Read text from file
            try:
                request = create_request_from_file(
                    text_file=text_file,
                    voice=voice,
                    model=model,
                )
            except FileNotFoundError as e:
                log_request_error(VALIDATION_ERROR, f"Input file not found: {text_file}", http_status=None)
                typer.echo(f"ERROR: {e}", err=True)
                raise typer.Exit(2)
            except Exception as e:
                log_request_error(VALIDATION_ERROR, f"Error reading input file: {e}", http_status=None)
                typer.echo(f"ERROR: Failed to read input file '{text_file}': {e}", err=True)
                raise typer.Exit(2)
        elif text is not None:
            # Use --text argument
            try:
                request = create_request_from_cli_args(
                    text=text,
                    voice=voice,
                    model=model,
                )
            except ValidationError as e:
                error_msg = "; ".join([f"{err['loc']}: {err['msg']}" for err in e.errors()])
                log_request_error(VALIDATION_ERROR, f"Validation error: {error_msg}", http_status=None)
                typer.echo(f"ERROR: Validation failed: {error_msg}", err=True)
                raise typer.Exit(2)
        else:
            # Use default text from settings (n8n default)
            try:
                request = create_request_from_cli_args(
                    text=None,  # Will use settings.default_text
                    voice=voice,
                    model=model,
                )
            except ValidationError as e:
                error_msg = "; ".join([f"{err['loc']}: {err['msg']}" for err in e.errors()])
                log_request_error(VALIDATION_ERROR, f"Validation error: {error_msg}", http_status=None)
                typer.echo(f"ERROR: Validation failed: {error_msg}", err=True)
                raise typer.Exit(2)
        
        # Step 2: Generate speech bytes
        try:
            audio_bytes = generate_speech_bytes(request)
        except BadRequestError as e:
            # 400 - Validation error (fail fast)
            exit_code = 2
            error_msg = str(e)
            log_request_error(VALIDATION_ERROR, error_msg, http_status=400)
            typer.echo(f"ERROR: Invalid request: {error_msg}", err=True)
            raise typer.Exit(exit_code)
        except (AuthenticationError, PermissionDeniedError) as e:
            # 401/403 - Auth error (fail fast)
            exit_code = 3
            error_msg = str(e)
            log_request_error(AUTH_ERROR, error_msg, http_status=getattr(e, "status_code", None))
            typer.echo(f"ERROR: Authentication failed: {error_msg}", err=True)
            raise typer.Exit(exit_code)
        except (RateLimitError, InternalServerError, APIConnectionError, APITimeoutError) as e:
            # 429, 5xx, network errors (after client retries exhausted)
            exit_code = 4
            error_msg = str(e)
            http_status = getattr(e, "status_code", None)
            log_request_error(NETWORK_ERROR, error_msg, http_status=http_status)
            typer.echo(f"ERROR: Request failed after retries: {error_msg}", err=True)
            raise typer.Exit(exit_code)
        except OpenAIError as e:
            # Other OpenAI errors (non-retryable)
            exit_code = 3
            error_msg = str(e)
            http_status = getattr(e, "status_code", None)
            log_request_error(API_ERROR, error_msg, http_status=http_status)
            typer.echo(f"ERROR: API error: {error_msg}", err=True)
            raise typer.Exit(exit_code)
        except Exception as e:
            # Unexpected errors
            exit_code = _get_exit_code_for_error(e)
            error_msg = str(e)
            log_request_error(API_ERROR, f"Unexpected error: {error_msg}", http_status=None)
            typer.echo(f"ERROR: {error_msg}", err=True)
            raise typer.Exit(exit_code)
        
        # Step 3: Write audio bytes to file
        try:
            # Create parent directories if needed
            out.parent.mkdir(parents=True, exist_ok=True)
            
            # Write binary data
            out.write_bytes(audio_bytes)
            
            # Calculate file size
            file_size = len(audio_bytes)
            
            # Note: generate_speech_bytes already logged success with duration
            # We just need to ensure the output path is correct in the final message
            
            # Print output information to stdout (separate from logging which goes to stderr)
            typer.echo(f"Generated: {out} ({file_size} bytes)")
            
        except PermissionError as e:
            log_request_error(VALIDATION_ERROR, f"Permission denied writing to {out}: {e}", http_status=None)
            typer.echo(f"ERROR: Permission denied writing to '{out}': {e}", err=True)
            raise typer.Exit(2)
        except OSError as e:
            log_request_error(VALIDATION_ERROR, f"File system error writing to {out}: {e}", http_status=None)
            typer.echo(f"ERROR: Failed to write output file '{out}': {e}", err=True)
            raise typer.Exit(2)
        except Exception as e:
            log_request_error(VALIDATION_ERROR, f"Unexpected error writing file: {e}", http_status=None)
            typer.echo(f"ERROR: Unexpected error writing file: {e}", err=True)
            raise typer.Exit(2)
        
        # Success - exit code 0
        raise typer.Exit(0)


if __name__ == "__main__":
    app()
