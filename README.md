# KakaoScan

Aplikasi Streamlit untuk identifikasi awal kondisi visual buah kakao dengan **MobileNetV2 Fine-Tuning + StandardScaler + SVM**. Model aktif berasal dari ZIP yang dipilih pengguna. Aplikasi tidak melakukan training saat dibuka dan tidak menggunakan model lama di repositori teman.

Baru clone proyek ini? Ikuti [panduan instalasi dan menjalankan KakaoScan di lokal](docs/PANDUAN_LOKAL.md), mulai dari Git/Python, virtual environment, dependency, sampai pemeriksaan contoh. Tersedia langkah Windows PowerShell dan Linux.

## Fitur

- Enam menu: Beranda, Deteksi Buah, Edukasi Kakao, Riwayat Deteksi, Evaluasi Model, dan Tentang Kami.
- Beranda dengan video gabungan lokal muted loop, poster sejak awal, pergantian setelah frame video siap, dan dukungan reduced-motion.
- Upload JPG/JPEG, PNG, WebP; maksimum 8 MiB dan 20 juta piksel. Isi berkas diverifikasi dengan Pillow.
- Kamera snapshot melalui `st.camera_input`; akses memerlukan izin browser.
- Tiga contoh asli dari arsip dataset lokal, dengan label dan checksum pada `data/samples/provenance.json`.
- Preview, metadata gambar, klasifikasi nyata, waktu inferensi terukur, dan grafik decision score.
- Riwayat sesi dengan detail langsung untuk satu catatan, daftar untuk beberapa catatan, serta pencarian nama foto/filter kondisi mulai enam catatan; hapus satu/semua dan ekspor CSV.
- PDF pemeriksaan berisi gambar, label, skor, rekomendasi, referensi, dan keterbatasan; CSV memuat nilai aktual.
- Edukasi bersumber; evaluasi tiga model, confusion matrix, classification report, distribusi data, dan kurva training dari notebook.

## Menjalankan environment yang sudah disiapkan

Dari folder `Web`:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Atau gunakan `./run.ps1`. Buka `http://127.0.0.1:8501`. `run.ps1` mengikat server ke localhost; tidak melakukan deployment publik.

Setelah environment aktif, perintah utama aplikasi adalah:

```bash
streamlit run app.py
```

Pemuatan TensorFlow pertama dapat memerlukan beberapa waktu. Model di-cache untuk proses berikutnya; waktu inferensi yang ditampilkan hanya mencakup ekstraksi fitur dan klasifikasi, di luar pemuatan awal serta praproses.

## Instalasi baru

Environment yang diuji memakai **Python 3.11** dan TensorFlow 2.20.0 sebagai interpreter TFLite. Bobot hasil training tetap sama. Paket ZIP asli beserta requirements aslinya dipertahankan.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Untuk instalasi lokal pada sesi pengembangan ini, `.venv` dibuat dengan `--system-site-packages` agar memakai TensorFlow yang sudah ada. Paket aplikasi tambahan dipasang di `.venv`; paket global tidak diperbarui. Untuk environment baru yang terisolasi penuh gunakan perintah di atas.

## Model dan pipeline

```text
artifacts/models/kakaoscan_zip/
├── mobilenetv2.tflite
├── svm.npz
└── metadata.json
```

Ketiga berkas disalin tanpa perubahan dari `KakaoScan_Streamlit_20261223_015147_898698.zip`. Loader memeriksa checksum dan dimensi tensor. ZIP sumber harus dipertahankan untuk pengujian referensi, tetapi aplikasi memuat berkas hasil ekstrak di atas.

Alur: validasi isi gambar → EXIF transpose → RGB → bilinear 224 × 224 → `float32 / 127.5 - 1` satu kali → 1.280 fitur MobileNetV2 → StandardScaler tersimpan → SVM RBF, C=3 dan gamma=0,001. Urutan kelas: `black_pod_rot`, `healthy`, `pod_borer`. Prediksi memakai voting antarpasangan, sedangkan grafik memakai skor OVR sesuai ekspor notebook. Skor tidak diubah menjadi probabilitas.

