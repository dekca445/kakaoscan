from html import escape
import streamlit as st

from components.common import go
from components.editorial import heading, photo, metric, CONDITIONS, open_condition
from components.icons import icon
from components.video_background import render_background
from config.settings import ROOT, NAMES, COLORS, SAMPLE_DIR, research


def render() -> None:
    data=research()
    metrics=data["selected_package"]["metadata"]["evaluasi"]
    with st.container(key="hero"):
        render_background(ROOT/"Assets/videos/kakaoscan-hero-720p.mp4",ROOT/"Assets/videos/kakaoscan-hero-1080p.mp4")
        st.html('''<div class="hero-copy" id="main-content"><div class="eyebrow"><span class="status-dot"></span>COCOA FRUIT ANALYSIS PLATFORM</div>
            <h1>Understanding Cocoa.<br><em>Protecting Its Future.</em></h1>
            <p>Kenali kondisi buah kakao dari foto. Lihat hasil analisis, pelajari gejalanya, dan temukan panduan perawatannya.</p></div>
            <div class="hero-side-note">THEOBROMA CACAO &nbsp; / &nbsp; NATURE MEETS TECHNOLOGY</div>''')
        with st.container(key="hero_actions"):
            a,b=st.columns(2,gap="small")
            a.button("Mulai Pemeriksaan",key="hero_start",type="primary",width="stretch",on_click=go,args=("Deteksi Buah",))
            b.button("Jelajahi Informasi",key="hero_education",width="stretch",on_click=go,args=("Edukasi Kakao",))
        st.html('<div class="hero-foot"><span>COCOA INTELLIGENCE — 01</span><span class="hero-tech"><b>MobileNetV2</b> &nbsp; + &nbsp; <b>Support Vector Machine</b></span><span class="hero-scroll">JELAJAHI KAKAOSCAN</span></div>')
    with st.container(key="home_introduction"):
        left,right=st.columns([1,1.03],gap="large",vertical_alignment="center")
        with left:
            st.html('<div class="intro-copy reveal"><div class="eyebrow">01 / MENGENAL KAKAOSCAN</div><h2>Kenali perubahan<br>pada buah kakao.</h2><p>Perubahan pada kulit buah dapat menjadi tanda awal masalah. KakaoScan membantu mengenali tiga kondisi visual: Healthy, Black Pod Rot, dan Pod Borer.</p><p>Unggah foto yang jelas untuk melihat hasil analisis dan panduan pemeriksaan lebih lanjut.</p></div>')
            st.html(f'<div class="intro-signature">{icon("leaf",size=30)}<div><strong>Mulai dari pengamatan yang lebih jelas.</strong><span>Periksa foto, lalu cocokkan dengan kondisi di kebun.</span></div></div>')
            st.button("Lihat evaluasi model",key="intro_technology",on_click=go,args=("Evaluasi Model",))
        with right:
            photo(ROOT/"static/editorial/cacao-open.jpg","Bagian dalam buah kakao dan bijinya",kind="intro-photo",caption="Biji kakao di dalam buah yang telah dibuka.",parallax=True)

    with st.container(key="statistics"):
        st.html('<div class="stats-heading"><div class="eyebrow">02 / HASIL PENELITIAN</div><span>MobileNetV2 Fine-Tuning + SVM</span></div>')
        values=[(f'{metrics["test_accuracy"]*100:.2f}%'.replace('.',','),"Akurasi uji","Hasil evaluasi internal",metrics["test_accuracy"]*100,2,"%"),
                (f'{metrics["test_macro_f1"]*100:.2f}%'.replace('.',','),"Macro F1","Rata-rata tiga kelas",metrics["test_macro_f1"]*100,2,"%"),
                ("3","Kondisi buah","Kategori yang dikenali",3,0,""),
                ("1.280","Fitur visual","Dibaca dari setiap foto",data["pipeline"]["features"],0,""),
                (str(data["dataset"]["split"]["test"]),"Foto uji","Pada penelitian ini",data["dataset"]["split"]["test"],0,"")]
        for column,(value,label,detail,number,decimals,suffix) in zip(st.columns(5),values):
            column.html(metric(value,label,detail,number=number,decimals=decimals,suffix=suffix))
        st.html('<p class="stats-footnote">Angka berasal dari evaluasi notebook penelitian. Hasil pada foto dari kebun atau kamera lain dapat berbeda.</p>')

    with st.container(key="home_process"):
        heading("CARA KERJA","Dari foto ke hasil pemeriksaan.","Empat langkah untuk mengenali kondisi visual buah kakao.",index="03")
        steps=[("01","upload","Siapkan foto","Unggah gambar atau ambil foto buah langsung dari kamera."),
               ("02","scan","Baca pola visual","MobileNetV2 mengenali karakteristik yang tampak pada foto."),
               ("03","layers","Tentukan kondisi","SVM membandingkan fitur untuk memilih satu dari tiga kelas."),
               ("04","file","Pahami hasilnya","Lihat indikasi kondisi, pelajari perawatan, dan simpan laporannya.")]
        html=''.join(f'<article class="process-step reveal"><span class="process-index">{index}</span>{icon(symbol,size=28)}<h3>{title}</h3><p>{text}</p></article>' for index,symbol,title,text in steps)
        st.html('<div class="process-grid">'+html+'</div>')

    with st.container(key="home_conditions"):
        heading("KENALI KONDISINYA","Tiga kondisi.\nPerhatian yang berbeda.","Pelajari tanda yang umum terlihat pada buah kakao sebelum memulai pemeriksaan.",index="04")
        with st.container(key="category_grid"):
            for column,label in zip(st.columns(3,gap="large"),["healthy","black_pod_rot","pod_borer"]):
                item=CONDITIONS[label]
                with column,st.container(key="condition_"+label):
                    photo(SAMPLE_DIR/f"{label}.jpg",NAMES[label],kind="condition-photo")
                    st.html(f'<div class="condition-body"><div class="condition-meta"><span>{item["short"]}</span><b>{item["index"]}</b></div><h3>{NAMES[label]}</h3><p>{item["summary"]}</p></div>')
                    st.button("Kenali lebih lanjut",key="home_condition_"+label,width="stretch",on_click=open_condition,args=(label,))
        st.html('<p class="category-note">Jelajahi contoh gambar untuk melihat cara kerja KakaoScan.</p>')

    with st.container(key="home_technology"):
        heading("DI BALIK PEMERIKSAAN","Dua teknologi. Satu alur yang jelas.","Pengenalan pola visual dan klasifikasi bekerja bersama untuk membaca kondisi buah.",index="05")
        nodes=[("camera","01 / MASUKAN","Foto buah","Satu gambar dengan objek yang terlihat jelas."),
               ("scan","02 / FEATURE EXTRACTION","MobileNetV2","Mengubah pola visual menjadi 1.280 fitur."),
               ("layers","03 / IMAGE CLASSIFICATION","SVM","Membandingkan fitur dan menentukan kelas."),
               ("file","04 / INFORMASI","Hasil pemeriksaan","Indikasi kondisi, skor, dan panduan tindak lanjut.")]
        st.html('<div class="technology-pipeline reveal">'+''.join(f'<div class="pipeline-node">{icon(symbol,size=25)}<small>{label}</small><strong>{title}</strong><p>{text}</p></div>' for symbol,label,title,text in nodes)+'</div><p class="technology-caption">MOBILE​NETV2 + STANDARD​SCALER + SUPPORT VECTOR MACHINE</p>')

    with st.container(key="home_cta"):
        st.html('<div class="reveal"><div class="cta-eyebrow">LANGKAH KECIL, INFORMASI BERARTI</div><h2 class="cta-heading">Mulai kenali kondisi<br>buah kakaomu.</h2><p>Siapkan satu foto yang jelas. KakaoScan akan membantu membaca kondisi visualnya.</p></div>')
        st.button("Mulai Pemeriksaan",key="home_cta_start",type="primary",on_click=go,args=("Deteksi Buah",))
