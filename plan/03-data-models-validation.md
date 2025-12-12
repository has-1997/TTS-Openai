# 03 - Data Models & Validation ✅ COMPLETE

## Overview
This phase implements the data models and validation layer using Pydantic. This ensures type safety, validates input according to OpenAI API constraints (4096 character limit, valid voices), and transforms CLI arguments into structured request objects.

**Reference:** PRD Section 3 (FR-2) - Input Object Construction and Validation requirements

**Status:** ✅ All tasks completed and verified through comprehensive testing (see `03-testing-instructions.md`)

## Prerequisites
- Configuration & Settings completed (02-configuration-settings.md)
- `pydantic` package installed
- Understanding of Pydantic models and validators

## Implementation Tasks

### Request Model Foundation
- [x] Create `app/tts_cli/schemas.py` with Pydantic imports
  - ✅ Imports: `BaseModel`, `Field`, `field_validator`, `ValidationError`
- [x] Define `TTSRequest` class inheriting from `pydantic.BaseModel`
  - ✅ Class defined with comprehensive docstring
- [x] Add `input_text: str` field with validation
  - ✅ Field defined with description
- [x] Add `voice: str` field with validation
  - ✅ Field defined with description (validation to be added in next section)
- [x] Add `model: str` field with validation
  - ✅ Field defined with description (validation to be added in next section)
- [x] Add docstrings explaining each field's purpose
  - ✅ Class docstring and field descriptions added

**Expected Outcome:** Basic `TTSRequest` model exists with three core fields.

### Input Text Validation
- [x] Add Pydantic validator for `input_text` to ensure it's non-empty
  - ✅ Validator checks for empty string after stripping whitespace
- [x] Add validator to check `input_text` length ≤ 4096 characters
  - ✅ Validator checks length against `settings.max_input_length` (4096)
- [x] Import `max_input_length` from `settings` for validation
  - ✅ Imports `settings` and uses `settings.max_input_length` in validator
- [x] Add custom error message for empty text: "Input text cannot be empty"
  - ✅ Error message: "Input text cannot be empty"
- [x] Add custom error message for length violation: "Input text exceeds 4096 character limit"
  - ✅ Error message includes limit and actual length: "Input text exceeds 4096 character limit. Got X characters."
- [x] Add warning log when input text is close to limit (e.g., > 3500 characters)
  - ✅ Warning logged when text > 3500 characters, shows percentage of limit used
- [x] Use Pydantic `field_validator` decorator for validation
  - ✅ Uses `@field_validator("input_text")` decorator

**Expected Outcome:** `TTSRequest` rejects empty or overly long input text with clear error messages.

### Voice Validation
- [x] Create constant `SUPPORTED_VOICES` list with OpenAI voices from actual package:
  - ✅ Uses `SUPPORTED_VOICES` imported from `settings.py` (avoids duplication)
  - ✅ Voices: `["alloy", "ash", "ballad", "coral", "echo", "sage", "shimmer", "verse", "marin", "cedar"]`
  - ✅ Matches PRD and OpenAI package implementation
- [x] Add validator for `voice` field to ensure it's in `SUPPORTED_VOICES`
  - ✅ Uses `@field_validator("voice")` decorator
- [x] Make validation case-insensitive (normalize to lowercase)
  - ✅ Normalizes to lowercase: `v.lower().strip()`
- [x] Add custom error message listing supported voices if validation fails
  - ✅ Error message: "Invalid voice '{v}'. Supported voices are: {list}"
- [x] Update list if OpenAI adds new voices (check `openai.resources.audio.speech.Speech.create` type hints)
  - ✅ List is centralized in `settings.py` for easy updates

**Expected Outcome:** `TTSRequest` only accepts valid OpenAI voice names.

### Model Validation
- [x] Create constant `SUPPORTED_MODELS` list from actual package:
  - ✅ Uses `SUPPORTED_MODELS` imported from `settings.py` (avoids duplication)
  - ✅ Models: `["tts-1", "tts-1-hd", "gpt-4o-mini-tts"]`
  - ✅ Matches PRD and OpenAI package implementation
- [x] Add validator for `model` field to ensure it's in `SUPPORTED_MODELS`
  - ✅ Uses `@field_validator("model")` decorator
- [x] Add custom error message listing supported models if validation fails
  - ✅ Error message: "Invalid model '{v}'. Supported models are: {list}"
- [x] Consider future-proofing by allowing additional models if they match pattern
  - ✅ List is centralized in `settings.py` for easy updates when OpenAI adds new models

**Expected Outcome:** `TTSRequest` only accepts valid OpenAI TTS model names.

### Model Factory Functions
- [x] Create function `create_request_from_cli_args(text: str, voice: str, model: str) -> TTSRequest`
  - ✅ Function signature: `create_request_from_cli_args(text: str | None = None, voice: str | None = None, model: str | None = None) -> TTSRequest`
- [x] Function should use defaults from `settings` for missing arguments
  - ✅ Uses `settings.default_text`, `settings.default_voice`, `settings.default_model` when None
- [x] Function should apply all validations via Pydantic
  - ✅ Creates `TTSRequest` which applies all validations automatically
