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
- [ ] Create `app/tts_cli/settings.py` with imports: `pydantic_settings`, `pydantic`
- [ ] Define `Settings` class inheriting from `pydantic_settings.BaseSettings`
- [ ] Configure settings to read from environment variables with `pydantic_settings.SettingsConfigDict`
- [ ] Set up case-insensitive environment variable reading (for cross-platform compatibility)

**Expected Outcome:** Basic settings class structure exists and can be instantiated.

### OpenAI API Configuration
- [ ] Add `openai_api_key: str` field to `Settings` class
- [ ] Configure field to read from `OPENAI_API_KEY` environment variable
- [ ] Add validation to ensure API key is non-empty (use Pydantic validators)
- [ ] Add helpful error message if API key is missing
- [ ] Add field description/docstring explaining the API key requirement
- [ ] Note: OpenAI client can also auto-read from `OPENAI_API_KEY` env var (see `openai._client.OpenAI.__init__:134-139`), but we validate it in settings for early failure

**Expected Outcome:** Settings can load and validate `OPENAI_API_KEY` from environment.

### Default Configuration Values
- [ ] Add `default_text: str` field with default value: `"The quick brown fox jumped over the lazy dog."` (exact n8n match)
- [ ] Add `default_voice: str` field with default value: `"alloy"` (exact n8n match)
- [ ] Add `default_model: str` field with default value: `"tts-1"` (exact n8n match)
- [ ] Add `default_output_path: str` field with default value: `"speech.mp3"`
- [ ] Add `default_format: str` field with default value: `"mp3"`
- [ ] Use Pydantic `Field()` with default values to ensure immutability of defaults

**Expected Outcome:** All default values match n8n workflow exactly and are accessible via settings.

### Settings Validation & Constraints
- [ ] Add validation for `default_voice` to ensure it's a valid OpenAI voice (create list of supported voices)
- [ ] Add validation for `default_model` to ensure it's a valid OpenAI TTS model
- [ ] Add `max_input_length: int` field with value `4096` (OpenAI API limit)
- [ ] Add docstrings to all fields explaining their purpose and constraints

**Expected Outcome:** Settings class validates inputs and provides clear error messages for invalid configurations.

### Settings Instance Management
- [ ] Create module-level `settings` instance: `settings = Settings()` (singleton pattern)
- [ ] Add function `get_settings() -> Settings` that returns the singleton instance
- [ ] Add error handling for settings initialization (catch validation errors)
- [ ] Export `settings` and `get_settings` in `app/tts_cli/__init__.py`

**Expected Outcome:** Settings can be imported and used throughout the application: `from tts_cli.settings import settings`.

### Environment Variable Documentation
- [ ] Add `.env.example` file in `app/` directory showing required environment variables
- [ ] Document `OPENAI_API_KEY` in `.env.example` with placeholder value
- [ ] Add `.env` to `.gitignore` (if not already present)
- [ ] Update `app/README.md` with environment setup instructions

**Expected Outcome:** Developers can easily set up environment variables using `.env.example` as a template.

## Validation Checklist
- [ ] `Settings` class can be instantiated successfully
- [ ] Missing `OPENAI_API_KEY` raises clear validation error
- [ ] Valid `OPENAI_API_KEY` loads correctly from environment
- [ ] All default values match n8n workflow exactly:
  - `default_text` = `"The quick brown fox jumped over the lazy dog."`
  - `default_voice` = `"alloy"`
  - `default_model` = `"tts-1"`
- [ ] Invalid voice/model values raise validation errors
- [ ] Settings singleton can be imported: `from tts_cli.settings import settings`
- [ ] Settings work in both development and production environments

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

