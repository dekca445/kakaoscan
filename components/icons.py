"""Consistent outline SVGs for product UI; no icon font or emoji dependency."""
from base64 import b64encode
from functools import lru_cache

PATHS = {
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-up": '<path d="M6 18 18 6M6 6h12v12"/>',
    "upload": '<path d="M12 16V3m-5 5 5-5 5 5M4 15v5a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-5"/>',
    "camera": '<path d="M8 5 9.5 3h5L16 5h4a1 1 0 0 1 1 1v13H3V6a1 1 0 0 1 1-1z"/><circle cx="12" cy="12" r="4"/>',
    "scan": '<path d="M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5M7 12h10"/>',
    "layers": '<path d="m12 3 10 6-10 6L2 9zm-9 11 9 5 9-5M3 18l9 5 9-5"/>',
    "chart": '<path d="M4 3v18h17M9 16v-5m5 5V7m5 9V4"/>',
    "check": '<path d="m5 12 4 4L19 6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "file": '<path d="M14 3H5v18h14V8zM14 3v5h5M8 12h8m-8 4h6"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
    "leaf": '<path d="M20 3C7 2 1 8 5 16c8 5 14-1 15-13ZM4 21 16 9"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10h.01"/>',
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
    "download": '<path d="M12 3v13m-5-5 5 5 5-5M4 17v4h16v-4"/>',
    "shield": '<path d="m12 3 8 3v6c0 4-4 7-8 9-4-2-8-5-8-9V6z"/><path d="m8 12 3 3 5-6"/>',
    "cacao": '<path d="M12 5C1 8 2 17 12 22 22 17 23 8 12 5ZM12 5C6 11 7 17 12 22M12 5c6 6 5 12 0 17M12 5V1m0 4c2-4 5-4 8-3-3 3-5 4-8 3Zm0 1v15"/>',
}


@lru_cache(maxsize=64)
def uri(name: str, color: str = "#315C3B") -> str:
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round">{PATHS[name]}</svg>'
    return "data:image/svg+xml;base64,"+b64encode(svg.encode()).decode()


def icon(name: str, color: str = "#315C3B", size: int = 24) -> str:
    return f'<img class="ui-icon" src="{uri(name,color)}" width="{size}" height="{size}" alt="" aria-hidden="true">'
