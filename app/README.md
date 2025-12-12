# TTS CLI - Text-to-Speech with OpenAI

A Python CLI tool that generates MP3 voice narration from text using OpenAI's Text-to-Speech API. This tool provides n8n workflow parity for quick audio generation in automation pipelines.

## Features

- Generate MP3 audio from text using OpenAI TTS API
- Command-line interface with flexible options
- Default values matching n8n workflow behavior
- Comprehensive error handling and retry logic
- Structured logging for monitoring and debugging

## Installation

### Prerequisites

- Python 3.9+
- `uv` package manager
- OpenAI API key

### Setup

1. Install dependencies:
```bash
cd app
uv sync
# or
uv pip install -e .
```

2. Set up environment variables:

**Option 1: Using `.env` file (recommended)**
```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-your-actual-api-key-here
```

**Option 2: Using environment variables**
```bash
export OPENAI_API_KEY="your-api-key-here"
```

**Getting your API key:**
- Visit https://platform.openai.com/api-keys
- Create a new API key
- Copy it to your `.env` file or export it as an environment variable

**Note:** The `.env` file is automatically ignored by git (see `.gitignore`). Never commit your actual API key!

## Usage

### Basic Usage (Default Values)

Generate audio with n8n default values:
```bash
python -m tts_cli
```

This will:
- Use default text: "The quick brown fox jumped over the lazy dog."
- Use voice: "alloy"
- Use model: "tts-1"
- Output to: "speech.mp3"

### Custom Text

```bash
python -m tts_cli --text "Hello, world!"
```

### From File

```bash
python -m tts_cli --text-file input.txt --out output.mp3
```

### Custom Voice and Model

```bash
python -m tts_cli --text "Hello" --voice nova --model tts-1-hd
```

### All Options

```bash
python -m tts_cli \
  --text "Your text here" \
  --text-file input.txt \
  --voice alloy \
  --model tts-1 \
  --out speech.mp3 \
  --format mp3
```

## CLI Options

- `--text TEXT`: Input text for TTS (string)
- `--text-file PATH`: File containing input text (overrides `--text` if set)
- `--voice VOICE`: Voice to use (default: `alloy`)
  - Supported: `alloy`, `ash`, `ballad`, `coral`, `echo`, `sage`, `shimmer`, `verse`, `marin`, `cedar`
- `--model MODEL`: Model to use (default: `tts-1`)
  - Supported: `tts-1`, `tts-1-hd`, `gpt-4o-mini-tts`
- `--out PATH`: Output file path (default: `speech.mp3`)
- `--format FORMAT`: Audio format (default: `mp3`)
  - Supported: `mp3`, `opus`, `aac`, `flac`, `wav`, `pcm`

## Exit Codes

- `0` - Success
- `2` - Validation/config errors (missing key, invalid voice, empty text)
- `3` - OpenAI/API errors (non-retryable)
- `4` - Transient failures after retries (timeouts/5xx/429 exhausted)

## Development

### Project Structure

```
app/
├── tts_cli/          # Main package
│   ├── __init__.py
│   ├── __main__.py
│   ├── settings.py   # Configuration management
│   ├── schemas.py    # Data models & validation
│   ├── logging.py    # Logging configuration
│   ├── tts.py        # OpenAI TTS service
│   └── cli.py        # CLI interface
├── tests/            # Test suite
└── README.md         # This file
```

### Running Tests

```bash
pytest app/tests/
```

## License

See project root for license information.

## References

- [OpenAI Text-to-Speech API](https://platform.openai.com/docs/api-reference/audio)
- [PRD Documentation](../PRD.md)
- [Implementation Plan](../plan/)

