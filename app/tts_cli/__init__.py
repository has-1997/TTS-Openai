"""Text-to-Speech CLI tool using OpenAI TTS API.

A Python CLI tool that generates MP3 voice narration from text using OpenAI's
Text-to-Speech API, providing n8n workflow parity for automation pipelines.
"""

from tts_cli.settings import settings, get_settings

__version__ = "0.1.0"
__author__ = "TTS-Openai Project"

__all__ = ["settings", "get_settings"]

