import hashlib
from html import escape
from datetime import datetime
import logging

import streamlit as st

from components.common import section_title, education_details, focus_on
from components.content import web_education, SOURCE_NAMES
from components.editorial import photo, model_note
from components.icons import icon
from components.charts import decision_chart
from config.settings import SAMPLE_DIR, CLASSES, NAMES, COLORS, education
from core.images import prepare_image
from core.model import CocoaModel
from core.prediction import predict
from services.history import reset_input, save_result
from services.reports import result_pdf, results_csv


@st.cache_resource(show_spinner=False)
def load_model() -> CocoaModel:
    return CocoaModel()


def pdf_bytes(result: dict) -> bytes:
    return result_pdf(result)


def select_input(blob: bytes, filename: str, source: str) -> None:
    digest = hashlib.sha256(blob).hexdigest()
    previous = st.session_state.selected_input
    if previous is None or previous["digest"] != digest or previous["source"] != source:
        st.session_state.selected_input = dict(blob=blob, filename=filename, source=source, digest=digest)
        st.session_state.result = None


def input_changed(widget_key: str, source: str) -> None:
    value = st.session_state.get(widget_key)
    selected = st.session_state.selected_input
    if value is None and selected and selected["source"] == source:
        reset_input(st.session_state)


def clear_active_result() -> None:
    st.session_state.result = None


def choose_sample(label: str) -> None:
    select_input((SAMPLE_DIR/f"{label}.jpg").read_bytes(),f"{label}.jpg","Contoh Dataset")


def render_result(result: dict) -> None:
    label=result["label"]
    checked=datetime.fromisoformat(result["checked_at"])
    date_text=checked.strftime("%d.%m.%Y")
    st.html(f'<div class="result-card" id="analysis-result" tabindex="-1" aria-label="Hasil pemeriksaan: {NAMES[label]}" style="--result-color:{COLORS[label]}"><div class="eyebrow" role="status">{icon("check",COLORS[label],16)} PEMERIKSAAN SELESAI</div><h2>{NAMES[label]}</h2><p>{escape(web_education()[label]["status"])}.</p><span class="result-status">{escape(SOURCE_NAMES.get(result["source"],result["source"]))} &nbsp; / &nbsp; #{result["id"]}</span></div>')
    st.html(f'<div class="result-meta"><div><span>Waktu analisis</span><strong>{result["seconds"]:.3f} detik</strong></div><div><span>Tanggal pemeriksaan</span><strong>{date_text}</strong><br><small>{checked.strftime("%H:%M:%S")} &nbsp; {checked.strftime("%z")}</small></div></div><p class="score-heading">Skor keputusan per kelas</p>')
    decision_chart(result["scores"])
    st.caption("Skor keputusan, bukan persentase keyakinan.")
    a,b=st.columns(2)
    with st.spinner("Menyiapkan laporan PDF…"):
        pdf=pdf_bytes(result)
    a.download_button("Unduh PDF",pdf,file_name=f'KakaoScan_{result["id"]}.pdf',mime="application/pdf",width="stretch",key="pdf_"+result["id"],on_click="ignore")
    b.download_button("Unduh CSV",results_csv([result]),file_name=f'KakaoScan_{result["id"]}.csv',mime="text/csv",width="stretch",key="csv_"+result["id"],on_click="ignore")
    with st.expander("Detail teknis"):
        st.write(f'**Label model:** {label}')
        st.write(f'**Metode:** {result["model"]}')
        st.caption("Runtime: "+result["runtime"])
        st.caption("Waktu analisis mencakup ekstraksi fitur dan SVM, di luar pemuatan awal model serta praproses.")
        st.caption("Prediksi memakai voting antarpasangan kelas. Grafik menampilkan skor one-vs-rest SVM, bukan probabilitas terkalibrasi.")
        st.table([{"Kelas":NAMES[k],"Decision score":f'{result["scores"][k]:.6f}'} for k in CLASSES])
    if st.session_state.route=="Deteksi Buah":
        st.button("Hapus hasil di layar",on_click=clear_active_result,key="clear_active_result",width="stretch")
        st.caption("Catatannya tetap tersedia di Riwayat Deteksi.")


