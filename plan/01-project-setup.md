# 01 - Project Setup & Dependencies

## Overview
This phase establishes the project foundation: directory structure, virtual environment configuration, dependency management with `uv`, and initial project scaffolding. This sets up the development environment and ensures all required Python packages are properly managed.

## Prerequisites
- Python 3.9+ installed
- `uv` package manager installed
- Access to OpenAI API (for later testing)
- Git initialized (if using version control)

## Implementation Tasks

### Project Structure Setup
- [x] Create `app/` directory as the main project root
- [x] Create `app/tts_cli/` package directory (for `python -m tts_cli` invocation)
- [x] Create `app/tts_cli/__init__.py` with package metadata (version, author, etc.)
- [x] Create `app/tts_cli/__main__.py` to enable `python -m tts_cli` execution
- [x] Create `app/tests/` directory for test files
- [x] Create `app/README.md` with project description and usage instructions

**Expected Outcome:** Project has proper Python package structure with `app/tts_cli/` as the main package and `app/tests/` for testing.

### Dependency Management with uv
- [x] Initialize `pyproject.toml` in `app/` directory with project metadata
- [x] Add `openai` package dependency (latest stable version)
  - Note: This package provides `OpenAI` client class and `audio.speech` API
  - Reference implementation: `app/.venv/Lib/site-packages/openai/`
- [x] Add `typer` package dependency (no extras needed - typer doesn't have an `all` extra)
- [x] Add `pydantic-settings` package dependency
- [x] Add `tenacity` package dependency for retry logic (optional - OpenAI client has built-in retries, but useful for custom retry strategies)
- [x] Add `pydantic` as explicit dependency (required by pydantic-settings)
- [x] Configure `pyproject.toml` with build system settings for `uv`
- [x] Add development dependencies: `pytest`, `pytest-cov`, `black`, `ruff` (or `flake8`)
- [ ] Create `.python-version` file specifying Python version (if using pyenv)
- [x] Install all dependencies using `uv sync` or `uv pip install -e .`
  - ✅ Package installed in editable mode
  - ⚠️ Note: May need to install dependencies separately if not auto-installed

**Expected Outcome:** All required packages are defined in `pyproject.toml` and installed in the virtual environment. Running `uv pip list` shows all dependencies.

### Virtual Environment Verification
- [x] Verify virtual environment is activated (check `VIRTUAL_ENV` or `which python`)
  - Note: Currently using venv from another project; will need project-specific venv after dependency installation
- [x] Verify `python -m tts_cli` can be imported (should fail gracefully with proper error, not import error)
  - ✅ Works correctly: Shows "CLI interface not yet implemented" message
- [x] Test that `openai`, `typer`, `pydantic`, `tenacity` can be imported in Python shell
  - ✅ `pydantic`: OK (installed - 2.12.5)
  - ✅ `tenacity`: OK (installed - 9.1.2)
  - ✅ `openai`: OK (installed - 2.11.0)
  - ✅ `typer`: OK (installed - 0.20.0)
  - ✅ `pydantic-settings`: OK (installed - 2.12.0)

**Expected Outcome:** Virtual environment is properly configured and all dependencies are importable.

### Initial Package Structure
- [x] Create placeholder files for core modules (will be implemented in later phases):
  - `app/tts_cli/settings.py` (empty for now)
  - `app/tts_cli/schemas.py` (empty for now)
  - `app/tts_cli/tts.py` (empty for now)
  - `app/tts_cli/cli.py` (empty for now)
  - `app/tts_cli/logging.py` (empty for now)
- [x] Add `__all__` exports in `app/tts_cli/__init__.py` (can be empty initially)

**Expected Outcome:** All module files exist with proper structure, ready for implementation in subsequent phases.

## Validation Checklist
- [x] `app/` directory exists with proper structure
- [x] `app/tts_cli/` is a valid Python package (has `__init__.py`)
- [x] `pyproject.toml` contains all required dependencies
  - ✅ Contains: `openai`, `typer`, `pydantic`, `pydantic-settings`, `tenacity`
- [x] All dependencies install successfully with `uv`
  - ✅ Ran: `cd app && uv pip install -e .` (installed package)
  - ✅ Ran: `cd app && uv pip install openai typer pydantic-settings` (installed dependencies)
  - ✅ All dependencies verified and importable
- [x] Virtual environment is active and working
  - ✅ Virtual environment active and functional
- [x] Can run `python -m tts_cli` (should show help or error, not import error)
  - ✅ Works: Shows graceful error message "CLI interface not yet implemented"
- [x] Project structure matches expected layout
  - ✅ All required files and directories exist

## Files Created/Modified
- `app/pyproject.toml` - Project configuration and dependencies
- `app/tts_cli/__init__.py` - Package initialization
- `app/tts_cli/__main__.py` - CLI entry point module
- `app/tts_cli/settings.py` - Placeholder for settings module
- `app/tts_cli/schemas.py` - Placeholder for data models
- `app/tts_cli/tts.py` - Placeholder for TTS service
- `app/tts_cli/cli.py` - Placeholder for CLI interface
- `app/tts_cli/logging.py` - Placeholder for logging configuration
- `app/tests/` - Test directory (empty initially)
- `app/README.md` - Project documentation

## Next Steps
Proceed to **02-configuration-settings.md** to implement environment variable loading and default configuration management.

