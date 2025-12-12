"""CLI entry point for tts_cli package.

Enables execution via: python -m tts_cli
"""

try:
    from tts_cli.cli import app

    if __name__ == "__main__":
        app()
except ImportError:
    # CLI not yet implemented (Phase 06)
    print("CLI interface not yet implemented. Please complete Phase 06.")
    print("For now, you can import and use the package modules directly.")
    exit(1)

