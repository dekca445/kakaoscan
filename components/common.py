from datetime import datetime
from html import escape
import streamlit as st

from config.settings import ROOT
from components.content import web_education
from components.icons import icon, uri

ROUTES=["Beranda","Deteksi Buah","Edukasi Kakao","Riwayat Deteksi","Evaluasi Model","Tentang Kami"]


def go(route: str) -> None:
    st.session_state.route=route


def focus_on(target: str) -> None:
    """One-shot attention request, consumed after the page has rendered."""
    st.session_state.ui_focus_target=target


def brand_markup(light: bool = False) -> str:
    color="#F7F3EA" if light else "#315C3B"
    return f'<div class="brand">{icon("cacao",color,34)}<span>Kakao<span class="brand-light">Scan</span><small>COCOA INTELLIGENCE</small></span></div>'


def navigation() -> None:
    with st.container(key="navigation"):
        columns=st.columns([1.7,.8,1.05,1.05,1.2,1.1,1.05],gap="small",vertical_alignment="center")
        with columns[0],st.container(key="desktop_brand"):
            st.button("KakaoScan",key="brand_home",width="stretch",on_click=go,args=("Beranda",))
            st.html('<span class="brand-caption">COCOA INTELLIGENCE</span>')
        for column,route in zip(columns[1:],ROUTES):
            column.button(route,key="nav_"+route,type="primary" if st.session_state.route==route else "secondary",width="stretch",on_click=go,args=(route,))
    with st.container(key="mobile_navigation"):
        with st.container(key="mobile_brand"):
            st.button("KakaoScan",key="brand_home_mobile",on_click=go,args=("Beranda",))
            st.html('<span class="brand-caption">COCOA INTELLIGENCE</span>')
        with st.container(key="mobile_menu_trigger"):
            with st.popover("Menu",width="stretch"):
                with st.container(key="mobile_menu_items"):
                    for route in ROUTES:
                        st.button(route,key="mobile_nav_"+route,type="primary" if st.session_state.route==route else "secondary",width="stretch",on_click=go,args=(route,))


def section_title(eyebrow: str, title: str, description: str = "", *, index: str = "") -> None:
    st.html(f'<header class="page-heading"><div class="eyebrow">{escape(index)+" / &nbsp; " if index else ""}{escape(eyebrow)}</div><h1>{escape(title).replace(chr(10),"<br>")}</h1>{"<p>"+escape(description)+"</p>" if description else ""}</header>')


def small_title(eyebrow: str, title: str) -> None:
    from components.editorial import heading
    heading(eyebrow,title)


def education_details(label: str, compact: bool = False) -> None:
    item = web_education()[label]
    st.write(item["description"])
    if not compact:
        st.markdown("**Yang bisa diamati**")
        for text in item["signs"]:
            st.markdown("- " + text)
        st.markdown("**Yang perlu diperhatikan**" if label=="healthy" else "**Penyebab dan dampaknya**")
        st.write(item["cause"]+" "+item["impact"])
    st.markdown("**Langkah perawatan**")
    for text in item["actions"]:
        st.markdown("- " + text)
    if not compact:
        st.markdown("**Pencegahan**")
        for text in item["prevention"]:
            st.markdown("- " + text)


def footer() -> None:
    with st.container(key="site_footer"):
        left,middle,right=st.columns([1.9,1,1.3],gap="large")
        with left:
            st.html(brand_markup(light=True))
            st.html('<p class="footer-description">Kenali kondisi buah kakao dari foto.<br>Pahami gejala dan langkah perawatannya.</p>')
        with middle:
            st.html('<div class="footer-label">JELAJAHI</div>')
            for route in ["Beranda","Deteksi Buah","Edukasi Kakao"]:
                st.button(route,key="footer_"+route,on_click=go,args=(route,),width="stretch")
        with right:
            st.html('<div class="footer-label">PROYEK & PENELITIAN</div>')
            for route in ["Riwayat Deteksi","Evaluasi Model","Tentang Kami"]:
                st.button(route,key="footer_"+route,on_click=go,args=(route,),width="stretch")
        st.html(f'<div class="footer-bottom"><span>© {datetime.now().year} KakaoScan · Proyek UAS Deep Learning</span><span>MobileNetV2 &nbsp; / &nbsp; Support Vector Machine</span></div>')


def load_theme() -> None:
    css="\n".join((ROOT/"components"/name).read_text(encoding="utf-8") for name in ["style.css","interaction.css","usability.css"])
    css=css.replace("__BRAND_ICON__",uri("cacao")).replace("__UPLOAD_ICON__",uri("upload")).replace("__ARROW_ICON__",uri("arrow","#17291F"))
    st.html("<style>"+css+"</style>")
