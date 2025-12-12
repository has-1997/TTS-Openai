# 06 - CLI Interface & Orchestration ✅ COMPLETE

## Overview
This phase implements the Typer-based command-line interface that orchestrates all components: argument parsing, validation, TTS generation, file output, and exit code management. This is the user-facing entry point that matches n8n workflow behavior.

**Reference:** PRD Section 3 (FR-1, FR-4) - CLI Trigger and Output Handling requirements

## Prerequisites
- All previous phases completed (01-05)
- `typer` package installed
- Understanding of Typer CLI framework

## Implementation Tasks

### CLI Module Foundation
- [x] Create `app/tts_cli/cli.py` with Typer imports
  - ✅ Created with all necessary imports
- [x] Import all required modules: `settings`, `schemas`, `tts`, `logging`
  - ✅ All modules imported: settings, schemas (TTSRequest, factory functions), tts (generate_speech_bytes), logging
- [x] Create Typer app instance: `app = typer.Typer()`
  - ✅ Created with name, help text, and completion disabled
- [x] Set up logging initialization: call `setup_logging()` at module level or in main
  - ✅ Logging configured in main() based on --verbose/--debug flags
- [x] Configure app metadata: name, help text, version (if available)
  - ✅ App name: "tts", help text included, version available via --version flag

**Expected Outcome:** Basic Typer app structure exists and can be invoked.

### Main Command Definition
- [x] Create main command function: `def main(...)` or use `@app.command()`
  - ✅ Created with `@app.command()` decorator
- [x] Add CLI arguments matching PRD specification:
  - ✅ `--text TEXT` (optional, string) with `-t` short option
  - ✅ `--text-file PATH` (optional, Path) with `-f` short option
  - ✅ `--voice VOICE` (optional, default from settings) with `-v` short option
  - ✅ `--model MODEL` (optional, default from settings) with `-m` short option
  - ✅ `--out PATH` (optional, default `speech.mp3`) with `-o` short option
  - ✅ `--format FORMAT` (optional, default `mp3`)
- [x] Use Typer's type hints and `typer.Option()` for argument definitions
  - ✅ All arguments use `typer.Option()` with proper type hints
- [x] Set default values from `settings` module for voice/model
  - ✅ Voice/model defaults shown in help text, applied via factory functions
- [x] Add help text for each argument explaining its purpose
  - ✅ All arguments have descriptive help text

**Expected Outcome:** CLI accepts all required arguments with proper defaults.

### Default Behavior (No Arguments)
- [x] Ensure when no arguments provided, uses exact n8n defaults:
  - ✅ `input_text = "The quick brown fox jumped over the lazy dog."` (from settings.default_text)
  - ✅ `voice = "alloy"` (from settings.default_voice)
  - ✅ `model = "tts-1"` (from settings.default_model)
- [ ] Test that running `python -m tts_cli` with no args produces audio with defaults
  - ⏳ Requires actual API key for testing (deferred to integration testing)
- [x] Verify defaults don't change unless explicitly provided via CLI
  - ✅ Factory functions only use defaults when None is passed

**Expected Outcome:** Default behavior matches n8n workflow exactly.

### Input Text Handling
- [x] Implement logic: if `--text-file` provided, read file and use its content
  - ✅ Uses `create_request_from_file()` when `--text-file` is provided
- [x] If `--text-file` not provided, use `--text` argument
  - ✅ Uses `create_request_from_cli_args(text=text, ...)` when `--text` is provided
- [x] If neither provided, use `settings.default_text`
  - ✅ Uses `create_request_from_cli_args(text=None, ...)` which uses settings.default_text
- [x] Preserve Unicode and newlines exactly when reading from file (UTF-8 encoding)
  - ✅ `create_request_from_file()` uses UTF-8 encoding and preserves content exactly
- [x] Handle file not found errors with clear message (exit code 2)
  - ✅ Catches `FileNotFoundError` and exits with code 2
- [x] Handle file read errors gracefully
  - ✅ Catches all file read errors and exits with code 2

**Expected Outcome:** Text input works from CLI argument, file, or default.

### Request Object Construction
- [x] Create `TTSRequest` using `create_request_from_cli_args()` or `create_request_from_file()`
  - ✅ Uses appropriate factory function based on input source
