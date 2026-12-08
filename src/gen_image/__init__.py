"""Educational image generator (OpenAI + Google Gemini)."""

from importlib.metadata import version

# Read from the installed metadata so it cannot drift from pyproject.toml.
__version__ = version("gen-image")