- [x] Add function `create_request_from_file(text_file: Path, voice: str, model: str) -> TTSRequest`
  - ✅ Function signature: `create_request_from_file(text_file: Path, voice: str | None = None, model: str | None = None) -> TTSRequest`
- [x] File function should read file content and preserve Unicode/newlines exactly
  - ✅ Uses `Path.read_text(encoding="utf-8")` to preserve Unicode and newlines exactly (PRD requirement)
- [x] File function should handle file encoding (UTF-8) and file not found errors
  - ✅ Handles `FileNotFoundError` with clear message
  - ✅ Handles `UnicodeDecodeError` with clear message
  - ✅ Handles other file read errors
- [x] Both functions should raise `ValidationError` with clear messages on failure
  - ✅ Both raise `ValidationError` via Pydantic when creating `TTSRequest`
  - ✅ File function raises `FileNotFoundError` or `ValueError` for file-related errors

**Expected Outcome:** Helper functions can create validated `TTSRequest` objects from CLI arguments or file input.

### Output Model (Optional but Recommended)
- [x] Create `TTSResponse` class with fields: `output_path: Path`, `file_size: int`, `duration_ms: Optional[int]`
  - ✅ All fields defined with proper types and descriptions
- [x] Add validation for file size > 0
  - ✅ `@field_validator("file_size")` ensures file_size > 0
- [x] This will be used later for structured output handling
  - ✅ Model ready for use in CLI and TTS service modules

**Expected Outcome:** Response model exists for structured output (used in later phases).

### Error Model
- [x] Create `TTSError` class or use Pydantic's `ValidationError` for structured error handling
  - ✅ Created `TTSError` as base exception class
  - ✅ Pydantic's `ValidationError` is used for validation failures
- [x] Consider creating custom exception classes: `TTSValidationError`, `TTSConfigError`
  - ✅ Created `TTSValidationError` for input validation errors (exit code 2)
  - ✅ Created `TTSConfigError` for configuration errors (exit code 2)
- [x] Add error codes matching PRD exit codes (2, 3, 4) as class attributes
  - ✅ `TTSValidationError.exit_code = 2` (validation/config errors)
  - ✅ `TTSConfigError.exit_code = 2` (validation/config errors)
  - ✅ Note: Exit codes 3 and 4 will be handled in CLI layer for API errors

**Expected Outcome:** Clear error types exist for different failure scenarios.

## Validation Checklist
- [x] `TTSRequest` can be instantiated with valid data
  - ✅ Verified: `TTSRequest(input_text="Hello", voice="alloy", model="tts-1")` works
- [x] Empty `input_text` raises `ValidationError` with clear message
  - ✅ Verified: Raises `ValidationError` with "Input text cannot be empty"
- [x] `input_text` > 4096 characters raises `ValidationError`
  - ✅ Verified: Raises `ValidationError` with length information
- [x] Invalid `voice` (not in supported list) raises `ValidationError`
  - ✅ Verified: Raises `ValidationError` listing supported voices
- [x] Invalid `model` (not in supported list) raises `ValidationError`
  - ✅ Verified: Raises `ValidationError` listing supported models
- [x] Valid request with defaults from settings works correctly
  - ✅ Verified: `create_request_from_cli_args()` uses n8n defaults correctly
- [x] `create_request_from_file` preserves Unicode and newlines exactly
  - ✅ Verified: File reading preserves Unicode characters and newlines (PRD requirement)
- [x] `create_request_from_file` handles file not found gracefully
  - ✅ Verified: Raises `FileNotFoundError` with clear message
- [x] Warning is logged when input text is close to 4096 character limit
  - ✅ Verified: Warning logged when text > 3500 characters

## Files Created/Modified
- `app/tts_cli/schemas.py` - Complete data models with validation, factory functions, response model, and custom exceptions
- `app/tts_cli/__init__.py` - Exports all public APIs: `TTSRequest`, `TTSResponse`, factory functions, exceptions, and settings
- `plan/03-testing-instructions.md` - Comprehensive testing guide with 22 test cases

## Testing Approach
Test the schemas module by:
1. Creating valid request: `TTSRequest(input_text="test", voice="alloy", model="tts-1")`
2. Testing empty text: `TTSRequest(input_text="", voice="alloy", model="tts-1")` → should raise error
3. Testing long text: `TTSRequest(input_text="x" * 4097, ...)` → should raise error
4. Testing invalid voice: `TTSRequest(..., voice="invalid", ...)` → should raise error
5. Testing file reading: create test file with Unicode and verify preservation

## Code Structure Suggestions
```python
# Example structure for schemas.py
from pydantic import BaseModel, field_validator, ValidationError
from pathlib import Path
from typing import Optional
import logging

SUPPORTED_VOICES = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
SUPPORTED_MODELS = ["tts-1", "tts-1-hd", "gpt-4o-mini-tts"]

class TTSRequest(BaseModel):
    input_text: str
    voice: str
    model: str
    
    @field_validator('input_text')
    @classmethod
    def validate_input_text(cls, v: str) -> str:
        # Validation logic here
        pass
```

## Next Steps
Proceed to **04-logging-infrastructure.md** to implement structured logging for request tracking, performance monitoring, and error reporting.

