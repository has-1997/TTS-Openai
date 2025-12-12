# TTS CLI - Text-to-Speech with OpenAI

A Python CLI tool that generates MP3 voice narration from text using OpenAI's Text-to-Speech API. This tool provides n8n workflow parity for quick audio generation in automation pipelines.

## Features

- ✅ Generate MP3 audio from text using OpenAI TTS API
- ✅ Command-line interface with flexible options
- ✅ Default values matching n8n workflow behavior exactly
- ✅ Comprehensive error handling and retry logic
- ✅ Structured logging for monitoring and debugging
- ✅ Full test coverage with pytest
- ✅ Type-safe with Pydantic validation

## Installation

### Prerequisites

- Python 3.12+
- `uv` package manager (recommended) or `pip`
- OpenAI API key

### Setup

1. **Install dependencies using `uv` (recommended):**
```bash
cd app
uv sync
# or
uv pip install -e .
```

**Or using `pip`:**
```bash
cd app
pip install -e .
```

2. **Set up environment variables:**

**Option 1: Using `.env` file (recommended)**
```bash
# Create .env file in the app/ directory
echo "OPENAI_API_KEY=sk-your-actual-api-key-here" > .env
```

**Option 2: Using environment variables**
```bash
# Windows (PowerShell)
$env:OPENAI_API_KEY="your-api-key-here"

# Linux/Mac
export OPENAI_API_KEY="your-api-key-here"
```

**Getting your API key:**
- Visit https://platform.openai.com/api-keys
- Create a new API key
- Copy it to your `.env` file or export it as an environment variable

**⚠️ Security Note:** The `.env` file is automatically ignored by git. Never commit your actual API key!

## Usage

### Basic Usage (Default Values - n8n Parity)

Generate audio with n8n default values (no arguments required):
```bash
python -m tts_cli
```

This will:
- Use default text: `"The quick brown fox jumped over the lazy dog."`
- Use voice: `"alloy"`
- Use model: `"tts-1"`
- Output to: `"speech.mp3"`

### Custom Text

```bash
python -m tts_cli --text "Hello, world!"
```

### From File

Read text from a file (preserves Unicode and newlines):
```bash
python -m tts_cli --text-file input.txt --out output.mp3
```

### Custom Voice and Model

```bash
python -m tts_cli --text "Hello" --voice echo --model tts-1-hd
```

### Verbose Logging

Enable verbose logging for debugging:
```bash
python -m tts_cli --text "Hello" --verbose
# or for debug level
python -m tts_cli --text "Hello" --debug
```

### Show Version

```bash
python -m tts_cli --version
```

### All Options

```bash
python -m tts_cli \
  --text "Your text here" \
  --text-file input.txt \
  --voice alloy \
  --model tts-1 \
  --out speech.mp3 \
  --format mp3 \
  --verbose
```

**Note:** `--text-file` overrides `--text` if both are provided.

## CLI Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--text` | `-t` | Input text for TTS generation | n8n default text |
| `--text-file` | `-f` | File containing input text (overrides `--text`) | None |
| `--voice` | `-v` | Voice to use | `alloy` |
| `--model` | `-m` | TTS model to use | `tts-1` |
| `--out` | `-o` | Output file path | `speech.mp3` |
| `--format` | | Audio format | `mp3` |
| `--verbose` | | Enable verbose logging (INFO level) | False |
| `--debug` | | Enable debug logging (DEBUG level) | False |
| `--version` | | Show version and exit | False |
| `--help` | `-h` | Show help message | False |

### Supported Voices
`alloy`, `ash`, `ballad`, `coral`, `echo`, `sage`, `shimmer`, `verse`, `marin`, `cedar`

### Supported Models
`tts-1`, `tts-1-hd`, `gpt-4o-mini-tts`

### Supported Formats
`mp3`, `opus`, `aac`, `flac`, `wav`, `pcm`

## Exit Codes

The CLI returns specific exit codes for scripting and automation:

- **`0`** - Success: Audio file generated successfully
- **`2`** - Validation/config errors: Missing API key, invalid voice/model, empty text, file errors
- **`3`** - OpenAI/API errors (non-retryable): Authentication errors (401/403), invalid requests (400)
- **`4`** - Transient failures after retries: Rate limits (429), server errors (5xx), network timeouts

## Examples

### Example 1: Default Usage
```bash
# Uses n8n defaults, creates speech.mp3
python -m tts_cli
```

### Example 2: Custom Text
```bash
python -m tts_cli --text "Welcome to the future of text-to-speech!"
```

### Example 3: Read from File
```bash
# Create input file
echo "This text will be converted to speech." > input.txt

# Generate audio
python -m tts_cli --text-file input.txt --out output.mp3
```

