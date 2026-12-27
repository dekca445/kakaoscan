"""Resolve custom HTML media inside the app, including Community Cloud's frame."""
import streamlit as st


def relative_media_url(url: str) -> str:
    # Native Streamlit widgets add their frontend base path automatically;
    # custom HTML must use a URL relative to the document instead of the origin.
    path = url.lstrip("/")
    base = st.get_option("server.baseUrlPath").strip("/")
    if base and path.startswith(base + "/"):
        path = path[len(base) + 1:]
    return path
