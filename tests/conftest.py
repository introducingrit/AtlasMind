"""Offline unit tests do not require real Groq or Unsplash credentials."""
import os

os.environ.setdefault("GROQ_API_KEY", "local-unit-test-placeholder")
