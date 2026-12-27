from collections import Counter
from datetime import datetime
from html import escape
import pandas as pd
import streamlit as st
from streamlit.runtime import get_instance

from components.common import section_title, go, focus_on
from components.editorial import metric
from components.content import SOURCE_NAMES
from components.icons import icon
from components.media import relative_media_url
from config.settings import CLASSES, NAMES, COLORS
from services.history import remove_result, clear_history
from services.reports import results_csv
from views.detection import render_result

TOOLS_THRESHOLD=6


def open_record(record_id: str) -> None:
    st.session_state.history_detail_id=record_id
    focus_on("analysis-result")


def record_details(record: dict, *, single: bool = False) -> None:
    with st.container(key="history_detail"):
        if single:
            photo,result=st.columns([1,1.2],gap="large")
            with photo:
                st.image(record["preview"],width="stretch")
            with result:
                render_result(record)
                st.button("Hapus pemeriksaan ini",key="delete_selected_record",on_click=remove_result,args=(st.session_state,record["id"]),width="stretch")
        else:
            st.image(record["preview"],width="stretch")
            render_result(record)
            st.button("Hapus pemeriksaan ini",key="delete_selected_record",on_click=remove_result,args=(st.session_state,record["id"]),width="stretch")


def render() -> None:
    section_title("CATATAN PEMERIKSAAN","Riwayat pemeriksaan\nbuah kakao.","Buka kembali hasil pemeriksaan dan simpan laporan yang kamu perlukan.",index="04")
    records=st.session_state.history
    if not records:
        st.html(f'<div class="history-empty"><div class="empty-state"><span class="empty-icon">{icon("clock",size=30)}</span><h3>Belum ada pemeriksaan.</h3><p>Periksa satu foto buah kakao untuk mulai mengisi riwayat.</p></div></div>')
        st.button("Mulai Pemeriksaan",key="history_start",type="primary",on_click=go,args=("Deteksi Buah",))
        return

    counts=Counter(row["label"] for row in records)
    if len(records)<TOOLS_THRESHOLD:
        summary=" · ".join(f'{NAMES[label]} {counts[label]}' for label in ["healthy","black_pod_rot","pod_borer"] if counts[label])
        st.html(f'<div class="history-compact"><strong>{len(records)} pemeriksaan</strong><span>{escape(summary)}</span></div>')
    else:
        with st.container(key="history_summary"):
            values=[(len(records),"Pemeriksaan","Dalam sesi ini"),*[(counts[label],NAMES[label],"Hasil pemeriksaan") for label in ["healthy","black_pod_rot","pod_borer"]]]
            for column,(count,label,detail) in zip(st.columns(4),values):
                column.html(metric(str(count),label,detail))
            segments=''.join(f'<span style="flex:{counts[label]};background:{COLORS[label]}"></span>' for label in CLASSES if counts[label])
            labels=''.join(f'<span><i style="background:{COLORS[label]}"></i>{NAMES[label]} · {counts[label]}</span>' for label in CLASSES)
            st.html('<div class="history-distribution" aria-hidden="true">'+segments+'</div><div class="history-counts">'+labels+'</div>')

    query=""
    category="Semua"
    if len(records)>=TOOLS_THRESHOLD:
        with st.container(key="history_tools"):
            query=st.text_input("Cari foto",placeholder="Nama foto…",key="history_search")
            st.html('<p class="search-help" id="history-search-help">Tekan Enter untuk mencari.</p>')
            category=st.radio("Kondisi",["Semua",*CLASSES],format_func=lambda value:NAMES.get(value,"Semua kondisi"),horizontal=True,key="history_filter")
    filtered=[record for record in records if (category=="Semua" or record["label"]==category) and (not query or query.casefold() in record["filename"].casefold())]

    if len(records)>1:
        with st.container(key="history_actions"):
            export,remove=st.columns(2,gap="small")
            export.download_button("Unduh riwayat CSV",results_csv(filtered),file_name="KakaoScan_riwayat.csv",mime="text/csv",width="stretch",on_click="ignore",disabled=not filtered)
            with remove.popover("Hapus riwayat",width="stretch"):
                st.write("Hapus semua pemeriksaan dari riwayat?")
                st.button("Ya, hapus semua",on_click=clear_history,args=(st.session_state,),width="stretch")
    st.caption(f"{len(filtered)} dari {len(records)} pemeriksaan")
    if not filtered:
        st.info("Foto tidak ditemukan. Coba nama lain atau pilih semua kondisi.")
    elif len(records)==1:
        st.session_state.history_detail_id=records[0]["id"]
        record_details(records[0],single=True)
    else:
        ids=[record["id"] for record in filtered]
        if st.session_state.get("history_detail_id") not in ids:
            st.session_state.history_detail_id=ids[0]
        chosen=st.session_state.history_detail_id
        left,right=st.columns([1.05,1],gap="large")
        with left:
            for record in filtered:
                stamp=datetime.fromisoformat(record["checked_at"]).strftime("%d.%m.%Y · %H:%M")
                image=relative_media_url(get_instance().media_file_mgr.add(record["preview"],"image/jpeg","history-"+record["id"]))
                with st.container(key="history_record_"+record["id"]):
                    body,action=st.columns([5,1],gap="small",vertical_alignment="center")
                    body.html(f'<div class="history-row"><img src="{escape(image,quote=True)}" alt="{escape(record["filename"],quote=True)}"><div><strong>{escape(record["filename"])}</strong><small>{stamp}<br>{escape(SOURCE_NAMES.get(record["source"],record["source"]))}</small></div><span class="history-class">{NAMES[record["label"]]}</span></div>')
                    action.button("Buka",key="open_"+record["id"],type="primary" if record["id"]==chosen else "secondary",on_click=open_record,args=(record["id"],),width="stretch")
            with st.expander("Lihat sebagai tabel"):
                rows=[dict(ID=record["id"],Foto=record["filename"],Kondisi=NAMES[record["label"]],Tanggal=record["checked_at"]) for record in filtered]
                st.dataframe(pd.DataFrame(rows),hide_index=True,width="stretch")
        with right:
            record_details(next(record for record in filtered if record["id"]==chosen))
    st.html('<p class="care-note">Riwayat hanya tersedia selama sesi ini. Unduh laporan agar kamu tetap punya salinannya.</p>')
