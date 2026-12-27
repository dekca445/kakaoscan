# Video hero KakaoScan

Ketiga footage pengguna telah digabung menjadi loop 25,625 detik dengan crossfade satu detik.

- `kakaoscan-hero-1080p.mp4`: 1920 × 1080, 6.909.149 byte.
- `kakaoscan-hero-720p.mp4`: 1280 × 720, 3.058.300 byte.
- `kakaoscan-hero-poster.jpg`: poster fallback, 160.186 byte.
- `hero_manifest.json`: sumber, checksum, perintah encoding, dan hasil verifikasi.

Keduanya H.264/yuv420p, 24 fps, tanpa audio, dengan MP4 faststart. Seluruh frame berhasil didekode saat verifikasi lokal. Berkas asli di folder `Assets` tidak diubah.

Gunakan versi 1080p untuk tampilan besar dan 720p untuk pemuatan lebih ringan. Saat integrasi Streamlit, atur URL aset lokal yang benar serta atribut autoplay, muted, loop, dan playsinline. Tampilkan poster saat reduced-motion aktif atau video gagal dimuat. Aset belum dipasang pada aplikasi dalam tahap persiapan ini.

Jalankan `python tools/prepare_hero_video.py --force` dari root Web untuk menghasilkan ulang dengan FFmpeg lokal, kemudian `python tools/verify_hero_video.py` untuk memverifikasi hasil.
