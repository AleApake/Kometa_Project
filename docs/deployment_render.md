# Panduan Deployment Backend ke Render — KOMETA

Backend KOMETA dibangun dengan **Python + Django 5.2 + DRF + Gunicorn + WhiteNoise** di folder `backend/`, terhubung ke **Layerbase MariaDB 10.11** (`cedar.cloud.layerbase.dev:31262`) dan melayani frontend **Vercel** (`https://kometa-nine.vercel.app`).

---

## 1. File Konfigurasi Render

- `backend/requirements.txt`: Library Python termasuk `Django`, `djangorestframework`, `djangorestframework-simplejwt`, `django-cors-headers`, `PyMySQL`, `cryptography`, `gunicorn`, `whitenoise`, `celery`, `redis`, `reportlab`, `openpyxl`, `qrcode`.
- `backend/build.sh`: Menjalankan `pip install`, `collectstatic --noinput`, `migrate --noinput`, dan `init_reference_data`.
- `backend/render.yaml`: Blueprint IaC untuk Web Service `kometa-api` dengan health check `/api/health/`.

---

## 2. Langkah Deployment di Render

1. Push repository GitHub baru yang berisi kode revisi KOMETA.
2. Di **Render Dashboard**, pilih **New + -> Web Service** (atau **Blueprint** memakai `backend/render.yaml`):
   - **Root Directory**: `backend`
   - **Runtime**: Python 3
   - **Build Command**: `./build.sh`
   - **Start Command**: `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --timeout 120`
   - **Health Check Path**: `/api/health/`
3. Setelah Web Service terbuat dan mendapatkan URL publik (misal `https://kometa-api-xxxx.onrender.com`), perbarui environment variable `BACKEND_URL` di Render dan `VITE_API_BASE_URL` di Vercel.

---

## 3. Environment Variables pada Render

Lihat daftar lengkap di [`docs/environment_variables.md`](environment_variables.md). Ringkasan inti:

- **Core & Security**: `DJANGO_SETTINGS_MODULE=config.settings.production`, `DEBUG=False`, `TIME_ZONE=Asia/Jakarta`, `DJANGO_SECRET_KEY`, `JWT_SECRET`, `QR_HMAC_SECRET`.
- **Origin & URL**: `FRONTEND_URL=https://kometa-nine.vercel.app`, `BACKEND_URL=<URL-RENDER-ANDA>`, `ALLOWED_HOSTS=.onrender.com`, `CORS_ALLOWED_ORIGINS=https://kometa-nine.vercel.app`, `CSRF_TRUSTED_ORIGINS=https://kometa-nine.vercel.app`.
- **Layerbase MariaDB**: `DB_NAME=kometa_db`, `DB_USER=kometa_django`, `DB_PASSWORD`, `DB_HOST=cedar.cloud.layerbase.dev`, `DB_PORT=31262`, `DB_CONNECT_TIMEOUT=10`, `DB_CONN_MAX_AGE=60`, `DB_SSL_MODE`.
- **SMTP Email**: `CELERY_TASK_ALWAYS_EAGER=True`, `SMTP_HOST=smtp.gmail.com`, `SMTP_PORT=587`, `SMTP_USE_TLS=True`, `SMTP_USER=jalerbelajar@gmail.com`, `SMTP_PASS` *(Gmail App Password)*, `SMTP_FROM="KOMETA UBL <jalerbelajar@gmail.com>"`.

---

## 4. Penyimpanan Lampiran & Media

Filesystem container Render bersifat **ephemeral** (hilang saat redeploy). Untuk penyimpanan file lampiran permanen lintas redeploy di production, aktifkan Object Storage (`STORAGE_BACKEND=s3`, isi kredensial bucket S3/Cloudflare R2). Jika masih pada tahap uji coba awal dengan `STORAGE_BACKEND=local`, lampiran tersimpan di container hingga redeploy berikutnya.

---

## 5. Inisialisasi Pertama & Akun Admin Pertama

`build.sh` sudah menjalankan `migrate --noinput` dan `init_reference_data` (hanya lookup `Role` dan `OrganizationCategory`, **0 akun seed & 0 data dummy**).

Setelah deploy sukses:
1. Verifikasi `/api/health/` mengembalikan `{"status": "ok", "database": true, "engine": "mysql"}`.
2. Buka `https://kometa-nine.vercel.app` -> layar **Setup Pertama Kali** tampil otomatis untuk membuat akun Administrator pertama (atau jalankan `python manage.py createsuperuser` via Render Shell).
