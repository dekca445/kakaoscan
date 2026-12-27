from html.parser import HTMLParser
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urljoin

from components import media, video_background


def test_custom_media_resolves_at_local_root_cloud_proxy_and_configured_base(monkeypatch):
    cases = [
        ("", "/media/photo.jpg", "http://localhost:8501/", "http://localhost:8501/media/photo.jpg"),
        ("", "/media/photo.jpg", "https://example.streamlit.app/~/+/", "https://example.streamlit.app/~/+/media/photo.jpg"),
        ("kakao", "/kakao/media/photo.jpg", "https://example.org/kakao/", "https://example.org/kakao/media/photo.jpg"),
    ]
    for base, supplied, document, expected in cases:
        monkeypatch.setattr(media.st, "get_option", lambda name: base)
        assert urljoin(document, media.relative_media_url(supplied)) == expected


def test_video_poster_and_both_sources_use_the_cloud_app_path(monkeypatch):
    rendered = []
    monkeypatch.setattr(media.st, "get_option", lambda name: "")
    manager = SimpleNamespace(add=lambda path, mime, name: "/media/" + Path(path).name)
    monkeypatch.setattr(video_background, "get_instance", lambda: SimpleNamespace(media_file_mgr=manager))
    monkeypatch.setattr(video_background.st, "html", rendered.append)
    video_background.render_background(Path("mobile.mp4"), Path("desktop.mp4"))

    class MediaHTML(HTMLParser):
        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if tag == "video":
                self.poster = attrs["poster"]
            elif tag == "source":
                self.sources.append(attrs["src"])

    html = MediaHTML()
    html.sources = []
    html.feed(rendered[0])
    document = "https://example.streamlit.app/~/+/"
    assert urljoin(document, html.poster) == document + "app/static/hero-poster.jpg"
    assert [urljoin(document, source) for source in html.sources] == [document + "media/desktop.mp4", document + "media/mobile.mp4"]
