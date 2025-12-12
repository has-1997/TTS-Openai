# PRD: Python CLI Migration for "Text to Speech (OpenAI)"

## 1) Executive Summary

**Business purpose:** Generate an MP3 voice narration from a text string using OpenAI Text-to-Speech, for quick audio generation in automation pipelines.

### Workflow behavior (n8n parity)

- **Trigger:** manual run → in Python, CLI invocation
- **Set defaults:**
  - `input_text = "The quick brown fox jumped over the lazy dog."`
  - `voice = "alloy"`
- **Call OpenAI TTS endpoint** `POST /v1/audio/speech` with:
  - `model = "tts-1"`
  - `input = input_text`
  - `voice = voice`
- **Receive binary MP3 output**

OpenAI's API specifies max input length 4096 characters and lists supported voices/models. See [OpenAI Platform](https://platform.openai.com/docs/api-reference/audio).

## 2) Workflow Architecture

### n8n nodes → Python CLI mapping

| n8n Node | n8n Type | Python CLI Equivalent | Notes |
|----------|----------|----------------------|-------|
| When clicking "Test workflow" | manualTrigger | `python -m tts_cli ...` | CLI run = trigger |
| Set input text and TTS voice | set | Load CLI args → build request object | Defaults must match n8n |
| Send HTTP Request to OpenAI's TTS Endpoint | httpRequest | OpenAI SDK call (or raw HTTP) | Must hit same endpoint/payload |

### Control flow (linear)

```
CLI entrypoint → build payload → call TTS → write MP3 → exit code
```

## 3) Functional Requirements

### FR-1: CLI Trigger (Manual Trigger parity)

**Command:** `tts` (or `python -m tts_cli`)

**Default behavior (no args):** must produce audio using n8n defaults.

**CLI options** (must not change defaults unless provided):

