# Panduan Troubleshooting — KOMETA

## 1. Error Koneksi Layerbase MariaDB 10.11 (`Can't connect to MySQL server` / `Lost connection`)
- Pastikan `DB_HOST=cedar.cloud.layerbase.dev`, `DB_PORT=31262`, `DB_NAME=kometa_db`, `DB_USER=kometa_django`, dan `DB_PASSWORD` terisi benar pada Render Environment.
- Pastikan Layerbase mengizinkan koneksi eksternal dari IP keluar Render.
- Jika muncul error SSL/TLS (`Access denied` / `SSL connection required`), uji set `DB_SSL_MODE=required` (atau pasang `DB_SSL_CA` jika disediakan penyedia).
- `CONN_HEALTH_CHECKS=True` dan `DB_CONN_MAX_AGE=60` sudah aktif di `settings/base.py` untuk mencegah error koneksi idle `MySQL server has gone away`.

## 2. Error `ImproperlyConfigured` Saat Boot Production di Render
- `backend/config/settings/production.py` wajib menerima `DJANGO_SECRET_KEY`, `JWT_SECRET`, `QR_HMAC_SECRET`, serta menolak `DB_HOST=localhost` atau `127.0.0.1`. Pastikan semua variabel ini terisi di Render Dashboard -> Environment.

## 3. CORS / CSRF Error antara Vercel (`https://kometa-nine.vercel.app`) dan Render
- Error `No 'Access-Control-Allow-Origin' header`:
  - Periksa `CORS_ALLOWED_ORIGINS` & `FRONTEND_URL` di Render — harus `https://kometa-nine.vercel.app` **tanpa trailing slash**.
  - Periksa `VITE_API_BASE_URL` di Vercel — harus mengarah ke `https://<service-render>.onrender.com/api` lalu lakukan **Redeploy** di Vercel agar bundle Vite memperbarui env var build-time.

## 4. Email Tidak Terkirim (`EmailLog.status = FAILED`)
- Periksa halaman **Admin -> Email Logs** untuk melihat `error_message` SMTP aktual.
- Untuk Gmail (`SMTP_HOST=smtp.gmail.com`, `SMTP_PORT=587`, `SMTP_USER=jalerbelajar@gmail.com`), **wajib menggunakan Google App Password** di `SMTP_PASS` (bukan kata sandi login Gmail reguler).
- Pastikan `CELERY_TASK_ALWAYS_EAGER=True` bila belum menjalankan Celery worker + Redis terpisah.
- Gunakan tombol **Retry** pada Admin Email Logs untuk mengirim ulang tanpa duplikasi (`idempotency_key`).

## 5. Lampiran Hilang Setelah Redeploy Render
- Render memakai disk container sementara (*ephemeral*). Aktifkan `STORAGE_BACKEND=s3` pada Render environment agar unggahan tersimpan permanen di bucket S3/Cloudflare R2.

## 6. Kamera QR Scanner Tidak Muncul di `#/verifikasi`
- Browser mewajibkan **HTTPS** agar `navigator.mediaDevices.getUserMedia` diizinkan (`https://kometa-nine.vercel.app` sudah HTTPS dan header `Permissions-Policy: camera=(self)` telah diset di `frontend/vercel.json`).
- Sebagai alternatif di desktop tanpa kamera, gunakan tombol **Unggah Gambar QR** (`jsQR`) atau masukkan kode token manual.
