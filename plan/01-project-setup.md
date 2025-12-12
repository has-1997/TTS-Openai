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
- [ ] Create `app/` directory as the main project root
- [ ] Create `app/tts_cli/` package directory (for `python -m tts_cli` invocation)
- [ ] Create `app/tts_cli/__init__.py` with package metadata (version, author, etc.)
- [ ] Create `app/tts_cli/__main__.py` to enable `python -m tts_cli` execution
- [ ] Create `app/tests/` directory for test files
- [ ] Create `app/README.md` with project description and usage instructions

**Expected Outcome:** Project has proper Python package structure with `app/tts_cli/` as the main package and `app/tests/` for testing.

### Dependency Management with uv
- [ ] Initialize `pyproject.toml` in `app/` directory with project metadata
- [ ] Add `openai` package dependency (latest stable version)
  - Note: This package provides `OpenAI` client class and `audio.speech` API
  - Reference implementation: `app/.venv/Lib/site-packages/openai/`
- [ ] Add `typer` package dependency with `[all]` extras for rich CLI features
- [ ] Add `pydantic-settings` package dependency
- [ ] Add `tenacity` package dependency for retry logic (optional - OpenAI client has built-in retries, but useful for custom retry strategies)
- [ ] Add `pydantic` as explicit dependency (required by pydantic-settings)
- [ ] Configure `pyproject.toml` with build system settings for `uv`
- [ ] Add development dependencies: `pytest`, `pytest-cov`, `black`, `ruff` (or `flake8`)
- [ ] Create `.python-version` file specifying Python version (if using pyenv)
- [ ] Install all dependencies using `uv sync` or `uv pip install -e .`

**Expected Outcome:** All required packages are defined in `pyproject.toml` and installed in the virtual environment. Running `uv pip list` shows all dependencies.

### Virtual Environment Verification
- [ ] Verify virtual environment is activated (check `VIRTUAL_ENV` or `which python`)
- [ ] Verify `python -m tts_cli` can be imported (should fail gracefully with proper error, not import error)
- [ ] Test that `openai`, `typer`, `pydantic`, `tenacity` can be imported in Python shell

**Expected Outcome:** Virtual environment is properly configured and all dependencies are importable.

### Initial Package Structure
- [ ] Create placeholder files for core modules (will be implemented in later phases):
  - `app/tts_cli/settings.py` (empty for now)
  - `app/tts_cli/schemas.py` (empty for now)
  - `app/tts_cli/tts.py` (empty for now)
  - `app/tts_cli/cli.py` (empty for now)
  - `app/tts_cli/logging.py` (empty for now)
- [ ] Add `__all__` exports in `app/tts_cli/__init__.py` (can be empty initially)

**Expected Outcome:** All module files exist with proper structure, ready for implementation in subsequent phases.

## Validation Checklist
- [ ] `app/` directory exists with proper structure
- [ ] `app/tts_cli/` is a valid Python package (has `__init__.py`)
- [ ] `pyproject.toml` contains all required dependencies
- [ ] All dependencies install successfully with `uv`
- [ ] Virtual environment is active and working
- [ ] Can run `python -m tts_cli` (should show help or error, not import error)
- [ ] Project structure matches expected layout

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

