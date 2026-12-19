
from pathlib import Path
import streamlit as st


CSS_PATH = Path(__file__).resolve().parent / "theme.css"


def load_theme():

    try:
        css = CSS_PATH.read_text(encoding="utf-8")

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )

    except OSError:
        st.warning(
            "Custom theme could not be loaded. "
            "Using the default Streamlit theme."
        )