Runtime terlebih dahulu mencoba LiteRT apabila tersedia, lalu TensorFlow Lite yang sudah diuji. Model di-cache menggunakan `st.cache_resource`; akses interpreter dibatasi lock agar tensor antarsesi tidak tercampur. Gambar pengguna dan PDF tidak di-cache secara global atau ditulis ke disk oleh alur aplikasi.

## Struktur

```text
app.py                    # router, navigasi, dan tampilan bersama
config/                   # path, kelas, identitas, edukasi
core/                     # validasi, preprocessing, loader, prediksi
components/               # CSS, grafik, navigasi, video background
views/                    # enam halaman
services/                 # riwayat sesi dan ekspor
data/samples/             # contoh asli + provenance
artifacts/models/         # model ZIP aktif
artifacts/evaluation/     # metrik terpusat + bukti notebook
Assets/videos/            # video gabungan, poster, manifest
static/                   # poster, foto editorial dari video, font lokal, logo
tests/                    # validasi, kesetaraan ekspor, riwayat, laporan, UI
tools/                    # audit notebook serta pengolahan video
.streamlit/config.toml    # tema, batas upload, static serving
```

Video disajikan melalui media manager Streamlit sehingga tidak dimasukkan sebagai base64. Komponen memakai muted, loop, playsinline, dan poster; controller memulai playback lalu menampilkan video setelah playable frame. Reduced-motion memakai poster. Integrasi media manager mengacu pada Streamlit 1.52.2 yang dipin; periksa kembali komponen jika menaikkan versi framework.

## Menggunakan aplikasi

1. Pilih **Deteksi Buah** atau tombol **Mulai Pemeriksaan**.
2. Unggah foto, ambil snapshot kamera, atau pilih salah satu gambar pada **Coba contoh**.
3. Periksa preview dan metadata, lalu tekan **Periksa Buah**.
4. Baca hasil visual, skor keputusan, dan informasi tindak lanjut. Unduh PDF/CSV bila diperlukan.
5. Buka **Riwayat Deteksi** untuk meninjau hasil sesi. **Gambar baru** dan **Hapus hasil di layar** tidak menghapus riwayat.

## Evaluasi dan keterbatasan

Metrik internal dari notebook: accuracy 95,69%, macro F1 94,75%, 666 benar dari 696 citra uji. Ringkasan pada `artifacts/evaluation/research_summary.json` menghitung metrik dari confusion matrix dan memeriksa kecocokannya dengan metadata ZIP. Angka ini bukan hasil evaluasi ulang seluruh dataset dalam aplikasi.

Contoh demonstrasi adalah bagian dataset asli; jangan menganggapnya data uji independen. Variasi latar, plastik pembungkus, sumber kamera, dan kondisi kebun dapat memengaruhi model. Model selalu memilih satu dari tiga kelas, termasuk bila objek bukan kakao. Hasil tidak menggantikan ahli pertanian.

Riwayat bersifat sementara dan dapat hilang saat sesi atau server berakhir. Akses kamera nyata harus diuji pada perangkat pengguna dengan izin browser; pada deployment gunakan HTTPS. Informasi universitas, program studi, dosen, pembagian tugas, GitHub aplikasi, serta URL/lisensi dataset yang belum dikonfirmasi ditandai jelas pada konfigurasi dan UI.

Referensi edukasi yang diperiksa:

