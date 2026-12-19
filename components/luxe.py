"""Shared visual tokens for Obsidian Luxe."""
from html import escape
from urllib.parse import urlsplit
import streamlit as st

PALETTE = ["#D4B483", "#659B83", "#A77B50", "#9BAE9C",
           "#B58C81", "#58736A", "#E1D5BD"]


def valid_photo_url(image):
    if not image:
        return None
    raw = str(image.get("url", ""))
    try:
        parsed = urlsplit(raw)
        if parsed.scheme == "https" and parsed.hostname == "images.unsplash.com" and not any(ch in raw for ch in ('"', "'", "\\", "<", ">", "\n", "\r")):
            return raw
    except ValueError:
        pass
    return None


def photo_background(image, *, hero=False):
    """Only accept HTTPS Unsplash image URLs in the inline background."""
    dark = (
        "linear-gradient(90deg,rgba(9,11,10,.94),rgba(9,11,10,.20))"
        if hero else
        "linear-gradient(0deg,rgba(9,11,10,.98),rgba(9,11,10,.06) 80%)"
    )
    fallback = "radial-gradient(ellipse at 80% 20%,#305245,#131A16 60%,#121411)"
    raw = valid_photo_url(image)
    if raw:
        return f"{dark},url('{escape(raw, quote=True)}'),{fallback}"
    return f"{dark},{fallback}"


def photo_credit(image):
    if image and image.get("source") == "Unsplash":
        st.caption(
            f"Photo by [{image['photographer']}]({image['photographer_url']}) "
            f"on [Unsplash]({image['source_url']})"
        )


def page_heading(title, subtitle):
    st.html(
        f'<header class="luxe-page"><h1>{escape(title)}</h1>'
        f'<p>{escape(subtitle)}</p></header>'
    )


def style_chart(fig):
    """Match Plotly charts to the app rather than Plotly's blue-black theme."""
    fig.update_layout(
        font={"family": "Manrope, Arial, sans-serif", "color": "#E7DED0", "size": 12},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        title_font={"color": "#F5EFE6", "size": 18},
        legend={"bgcolor": "rgba(0,0,0,0)"},
        margin={"l": 20, "r": 15, "t": 60, "b": 35},
    )
    fig.update_xaxes(gridcolor="#303832", linecolor="#40463E")
    fig.update_yaxes(gridcolor="#303832", linecolor="#40463E")
    return fig
