from html import escape
import altair as alt
import pandas as pd
import streamlit as st

from components.common import section_title
from components.editorial import metric
from components.icons import icon
from components.charts import confusion_chart, themed
from config.settings import ROOT, EVIDENCE_DIR, CLASSES, NAMES, research, read_json


def render() -> None:
    data=research()
    selected=data["selection"]["method"]
    best=data["methods"][selected]["metrics"]
    section_title("PENELITIAN & PERFORMA","Performa yang\nbisa ditelusuri.","Bandingkan metode, tinjau hasil pengujian, dan lihat proses yang mendasari pemeriksaan KakaoScan.",index="05")
    st.html(f'<div class="research-overview"><div><h3>{escape(selected)}</h3><p>Dipilih berdasarkan macro F1 validasi.</p></div><span class="research-badge">EVALUASI INTERNAL · {best["total"]} FOTO UJI</span></div>')
    with st.container(key="research_metrics"):
        values=[(f'{best["accuracy"]:.2%}'.replace('.',','),"Akurasi uji","Kecocokan seluruh prediksi"),
                (f'{best["f1_macro"]:.2%}'.replace('.',','),"Macro F1","Bobot sama untuk tiap kelas"),
                (str(best["total"]),"Gambar uji","Foto asli tanpa augmentasi"),
                (str(best["correct"]),"Prediksi benar",f'{best["total"]-best["correct"]} prediksi tidak sesuai')]
        for column,(value,label,detail) in zip(st.columns(4),values): column.html(metric(value,label,detail))
    st.html('<p class="tabs-hint">Geser tab untuk melihat semua bagian →</p>')
    with st.container(key="research_tabs"):
        tabs=st.tabs(["Perbandingan Model","Dataset & Audit","Training & Konfigurasi","Sumber Bukti"])
        with tabs[0]:
            st.html(f'<div class="research-callout">{icon("chart",size=25)}<p><strong>Tiga pendekatan, satu data uji.</strong><br>Semua metode dievaluasi pada {best["total"]} gambar yang sama. Angka berikut berasal dari hasil notebook penelitian.</p></div>')
            rows=[]
            for name,item in data["methods"].items():
                m=item["metrics"]
                rows.append({"Model":name,"Accuracy":m["accuracy"],"Precision macro":m["precision_macro"],"Recall macro":m["recall_macro"],"F1 macro":m["f1_macro"]})
            table=pd.DataFrame(rows)
            st.dataframe(table.style.format({name:"{:.2%}" for name in table.columns if name!="Model"}),hide_index=True,width="stretch")
            method=st.radio("Model yang ditampilkan",list(data["methods"]),index=list(data["methods"]).index(selected),key="evaluation_model")
            item=data["methods"][method]
            left,right=st.columns([1,1.25],gap="large")
            with left:
                st.html('<div class="chart-title">Confusion matrix</div>')
                confusion_chart(item["confusion_matrix"])
            with right:
                st.html('<div class="chart-title">Classification report</div>')
                report=[]
                for key,value in item["metrics"]["classification_report"].items():
                    report.append({"Kelas":NAMES.get(key,key.replace('_',' ')),"Precision":value["precision"],"Recall":value["recall"],"F1":value["f1_score"],"Support":value["support"]})
                st.dataframe(pd.DataFrame(report),hide_index=True,width="stretch",column_config={key:st.column_config.NumberColumn(format="%.4f") for key in ["Precision","Recall","F1"]})
            matrix=item["confusion_matrix"]
            mistakes=[(matrix[i][j],NAMES[a],NAMES[b]) for i,a in enumerate(CLASSES) for j,b in enumerate(CLASSES) if i!=j]
            count,actual,predicted=max(mistakes)
            st.caption(f'Kesalahan paling sering: {count} gambar berlabel {actual} terbaca sebagai {predicted}. Total benar {item["metrics"]["correct"]} dari {item["metrics"]["total"]}. Baris menunjukkan kelas aktual; kolom menunjukkan prediksi.')
            st.download_button("Unduh data evaluasi JSON",(ROOT/"artifacts/evaluation/research_summary.json").read_bytes(),file_name="KakaoScan_evaluasi.json",mime="application/json")
        with tabs[1]:
            dataset=data["dataset"]
            for column,(count,label,detail) in zip(st.columns(3),[(dataset["raw_total"],"Dataset awal","Sebelum pembersihan"),(dataset["exact_duplicates_removed"],"Duplikat dihapus","Duplikat piksel"),(dataset["clean_total"],"Foto bersih","Untuk pembagian data")]):
                column.html(metric(f'{count:,}'.replace(',','.'),label,detail))
            left,right=st.columns(2,gap="large")
            with left:
                st.html('<div class="chart-title">Distribusi kelas setelah pembersihan</div>')
                df=pd.DataFrame({"Kelas":[NAMES[k] for k in CLASSES],"Jumlah":[dataset["clean_by_class"][k] for k in CLASSES]})
                chart=alt.Chart(df).mark_bar(color="#315C3B",cornerRadiusEnd=3,size=26).encode(x=alt.X("Kelas:N",axis=alt.Axis(labelAngle=0)),y="Jumlah:Q",tooltip=["Kelas","Jumlah"]).properties(height=260)
                st.altair_chart(themed(chart),width="stretch")
            with right:
                st.html('<div class="chart-title">Pembagian dataset</div>')
                df=pd.DataFrame([{"Bagian":{"train":"Training","validation":"Validasi","test":"Testing"}[key],"Jumlah":value} for key,value in dataset["split"].items()])
                chart=alt.Chart(df).mark_arc(innerRadius=75,cornerRadius=3,padAngle=.025).encode(theta="Jumlah:Q",color=alt.Color("Bagian:N",scale=alt.Scale(domain=["Training","Validasi","Testing"],range=["#315C3B","#C69C55","#A8B89B"])),tooltip=["Bagian","Jumlah"]).properties(height=260)
                st.altair_chart(themed(chart),width="stretch")
            counts=pd.DataFrame(dataset["per_class_split"],index=["Training","Validasi","Testing"]).T
            counts.index=[NAMES[k] for k in counts.index]
            st.dataframe(counts,width="stretch")
            st.caption("Skenario terpilih: full_weight_flip. Sebanyak 3.252 foto latih asli ditambah horizontal flip menjadi 6.504 sampel. Validasi 697 dan testing 696 tetap menggunakan foto asli.")
            with st.expander("Audit data dan sumber dataset"):
                st.write("Dataset 1: cacao_diseases.zip, dengan tiga kelas. Dataset 2: pod_borer.zip, sebagai tambahan kelas penggerek. URL sumber dan lisensi daring masih perlu diverifikasi.")
                st.write("Pembersihan memeriksa keterbacaan, duplikat piksel, konflik label, dan kemiripan pHash. Pembagian memakai StratifiedGroupKFold. Identitas berkas, digest, grup, dan asal dilaporkan tidak beririsan antarsplit; identitas fisik buah yang tidak diketahui tetap membatasi audit leakage.")
            st.image(str(EVIDENCE_DIR/"augmentation_examples.png"),caption="Variasi augmentasi pada notebook. Model terpilih menggunakan horizontal flip; variasi lainnya adalah eksperimen pembanding.",width="stretch")
        with tabs[2]:
            details=read_json(ROOT/"artifacts/evaluation/experiment_details.json")
            labels={"classification_head":"Lapisan klasifikasi","fine_tuning_1e-05":"Fine-tuning · learning rate 0,00001","fine_tuning_5e-05":"Fine-tuning · learning rate 0,00005"}
            stage=st.radio("Tahap training CNN",[row["stage"] for row in details["cnn_runs"]],format_func=lambda key:labels[key],key="training_stage")
            history=read_json(ROOT/"artifacts/evaluation/training_history_from_notebook.json")
            logs=pd.DataFrame([row for row in history["epochs"] if row["stage"]==stage])
            if not logs.empty:
                left,right=st.columns(2,gap="large")
                for column,fields,title in [(left,["accuracy","val_accuracy"],"Akurasi CNN"),(right,["loss","val_loss"],"Loss CNN")]:
                    plot=logs.melt(id_vars="epoch",value_vars=fields,var_name="Seri",value_name="Nilai")
                    chart=alt.Chart(plot).mark_line(point=alt.OverlayMarkDef(size=28),strokeWidth=2).encode(x=alt.X("epoch:Q",title="Epoch",axis=alt.Axis(tickMinStep=1)),y="Nilai:Q",color=alt.Color("Seri:N",scale=alt.Scale(range=["#315C3B","#C69C55"])),tooltip=["epoch","Seri","Nilai"]).properties(title=title,height=240)
                    column.altair_chart(themed(chart),width="stretch")
            else:
                st.info("Log training untuk tahap ini belum tersedia.")
            st.caption("Kurva menunjukkan training CNN, bukan training loss SVM. Nilai mengikuti log notebook; titik yang tidak tersedia tidak ditambahkan.")
            st.dataframe(pd.DataFrame(details["cnn_runs"]),hide_index=True,width="stretch")
            with st.expander("Cara membaca durasi training"):
                st.write(details["timing_scope"])
                st.write("Durasi penuh tiap pipeline belum tersedia sebagai satu ukuran.")
            for name,params in details["methods"].items():
                with st.expander(name): st.json(params)
        with tabs[3]:
            st.html('<div class="research-provenance"><div class="eyebrow">SUMBER UTAMA</div><h3>Cocoa_MobileNetV2_SVM.ipynb</h3><p>Output sel 18–162, metadata paket ZIP, dan confusion matrix pada sel 146.</p></div>')
            st.write("Metrik dihitung dari hitungan confusion matrix dan dicocokkan dengan metadata ZIP. Ini merupakan ringkasan hasil notebook tersimpan, bukan pengujian ulang seluruh dataset pada aplikasi.")
            with st.expander("Identitas berkas dan cakupan verifikasi"):
                st.code(data["notebook"]["sha256"],language=None)
                st.caption("SHA-256 notebook sumber")
                st.write("Pengujian ulang seluruh testing dan audit kesetaraan konversi penuh memerlukan berkas Keras/joblib serta citra aslinya. Aplikasi memakai paket TFLite dan NPZ dari ZIP yang dipilih.")
            st.image(str(EVIDENCE_DIR/"confusion_matrices.png"),caption="Gambar asli output notebook.",width="stretch")
