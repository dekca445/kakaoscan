"""Local video served through Streamlit's media manager, never embedded as base64."""
from html import escape
from pathlib import Path

import streamlit as st
from streamlit.runtime import get_instance
from components.media import relative_media_url


def render_background(path: Path, desktop_path: Path | None = None) -> None:
    # This is the same media manager used by st.video. Call on each rerun to
    # retain the session reference; the content-addressed URL is reused.
    url = relative_media_url(get_instance().media_file_mgr.add(str(path), "video/mp4", "kakaoscan-hero"))
    desktop_source = ""
    if desktop_path is not None:
        desktop_url = relative_media_url(get_instance().media_file_mgr.add(str(desktop_path), "video/mp4", "kakaoscan-hero-desktop"))
        desktop_source = f'<source src="{escape(desktop_url, quote=True)}" type="video/mp4" media="(min-width: 1024px)">'
    st.html(f'''<video id="kakaoscan-hero-video" class="hero-video" muted loop playsinline
        preload="none" poster="app/static/hero-poster.jpg" aria-hidden="true"
        disablepictureinpicture>{desktop_source}<source src="{escape(url, quote=True)}" type="video/mp4"></video>''')
