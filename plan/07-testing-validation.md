# 07 - Testing & Validation

## Overview
This final phase implements comprehensive testing, validates edge cases, ensures PRD parity requirements are met, and prepares the project for production use. This includes unit tests, integration tests, edge case validation, and documentation updates.

**Reference:** PRD Section 7 (Success Criteria) and Section 8 (Edge Cases & Special Handling)

## Prerequisites
- All previous phases completed (01-06)
- `pytest` and testing dependencies installed
- Understanding of pytest framework
- Mocking libraries (`responses`, `httpx`, or `unittest.mock`)

## Implementation Tasks

### Test Infrastructure Setup
- [ ] Create `app/tests/__init__.py` (empty file for test package)
- [ ] Create `app/tests/conftest.py` for pytest configuration and shared fixtures
- [ ] Set up pytest configuration in `pyproject.toml`:
  - Test discovery patterns
  - Coverage settings
  - Test output options
- [ ] Create fixtures for common test data:
  - Mock `TTSRequest` objects
  - Mock OpenAI API responses
  - Temporary file fixtures
  - Mock settings fixtures

**Expected Outcome:** Test infrastructure is ready and pytest can discover and run tests.

### Unit Tests: Settings Module
- [ ] Test `Settings` class initialization with valid API key
- [ ] Test `Settings` class fails with missing API key
- [ ] Test default values match n8n exactly:
  - `default_text = "The quick brown fox jumped over the lazy dog."`
  - `default_voice = "alloy"`
  - `default_model = "tts-1"`
- [ ] Test invalid voice/model validation
- [ ] Test settings singleton pattern

**Expected Outcome:** All settings functionality is covered by unit tests.

### Unit Tests: Schemas Module
- [ ] Test `TTSRequest` creation with valid data
- [ ] Test `TTSRequest` rejects empty `input_text` (raises ValidationError)
- [ ] Test `TTSRequest` rejects `input_text` > 4096 characters
- [ ] Test `TTSRequest` rejects invalid voice (not in SUPPORTED_VOICES)
- [ ] Test `TTSRequest` rejects invalid model (not in SUPPORTED_MODELS)
- [ ] Test `create_request_from_cli_args()` with various inputs
- [ ] Test `create_request_from_file()` preserves Unicode and newlines
- [ ] Test `create_request_from_file()` handles file not found
- [ ] Test case-insensitive voice validation

**Expected Outcome:** All validation logic is tested and working correctly.

### Unit Tests: TTS Service Module
- [ ] Mock OpenAI client and test successful `generate_speech_bytes()` call
- [ ] Test API error handling (400, 401, 403, 429, 5xx)
- [ ] Test retry logic for 429 rate limits (verify retry attempts)
- [ ] Test retry logic for 5xx errors (verify retry attempts)
- [ ] Test retry logic for network timeouts
- [ ] Test that 400/401/403 errors don't trigger retries (fail fast)
- [ ] Test missing API key error handling
- [ ] Test response validation (binary data check)
- [ ] Test performance tracking (duration logging)

**Expected Outcome:** TTS service handles all error scenarios correctly with proper retries.

### Integration Tests: CLI End-to-End
- [ ] Test CLI with no arguments → uses defaults, generates `speech.mp3`
- [ ] Test CLI with `--text` argument → uses custom text
- [ ] Test CLI with `--text-file` argument → reads from file
- [ ] Test CLI with `--voice` and `--model` overrides
- [ ] Test CLI with `--out` custom output path
- [ ] Test CLI exit codes:
  - Success → exit code 0
  - Validation error → exit code 2
  - Auth error → exit code 3
  - Retry exhaustion → exit code 4
- [ ] Test CLI help output (`--help`)

**Expected Outcome:** CLI works end-to-end with all argument combinations.

### Edge Case Tests
- [ ] Test `--text-file` with Unicode characters (emojis, non-ASCII)
- [ ] Test `--text-file` with newlines and special characters
- [ ] Test input text exactly at 4096 characters (should pass)
- [ ] Test input text at 4097 characters (should fail)
- [ ] Test input text near limit (>3500 chars) → verify warning logged
- [ ] Test output path in non-existent directory → should create directories
- [ ] Test output path with no write permissions → should fail with exit code 2
- [ ] Test API returns JSON error instead of audio → should parse and surface error
- [ ] Test very long file paths
- [ ] Test empty file as `--text-file` input

