from functools import lru_cache
from html import escape
from pathlib import Path
import mimetypes

import streamlit as st
from streamlit.runtime import get_instance

from components.icons import icon
from components.media import relative_media_url
from config.settings import ROOT, CLASSES, NAMES, COLORS, LIMITATION

CONDITIONS = {
    "healthy": {"en":"Healthy", "short":"Tampak sehat", "summary":"Permukaan buah tampak utuh, tanpa kerusakan yang jelas terlihat.", "index":"01"},
    "black_pod_rot": {"en":"Black Pod Rot", "short":"Gejala pembusukan", "summary":"Bercak cokelat gelap yang meluas pada kulit buah perlu diperiksa lebih lanjut.", "index":"02"},
    "pod_borer": {"en":"Pod Borer", "short":"Serangan penggerek", "summary":"Warna kulit tidak merata dan jejak gerekan dapat menandakan serangan hama.", "index":"03"},
}


@lru_cache(maxsize=64)
def _asset_bytes(path: str, modified: int) -> bytes:
    return Path(path).read_bytes()


def media_url(path: Path) -> str:
    mime=mimetypes.guess_type(path.name)[0] or "image/jpeg"
    return relative_media_url(get_instance().media_file_mgr.add(_asset_bytes(str(path),path.stat().st_mtime_ns),mime,"editorial-"+path.as_posix()))


def photo(path: Path, alt: str, *, kind: str = "", caption: str = "", parallax: bool = False) -> None:
    image_class="parallax-image" if parallax else ""
    st.html(f'<figure class="editorial-photo reveal {escape(kind)}"><div class="photo-frame"><img class="{image_class}" src="{escape(media_url(path),quote=True)}" alt="{escape(alt,quote=True)}" loading="lazy" decoding="async"></div>{"<figcaption>"+escape(caption)+"</figcaption>" if caption else ""}</figure>')


def heading(kicker: str, title: str, description: str = "", *, index: str = "", dark: bool = False) -> None:
    st.html(f'<div class="editorial-heading reveal {"on-dark" if dark else ""}"><div class="eyebrow">{escape(index)+" / &nbsp; " if index else ""}{escape(kicker)}</div><h2>{escape(title).replace(chr(10),"<br>")}</h2>{"<p>"+escape(description)+"</p>" if description else ""}</div>')


def note(title: str, text: str, *, symbol: str = "info") -> None:
    st.html(f'<aside class="editorial-note">{icon(symbol)}<div><strong>{escape(title)}</strong><p>{escape(text)}</p></div></aside>')


def model_note(*, has_result: bool) -> None:
    if has_result:
        st.html('<p class="care-note">Gunakan hasil ini sebagai panduan awal, lalu periksa buah secara langsung.</p>')
    else:
        st.html('<p class="care-note">Gunakan foto buah kakao yang jelas agar kondisinya lebih mudah dikenali.</p>')
    with st.expander("Tentang hasil ini" if has_result else "Tentang pemeriksaan foto"):
        st.write("KakaoScan membantu mengenali kondisi buah dari foto. Untuk memastikan kondisinya, lakukan pemeriksaan langsung atau tanyakan kepada penyuluh.")
        st.write("Aplikasi tetap memilih salah satu dari tiga kondisi, meski foto tidak berisi buah kakao. Karena itu, gunakan foto buah kakao yang jelas.")


def metric(value: str, label: str, detail: str = "", *, number: float | None = None, decimals: int = 0, suffix: str = "") -> str:
    numeric=f' data-countup="{number}" data-decimals="{decimals}" data-suffix="{escape(suffix,quote=True)}"' if number is not None else ""
    return f'<div class="editorial-stat reveal"><div class="stat-label">{escape(label)}</div><div class="stat-value"{numeric}>{escape(value)}</div>{"<div class=stat-detail>"+escape(detail)+"</div>" if detail else ""}</div>'


def open_condition(label: str) -> None:
    from components.common import go, focus_on
    st.session_state["education_detail"]=label
    go("Edukasi Kakao")
    focus_on("condition-detail")
