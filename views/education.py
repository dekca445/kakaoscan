from html import escape
import pandas as pd
import streamlit as st

from components.common import section_title, focus_on
from components.content import web_education
from components.editorial import media_url
from config.settings import CLASSES, NAMES, SAMPLE_DIR


def select_detail(label: str) -> None:
    st.session_state.education_detail=label
    focus_on("condition-detail")


def render() -> None:
    content=web_education()
    labels=["healthy","black_pod_rot","pod_borer"]
    current=st.session_state.get("education_detail","healthy")
    if current not in labels:
        current="healthy"
    st.session_state.education_detail=current
    section_title("PANDUAN KAKAO","Panduan kondisi kakao.","Pilih kondisi untuk melihat gejala dan cara merawat buah kakao.",index="03")

    with st.container(key="education_picker"):
        for column,label in zip(st.columns(3,gap="small"),labels):
            column.button(NAMES[label],key="learn_"+label,type="primary" if label==current else "secondary",width="stretch",on_click=select_detail,args=(label,))

    item=content[current]
    image=media_url(SAMPLE_DIR/f"{current}.jpg")
    st.html(f'<section class="guide-summary" id="condition-detail" data-condition="{current}" tabindex="-1" aria-label="Panduan {NAMES[current]}"><img src="{escape(image,quote=True)}" alt="Contoh {NAMES[current]}" decoding="async"><div><h2>{NAMES[current]}</h2><p>{escape(item["description"])}</p></div></section>')
    left,right=st.columns(2,gap="large")
    with left:
        st.html('<h3 class="guide-heading">Ciri yang bisa diamati</h3>')
        for line in item["signs"]:
            st.markdown("- "+line)
        context="Yang perlu diperhatikan" if current=="healthy" else "Penyebab dan dampaknya"
        st.html(f'<h3 class="guide-heading">{context}</h3>')
        st.write(item["cause"]+" "+item["impact"])
    with right:
        st.html('<h3 class="guide-heading">Langkah perawatan</h3>')
        for line in item["actions"]:
            st.markdown("- "+line)
        st.html('<h3 class="guide-heading">Pencegahan</h3>')
        for line in item["prevention"]:
            st.markdown("- "+line)

    st.html('<p class="guide-note">Cocokkan gejala di panduan ini dengan kondisi buah di kebun.</p>')
    with st.expander("Bandingkan tiga kondisi"):
        rows=[dict(Kondisi=NAMES[k],Ciri=" ".join(content[k]["signs"]),Perawatan=" ".join(content[k]["actions"])) for k in CLASSES]
        st.dataframe(pd.DataFrame(rows),hide_index=True,width="stretch")
    with st.expander("Tips mengambil foto"):
        st.markdown("- Gunakan cahaya merata dan pastikan foto tajam.\n- Tampilkan satu buah yang tidak tertutup daun atau pantulan plastik.\n- Ambil foto dari sisi lain jika ada bagian yang belum terlihat.")