- [Cocoa Quality — Black pod](https://pm.cocoaquality.eu/good-agricultural-practices-for-cocoa/field-pest-identification-damage-and-ipm/diseases/black-pod)
- [Pacific Pests — Cocoa pod borer](https://apps.lucidcentral.org/pppw_v11/text/web_full/entities/cocoa_pod_borer_175.htm)
- [ICCO — A Global Review of Cocoa Farming Systems](https://www.icco.org/wp-content/uploads/Global-Review-of-Cocoa-Farming-Systems_Final.pdf)

## Pengujian

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest tests -q
```

Pengujian membandingkan tensor, label, dan skor aktual dengan fungsi ekspor asli di ZIP, menggunakan ketiga foto dataset. Uji format memakai gambar buatan khusus uji fungsi; gambar tersebut tidak digunakan sebagai data penelitian.

Catatan audit sebelum implementasi: `AUDIT_PROYEK.md` dan `AUDIT_NOTEBOOK_DAN_VIDEO.md`. Hasil pemeriksaan implementasi terbaru dicatat pada `VALIDASI_APLIKASI.md`.

## Refinement UI/UX

Enam halaman memakai desain editorial dengan Playfair Display dan Inter yang disajikan lokal, ikon SVG, serta warna cream, sand, forest, dan cocoa. Beranda mencakup hero video gabungan, pengenalan, statistik penelitian, alur empat langkah, tiga kondisi, diagram teknologi, CTA, dan footer.

Hover memakai CSS; scroll reveal, count-up, video, dan parallax desktop dikelola satu controller pada `components/motion.js`. Controller membersihkan observer/listener saat rerun dan menghormati reduced-motion. Konten tetap terlihat tanpa enhancement motion; Streamlit sendiri tetap memerlukan JavaScript. Keterbatasan model tersedia melalui expander.

Audit, hasil uji responsif, dan batas verifikasi ada di `REFINEMENT_UI.md`. Screenshot sebelum/sesudah serta checksum baseline disimpan pada `artifacts/refinement/`. Uji lifecycle motion dapat dijalankan dengan `node tools/verify_motion.cjs`.

Revisi setelah QA eksternal: nama kondisi Healthy / Black Pod Rot / Pod Borer, sumber bacaan hanya pada PDF/internal, feedback klik dan transisi route, fokus hasil/panduan, kontras teks, grid riwayat ponsel, poster hingga video siap, serta footer tanpa strip bawah. Hasil dan batas retest terbaru ada di `docs/RETEST_UI_UX.md`; bukti terstruktur pada `artifacts/qa_revision/`.

Revisi 03 setelah audit kontrol/bahasa: menu ponsel memakai enam tombol dalam popover, Edukasi memakai satu pemilih tiga kondisi dan satu foto, contoh deteksi hanya lewat thumbnail, riwayat pendek lebih ringkas, serta pilihan model/tahap training memakai radio. Pada tahap itu 16 tes lulus; retest dan batas pemeriksaan ada di `docs/RETEST_UI_UX_LANJUTAN.md`, dengan bukti di `artifacts/qa_usability_03/`. Model dan pipeline tetap sama. Deployment berikutnya dicatat pada bagian berikut.

## Deployment

Langkah dan status deployment dicatat pada [docs/DEPLOYMENT_STREAMLIT.md](docs/DEPLOYMENT_STREAMLIT.md). Targetnya Streamlit Community Cloud dengan Python 3.11 dan entry point `app.py`. Linux menggunakan paket `tensorflow-cpu` versi 2.20.0; platform lainnya tetap menggunakan TensorFlow 2.20.0. Folder QA, environment lokal, footage mentah, dan secrets tidak diperlukan dalam sumber deployment.

Aplikasi online: **https://kakaoscan.streamlit.app/**. Startup cloud, tiga klasifikasi contoh, PDF/CSV, riwayat, media Beranda, dan navigasi telah diperiksa. Regresi terbaru: 18 tes lulus di Windows dan Linux. URL custom HTML/CSS mengikuti path frame Cloud; header bawaan disembunyikan agar tidak menutupi navigasi ponsel. Rincian bukti dan batas uji unggahan/kamera ada pada dokumentasi deployment.