- `--text TEXT` (string)
- `--text-file PATH` (optional; overrides `--text` if set)
- `--voice VOICE` (default: `alloy`)
- `--model MODEL` (default: `tts-1`)
- `--out PATH` (default: `speech.mp3`)
- `--format FORMAT` (default: `mp3`, keep optional even if n8n doesn't set it; only used if passed)

Supported voices/models per [OpenAI reference](https://platform.openai.com/docs/api-reference/audio).

### FR-2: Input Object Construction (Set node parity)

**Input schema (internal):**

```json
{
  "input_text": "string",
  "voice": "string",
  "model": "string"
}
```

**Defaults (exact match):**

- `input_text`: `"The quick brown fox jumped over the lazy dog."`
- `voice`: `"alloy"`
- `model`: `"tts-1"`

**Validation:**

- `input_text` required, non-empty
- length ≤ 4096 characters ([OpenAI Platform](https://platform.openai.com/docs/api-reference/audio))
- `voice` must be one of OpenAI supported voices (includes `alloy`). See [OpenAI Platform](https://platform.openai.com/docs/api-reference/audio)

**Note:** the n8n sticky note mentions "tokens 4,000", but the OpenAI spec is 4096 characters; the Python implementation should enforce the spec and log a warning if input is close to the limit. See [OpenAI Platform](https://platform.openai.com/docs/api-reference/audio).

### FR-3: OpenAI TTS Request (HTTP Request node parity)

**Implementation:** Use OpenAI Python SDK (`openai` package)

**Client initialization:**
```python
from openai import OpenAI
client = OpenAI(api_key=settings.openai_api_key)
# Or: client = OpenAI()  # Automatically reads OPENAI_API_KEY from environment
```

**API call:**
```python
response = client.audio.speech.create(
    input=input_text,
    model=model,
    voice=voice,
    response_format="mp3"  # Optional, defaults to mp3
)
# Returns: HttpxBinaryResponseContent (binary audio data)
```

**Reference implementation:**
- Client class: `openai._client.OpenAI` (see `app/.venv/Lib/site-packages/openai/_client.py`)
- Speech API: `openai.resources.audio.speech.Speech.create()` (see `app/.venv/Lib/site-packages/openai/resources/audio/speech.py`)
- Audio resource: `openai.resources.audio.Audio` (see `app/.venv/Lib/site-packages/openai/resources/audio/audio.py`)
- Access pattern: `client.audio.speech.create(...)`

**Request parameters** (must match n8n):
- `input`: text string (max 4096 characters)
- `model`: `"tts-1"`, `"tts-1-hd"`, or `"gpt-4o-mini-tts"`
- `voice`: one of `alloy`, `ash`, `ballad`, `coral`, `echo`, `sage`, `shimmer`, `verse`, `marin`, `cedar`
- `response_format`: `"mp3"` (default), `"opus"`, `"aac"`, `"flac"`, `"wav"`, or `"pcm"`

**Auth:**
- Client automatically reads `OPENAI_API_KEY` from environment if not provided
- Client automatically sends `Authorization: Bearer <key>` header

**Response:**
- Returns `HttpxBinaryResponseContent` (binary audio data)
- Can be accessed as bytes: `response.content` or `bytes(response)`

### FR-4: Output Handling

- **Default output:** write binary to `speech.mp3`
- **Also return:** print the final path + file size to stdout (useful for scripting)

**Exit codes:**

- `0` - success
- `2` - validation/config errors (missing key, invalid voice, empty text)
- `3` - OpenAI/API errors (non-retryable)
- `4` - transient failures after retries (timeouts/5xx/429 exhausted)

### FR-5: Error Handling + Retries

**OpenAI SDK Exception Hierarchy:**
- `OpenAIError` (base exception, see `openai._exceptions.OpenAIError`)
- `APIError` (base for API errors, see `openai._exceptions.APIError`)
- `BadRequestError` (400, see `openai._exceptions.BadRequestError`)
- `AuthenticationError` (401, see `openai._exceptions.AuthenticationError`)
- `PermissionDeniedError` (403, see `openai._exceptions.PermissionDeniedError`)
- `RateLimitError` (429, see `openai._exceptions.RateLimitError`)
- `InternalServerError` (5xx, see `openai._exceptions.InternalServerError`)
- `APIConnectionError` (network errors, see `openai._exceptions.APIConnectionError`)
- `APITimeoutError` (timeouts, see `openai._exceptions.APITimeoutError`)

**Built-in Retry Behavior:**
The OpenAI client has automatic retry logic (see `openai._base_client.SyncAPIClient._should_retry`):
- **Default retries:** `DEFAULT_MAX_RETRIES = 2` (see `openai._constants.DEFAULT_MAX_RETRIES`)
- **Exponential backoff:** `INITIAL_RETRY_DELAY = 0.5s`, `MAX_RETRY_DELAY = 8.0s` (see `openai._constants`)
- **Automatic retry on:** 408 (timeout), 409 (conflict), 429 (rate limit), 500+ (server errors)
- **No retry on:** 400 (bad request), 401 (auth), 403 (permission), 404 (not found)

**Handle:**

- Missing/invalid API key: Client raises `OpenAIError` during initialization (fail fast)
- `400` validation errors: `BadRequestError` - no retry (fail fast)
- `401/403` auth errors: `AuthenticationError`/`PermissionDeniedError` - no retry (fail fast)
- `429` rate limit: `RateLimitError` - automatically retried by client with backoff (respects `Retry-After` header)
- `5xx` server errors: `InternalServerError` - automatically retried by client
- Network timeouts: `APITimeoutError`/`APIConnectionError` - automatically retried by client

**Note:** The client's built-in retry logic may be sufficient. Additional retry logic with `tenacity` can be added for custom retry strategies or to extend retry behavior beyond the default 2 retries.

## 4) Technical Requirements (Python)

### Recommended packages (modern, maintained)

- **OpenAI official SDK** (`openai`) — typed, sync/async, built on httpx. See [GitHub](https://github.com/openai/openai-python)
  - **Client initialization:** `OpenAI(api_key=...)` automatically reads from `OPENAI_API_KEY` environment variable if not provided (see `openai._client.OpenAI.__init__`)
  - **API access:** `client.audio.speech.create(input=..., model=..., voice=..., response_format=...)` (see `openai.resources.audio.speech.Speech.create`)
  - **Return type:** `HttpxBinaryResponseContent` (binary response, see `openai._legacy_response.HttpxBinaryResponseContent`)
  - **Built-in retries:** Client has automatic retry logic with `DEFAULT_MAX_RETRIES = 2`, exponential backoff (`INITIAL_RETRY_DELAY = 0.5s`, `MAX_RETRY_DELAY = 8.0s`), and automatic retry on 429, 408, 409, 500+ status codes (see `openai._base_client.SyncAPIClient._should_retry`)
  - **Supported voices:** `alloy`, `ash`, `ballad`, `coral`, `echo`, `sage`, `shimmer`, `verse`, `marin`, `cedar` (see `openai.resources.audio.speech.Speech.create` type hints)
  - **Supported models:** `tts-1`, `tts-1-hd`, `gpt-4o-mini-tts` (see `openai.types.audio.speech_model.SpeechModel`)
  - **Response formats:** `mp3`, `opus`, `aac`, `flac`, `wav`, `pcm` (see `openai.resources.audio.speech.Speech.create`)
  - **Max input length:** 4096 characters (confirmed in `openai.resources.audio.speech.Speech.create` docstring)
- **Typer** for CLI UX (type-hint based; built on Click). See [Typer](https://typer.tiangolo.com/)
- **pydantic-settings** for environment/config management. See [Pydantic](https://docs.pydantic.dev/latest/usage/settings/)
- **tenacity** for additional retry logic (optional, since OpenAI client has built-in retries, but useful for custom retry strategies)

### Implementation approach (modules)

- `settings.py` → loads `OPENAI_API_KEY`, default model/voice/output
- `schemas.py` → typed request model (pydantic)
- `tts.py` → `generate_speech_bytes(request) -> bytes` (OpenAI call)
- `cli.py` → Typer app: parse args → validate → call `tts.py` → write file → exit code
- `logging.py` → structured logging configuration

### Logging requirements

**Log:**

- model, voice, input length
- request duration
- output bytes written
- error category + HTTP status (if available)

## 5) Data Flow Diagram

```
CLI Args / Defaults
   |
   v
Validated Request Object
{model:"tts-1", input_text:"...", voice:"alloy"}
   |
   v
OpenAI API Call
POST /v1/audio/speech
Authorization: Bearer $OPENAI_API_KEY
   |
   v
Binary MP3 Bytes
   |
   v
Write to disk -> speech.mp3 (or --out)
```

Matches the n8n node connections and the binary MP3 output expectation.

## 6) Dependencies & Integrations

### OpenAI Audio API

- **Endpoint:** `POST /v1/audio/speech` - See [OpenAI Platform](https://platform.openai.com/docs/api-reference/audio)
- **Voices:** `alloy`, `ash`, `ballad`, `coral`, `echo`, `sage`, `shimmer`, `verse`, `marin`, `cedar` (see `openai.resources.audio.speech.Speech.create` type hints in `app/.venv/Lib/site-packages/openai/resources/audio/speech.py:54`)
- **Models:** `tts-1`, `tts-1-hd`, `gpt-4o-mini-tts` (workflow uses `tts-1`, see `openai.types.audio.speech_model.SpeechModel`)
- **Credential:** `OPENAI_API_KEY` env var (required)

## 7) Success Criteria (Parity Tests)

A Python dev should confirm parity by:

1. Running with no args creates an MP3 using the exact default text + `alloy` + `tts-1`
2. Request hits `https://api.openai.com/v1/audio/speech` with the same fields
3. Output is non-empty binary MP3 written to the expected path
4. Invalid input (>4096 chars) fails before the API call. See [OpenAI Platform](https://platform.openai.com/docs/api-reference/audio)

## 8) Edge Cases & Special Handling

- `--text-file` includes Unicode/newlines → preserve exactly (don't strip unless user opts in)
- Very long text near 4096 chars → warn + fail if exceeds
- Output path not writable → exit code 2 with clear message
- API returns JSON error payload instead of audio → parse and surface error text
- Rate limiting → backoff + retry
