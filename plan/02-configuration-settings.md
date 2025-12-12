# 02 - Configuration & Settings

## Overview
This phase implements the configuration management layer using `pydantic-settings`. This module loads environment variables (especially `OPENAI_API_KEY`), defines default values that match the n8n workflow exactly, and provides type-safe configuration access throughout the application.

**Reference:** PRD Section 4 (Technical Requirements) - `settings.py` module specification

## Prerequisites
- Project setup completed (01-project-setup.md)
- `pydantic-settings` and `pydantic` packages installed
- Understanding of environment variable management

## Implementation Tasks

### Settings Module Foundation
- [x] Create `app/tts_cli/settings.py` with imports: `pydantic_settings`, `pydantic`
- [x] Define `Settings` class inheriting from `pydantic_settings.BaseSettings`
- [x] Configure settings to read from environment variables with `pydantic_settings.SettingsConfigDict`
- [x] Set up case-insensitive environment variable reading (for cross-platform compatibility)

**Expected Outcome:** Basic settings class structure exists and can be instantiated.

### OpenAI API Configuration
- [x] Add `openai_api_key: str` field to `Settings` class
- [x] Configure field to read from `OPENAI_API_KEY` environment variable
  - ✅ Using `validation_alias="OPENAI_API_KEY"` to explicitly map the env var
- [x] Add validation to ensure API key is non-empty (use Pydantic validators)
  - ✅ Implemented `@field_validator` that checks for empty/whitespace-only values
- [x] Add helpful error message if API key is missing
  - ✅ Error message: "OPENAI_API_KEY is required and cannot be empty..."
- [x] Add field description/docstring explaining the API key requirement
  - ✅ Added Field description and class docstring
- [x] Note: OpenAI client can also auto-read from `OPENAI_API_KEY` env var (see `openai._client.OpenAI.__init__:134-139`), but we validate it in settings for early failure
  - ✅ Validation happens at settings initialization for early failure

**Expected Outcome:** Settings can load and validate `OPENAI_API_KEY` from environment.

### Default Configuration Values
- [x] Add `default_text: str` field with default value: `"The quick brown fox jumped over the lazy dog."` (exact n8n match)
- [x] Add `default_voice: str` field with default value: `"alloy"` (exact n8n match)
- [x] Add `default_model: str` field with default value: `"tts-1"` (exact n8n match)
- [x] Add `default_output_path: str` field with default value: `"speech.mp3"`
- [x] Add `default_format: str` field with default value: `"mp3"`
- [x] Use Pydantic `Field()` with default values to ensure immutability of defaults

**Expected Outcome:** All default values match n8n workflow exactly and are accessible via settings.

### Settings Validation & Constraints
- [x] Add validation for `default_voice` to ensure it's a valid OpenAI voice (create list of supported voices)
  - ✅ Created `SUPPORTED_VOICES` list: `["alloy", "ash", "ballad", "coral", "echo", "sage", "shimmer", "verse", "marin", "cedar"]`
  - ✅ Added `@field_validator` that normalizes to lowercase and validates against list
- [x] Add validation for `default_model` to ensure it's a valid OpenAI TTS model
  - ✅ Created `SUPPORTED_MODELS` list: `["tts-1", "tts-1-hd", "gpt-4o-mini-tts"]`
  - ✅ Added `@field_validator` that validates against list
- [x] Add `max_input_length: int` field with value `4096` (OpenAI API limit)
- [x] Add docstrings to all fields explaining their purpose and constraints
  - ✅ All fields have `description` parameter in `Field()`
  - ✅ Validators have comprehensive docstrings

**Expected Outcome:** Settings class validates inputs and provides clear error messages for invalid configurations.

### Settings Instance Management
- [x] Create module-level `settings` instance: `settings = Settings()` (singleton pattern)
  - ✅ Implemented singleton pattern with `_settings_instance` global variable
- [x] Add function `get_settings() -> Settings` that returns the singleton instance
  - ✅ Function creates instance on first call, reuses on subsequent calls
- [x] Add error handling for settings initialization (catch validation errors)
  - ✅ Wraps Settings() in try/except and provides clear error messages
- [x] Export `settings` and `get_settings` in `app/tts_cli/__init__.py`
  - ✅ Both exported in `__all__` and can be imported: `from tts_cli import settings`

**Expected Outcome:** Settings can be imported and used throughout the application: `from tts_cli.settings import settings`.

### Environment Variable Documentation
- [x] Add `.env.example` file in `app/` directory showing required environment variables
  - ✅ Created with `OPENAI_API_KEY` placeholder and helpful comments
- [x] Document `OPENAI_API_KEY` in `.env.example` with placeholder value
  - ✅ Includes placeholder: `sk-your-openai-api-key-here`
  - ✅ Includes link to OpenAI API keys page
- [x] Add `.env` to `.gitignore` (if not already present)
  - ✅ Already present in `.gitignore` (line 2)
- [x] Update `app/README.md` with environment setup instructions
  - ✅ Added detailed setup instructions with both `.env` file and environment variable options
  - ✅ Added link to OpenAI API keys page
  - ✅ Added security note about not committing API keys

**Expected Outcome:** Developers can easily set up environment variables using `.env.example` as a template.

## Validation Checklist
- [x] `Settings` class can be instantiated successfully
  - ✅ Verified: Settings() works with valid API key from .env
- [x] Missing `OPENAI_API_KEY` raises clear validation error
  - ✅ Validator checks for empty/whitespace and raises ValueError with helpful message
- [x] Valid `OPENAI_API_KEY` loads correctly from environment
  - ✅ Verified: API key loads from .env file (164 characters)
- [x] All default values match n8n workflow exactly:
  - ✅ `default_text` = `"The quick brown fox jumped over the lazy dog."` (verified)
  - ✅ `default_voice` = `"alloy"` (verified)
  - ✅ `default_model` = `"tts-1"` (verified)
- [x] Invalid voice/model values raise validation errors
  - ✅ Voice validator rejects invalid voices (e.g., "NOVA") with clear error message
  - ✅ Model validator rejects invalid models with clear error message
- [x] Settings singleton can be imported: `from tts_cli.settings import settings`
  - ✅ Can import: `from tts_cli import settings` or `from tts_cli.settings import settings`
  - ✅ Singleton pattern verified: `get_settings() is settings` returns True
- [x] Settings work in both development and production environments
  - ✅ Reads from .env file (development) and environment variables (production)

## Files Created/Modified
- `app/tts_cli/settings.py` - Complete settings module with environment variable loading
- `app/.env.example` - Example environment variables file
- `app/.gitignore` - Ensure `.env` is ignored (if not already)
- `app/tts_cli/__init__.py` - Export settings
- `app/README.md` - Environment setup documentation

## Testing Approach
Test the settings module by:
1. Running Python shell: `from tts_cli.settings import settings; print(settings.default_text)`
2. Testing missing API key: unset `OPENAI_API_KEY` and verify error message
3. Testing valid API key: set `OPENAI_API_KEY=test_key` and verify it loads
4. Testing invalid defaults: try setting invalid voice/model and verify validation

## Next Steps
Proceed to **03-data-models-validation.md** to implement Pydantic models for request validation and data transformation.