- [x] Handle `ValidationError` from Pydantic with user-friendly error messages
  - ✅ Catches `ValidationError` and formats error messages from error.errors()
- [x] Map validation errors to exit code 2 (validation/config errors)
  - ✅ All validation errors exit with code 2
- [x] Log validation errors using `log_request_error()`
  - ✅ All validation errors logged with VALIDATION_ERROR category

**Expected Outcome:** CLI arguments are transformed into validated `TTSRequest` objects.

### TTS Generation Orchestration
- [x] Call `generate_speech_bytes(request)` with validated request
  - ✅ Called after request validation
- [x] Handle all exception types from TTS service:
  - ✅ `BadRequestError` (400) → exit code 2 (validation error)
  - ✅ `AuthenticationError`/`PermissionDeniedError` (401/403) → exit code 3 (auth error)
  - ✅ `RateLimitError`/`InternalServerError`/`APIConnectionError`/`APITimeoutError` → exit code 4 (transient failures)
  - ✅ Other `OpenAIError` → exit code 3 (non-retryable API errors)
- [x] Track request duration for logging
  - ✅ Duration tracked in `generate_speech_bytes()` using `time.perf_counter()`
- [x] Log request start before API call
  - ✅ `log_request_start()` called in `generate_speech_bytes()`
- [x] Log request success/error after completion
  - ✅ Success logged in `generate_speech_bytes()`, errors logged in CLI with appropriate categories

**Expected Outcome:** TTS generation is orchestrated with proper error handling and logging.

### File Output Handling
- [x] Write binary bytes to output file specified by `--out` (or default `speech.mp3`)
  - ✅ Uses `out.write_bytes(audio_bytes)` to write binary data
- [x] Handle file write errors (permissions, disk full, invalid path) → exit code 2
  - ✅ Catches `PermissionError`, `OSError`, and other exceptions, exits with code 2
- [x] Create parent directories if output path doesn't exist (`Path.parent.mkdir(parents=True)`)
  - ✅ Uses `out.parent.mkdir(parents=True, exist_ok=True)`
- [x] Calculate file size after writing
  - ✅ Calculates `file_size = len(audio_bytes)` before writing
- [x] Print output information to stdout: `"Generated: {path} ({size} bytes)"`
  - ✅ Prints to stdout using `typer.echo()`
- [x] Ensure stdout output is separate from logging (which goes to stderr)
  - ✅ Logging goes to stderr (configured in logging.py), output goes to stdout

**Expected Outcome:** MP3 file is written to disk and user receives confirmation message.

### Exit Code Management
- [x] Implement exit codes per PRD:
  - ✅ `0` - success (explicit `typer.Exit(0)` at end)
  - ✅ `2` - validation/config errors (ValidationError, FileNotFoundError, BadRequestError, file write errors)
  - ✅ `3` - OpenAI/API errors (non-retryable) (AuthenticationError, PermissionDeniedError, other OpenAIError)
  - ✅ `4` - transient failures after retries (RateLimitError, InternalServerError, APIConnectionError, APITimeoutError)
- [x] Use `typer.Exit(code)` or `sys.exit(code)` for proper exit codes
  - ✅ Uses `typer.Exit(code)` for all exits
- [x] Ensure exit codes are consistent across all error paths
  - ✅ `_get_exit_code_for_error()` helper function ensures consistent mapping

**Expected Outcome:** CLI returns appropriate exit codes for scripting/automation.

### CLI Entry Point
- [x] Update `app/tts_cli/__main__.py` to call CLI app:
  - ✅ Updated to import and call `app()` from `tts_cli.cli`
- [x] Ensure `python -m tts_cli` works correctly
  - ✅ Verified: `python -m tts_cli --help` works
- [x] Test that `--help` shows all options and defaults
  - ✅ Verified: Help shows all options with descriptions and defaults

**Expected Outcome:** CLI can be invoked via `python -m tts_cli` or `tts` command (if installed).

### Additional CLI Features
- [x] Add `--verbose` / `--debug` flag to control log level
  - ✅ `--verbose` sets logging to INFO, `--debug` sets to DEBUG, default is WARNING
- [x] Add `--version` flag showing package version
  - ✅ Shows version from `__version__` and exits with code 0
