from pathlib import Path
import streamlit as st

CSS_PATH = Path(__file__).resolve().parent / "theme.css"

def load_theme():
    try:
        st.html(f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>")
    except OSError:
        st.warning("Custom theme unavailable. Using the default theme.")
