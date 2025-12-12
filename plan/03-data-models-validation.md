# 03 - Data Models & Validation

## Overview
This phase implements the data models and validation layer using Pydantic. This ensures type safety, validates input according to OpenAI API constraints (4096 character limit, valid voices), and transforms CLI arguments into structured request objects.

**Reference:** PRD Section 3 (FR-2) - Input Object Construction and Validation requirements

## Prerequisites
- Configuration & Settings completed (02-configuration-settings.md)
- `pydantic` package installed
- Understanding of Pydantic models and validators

## Implementation Tasks

### Request Model Foundation
- [ ] Create `app/tts_cli/schemas.py` with Pydantic imports
- [ ] Define `TTSRequest` class inheriting from `pydantic.BaseModel`
- [ ] Add `input_text: str` field with validation
- [ ] Add `voice: str` field with validation
- [ ] Add `model: str` field with validation
- [ ] Add docstrings explaining each field's purpose

**Expected Outcome:** Basic `TTSRequest` model exists with three core fields.

### Input Text Validation
- [ ] Add Pydantic validator for `input_text` to ensure it's non-empty
- [ ] Add validator to check `input_text` length ≤ 4096 characters
- [ ] Import `max_input_length` from `settings` for validation
- [ ] Add custom error message for empty text: "Input text cannot be empty"
- [ ] Add custom error message for length violation: "Input text exceeds 4096 character limit"
- [ ] Add warning log when input text is close to limit (e.g., > 3500 characters)
- [ ] Use Pydantic `field_validator` decorator for validation

**Expected Outcome:** `TTSRequest` rejects empty or overly long input text with clear error messages.

### Voice Validation
- [ ] Create constant `SUPPORTED_VOICES` list with OpenAI voices from actual package:
  - Reference: `openai.resources.audio.speech.Speech.create()` type hints (see `app/.venv/Lib/site-packages/openai/resources/audio/speech.py:54`)
  - Supported voices: `["alloy", "ash", "ballad", "coral", "echo", "sage", "shimmer", "verse", "marin", "cedar"]`
  - Note: This list may differ from n8n workflow (which may use older voice list)
- [ ] Add validator for `voice` field to ensure it's in `SUPPORTED_VOICES`
- [ ] Make validation case-insensitive (normalize to lowercase)
- [ ] Add custom error message listing supported voices if validation fails
- [ ] Update list if OpenAI adds new voices (check `openai.resources.audio.speech.Speech.create` type hints)

**Expected Outcome:** `TTSRequest` only accepts valid OpenAI voice names.

### Model Validation
- [ ] Create constant `SUPPORTED_MODELS` list from actual package:
  - Reference: `openai.types.audio.speech_model.SpeechModel` (see `app/.venv/Lib/site-packages/openai/types/audio/speech_model.py`)
  - Supported models: `["tts-1", "tts-1-hd", "gpt-4o-mini-tts"]`
  - Also referenced in `openai.resources.audio.speech.Speech.create()` docstring (line 73-75)
- [ ] Add validator for `model` field to ensure it's in `SUPPORTED_MODELS`
- [ ] Add custom error message listing supported models if validation fails
- [ ] Consider future-proofing by allowing additional models if they match pattern

**Expected Outcome:** `TTSRequest` only accepts valid OpenAI TTS model names.

### Model Factory Functions
- [ ] Create function `create_request_from_cli_args(text: str, voice: str, model: str) -> TTSRequest`
- [ ] Function should use defaults from `settings` for missing arguments
- [ ] Function should apply all validations via Pydantic
- [ ] Add function `create_request_from_file(text_file: Path, voice: str, model: str) -> TTSRequest`
- [ ] File function should read file content and preserve Unicode/newlines exactly
- [ ] File function should handle file encoding (UTF-8) and file not found errors
- [ ] Both functions should raise `ValidationError` with clear messages on failure

**Expected Outcome:** Helper functions can create validated `TTSRequest` objects from CLI arguments or file input.

### Output Model (Optional but Recommended)
- [ ] Create `TTSResponse` class with fields: `output_path: Path`, `file_size: int`, `duration_ms: Optional[int]`
- [ ] Add validation for file size > 0
- [ ] This will be used later for structured output handling

**Expected Outcome:** Response model exists for structured output (used in later phases).

### Error Model
- [ ] Create `TTSError` class or use Pydantic's `ValidationError` for structured error handling
- [ ] Consider creating custom exception classes: `TTSValidationError`, `TTSConfigError`
- [ ] Add error codes matching PRD exit codes (2, 3, 4) as class attributes

**Expected Outcome:** Clear error types exist for different failure scenarios.

## Validation Checklist
- [ ] `TTSRequest` can be instantiated with valid data
- [ ] Empty `input_text` raises `ValidationError` with clear message
- [ ] `input_text` > 4096 characters raises `ValidationError`
- [ ] Invalid `voice` (not in supported list) raises `ValidationError`
- [ ] Invalid `model` (not in supported list) raises `ValidationError`
- [ ] Valid request with defaults from settings works correctly
- [ ] `create_request_from_file` preserves Unicode and newlines exactly
- [ ] `create_request_from_file` handles file not found gracefully
- [ ] Warning is logged when input text is close to 4096 character limit

## Files Created/Modified
- `app/tts_cli/schemas.py` - Complete data models with validation
- `app/tts_cli/__init__.py` - Export `TTSRequest` and helper functions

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