def render() -> None:
    section_title("PEMERIKSAAN BUAH","Satu foto.\nKenali kondisi buahnya.","Unggah foto, gunakan kamera, atau pilih contoh. Pastikan buah terlihat jelas sebelum memulai analisis.",index="02")
    left,right=st.columns([1.1,1],gap="large")
    with left,st.container(key="upload_panel"):
        st.html('<div class="panel-heading"><strong>Siapkan foto buah</strong><span>01 / GAMBAR</span></div>')
        # Streamlit removes widget state while another page is rendered. Restore
        # the control from the selected image, which already persists in session.
        if "source_mode" not in st.session_state:
            selected_source=(st.session_state.selected_input or {}).get("source")
            st.session_state.source_mode={"Unggahan":"Unggah Foto","Kamera":"Kamera","Contoh Dataset":"Contoh Dataset"}.get(selected_source,"Unggah Foto")
        mode=st.radio("Sumber gambar",["Unggah Foto","Kamera","Contoh Dataset"],horizontal=True,label_visibility="collapsed",key="source_mode",format_func=lambda value:{"Unggah Foto":"Unggah foto","Kamera":"Kamera","Contoh Dataset":"Coba contoh"}[value])
        generation=st.session_state.input_generation
        if mode=="Unggah Foto":
            st.html('<p class="upload-lead" id="upload-instructions">Tarik foto ke area berikut, atau pilih dari perangkatmu.</p>')
            upload_key=f"upload_{generation}"
            uploaded=st.file_uploader("Foto buah kakao",type=["jpg","jpeg","png","webp"],key=upload_key,on_change=input_changed,args=(upload_key,"Unggahan"),label_visibility="collapsed")
            st.html('<p class="upload-formats" id="upload-formats">JPG/JPEG, PNG, atau WebP<br>Maksimal 8 MB · Resolusi hingga 20 megapiksel</p>')
            if uploaded is not None:
                select_input(uploaded.getvalue(),uploaded.name,"Unggahan")
        elif mode=="Kamera":
            st.caption("Izinkan akses kamera di browser, lalu ambil foto buah. Foto akan diperiksa setelah kamu menekan tombol pemeriksaan.")
            camera_key=f"camera_{generation}"
            camera=st.camera_input("Ambil foto buah",key=camera_key,on_change=input_changed,args=(camera_key,"Kamera"))
            if camera is not None:
                select_input(camera.getvalue(),camera.name,"Kamera")
        else:
            st.caption("Pilih gambar untuk mencoba pemeriksaan.")
            with st.container(key="sample_gallery"):
                for column,label in zip(st.columns(3,gap="small"),["healthy","black_pod_rot","pod_borer"]):
                    with column:
                        photo(SAMPLE_DIR/f"{label}.jpg",NAMES[label],kind="sample-thumb")
                        selected_sample=st.session_state.selected_input or {}
                        picked=selected_sample.get("source")=="Contoh Dataset" and selected_sample.get("filename")==f"{label}.jpg"
                        st.button(NAMES[label],key="sample_pick_"+label,type="primary" if picked else "secondary",width="stretch",on_click=choose_sample,args=(label,))
        selected=st.session_state.selected_input
        if selected:
            try:
                prepared=prepare_image(selected["blob"])
            except ValueError as error:
                st.error(str(error))
                st.button("Hapus gambar",on_click=reset_input,args=(st.session_state,),width="stretch")
                return
            st.html(f'<div class="input-ready">{icon("check",size=17)} Foto siap diperiksa</div>')
            with st.container(key="preview_image"):
                st.image(prepared.preview,width="stretch")
            st.html(f'<div class="input-file"><strong>{escape(selected["filename"])}</strong><small>{prepared.format} · {prepared.file_bytes/1024:.1f} KB<br>{prepared.width} × {prepared.height} px</small></div>')
            a,b=st.columns([1.5,1])
            process=a.button("Periksa Buah",key="run_prediction",type="primary",width="stretch")
            b.button("Gambar baru",key="new_image",on_click=reset_input,args=(st.session_state,),width="stretch")
            if process:
                try:
                    with st.status("Membaca kondisi buah…",expanded=True) as status:
                        st.write("Menyiapkan pemeriksaan…")
                        model=load_model()
                        st.write("Memeriksa foto buah…")
                        result=predict(prepared,selected["filename"],selected["source"],model)
                        save_result(st.session_state,result)
                        focus_on("analysis-result")
                        st.write("Analisis selesai. Hasil tersimpan di riwayat.")
                        status.update(label="Pemeriksaan selesai",state="complete",expanded=False)
                except Exception:
                    logging.exception("Inferensi KakaoScan gagal")
                    st.error("Foto belum berhasil diperiksa. Coba lagi. Jika masih gagal, pilih foto lain.")
            if st.session_state.result:
                st.button("Lihat hasil",key="view_result",on_click=focus_on,args=("analysis-result",),width="stretch")
        else:
            st.html('<div class="photo-checklist"><span>Foto yang membantu analisis</span><p>Satu buah yang terlihat utuh. Cahaya merata. Permukaan tajam dan tidak tertutup daun atau pantulan plastik.</p></div>')
    with right,st.container(key="result_panel"):
        if st.session_state.result:
            render_result(st.session_state.result)
        else:
            st.html(f'<div class="empty-state"><span class="empty-icon">{icon("scan",size=31)}</span><div class="eyebrow">02 / HASIL PEMERIKSAAN</div><h3>Kenali kondisi<br>yang terlihat.</h3><p>Hasil akan muncul di sini setelah foto diperiksa, lengkap dengan skor dan informasi perawatannya.</p></div>')
            st.html(f'<div class="photo-checklist"><span>Unggah. Periksa. Pahami.</span><p>{icon("shield",size=16)} Foto diproses dalam sesi ini. Simpan laporan bila ingin melihatnya kembali nanti.</p></div>')
    if st.session_state.result:
        with st.container(key="result_education"):
            st.html('<div class="result-guide reveal"><div class="eyebrow">LANGKAH BERIKUTNYA</div><h3>Pahami kondisi buahmu.</h3></div>')
            a,b=st.columns([1.15,1],gap="large")
            with a: education_details(st.session_state.result["label"])
            with b:
                label=st.session_state.result["label"]
                photo(SAMPLE_DIR/f"{label}.jpg","Contoh "+NAMES[label],kind="knowledge-photo",caption="Contoh "+NAMES[label])
    model_note(has_result=bool(st.session_state.result))
