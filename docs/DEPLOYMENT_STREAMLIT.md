# Dokumentasi deployment KakaoScan

Dokumen ini mencatat persiapan dan pelaksanaan deployment dari folder `D:\Semester 7\Deeplearning\UAS_Kakao\Web`. Status diperbarui sesuai hasil nyata; langkah yang belum dijalankan tidak dianggap selesai.

## 1. Target dan status

Target: **Streamlit Community Cloud**, aplikasi untuk diakses publik, dengan sumber [dekca445/kakaoscan](https://github.com/dekca445/kakaoscan). Repositori dibuat privat pada awal sesi; **verifikasi akhir GitHub API menunjukkan visibility public**. Entry point: **app.py**. Branch: **main**. Python yang dipilih saat membuat aplikasi: **3.11**.

Status akhir: **aplikasi online dan dapat diakses publik di https://kakaoscan.streamlit.app/**. Tiga foto contoh berhasil diklasifikasikan melalui UI cloud; PDF/CSV, riwayat, video, dan navigasi telah diperiksa. Repositori sumber juga terverifikasi publik pada akhir sesi. Batas pengujian unggahan dan kamera dijelaskan pada bagian 12.

Build dimulai pada 27 Desember 2026, 08:10:50 UTC. Commit sumber awal: `9d95c6d5e4316ec29880942e7e9329fdb619ee67`; branch berisi `d329f0393bf54f18f83e8e852607f76400a70153` saat build pertama. Perbaikan media: `c03e9c4`; perbaikan toolbar Cloud: `026dd42`. Commit dokumentasi setelahnya tidak mengubah pipeline aplikasi.

## 2. Memeriksa versi aplikasi

1. Gunakan folder aplikasi aktif yang telah melalui revisi UI/UX 03.
2. Baca `docs/RETEST_UI_UX_LANJUTAN.md` dan review independen `docs/QA_REVIEW_UPDATE_2026-12-27.md`.
3. Pertahankan model ZIP pilihan pengguna di `artifacts/models/kakaoscan_zip/`. Model dari repositori teman tidak digunakan.
4. Pastikan video gabungan 720p/1080p, poster, font, foto editorial, contoh gambar, dan bukti evaluasi tersedia di path yang dibaca aplikasi.
5. Hasil pengujian sebelum deployment: **16 passed, 3 warnings**; tiga peringatan merupakan deprecation TensorFlow Lite. Kecocokan tiga foto contoh tidak dipakai sebagai estimasi akurasi baru.

Perintah pengujian ulang dari folder `Web`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
node tools/verify_motion.cjs
```

## 3. Menyiapkan dependency untuk cloud

Community Cloud menjalankan aplikasi pada Linux. Dependency utama dikunci di `requirements.txt` agar sesuai versi aplikasi yang diuji. TensorFlow **2.20.0** dipakai pada kedua platform:

```text
tensorflow==2.20.0; sys_platform != "linux"
tensorflow-cpu==2.20.0; sys_platform == "linux"
```

Paket CPU di Linux menyediakan modul TensorFlow yang sama untuk interpreter TFLite tanpa paket GPU yang tidak dibutuhkan aplikasi. Bobot, preprocessing, perhitungan SVM, urutan kelas, dan skor tidak diubah. Hasil klasifikasi tetap harus diuji lagi pada cloud setelah build.

Versi tujuh dependency awal dan paket `tensorflow-cpu==2.20.0` telah diperiksa pada PyPI: tersedia wheel untuk Python 3.11/Linux. Bukti pemeriksaan lokal: `artifacts/deployment/dependency_preflight.json`. Ini belum membuktikan build atau inferensi Linux berhasil.

Resolver `pip` juga dijalankan dalam mode **dry-run** terhadap wheel Linux x86_64/Python 3.11. Resolusi selesai tanpa konflik pada sesi ini; tidak memasang wheel Linux ke environment Windows. Laporan lokal: `artifacts/deployment/linux_dependency_resolution.json`, log: `linux_dependency_resolution.log`. Environment marker dependency teratas dievaluasi untuk Linux sebelum dry-run; hasil ini tetap tidak menggantikan eksekusi pada Linux.

Workflow `.github/workflows/verify-deployment.yml` disiapkan untuk pemeriksaan Linux sebenarnya di GitHub Actions (Ubuntu 22.04, Python 3.11). Workflow memasang requirements runtime/dev, menjalankan `pip check`, seluruh tes, dan harness motion. Pemicu bersifat manual (**workflow_dispatch**) agar perubahan dokumentasi tidak menjalankan tes ulang secara otomatis. Hasil run dicatat setelah tersedia.

Run pertama **berhasil**: [GitHub Actions 52050223012](https://github.com/dekca445/kakaoscan/actions/runs/52050223012), commit `a1de36f56fdc5ddc147a7afdf93b1d8a4bcacf40`. Instalasi dependency dan `pip check` lulus; log Linux mencatat **16 passed, 3 warnings dalam 13,36 detik**, diikuti harness motion yang lulus. Salinan log lokal: `artifacts/deployment/linux_actions_job.log`. Ini verifikasi pada runner Linux, bukan hasil build Community Cloud. Untuk menjalankan lagi, buka tab Actions repositori, pilih **Verify Streamlit deployment**, lalu **Run workflow** pada branch main.

Tidak memerlukan `packages.txt` untuk alur runtime saat ini: video sudah berupa MP4 siap tayang, sehingga FFmpeg tidak dijalankan oleh aplikasi. Tidak memerlukan API key atau `secrets.toml` untuk klasifikasi model lokal.

## 4. Menyiapkan GitHub

Folder `Web` pada awal sesi belum menjadi repositori Git. Akses GitHub melalui kredensial Git yang sudah tersimpan telah diverifikasi untuk akun `dekca445`. Token/password tidak disalin ke dokumentasi atau kode.

Repositori lokal diinisialisasi dengan `git init -b main`. Berkas ditambahkan ke staging menggunakan daftar path yang dipilih, bukan `git add .`. `.gitignore` mengecualikan secrets, environment, footage mentah, dan arsip QA. `.gitattributes` menetapkan LF untuk sumber teks serta mempertahankan byte artefak model dan media.

Pemeriksaan staging memastikan tiga berkas model identik dengan isi ZIP asli dan setiap file berada di bawah 100 MiB. Payload sumber/aset awal sekitar 43 MiB sebelum kompresi Git. Berkas paling besar adalah ZIP model asli, sekitar 14 MiB; Git LFS tidak diperlukan untuk ukuran berkas pada versi ini.

Repositori privat dibuat melalui GitHub REST API (`POST /user/repos`, nama `kakaoscan`, `private: true`) menggunakan autentikasi Git yang sudah tersimpan. Alamat remote tidak memuat token:

```powershell
git remote add origin https://github.com/dekca445/kakaoscan.git
git commit -m "Prepare KakaoScan for Streamlit Community Cloud"
git push -u origin main
```

Perintah commit/push di atas dicatat sebagai urutan pelaksanaan; lihat tabel status untuk hasil aktualnya. Setelah push, gunakan `git rev-parse HEAD` dan `git ls-remote origin refs/heads/main` untuk mencocokkan commit lokal dengan remote.

Pada pemeriksaan akhir, `GET /repos/dekca445/kakaoscan` mengembalikan `private: false` dan `visibility: public`. Catatan pembuatan privat di atas merupakan riwayat awal, bukan status terkini. Agent tidak mengubah visibilitas pada tahap verifikasi akhir; penyebab perubahan visibilitas tidak disimpulkan dari pemeriksaan ini.

Berkas yang dikirim: entry point, dependency/config, komponen/halaman, core/layanan, model aktif, bukti evaluasi yang dipakai halaman, media siap tayang, foto contoh, pengujian, ZIP model asli untuk uji kesetaraan, README, dan dokumentasi deployment ini.

Environment lokal, cache, secrets, footage mentah, notebook penelitian, ZIP handoff, screenshot/log QA, dan repositori lama tidak diperlukan untuk menjalankan aplikasi di cloud. Berkas lokal tersebut tetap disimpan pada komputer pengguna.

## 5. Membuat aplikasi di Streamlit

Langkah berikut merupakan panduan untuk dijalankan; hasil aktual ditambahkan pada catatan pelaksanaan:

1. Buka [Streamlit Community Cloud](https://share.streamlit.io/) dan masuk menggunakan akun pemilik deployment.
2. Tinjau persetujuan layanan yang ditampilkan. Bila GitHub belum terhubung, tinjau izin akses yang diminta sebelum memberikan akses ke repositori privat.
3. Pilih **Create app**, lalu pilihan untuk aplikasi yang sudah tersedia.
4. Pilih repositori KakaoScan dan branch **main**.
5. Isi **Main file path** dengan `app.py`.
6. Buka **Advanced settings** dan pilih **Python 3.11**. Tidak perlu memasukkan secrets untuk versi ini.
7. Pilih subdomain yang masih tersedia, kemudian jalankan deployment.
8. Tunggu instalasi dependency dan startup. Baca build/runtime log jika gagal; jangan menganggap selesai hanya karena tombol Deploy sudah ditekan.
9. Periksa akses berbagi setelah build, terutama bila memakai sumber privat: **App settings → Sharing** atau panel **Share**. Akses aplikasi dan visibilitas repositori merupakan pengaturan berbeda. Pada deployment ini, **Make this app public** sudah terlihat aktif ketika diperiksa; detail akses anonim dan status sumber terkini ada pada bagian 12 serta tabel pelaksanaan.

Pemilihan Python dilakukan pada Advanced settings; `runtime.txt` tidak dipakai untuk mengatur versi Python Community Cloud.

## 6. Memeriksa aplikasi publik

Setelah URL tersedia:

1. Buka URL melalui HTTPS dan periksa enam halaman.
2. Pastikan Beranda menampilkan poster lalu video setelah siap; sumber media berhasil dimuat.
3. Pada Deteksi Buah, jalankan ketiga foto contoh. Catat label/ID hasil dan bandingkan dengan fungsi lokal/ekspor ZIP bila terjadi perbedaan.
4. Unduh PDF dan CSV; pastikan nama foto, ID hasil, label, dan skor sesuai.
5. Buka riwayat dan pastikan hasil tersedia pada sesi yang sama.
6. Periksa setidaknya desktop dan viewport ponsel. Kamera fisik memerlukan izin browser dan pemeriksaan pada perangkat pengguna.
7. Catat commit, URL, konfigurasi Python, hasil pemeriksaan, serta batas yang belum diverifikasi.

## 7. Memperbarui aplikasi setelah deployment

Perubahan pada branch deployment yang didorong ke GitHub akan dibaca Community Cloud. Uji perubahan secara lokal terlebih dahulu, commit, lalu push. Perubahan dependency dapat memicu instalasi ulang. Catat commit terakhir yang berhasil agar dapat dijadikan acuan pemulihan jika versi berikutnya gagal.

Riwayat pemeriksaan bersifat sementara per sesi. Jangan mengandalkan riwayat browser sebagai arsip permanen; unduh PDF/CSV.

## 8. Catatan pelaksanaan

| Langkah | Hasil aktual |
|---|---|
| Memeriksa sumber aplikasi | Folder aktif ditemukan; sebelumnya belum memiliki `.git` |
| Memeriksa GitHub | Kredensial Git tersimpan valid untuk `dekca445` |
| Memeriksa PyPI | Dependency yang dipin tersedia untuk Python 3.11/Linux |
| Menyiapkan requirements | TensorFlow CPU 2.20.0 dipilih khusus Linux melalui environment marker |
| Pengujian ulang lokal | 16 passed, 3 warnings dalam 47,90 detik; log lokal `artifacts/deployment/pytest.log` |
| Pemeriksaan source/model | Sepuluh checksum inti tetap cocok; tiga model staged identik dengan ZIP |
| Inisialisasi Git | `git init -b main` selesai; daftar berkas deployment telah masuk staging |
| Memeriksa akun Streamlit | Login berhasil; workspace pemilik `dekca445` telah diverifikasi |
| Membuat repositori | Selesai: `https://github.com/dekca445/kakaoscan`, privat |
| Visibilitas repositori saat verifikasi akhir | GitHub API: `private: false`, `visibility: public`; berbeda dari status ketika dibuat |
| Push branch main | Selesai; commit lokal dan remote sama: `9d95c6d5e4316ec29880942e7e9329fdb619ee67` |
| Resolver wheel Linux | Dry-run selesai tanpa konflik; tidak sama dengan instalasi/eksekusi Linux |
| GitHub Actions Linux | Run `52050223012` sukses pada commit `a1de36f`: 16 passed, 3 warnings (13,36 detik), pip check dan motion lulus |
| Membuka formulir deployment | Create app → Deploy from repo berhasil dibuka |
| Mengisi sumber dan URL | `dekca445/kakaoscan`, `main`, `app.py`; subdomain `kakaoscan` diterima saat Deploy dijalankan |
| Memilih Python | Setelah otorisasi dan pemulihan Chrome, Python 3.11 dipilih ulang, nilainya diverifikasi, lalu disimpan |
| Memeriksa akses privat | Streamlit menyatakan belum memiliki akses ke repositori privat; pesan formulir “This repository does not exist” muncul karena akses tersebut belum tersedia |
| Membuka permintaan OAuth | Halaman GitHub “Streamlit is requesting additional permissions” terbuka; tombol Authorize streamlit belum ditekan oleh agent |
| Izin privat sesudah persetujuan | Pemilik akun mengonfirmasi Authorize streamlit; repositori `dekca445/kakaoscan` muncul dan dapat dipilih pada formulir |
| Build Community Cloud | Berhasil startup; Python 3.11.18, Streamlit 1.52.2, TensorFlow CPU 2.20.0 terkonfirmasi pada log |
| Perbaikan media | URL relatif diperbarui; foto editorial, foto panduan, thumbnail riwayat, dan video termuat pada Cloud |
| Regresi terbaru | Windows: 18 passed, 3 warnings (47,55 detik). Linux: 18 passed, 3 warnings (12,40 detik), pip check dan motion lulus |
| Uji klasifikasi cloud | Healthy `90ef1683677a`; Black Pod Rot `01cd1eeaa51a`; Pod Borer `8ef12d857150` |
| PDF/CSV cloud | PDF satu halaman dan CSV satu baris untuk Healthy berhasil diunduh dan diperiksa; ID serta referensi PDF sesuai |
| Riwayat cloud | Tiga catatan, masing-masing satu per kondisi; tiga thumbnail termuat dan hasil Healthy dapat dibuka kembali |
| Akses publik | Toggle Make this app public terlihat aktif; HTTP dengan cookie jar baru tanpa kredensial pemilik mendapat 200 untuk root, frame aplikasi, dan health (`ok`) |
| Alamat deployment | **https://kakaoscan.streamlit.app/** |

## Referensi resmi

- [Deployment Community Cloud: repository, entry point, dan Advanced settings](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
- [Dependency dan environment aplikasi](https://docs.streamlit.io/deploy/concepts/dependencies)
- [Batas platform dan akses repositori privat](https://docs.streamlit.io/deploy/streamlit-community-cloud/status)
- [Mengatur akses aplikasi publik/privat](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app)

Referensi diperiksa pada sesi persiapan deployment ini. Dokumentasi layanan dapat berubah; cocokkan label tombol dengan halaman yang benar-benar tampil.

## 9. Kelanjutan setelah login Streamlit

Pada 27 Desember 2026, pemilik akun mengonfirmasi sudah login. Dashboard **dekca445's apps** berhasil dibuka. Langkah berikut telah dijalankan:

1. Pilih **Create app**, lalu **Deploy from repo**.
2. Isi Repository `dekca445/kakaoscan`, Branch `main`, Main file path `app.py`, dan App URL `kakaoscan`. Formulir menyatakan **Domain is available** pada saat pemeriksaan; ini belum merupakan URL aplikasi aktif atau jaminan nama tetap tersedia.
3. Buka **Advanced settings**. Versi default yang terlihat pada sesi ini adalah **3.14**, sehingga jangan mengandalkan default. Pilih **3.11**, konfirmasi nilai yang ditampilkan, lalu **Save**. Secrets tetap kosong.
4. Formulir belum dapat memverifikasi repository/branch/file dan tombol Deploy menjadi nonaktif. Periksa koneksi sumber, bukan mengganti nama file atau model yang sebenarnya sudah benar.
5. Pada workspace **dekca445**, buka menu akun → **Settings** → **Linked accounts**. Bagian **Source control** menunjukkan login GitHub `dekca445`, tetapi bagian **Private access** menyatakan Streamlit belum memiliki akses ke repositori privat akun tersebut.
6. Pilih **Connect here** untuk membuka halaman permintaan izin GitHub. Halaman menampilkan **Streamlit is requesting additional permissions**, permintaan akses **Repositories: Public and private**, serta tombol **Authorize streamlit** dan **Cancel**.

**Titik persetujuan pemilik akun:** permintaan tambahan ini mencakup akses repositori publik dan privat akun, bukan pembatasan hanya ke `kakaoscan`. Agent belum menekan Authorize. Pemilik akun perlu meninjau izin tersebut dan, bila setuju, menekan **Authorize streamlit**. Jangan membuat repositori publik sebagai jalan pintas tanpa persetujuan pemilik.

Sesudah otorisasi selesai dan kembali ke Streamlit, pilih kembali workspace `dekca445`, lalu periksa/isi ulang repository `dekca445/kakaoscan`, branch `main`, file `app.py`, subdomain yang tersedia, serta Python **3.11**. Formulir dapat direset setelah perpindahan workspace atau proses koneksi akun. Jalankan build hanya setelah repository berhasil terbaca; lanjutkan pengujian klasifikasi cloud dan pengaturan akses publik sesuai bagian 5–6.

Password, kode verifikasi, token, dan nilai OAuth sementara tidak disalin ke dokumentasi atau perlu dikirim lewat chat. Bagian ini mencatat titik pemeriksaan sebelum persetujuan; kelanjutannya ada di bagian berikut.

## 10. Menjalankan build setelah otorisasi

1. Pemilik akun mengonfirmasi telah menekan **Authorize streamlit** dan kembali ke Streamlit.
2. Sambungan Chrome sempat terputus ketika browser ditutup. Setelah pemilik memulihkan Chrome, dashboard Streamlit tetap login pada workspace **dekca445**. Tidak perlu mengulangi pemberian izin GitHub.
3. Buka **Create app → Deploy from repo**. Isi Repository `dekca445/kakaoscan`; kali ini opsi repositori muncul dan berhasil dipilih. Branch otomatis menjadi `main`.
4. Isi Main file path `app.py` dan App URL `kakaoscan`. Tidak ada lagi pesan repository/branch/file tidak tersedia; tombol **Deploy** aktif.
5. Buka **Advanced settings**. Default kembali terlihat **3.14**, sehingga dipilih ulang **3.11**, nilainya diperiksa sebelum menekan **Save**. Secrets tetap kosong.
6. Periksa kembali repository, branch, path, dan subdomain. Tekan **Deploy** satu kali.
7. Browser berpindah ke **https://kakaoscan.streamlit.app/** dan menampilkan **Your app is in the oven**. Buka **Manage app** untuk memantau log.
8. Log awal mencatat **Provisioning machine**, **Preparing system**, dan **Spinning up manager process** pada **08:10:50 UTC, 27 Desember 2026**. Identitas sumber pada panel adalah `dekca445/kakaoscan/main/app.py`.

Bukti awal log disimpan lokal di `artifacts/deployment/cloud-build-initial.txt`. Build yang dimulai belum dianggap aplikasi berhasil; hasil build, pengaturan akses publik, dan pengujian fungsi dilanjutkan setelah startup selesai.

## 11. Pemeriksaan startup dan penyesuaian media Cloud

Startup berhasil menampilkan Beranda. Log yang dibaca melalui **Manage app** mengonfirmasi Python **3.11.18**, Streamlit **1.52.2**, TensorFlow CPU **2.20.0**, serta instalasi dependency melalui `uv`. Salinan panel tersedia di `artifacts/deployment/cloud-build-complete.txt`. Cap waktu provisioning dan baris instalasi pada panel tidak berurutan; durasi build tidak dihitung dengan mengurangkan cap waktu tersebut.

Pada pemeriksaan browser ditemukan foto editorial gagal dimuat dan video belum siap. Aplikasi Cloud berada di frame dengan URL `/~/+/`, sedangkan custom HTML/CSS semula memakai alamat yang dimulai dari root domain, seperti `/media/<hash>.jpg` dan `/app/static/hero-poster.jpg`. Alamat tersebut tidak mengikuti jalur frame aplikasi.

Perbaikan deployment:

1. Tambahkan `components/media.py` untuk menghasilkan alamat media relatif terhadap dokumen aplikasi, sekaligus menangani konfigurasi `server.baseUrlPath` bila digunakan.
2. Terapkan helper pada foto editorial/panduan, video 720p/1080p, dan thumbnail riwayat yang dibuat lewat custom HTML. Widget media native Streamlit tetap memakai mekanismenya sendiri.
3. Ubah alamat font, poster, dan latar CSS dari `/app/static/...` menjadi `app/static/...`. Poster elemen video juga memakai alamat relatif.
4. Tambahkan regresi URL untuk localhost, frame Cloud, dan base path khusus, serta pemeriksaan sumber/poster video. Di Cloud, `media/<hash>.jpg` kini ditujukan agar terselesaikan menjadi `/~/+/media/<hash>.jpg`; pada localhost tetap `/media/<hash>.jpg`.
5. Uji kode, push perubahan ke branch `main`, lalu periksa pemuatan media setelah Cloud mengambil pembaruan. Hasil: **18 passed, 3 warnings** di Windows; commit `c03e9c4` dikirim dan foto/video terbukti termuat di Cloud.

Screenshot temuan awal: `artifacts/deployment/cloud-media-before.jpg`. Sepuluh berkas inti/model/evaluasi/layanan tetap sesuai checksum baseline; perbaikan hanya menyentuh pengalamatan aset pada lapisan tampilan.

Pemeriksaan Linux diulang melalui [GitHub Actions 52073273542](https://github.com/dekca445/kakaoscan/actions/runs/52073273542) pada commit `c03e9c40c9eb52491582cb0997f5f1201216d0dd`. Run sukses: **18 passed, 3 warnings dalam 12,40 detik**, `pip check` dan motion lulus. Log disimpan pada `artifacts/deployment/media_fix_actions_job.log`. Peringatan tetap berasal dari deprecation interpreter TensorFlow Lite.

Pada layar 390 × 844 ditemukan toolbar bawaan Cloud (Share dan ikon lain) menutupi tombol navigasi. Aplikasi sudah mempunyai navigasi sendiri, sehingga header bawaan disembunyikan melalui `components/usability.css`; panel **Manage app** milik Cloud tetap tersedia untuk pengelolaan. Setelah commit `026dd42`, menu ponsel bebas overlay. Perubahan CSS ini diperiksa langsung di browser, tanpa mengulang tes model yang sama.

## 12. Pengujian aplikasi online

### Beranda dan media

- Video desktop 1080p dan ponsel 720p berhasil diputar otomatis tanpa suara: `readyState=4`, `paused=false`, dan kelas kesiapan video aktif. Poster menggunakan alamat di dalam frame aplikasi.
- Foto editorial teramati mempunyai lebar asli 1.400 piksel; foto panduan 1.080 piksel. Ketiga thumbnail riwayat termuat pada lebar asli 850 piksel.
- Native image pada tab Dataset & Audit berhasil memuat bukti augmentasi notebook. Halaman Evaluasi dan Tentang Kami dibuka tanpa exception UI.
- Pemeriksaan ini memastikan media berhasil pada sesi cloud normal; tidak mengulang simulasi jaringan lambat, reduced-motion, atau seluruh matriks layout sebelumnya.

### Klasifikasi, laporan, dan riwayat

1. Buka **Deteksi Buah → Coba contoh**.
2. Pilih **Healthy**, lalu **Periksa Buah**. Hasil: Healthy, ID `90ef1683677a`.
3. Tekan **Unduh PDF** dan **Unduh CSV**. File benar-benar terunduh melalui kontrol browser.
4. Pilih dan periksa **Black Pod Rot** dan **Pod Borer**. Hasil masing-masing sesuai foto contoh, dengan ID `01cd1eeaa51a` dan `8ef12d857150`.
5. Buka **Riwayat Deteksi**: tampil **3 dari 3 pemeriksaan**, satu per kondisi. Ketiga thumbnail berhasil dimuat.
6. Tekan **Buka** pada catatan Healthy; detail menampilkan kembali ID `90ef1683677a`.

PDF Healthy satu halaman memuat nama foto, ID hasil, dan referensi ICCO yang dipertahankan. CSV satu baris memuat ID dan label sama. Ketiga decision score Healthy pada CSV cloud identik dengan baseline lokal (selisih absolut 0 untuk ketiganya). Salinan unduhan dan hasil pemeriksaan tersedia di `artifacts/deployment/exports/` dan `cloud_export_verification.json`.

Foto contoh berasal dari dataset yang disediakan pengguna. Pengujian ini membuktikan alur klasifikasi dan ekspor berjalan di cloud; tidak menjadi pengukuran akurasi baru. Angka penelitian tetap 95,69% dan macro F1 94,75% dari notebook.

### Akses publik

1. Sebelum header bawaan disembunyikan, buka **Share**. Checkbox **Make this app public** sudah aktif; agent tidak mengubahnya atau mengirim undangan email.
2. Jalankan pemeriksaan HTTP dengan cookie jar awal kosong, tanpa cookie Chrome pemilik dan tanpa header Authorization. Root `/`, frame `/~/+/`, dan `/~/+/_stcore/health` mengembalikan **200**; health berisi **ok**. Cookie anonim dari layanan ditangani seperti browser biasa.
3. Probe awal yang sama sekali tidak menyimpan cookie menerima redirect 303 pada root. Dengan cookie jar baru, root kembali 200 pada domain aplikasi tanpa berpindah ke halaman login. Hasil ini dicatat di `anonymous_http_check.json` dan `anonymous_browser_http_check.json`.
4. Poster dan font Inter mengembalikan 200 saat diminta melalui path frame. Pengujian akses anonim ini bersifat HTTP; tidak mengklaim sesi browser anonim interaktif lengkap sudah diuji.

### Desktop dan ponsel

Browser diperiksa pada desktop 1366 × 768 dan ponsel emulasi 390 × 844. Keenam tujuan navigasi ponsel berhasil dibuka, menu menutup setelah pemilihan, nol exception UI, dan tidak ditemukan overflow horizontal halaman pada keenam state tersebut. Pemilih Edukasi mulai y=359,83 px; foto terpilih berhasil dimuat. Viewport browser dikembalikan setelah pengujian.

### Batas unggahan dan kamera

Pengujian unggahan `healthy.jpg` melalui ekstensi Chrome sempat dicoba, tetapi pengiriman file tertahan sebelum unggahan karena ekstensi belum diberi **Allow access to file URLs**. Pengaturan ekstensi tidak diubah oleh agent. Karena itu, pengujian upload UI cloud belum dinyatakan lulus; pengujian klasifikasi cloud yang selesai memakai tiga contoh lokal aplikasi. Kamera fisik dan izin kamera pada perangkat pengguna juga belum diuji.

Petunjuk alat bila pemilik ingin mengaktifkan unggahan otomatis di sesi QA berikutnya:

> To enable file upload, open chrome://extensions, click Details under the ChatGPT browser extension, and enable "Allow access to file URLs." See [here](https://developers.openai.com/codex/app/chrome-extension#upload-files) for details.

### Arsip bukti

- `artifacts/deployment/cloud_validation.json`: observasi video, riwayat, navigasi, tampilan, dan batas uji.
- `cloud-home-desktop.jpg`, `cloud-home-mobile.jpg`, `cloud-education-mobile.jpg`, `cloud-detection-result.jpg`: screenshot cloud.
- `cloud-sharing.jpg`: status checkbox berbagi pada saat diperiksa.
- `cloud-build-complete.txt`: panel log startup.
- `cloud_export_verification.json`, `exports/cloud_healthy.pdf`, `exports/cloud_healthy.csv`: pemeriksaan laporan.
- `anonymous_browser_http_check.json`: akses tanpa sesi pemilik.
- `media_fix_actions_status.json`, `media_fix_actions_job.log`: hasil Linux terbaru.

Arsip bukti disimpan lokal dan dikecualikan dari Git; sumber aplikasi dan dokumentasi ini dikirim ke repositori GitHub yang pada verifikasi akhir berstatus publik. Riwayat hasil tetap per sesi, sehingga pengguna perlu mengunduh laporan bila ingin menyimpannya.
