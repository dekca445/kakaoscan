from html import escape
import streamlit as st

from components.common import section_title
from components.editorial import photo, heading
from config.settings import ROOT, read_json, research


def provided(value: str | None) -> bool:
    return bool(value and value.strip().casefold() not in {"belum diisi","belum tersedia","-"})


def render() -> None:
    info=read_json(ROOT/"config/project_info.json")
    section_title("TENTANG KAKAOSCAN","Dari penelitian,\nmenjadi aplikasi.","KakaoScan menggabungkan analisis foto dan panduan perawatan untuk membantu pengamatan buah kakao.",index="06")
    left,right=st.columns([1,1.25],gap="large",vertical_alignment="center")
    with left:
        photo(ROOT/"static/editorial/cacao-tree.jpg","Buah kakao hijau yang tumbuh pada batang pohon",kind="intro-photo",caption="Buah kakao yang tumbuh pada batang pohon.",parallax=True)
    with right:
        st.html('<div class="about-intro reveal"><div class="eyebrow">TENTANG PROYEK</div><div class="about-quote">Kenali kondisi buah.<br>Pelajari langkah perawatannya.</div><p>KakaoScan dikembangkan untuk UAS Deep Learning. Aplikasi ini menggunakan MobileNetV2 dan Support Vector Machine untuk mengenali tiga kondisi visual buah kakao dari foto.</p><p>Hasil analisis dilengkapi panduan gejala dan perawatan, serta laporan yang bisa disimpan. Pemeriksaan langsung tetap diperlukan untuk memastikan kondisi buah.</p></div>')
    heading("PENELITIAN","Landasan di balik aplikasi.",index="01")
    a,b=st.columns([1.5,1],gap="large")
    with a:
        st.write(info["title"])
        st.html('<div class="about-intro"><p>Penelitian membandingkan tiga metode klasifikasi pada data yang sama. Hasilnya dapat ditinjau pada halaman Evaluasi Model, sedangkan model terpilih digunakan untuk analisis foto di aplikasi.</p></div>')
        st.markdown("**Tujuan proyek**")
        st.markdown("- Membantu mengenali kondisi visual buah kakao.\n- Menyajikan hasil penelitian secara terbuka dan mudah ditinjau.\n- Mendukung pembelajaran melalui pemeriksaan, edukasi, dan laporan.")
    with b:
        fields=[(label,key) for label,key in [("Universitas","university"),("Program studi","program"),("Mata kuliah","course"),("Dosen pengampu","lecturer")] if provided(info.get(key))]
        st.html('<aside class="academic-details"><div class="eyebrow">IDENTITAS AKADEMIK</div><dl>'+''.join(f'<dt>{label}</dt><dd>{escape(info[key])}</dd>' for label,key in fields)+'</dl></aside>')
    heading("TIM PROYEK","Orang-orang di balik KakaoScan.",index="02")
    for i,person in enumerate(info["members"],1):
        role=f'<span>{escape(person["role"])}</span>' if provided(person.get("role")) else ""
        st.html(f'<div class="team-row reveal"><span class="team-number">{i:02d}</span><div><h3>{escape(person["name"])}</h3>{role}</div><p>{escape(person["nim"])}</p></div>')
    heading("DIBANGUN DENGAN","Teknologi yang saling melengkapi.",index="03")
    stack=["Python","Streamlit","MobileNetV2","TensorFlow Lite / LiteRT","StandardScaler","SVM","NumPy","Pillow","Altair","ReportLab"]
    st.html('<div class="stack-row">'+''.join(f'<span>{escape(name)}</span>' for name in stack)+'</div>')
    dataset=research()["dataset"]
    st.html(f'<div class="source-entry"><strong>Data penelitian</strong><p>Penelitian menggunakan {dataset["clean_total"]:,} foto setelah pembersihan, dengan tiga kategori: Healthy, Black Pod Rot, dan Pod Borer. Pembagian data dan hasil pengujiannya tersedia pada halaman Evaluasi Model.</p></div>'.replace(f'{dataset["clean_total"]:,}',f'{dataset["clean_total"]:,}'.replace(',','.')))
    if info["github"]:
        st.link_button("Lihat proyek di GitHub",info["github"])