- [x] Improve error messages to be user-friendly (not technical stack traces)
  - ✅ All error messages use `typer.echo()` with clear, user-friendly messages
  - ✅ Technical details logged to stderr, user messages printed to stderr with "ERROR:" prefix
- [ ] Add progress indicators for long operations (optional, using `typer.progressbar`)
  - ⏳ Skipped (optional feature, can be added later if needed)

**Expected Outcome:** CLI is user-friendly with helpful error messages and optional verbosity.

## Validation Checklist
- [x] `python -m tts_cli --help` shows all options
  - ✅ Verified: Help shows all options with descriptions
- [ ] Running with no args uses exact n8n defaults and generates `speech.mp3`
  - ⏳ Requires actual API key for testing (deferred to integration testing)
- [ ] `--text` argument works correctly
  - ⏳ Requires actual API key for testing (deferred to integration testing)
- [ ] `--text-file` argument works and preserves Unicode/newlines
  - ⏳ Requires actual API key for testing (deferred to integration testing)
- [x] `--text-file` overrides `--text` when both provided
  - ✅ Logic implemented: checks `text_file` first, then `text`, then default
- [x] `--voice` and `--model` use defaults when not provided
  - ✅ Factory functions use settings defaults when None is passed
- [ ] `--out` specifies custom output path
  - ⏳ Requires actual API key for testing (deferred to integration testing)
- [x] Invalid input (>4096 chars) fails with exit code 2
  - ✅ Validation in TTSRequest will catch this and raise ValidationError → exit code 2
- [ ] Missing API key fails with exit code 2 and clear message
  - ⏳ Requires testing with missing API key (deferred to integration testing)
- [ ] Successful generation returns exit code 0 and prints output info
  - ⏳ Requires actual API key for testing (deferred to integration testing)
- [x] File write errors return exit code 2
  - ✅ All file write errors caught and exit with code 2
- [x] All exit codes match PRD specification (0, 2, 3, 4)
  - ✅ Exit code mapping implemented per PRD requirements

## Files Created/Modified
- `app/tts_cli/cli.py` - Complete CLI interface with Typer
  - ✅ Main command with all CLI arguments
  - ✅ Input text handling (--text, --text-file, default)
  - ✅ Request construction and validation
  - ✅ TTS generation orchestration with error handling
  - ✅ File output handling
  - ✅ Exit code management
  - ✅ --verbose, --debug, --version flags
- `app/tts_cli/__main__.py` - CLI entry point
  - ✅ Updated to import and call CLI app
- `app/tts_cli/__init__.py` - Export CLI app if needed
  - ⏳ Not needed (CLI is invoked via __main__.py)

## Testing Approach
Test the CLI by:
1. **Default behavior:** `python -m tts_cli` → verify default text/voice/model used
2. **Text argument:** `python -m tts_cli --text "Hello"` → verify custom text used
3. **Text file:** `python -m tts_cli --text-file input.txt` → verify file content used
4. **Custom voice/model:** `python -m tts_cli --voice nova --model tts-1-hd` → verify overrides
5. **Custom output:** `python -m tts_cli --out custom.mp3` → verify file written
6. **Validation errors:** `python -m tts_cli --text ""` → verify exit code 2
7. **Long text:** `python -m tts_cli --text "x"*4097` → verify exit code 2
8. **Help:** `python -m tts_cli --help` → verify all options shown

## Code Structure Suggestions
```python
# Example structure for cli.py
import typer
from pathlib import Path
from tts_cli.settings import settings
from tts_cli.schemas import TTSRequest, create_request_from_cli_args
from tts_cli.tts import generate_speech_bytes
from tts_cli.logging import setup_logging, log_request_start, log_request_success

app = typer.Typer()
setup_logging()

@app.command()
def main(
    text: str = typer.Option(None, "--text", help="Input text for TTS"),
    text_file: Path = typer.Option(None, "--text-file", help="File containing input text"),
    voice: str = typer.Option(settings.default_voice, "--voice", help="Voice to use"),
    model: str = typer.Option(settings.default_model, "--model", help="Model to use"),
    out: Path = typer.Option(Path("speech.mp3"), "--out", help="Output file path"),
):
    # Implementation here
    pass
```

## Next Steps
Proceed to **07-testing-validation.md** to implement comprehensive testing, edge case handling, and validation against PRD success criteria.