**Expected Outcome:** All edge cases from PRD Section 8 are handled correctly.

### PRD Parity Validation Tests
- [ ] **Parity Test 1:** Running with no args creates MP3 using exact default text + `alloy` + `tts-1`
  - Verify default text matches: `"The quick brown fox jumped over the lazy dog."`
  - Verify voice is `alloy`
  - Verify model is `tts-1`
  - Verify MP3 file is created and non-empty
- [ ] **Parity Test 2:** Request hits `https://api.openai.com/v1/audio/speech` with same fields
  - Mock API call and verify request payload matches n8n
  - Verify `model`, `input`, `voice` fields are correct
  - Verify `Authorization: Bearer` header is present
- [ ] **Parity Test 3:** Output is non-empty binary MP3 written to expected path
  - Verify file exists at specified path
  - Verify file is non-empty
  - Verify file is valid MP3 (check magic bytes or file extension)
- [ ] **Parity Test 4:** Invalid input (>4096 chars) fails before API call
  - Verify validation happens before API call
  - Verify clear error message
  - Verify exit code 2

**Expected Outcome:** All PRD success criteria are validated and passing.

### Performance & Load Tests (Optional)
- [ ] Test with maximum input length (4096 chars) → verify reasonable performance
- [ ] Test concurrent requests (if applicable)
- [ ] Test memory usage with large inputs
- [ ] Test retry backoff timing (verify exponential backoff works)

**Expected Outcome:** Performance characteristics are understood and acceptable.

### Documentation Updates
- [ ] Update `app/README.md` with:
  - Installation instructions (using `uv`)
  - Usage examples
  - Environment variable setup
  - CLI argument reference
  - Exit code documentation
- [ ] Add docstrings to all public functions/modules
- [ ] Create `CHANGELOG.md` or update existing one
- [ ] Add example usage in README:
  ```bash
  # Default usage
  python -m tts_cli
  
  # Custom text
  python -m tts_cli --text "Hello world"
  
  # From file
  python -m tts_cli --text-file input.txt --out output.mp3
  ```

**Expected Outcome:** Project documentation is complete and helpful for users.

### Final Validation Checklist
- [ ] All unit tests pass (`pytest app/tests/`)
- [ ] All integration tests pass
- [ ] All edge case tests pass
- [ ] All PRD parity tests pass
- [ ] Code coverage is acceptable (>80% for core modules)
- [ ] No linter errors (run `ruff` or `black --check`)
- [ ] Documentation is complete
- [ ] Can run `python -m tts_cli` successfully with defaults
- [ ] Can run `python -m tts_cli --help` and see all options
- [ ] Exit codes match PRD specification
- [ ] Logging works correctly (check stderr output)

## Files Created/Modified
- `app/tests/__init__.py` - Test package initialization
- `app/tests/conftest.py` - Pytest configuration and fixtures
- `app/tests/test_settings.py` - Settings module tests
- `app/tests/test_schemas.py` - Schemas module tests
- `app/tests/test_tts.py` - TTS service tests
- `app/tests/test_cli.py` - CLI integration tests
- `app/tests/test_edge_cases.py` - Edge case tests
- `app/tests/test_parity.py` - PRD parity validation tests
- `app/README.md` - Complete project documentation
- `app/pyproject.toml` - Pytest configuration

## Testing Commands
```bash
# Run all tests
pytest app/tests/

# Run with coverage
pytest app/tests/ --cov=tts_cli --cov-report=html

# Run specific test file
pytest app/tests/test_cli.py

# Run with verbose output
pytest app/tests/ -v
```

## Success Criteria
After completing this phase:
- ✅ All tests pass
- ✅ PRD parity requirements are met
- ✅ Edge cases are handled
- ✅ Documentation is complete
- ✅ Project is ready for production use
- ✅ Code quality is high (no linter errors, good coverage)

## Next Steps
Project implementation is complete! The Python CLI tool should now:
1. Match n8n workflow behavior exactly
2. Handle all error scenarios properly
3. Provide clear user feedback
4. Be well-tested and documented
5. Be ready for deployment and use in automation pipelines

Consider additional enhancements:
- Add CI/CD pipeline configuration
- Create distribution package (wheel/sdist)
- Add pre-commit hooks for code quality
- Set up automated testing in CI

