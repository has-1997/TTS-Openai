# Implementation Plan Index

This directory contains the complete implementation plan for migrating the n8n "Text to Speech (OpenAI)" workflow to a Python CLI tool.

## Overview

The implementation is broken down into **7 sequential phases**, each focusing on a specific component or area of the project. Each document contains:

- Granular, checkable tasks
- Expected outcomes for each section
- Validation checklists
- File structure guidance
- Testing approaches
- Clear dependencies between phases

## Implementation Phases

### [01 - Project Setup & Dependencies](01-project-setup.md)
**Estimated Time:** 1-2 hours

Establishes project foundation: directory structure, virtual environment with `uv`, dependency management, and initial scaffolding.

**Prerequisites:** Python 3.9+, `uv` installed

**Key Deliverables:**
- `app/` directory structure
- `pyproject.toml` with all dependencies
- Virtual environment configured
- Placeholder module files

---

### [02 - Configuration & Settings](02-configuration-settings.md)
**Estimated Time:** 2-3 hours

Implements environment variable loading and default configuration management using `pydantic-settings`. Ensures exact n8n default parity.

**Prerequisites:** Phase 01 completed

**Key Deliverables:**
- `app/tts_cli/settings.py` with environment variable loading
- Default values matching n8n exactly
- API key validation
- `.env.example` file

---

### [03 - Data Models & Validation](03-data-models-validation.md) ✅ **COMPLETE**
**Estimated Time:** 3-4 hours

Implements Pydantic models for request validation, input text constraints (4096 char limit), voice/model validation, and helper functions.

**Prerequisites:** Phase 02 completed

**Key Deliverables:**
- `app/tts_cli/schemas.py` with `TTSRequest` model
- Validation for input length, voice, model
- File reading with Unicode preservation
- Factory functions for request creation
- Custom exception classes with exit codes
- `TTSResponse` model for structured output
- Comprehensive testing (22 test cases - all passing)

---

### [04 - Logging Infrastructure](04-logging-infrastructure.md) ✅ **COMPLETE**
**Estimated Time:** 2-3 hours

Sets up structured logging for request tracking, performance monitoring, and error reporting.

**Prerequisites:** Phase 03 completed

**Key Deliverables:**
- `app/tts_cli/logging.py` with logging configuration
- Request lifecycle logging (start, success, error)
- Performance tracking (duration)
- Error categorization
- All logging functions tested and verified

---

### [05 - OpenAI TTS Service Layer](05-openai-tts-service.md) ✅ **COMPLETE**
**Estimated Time:** 4-5 hours

Implements core OpenAI API integration with retry logic, error handling, and proper error categorization per PRD requirements.

**Prerequisites:** Phases 02, 03, 04 completed

**Key Deliverables:**
- `app/tts_cli/tts.py` with `generate_speech_bytes()` function
- OpenAI client integration
- Retry logic with exponential backoff (via client's built-in retries)
- Error handling (400, 401/403, 429, 5xx, timeouts)
- Response validation and performance tracking

---

### [06 - CLI Interface & Orchestration](06-cli-interface-orchestration.md) ✅ **COMPLETE**
**Estimated Time:** 4-5 hours

Implements Typer-based CLI that orchestrates all components: argument parsing, validation, TTS generation, file output, and exit codes.

**Prerequisites:** All previous phases completed

**Key Deliverables:**
- `app/tts_cli/cli.py` with Typer app
- All CLI arguments (`--text`, `--text-file`, `--voice`, `--model`, `--out`, `--format`)
- Default behavior matching n8n exactly
- Exit code management (0, 2, 3, 4)
- File output handling
- --verbose, --debug, --version flags

---

### [07 - Testing & Validation](07-testing-validation.md) ✅ **COMPLETE**
**Estimated Time:** 4-6 hours

Comprehensive testing, edge case validation, PRD parity verification, and documentation completion.

**Prerequisites:** All previous phases completed

**Key Deliverables:**
- Complete test suite (unit, integration, edge cases)
- PRD parity validation tests
- Documentation updates
- Code quality verification
- **70 tests passing** covering all functionality

---

## Quick Start Guide

1. **Start with Phase 01** - Set up the project structure and dependencies
2. **Follow sequentially** - Each phase builds on the previous one
3. **Check off tasks** - Use checkboxes to track progress
4. **Validate as you go** - Complete validation checklists before moving to next phase
5. **Test incrementally** - Test each component as you build it

## Project Structure

After completion, the project will have this structure:

```
app/
├── pyproject.toml          # Dependencies and project config
├── README.md                # Project documentation
├── .env.example            # Environment variable template
├── tts_cli/                # Main package
│   ├── __init__.py
│   ├── __main__.py         # CLI entry point
│   ├── settings.py          # Configuration management
│   ├── schemas.py           # Data models & validation
│   ├── logging.py           # Logging configuration
│   ├── tts.py               # OpenAI TTS service
│   └── cli.py               # CLI interface
└── tests/                   # Test suite
    ├── __init__.py
    ├── conftest.py
    ├── test_settings.py
    ├── test_schemas.py
    ├── test_tts.py
    ├── test_cli.py
    ├── test_edge_cases.py
    └── test_parity.py
```

## Key Requirements from PRD

- **Default values must match n8n exactly:**
  - `input_text`: `"The quick brown fox jumped over the lazy dog."`
  - `voice`: `"alloy"`
  - `model`: `"tts-1"`

- **Exit codes:**
  - `0` - success
  - `2` - validation/config errors
  - `3` - OpenAI/API errors (non-retryable)
  - `4` - transient failures after retries

- **Input validation:**
  - Max 4096 characters
  - Valid OpenAI voices only
  - Valid OpenAI models only

- **Error handling:**
  - Fail fast: 400, 401/403, missing API key
  - Retry with backoff: 429, 5xx, timeouts

## Technology Stack

- **Package Manager:** `uv`
- **CLI Framework:** `typer`
- **API Client:** `openai` (official SDK)
  - Client class: `openai._client.OpenAI`
  - Speech API: `client.audio.speech.create()`
  - Built-in retries: `DEFAULT_MAX_RETRIES = 2` with exponential backoff
  - Reference: `app/.venv/Lib/site-packages/openai/`
- **Validation:** `pydantic` + `pydantic-settings`
- **Retries:** Built into OpenAI client (optional: `tenacity` for custom retry strategies)
- **Testing:** `pytest`

## Estimated Total Time

**Total:** 20-28 hours of development time

This can be completed over 3-5 days of focused work, or spread across multiple weeks depending on schedule.

## Getting Help

- Refer back to [PRD.md](../PRD.md) for detailed requirements
- Check each phase's "Next Steps" section for guidance
- Review validation checklists to ensure completeness
- Test incrementally to catch issues early

---

**Ready to begin?** Start with [01-project-setup.md](01-project-setup.md)

