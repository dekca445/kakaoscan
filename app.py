"""KakaoScan entry point: streamlit run app.py."""
import os
os.environ.setdefault("OMP_NUM_THREADS","2")
os.environ.setdefault("OPENBLAS_NUM_THREADS","2")

import logging
import streamlit as st

from components.common import load_theme, navigation, footer
from components.motion import activate_motion
from config.settings import ROOT
from services.history import initialize
from views import home, detection, education, history, evaluation, about

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(name)s: %(message)s")
st.set_page_config(page_title="KakaoScan · Cocoa Intelligence",page_icon=str(ROOT/"static/brand.svg"),layout="wide",initial_sidebar_state="collapsed")
initialize(st.session_state)
load_theme()
pages={"Beranda":home.render,"Deteksi Buah":detection.render,"Edukasi Kakao":education.render,
       "Riwayat Deteksi":history.render,"Evaluasi Model":evaluation.render,"Tentang Kami":about.render}
with st.container(key="site_shell"):
    navigation()
    with st.container(key="page_content"):
        try:
            pages[st.session_state.route]()
        except Exception:
            logging.exception("Halaman KakaoScan gagal dirender")
            st.error("Halaman belum dapat ditampilkan. Coba pilih menu lain atau muat ulang halaman.")
    activate_motion(st.session_state.route)
    footer()
