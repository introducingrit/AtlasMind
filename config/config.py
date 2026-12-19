
import os

from pathlib import Path

import streamlit as st

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def get_config_value(name, default=""):

    value = os.getenv(name)

    if value:
        return value

    try:

        return st.secrets.get(name, default)

    except (FileNotFoundError, KeyError):

        return default


GROQ_API_KEY = get_config_value(
    "GROQ_API_KEY"
)

UNSPLASH_ACCESS_KEY = get_config_value(
    "UNSPLASH_ACCESS_KEY"
)


if not GROQ_API_KEY:

    raise RuntimeError(
        "GROQ_API_KEY is not configured."
    )
PUBLIC_DEMO = (
    str(get_config_value("PUBLIC_DEMO", "false"))
    .strip()
    .lower()
    == "true"
)