### Example 4: High-Quality Output
```bash
python -m tts_cli \
  --text "High quality audio generation" \
  --voice echo \
  --model tts-1-hd \
  --out high_quality.mp3
```

### Example 5: Unicode and Special Characters
```bash
# File with Unicode
echo "Hello 🌍! Café naïve 中文" > unicode.txt
python -m tts_cli --text-file unicode.txt
```

## Development

### Project Structure

```
app/
├── tts_cli/              # Main package
│   ├── __init__.py       # Package exports
│   ├── __main__.py       # CLI entry point
│   ├── settings.py       # Configuration management (pydantic-settings)
│   ├── schemas.py        # Data models & validation (Pydantic)
│   ├── logging.py        # Structured logging configuration
│   ├── tts.py            # OpenAI TTS service layer
│   └── cli.py            # CLI interface (Typer)
├── tests/                # Test suite
│   ├── conftest.py       # Pytest fixtures
│   ├── test_settings.py  # Settings module tests
│   ├── test_schemas.py   # Schemas module tests
│   ├── test_tts.py       # TTS service tests
│   ├── test_cli.py       # CLI integration tests
│   ├── test_edge_cases.py # Edge case tests
│   └── test_parity.py    # PRD parity validation tests
├── pyproject.toml        # Project configuration
└── README.md              # This file
```

### Running Tests

```bash
# Run all tests
uv run pytest tests/

# Run with coverage
uv run pytest tests/ --cov=tts_cli --cov-report=html

# Run specific test file
uv run pytest tests/test_cli.py

# Run with verbose output
uv run pytest tests/ -v

# Run only parity tests
uv run pytest tests/ -m parity
```

### Code Quality

```bash
# Format code
uv run black tts_cli/ tests/

# Lint code
uv run ruff check tts_cli/ tests/

# Type checking (if mypy is installed)
uv run mypy tts_cli/
```

## Error Handling

The CLI provides comprehensive error handling:

- **Validation Errors**: Input validation happens before API calls (empty text, invalid voice/model, text too long)
- **Authentication Errors**: Invalid or missing API key (fail fast, no retry)
- **Rate Limiting**: Automatic retry with exponential backoff (client handles up to 2 retries)
- **Network Errors**: Automatic retry for transient failures (timeouts, connection errors)
- **Server Errors**: Automatic retry for 5xx errors

All errors are logged to stderr with appropriate categories and HTTP status codes.

## Logging

Logging is configured to write to stderr (separate from stdout output):

- **Default**: Only warnings and errors are shown
- **`--verbose`**: Shows INFO level logs (request details, success messages)
- **`--debug`**: Shows DEBUG level logs (detailed debugging information)

Example log output:
```
2025-12-12 15:42:33 [INFO] tts_cli: Starting TTS request
2025-12-12 15:42:33 [INFO] tts_cli: TTS request: model=tts-1, voice=alloy, input_length=11 chars
2025-12-12 15:42:33 [INFO] tts_cli: TTS request completed successfully
2025-12-12 15:42:33 [INFO] tts_cli: Generated audio: speech.mp3 (1024 bytes, 123.50ms)
```

## Limitations

- Maximum input text length: **4096 characters** (OpenAI API limit)
- Input text longer than 3500 characters will log a warning
- File reading preserves Unicode and newlines exactly (UTF-8 encoding)

## Troubleshooting

### "OPENAI_API_KEY is required"
- Ensure you have set `OPENAI_API_KEY` in your `.env` file or environment variables
- Check that the `.env` file is in the `app/` directory
- Verify the API key is valid and not expired

### "Invalid voice" or "Invalid model"
- Check that you're using a supported voice/model (see CLI Options section)
- Voice names are case-insensitive
- Supported voices: `alloy`, `ash`, `ballad`, `coral`, `echo`, `sage`, `shimmer`, `verse`, `marin`, `cedar`
- Supported models: `tts-1`, `tts-1-hd`, `gpt-4o-mini-tts`

### "Input text exceeds 4096 character limit"
- Reduce the input text length to 4096 characters or less
- Split long text into multiple files and generate multiple audio files
- Use `--text-file` for large text files

### Permission errors when writing output
- Check that you have write permissions for the output directory
- Ensure the output path is valid and accessible
- Try using an absolute path: `--out /path/to/output.mp3`

## License

See project root for license information.

## References

- [OpenAI Text-to-Speech API Documentation](https://platform.openai.com/docs/api-reference/audio)
- [PRD Documentation](../PRD.md)
- [Implementation Plan](../plan/)
- [OpenAI API Keys](https://platform.openai.com/api-keys)

