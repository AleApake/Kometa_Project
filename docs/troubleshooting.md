# Panduan Troubleshooting — KOMETA

## 1. Error Koneksi MariaDB 10.11 (`Can't connect to MySQL server` / `mysqlclient`)
- Pastikan service MariaDB aktif: `sudo systemctl status mariadb`.
- Pada Linux jika `mysqlclient` gagal compile saat `pip install`, install header sistem terlebih dahulu (`sudo apt install libmariadb-dev pkg-config build-essential`) atau gunakan fallback driver `PyMySQL` yang sudah disertakan di `requirements.txt`.
- Pastikan database dan privilege sudah dibuat memakai `database/mariadb/01_init.sql` dengan charset `utf8mb4`.

## 2. Error Oracle OCI (`DPY-6005` / `ORA-12514` / Wallet TLS)
- Pastikan `ORACLE_WALLET_DIR` mengarah ke direktori ekstrak Wallet yang berisi `ewallet.pem`, `tnsnames.ora`, dan `sqlnet.ora`.
- Periksa apakah IP keluar Render/lokal sudah diizinkan di **OCI Autonomous DB -> Network -> Access Control List (ACL)**.
- Pastikan panjang identifier atau migration dijalankan dengan `DB_ENGINE=oracle` dan `DJANGO_SETTINGS_MODULE=config.settings.production`.

## 3. CORS Error antara Vercel dan Render
- Error `No 'Access-Control-Allow-Origin' header`:
  - Periksa `CORS_ALLOWED_ORIGINS` di Render — harus memuat origin lengkap dengan `https://` dan **tanpa trailing slash** (contoh: `https://kometa-ubl.vercel.app`).
  - Periksa `VITE_API_BASE_URL` di Vercel — harus mengarah ke `https://<service>.onrender.com/api`.

## 4. Email Tidak Terkirim (`EmailLog.status = FAILED`)
- Periksa halaman **Admin -> Email Logs** atau jalankan inspeksi `EmailLog` untuk melihat `error_message` SMTP aktual.
- Pastikan untuk Gmail Anda menggunakan **App Password**, bukan kata sandi akun reguler.
- Pastikan worker Celery berjalan (`celery -A config worker -l info`) bila `CELERY_TASK_ALWAYS_EAGER=False`.
- Gunakan tombol **Retry** untuk mengirim ulang tanpa membuat duplikasi.

## 5. Lampiran Hilang Setelah Redeploy Render
- Render memakai disk container sementara (*ephemeral*). Aktifkan `STORAGE_BACKEND=s3` pada Render environment agar semua unggahan tersimpan permanen di bucket S3/R2/OCI Object Storage.

## 6. Kamera QR Scanner Tidak Muncul di `#/verifikasi`
- Browser mewajibkan koneksi **HTTPS** (kecuali `localhost`) agar API `navigator.mediaDevices.getUserMedia` diizinkan.
- Pastikan header `Permissions-Policy` tidak memblokir kamera (`camera=(self)` sudah dikonfigurasi pada `frontend/vercel.json`).
- Sebagai alternatif instan di desktop tanpa webcam, gunakan tombol **Unggah Gambar QR** (`jsQR`) atau masukkan token manual.
