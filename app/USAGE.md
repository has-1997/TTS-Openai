# Quick Usage Guide

## Prerequisites

1. **Set your OpenAI API key** in `.env` file:
   ```bash
   cd app
   echo "OPENAI_API_KEY=sk-your-actual-key-here" > .env
   ```

2. **Install the package** (if not already installed):
   ```bash
   uv pip install -e .
   ```

## Basic Usage

### 1. Default Usage (n8n Parity)

Generate audio with default values (no arguments needed):
```bash
python -m tts_cli
```

This creates `speech.mp3` with:
- Text: "The quick brown fox jumped over the lazy dog."
- Voice: "alloy"
- Model: "tts-1"

### 2. Custom Text

```bash
python -m tts_cli --text "Hello, this is a test"
```

### 3. Read from File

```bash
# Create a text file
echo "This text will be converted to speech." > input.txt

# Generate audio
python -m tts_cli --text-file input.txt --out output.mp3
```

### 4. Custom Voice and Model

```bash
python -m tts_cli \
  --text "High quality audio" \
  --voice echo \
  --model tts-1-hd \
  --out high_quality.mp3
```

### 5. All Options

```bash
python -m tts_cli \
  --text "Your text here" \
  --voice alloy \
  --model tts-1 \
  --out custom_output.mp3 \
  --verbose
```

## Common Use Cases

### Use Case 1: Quick Audio Generation
```bash
# Simplest usage - uses all defaults
python -m tts_cli
# Output: speech.mp3
```

### Use Case 2: Generate from Text File
```bash
# Read from file, save to custom location
python -m tts_cli --text-file script.txt --out audio/script.mp3
```

### Use Case 3: High-Quality Output
```bash
# Use HD model for better quality
python -m tts_cli \
  --text "Important announcement" \
  --model tts-1-hd \
  --voice echo
```

### Use Case 4: Batch Processing (Script)
```bash
#!/bin/bash
# Process multiple text files
for file in scripts/*.txt; do
    python -m tts_cli \
      --text-file "$file" \
      --out "audio/$(basename "$file" .txt).mp3"
done
```

### Use Case 5: With Verbose Logging
```bash
# See detailed logs
python -m tts_cli --text "Test" --verbose
```

## Exit Codes for Scripting

The CLI returns specific exit codes you can use in scripts:

```bash
python -m tts_cli --text "Hello"
exit_code=$?

if [ $exit_code -eq 0 ]; then
    echo "Success!"
elif [ $exit_code -eq 2 ]; then
    echo "Validation error"
elif [ $exit_code -eq 3 ]; then
    echo "API error"
elif [ $exit_code -eq 4 ]; then
    echo "Retry exhausted"
fi
```

## Troubleshooting

### "OPENAI_API_KEY is required"
- Check that `.env` file exists in `app/` directory
- Verify the API key is set: `cat .env`
- Or export it: `export OPENAI_API_KEY="sk-..."`

### "Invalid voice" or "Invalid model"
- Check supported values: `python -m tts_cli --help`
- Voice names are case-insensitive
- Supported voices: `alloy`, `ash`, `ballad`, `coral`, `echo`, `sage`, `shimmer`, `verse`, `marin`, `cedar`
- Supported models: `tts-1`, `tts-1-hd`, `gpt-4o-mini-tts`

### "Input text exceeds 4096 character limit"
- Reduce text to 4096 characters or less
- Split long text into multiple files
- Use `--text-file` for large files

## Examples

### Example 1: Simple Usage
```bash
$ python -m tts_cli
Generated: speech.mp3 (24567 bytes)
```

### Example 2: Custom Text
```bash
$ python -m tts_cli --text "Welcome to the future"
Generated: speech.mp3 (18923 bytes)
```

### Example 3: From File with Custom Output
```bash
$ python -m tts_cli --text-file welcome.txt --out welcome.mp3
Generated: welcome.mp3 (31245 bytes)
```

### Example 4: With Verbose Logging
```bash
$ python -m tts_cli --text "Test" --verbose
2025-12-12 15:42:33 [INFO] tts_cli: Starting TTS request
2025-12-12 15:42:33 [INFO] tts_cli: TTS request: model=tts-1, voice=alloy, input_length=4 chars
2025-12-12 15:42:33 [INFO] tts_cli: TTS request completed successfully
2025-12-12 15:42:33 [INFO] tts_cli: Generated audio: speech.mp3 (1024 bytes, 123.50ms)
Generated: speech.mp3 (1024 bytes)
```

## Getting Help

```bash
# Show all options
python -m tts_cli --help

# Show version
python -m tts_cli --version
```

