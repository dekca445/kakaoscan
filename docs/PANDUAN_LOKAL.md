# Panduan clone dan menjalankan KakaoScan di lokal

Repositori: [github.com/dekca445/kakaoscan](https://github.com/dekca445/kakaoscan).

Panduan utama menggunakan **Windows PowerShell dan Python 3.11 64-bit**. Langkah Linux tersedia di bagian akhir. Model terlatih, foto contoh, dan video siap tayang sudah tersedia dalam repositori; tidak perlu melakukan training atau mengunduh dataset penuh.

## 1. Siapkan Git dan Python

Pasang bila belum tersedia:

- [Git untuk Windows](https://git-scm.com/downloads/win).
- [Python untuk Windows](https://www.python.org/downloads/windows/): gunakan **Python 3.11 64-bit** untuk mengikuti environment proyek yang sudah diuji. Jangan langsung memilih versi Python terbaru di halaman unduhan. Jika installer menyediakan pilihan Add python.exe to PATH dan Python Launcher, aktifkan keduanya.

Buka PowerShell baru setelah instalasi, lalu periksa:

```powershell
git --version
py -3.11 --version
```

Perintah kedua harus menampilkan `Python 3.11.x`. Jika Python lain juga terpasang, `py -3.11` memilih versi yang dibutuhkan proyek ini.

Gunakan komputer Windows x64 dan koneksi internet untuk clone serta instalasi. Dependency TensorFlow cukup besar; siapkan ruang disk untuk environment Python. GPU/CUDA tidak diperlukan untuk menjalankan klasifikasi ini.

## 2. Clone repositori

Buka PowerShell di folder tempat proyek ingin disimpan. Tidak perlu memakai lokasi folder yang sama dengan komputer pembuat aplikasi.

```powershell
git clone https://github.com/dekca445/kakaoscan.git
cd kakaoscan
```

Repositori publik dapat di-clone tanpa undangan collaborator. Setelah masuk, pastikan file utama tersedia:

```powershell
Test-Path app.py
Test-Path requirements.txt
```

Keduanya harus menghasilkan `True`. Seluruh perintah berikut dijalankan dari folder **kakaoscan** ini.

## 3. Buat virtual environment

```powershell
py -3.11 -m venv .venv
```

Folder `.venv` dibuat pada komputer masing-masing dan tidak ikut repositori. Gunakan environment baru yang terisolasi; tidak perlu opsi `--system-site-packages` dari environment pengembangan pembuat aplikasi.

Panduan ini memanggil Python `.venv` secara langsung, sehingga tidak perlu menjalankan `Activate.ps1` atau mengubah execution policy PowerShell.

## 4. Instal dependency

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Tunggu hingga instalasi selesai. Pemeriksaan terakhir seharusnya menampilkan `No broken requirements found.`

`requirements.txt` sudah mengunci versi paket. Windows menggunakan TensorFlow 2.20.0, sedangkan Linux menggunakan TensorFlow CPU 2.20.0 secara otomatis. Jangan memasang versi Streamlit/TensorFlow lain secara terpisah untuk mengikuti panduan ini.

Tidak diperlukan API key atau file `secrets.toml`. Model dibaca dari file lokal:

```text
artifacts/models/kakaoscan_zip/
├── mobilenetv2.tflite
├── svm.npz
└── metadata.json
```

Ketiga artefak tersebut berasal dari paket model ZIP yang dipilih untuk KakaoScan. Tidak perlu mengekstrak ulang ZIP model atau menggantinya dengan model dari repositori lain.

## 5. Jalankan aplikasi

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1 --server.port=8501
```

Buka alamat berikut di browser:

**http://127.0.0.1:8501**

Jika browser tidak terbuka otomatis, salin alamat tersebut secara manual. Biarkan terminal menjalankan server selama aplikasi digunakan. File `app.py` dijalankan melalui Streamlit, bukan dibuka sebagai file HTML atau dijalankan dengan double-click.

## 6. Pastikan klasifikasi berfungsi

1. Buka **Deteksi Buah**.
2. Pilih **Coba contoh**.
3. Pilih thumbnail **Healthy**, lalu tekan **Periksa Buah**.
4. Tunggu hasil. Pemuatan TensorFlow/model pertama dapat lebih lama; pemeriksaan berikutnya memakai model yang sudah dimuat.
5. Ulangi dengan **Black Pod Rot** dan **Pod Borer**. Ketiga contoh tersebut menghasilkan kondisi sesuai namanya pada pengujian proyek.
6. Coba **Unduh PDF** dan **Unduh CSV**, lalu buka **Riwayat Deteksi** untuk melihat hasil sesi yang sama.
7. Periksa Beranda, foto panduan, dan video gabungan. Bila browser memakai pengaturan reduced-motion, Beranda menggunakan poster.

Untuk foto sendiri, pilih **Unggah foto**. Format yang didukung: JPG/JPEG, PNG, dan WebP, hingga 8 MB dan 20 megapiksel. Gunakan foto buah kakao yang jelas. Pilihan **Kamera** memerlukan webcam serta izin browser.

## 7. Menjalankan lagi setelah instalasi selesai

Buka PowerShell di folder `kakaoscan`, lalu gunakan kembali:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1 --server.port=8501
```

Tidak perlu mengulangi clone, membuat `.venv`, atau memasang dependency setiap kali membuka aplikasi.

## 8. Mengambil pembaruan dari repositori

Dari folder `kakaoscan`:

```powershell
git pull --ff-only
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Jalankan versi terbaru pada sesi terminal baru setelah server lama selesai digunakan. Bila Git menolak pembaruan karena ada perubahan lokal atau branch berbeda, periksa `git status` dan simpan perubahan sendiri terlebih dahulu. Jangan menghapus perubahan lokal hanya untuk memaksa pembaruan.

## 9. Mengatasi masalah umum

| Kendala | Langkah yang dapat dicoba |
|---|---|
| `git` tidak dikenali | Pastikan Git sudah dipasang, lalu buka PowerShell baru. |
| `py -3.11` tidak ditemukan | Pasang Python 3.11 beserta launcher. Jika memakai perintah `python`, pastikan `python --version` benar-benar menunjukkan 3.11 sebelum membuat `.venv`. |
| `requirements.txt` atau `app.py` tidak ditemukan | Masuk ke folder hasil clone dengan `cd kakaoscan`; periksa kembali kedua file menggunakan `Test-Path`. |
| Python `.venv` tidak ditemukan | Jalankan langkah pembuatan environment dari root proyek; pastikan berada di folder clone yang sama. |
| `ModuleNotFoundError` | Ulangi instalasi menggunakan `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`, lalu jalankan aplikasi dengan Python `.venv` yang sama. |
| `No matching distribution found` | Periksa Python 3.11 64-bit dan koneksi ke PyPI; perbarui pip di `.venv`. Gunakan versi requirements yang disediakan. |
| Instalasi terputus atau timeout | Periksa koneksi, lalu jalankan lagi perintah instalasi requirements. Beberapa paket berukuran besar. |
| Port 8501 sudah dipakai | Jalankan perintah alternatif di bawah dengan port 8502, lalu buka alamat yang sesuai. |
| Model atau media tidak ditemukan | Pastikan clone lengkap dan folder model, `Assets/videos/`, `static/`, serta `data/samples/` tersedia. Jangan memindahkan hanya `app.py` ke folder lain. |
| PDF/CSV tidak langsung terlihat | Periksa folder unduhan browser dan izin unduhan untuk localhost. |

Port alternatif:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1 --server.port=8502
```

Alamatnya menjadi **http://127.0.0.1:8502**.

Jika TensorFlow menampilkan **DLL load failed** pada Windows, periksa Python x64 serta kebutuhan Microsoft Visual C++ Redistributable pada [panduan resmi TensorFlow untuk Windows](https://www.tensorflow.org/install/pip#windows-native). Simpan pesan error lengkap bila perlu meminta bantuan.

## 10. Alternatif Linux x86_64

Gunakan Python **3.11**, Git, dan dukungan `venv` yang sudah tersedia pada distribusi Linux. Environment Linux x86_64/Python 3.11 telah diuji di GitHub Actions; panduan ini tidak menyatakan semua distribusi atau arsitektur lain sudah diuji.

```bash
git clone https://github.com/dekca445/kakaoscan.git
cd kakaoscan
python3.11 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
.venv/bin/python -m streamlit run app.py --server.address=127.0.0.1 --server.port=8501
```

Buka **http://127.0.0.1:8501**, lalu ikuti pemeriksaan contoh pada bagian 6. Jika pembuatan environment gagal karena `venv` tidak tersedia, pasang komponen `venv` untuk Python 3.11 yang sesuai dengan distribusi tersebut.

macOS, Windows ARM, dan perangkat fisik lain belum diverifikasi pada pengujian proyek ini; langkah Windows x64/Linux x86_64 di atas menjadi acuan yang sudah diperiksa.

## 11. Opsional: pengujian untuk pengembang

Bagian ini tidak wajib untuk memakai aplikasi. Pada Windows:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest tests -q
```

Pada Linux, ganti `.\.venv\Scripts\python.exe` dengan `.venv/bin/python`.

Hasil regresi versi yang menjadi acuan panduan: **18 tes lulus** di Windows dan Linux. Peringatan deprecation interpreter TensorFlow Lite masih dapat muncul. ZIP model asli yang ikut repositori dipakai oleh tes kesetaraan ekspor, bukan diekstrak ulang saat aplikasi dibuka.

Jika Node.js sudah tersedia, uji controller interaksi juga dapat dijalankan:

```text
node tools/verify_motion.cjs
```

Node.js tidak diperlukan untuk menjalankan KakaoScan.
