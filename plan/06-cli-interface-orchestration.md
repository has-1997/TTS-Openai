# 06 - CLI Interface & Orchestration

## Overview
This phase implements the Typer-based command-line interface that orchestrates all components: argument parsing, validation, TTS generation, file output, and exit code management. This is the user-facing entry point that matches n8n workflow behavior.

**Reference:** PRD Section 3 (FR-1, FR-4) - CLI Trigger and Output Handling requirements

## Prerequisites
- All previous phases completed (01-05)
- `typer` package installed
- Understanding of Typer CLI framework

## Implementation Tasks

### CLI Module Foundation
- [ ] Create `app/tts_cli/cli.py` with Typer imports
- [ ] Import all required modules: `settings`, `schemas`, `tts`, `logging`
- [ ] Create Typer app instance: `app = typer.Typer()`
- [ ] Set up logging initialization: call `setup_logging()` at module level or in main
- [ ] Configure app metadata: name, help text, version (if available)

**Expected Outcome:** Basic Typer app structure exists and can be invoked.

### Main Command Definition
- [ ] Create main command function: `def main(...)` or use `@app.command()`
- [ ] Add CLI arguments matching PRD specification:
  - `--text TEXT` (optional, string)
  - `--text-file PATH` (optional, Path)
  - `--voice VOICE` (optional, default from settings)
  - `--model MODEL` (optional, default from settings)
  - `--out PATH` (optional, default `speech.mp3`)
  - `--format FORMAT` (optional, default `mp3`)
- [ ] Use Typer's type hints and `typer.Option()` for argument definitions
- [ ] Set default values from `settings` module for voice/model
- [ ] Add help text for each argument explaining its purpose

**Expected Outcome:** CLI accepts all required arguments with proper defaults.

### Default Behavior (No Arguments)
- [ ] Ensure when no arguments provided, uses exact n8n defaults:
  - `input_text = "The quick brown fox jumped over the lazy dog."`
  - `voice = "alloy"`
  - `model = "tts-1"`
- [ ] Test that running `python -m tts_cli` with no args produces audio with defaults
- [ ] Verify defaults don't change unless explicitly provided via CLI

**Expected Outcome:** Default behavior matches n8n workflow exactly.

### Input Text Handling
- [ ] Implement logic: if `--text-file` provided, read file and use its content
- [ ] If `--text-file` not provided, use `--text` argument
- [ ] If neither provided, use `settings.default_text`
- [ ] Preserve Unicode and newlines exactly when reading from file (UTF-8 encoding)
- [ ] Handle file not found errors with clear message (exit code 2)
- [ ] Handle file read errors gracefully

**Expected Outcome:** Text input works from CLI argument, file, or default.

### Request Object Construction
- [ ] Create `TTSRequest` using `create_request_from_cli_args()` or `create_request_from_file()`
- [ ] Handle `ValidationError` from Pydantic with user-friendly error messages
- [ ] Map validation errors to exit code 2 (validation/config errors)
- [ ] Log validation errors using `log_request_error()`

**Expected Outcome:** CLI arguments are transformed into validated `TTSRequest` objects.

### TTS Generation Orchestration
- [ ] Call `generate_speech_bytes(request)` with validated request
- [ ] Handle all exception types from TTS service:
  - Validation errors → exit code 2
  - Auth errors → exit code 3
  - API/network errors after retries → exit code 4
- [ ] Track request duration for logging
- [ ] Log request start before API call
- [ ] Log request success/error after completion

**Expected Outcome:** TTS generation is orchestrated with proper error handling and logging.

### File Output Handling
- [ ] Write binary bytes to output file specified by `--out` (or default `speech.mp3`)
- [ ] Handle file write errors (permissions, disk full, invalid path) → exit code 2
- [ ] Create parent directories if output path doesn't exist (`Path.parent.mkdir(parents=True)`)
- [ ] Calculate file size after writing
- [ ] Print output information to stdout: `"Generated: {path} ({size} bytes)"`
- [ ] Ensure stdout output is separate from logging (which goes to stderr)

**Expected Outcome:** MP3 file is written to disk and user receives confirmation message.

### Exit Code Management
- [ ] Implement exit codes per PRD:
  - `0` - success
  - `2` - validation/config errors
  - `3` - OpenAI/API errors (non-retryable)
  - `4` - transient failures after retries
- [ ] Use `typer.Exit(code)` or `sys.exit(code)` for proper exit codes
- [ ] Ensure exit codes are consistent across all error paths

**Expected Outcome:** CLI returns appropriate exit codes for scripting/automation.

### CLI Entry Point
- [ ] Update `app/tts_cli/__main__.py` to call CLI app:
  ```python
  from tts_cli.cli import app
  if __name__ == "__main__":
      app()
  ```
- [ ] Ensure `python -m tts_cli` works correctly
- [ ] Test that `--help` shows all options and defaults

**Expected Outcome:** CLI can be invoked via `python -m tts_cli` or `tts` command (if installed).

### Additional CLI Features
- [ ] Add `--verbose` / `--debug` flag to control log level
- [ ] Add `--version` flag showing package version
- [ ] Improve error messages to be user-friendly (not technical stack traces)
- [ ] Add progress indicators for long operations (optional, using `typer.progressbar`)

**Expected Outcome:** CLI is user-friendly with helpful error messages and optional verbosity.

## Validation Checklist
- [ ] `python -m tts_cli --help` shows all options
- [ ] Running with no args uses exact n8n defaults and generates `speech.mp3`
- [ ] `--text` argument works correctly
- [ ] `--text-file` argument works and preserves Unicode/newlines
- [ ] `--text-file` overrides `--text` when both provided
- [ ] `--voice` and `--model` use defaults when not provided
- [ ] `--out` specifies custom output path
- [ ] Invalid input (>4096 chars) fails with exit code 2
- [ ] Missing API key fails with exit code 2 and clear message
- [ ] Successful generation returns exit code 0 and prints output info
- [ ] File write errors return exit code 2
- [ ] All exit codes match PRD specification (0, 2, 3, 4)

## Files Created/Modified
- `app/tts_cli/cli.py` - Complete CLI interface with Typer
- `app/tts_cli/__main__.py` - CLI entry point
- `app/tts_cli/__init__.py` - Export CLI app if needed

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

