# Panduan Deployment Backend ke Render — KOMETA

Backend KOMETA dibangun dengan **Python + Django + DRF + Gunicorn + WhiteNoise + Celery** di folder `backend/` dan dilengkapi `render.yaml` serta `build.sh`.

---

## 1. File Konfigurasi Render

- `backend/requirements.txt`: Seluruh library Python termasuk `gunicorn`, `whitenoise`, `oracledb`, `mysqlclient`/`PyMySQL`, `celery`, `redis`, `reportlab`, `openpyxl`, `qrcode`.
- `backend/build.sh`: Menjalankan `pip install`, `collectstatic --noinput`, dan `migrate --noinput`.
- `backend/render.yaml`: Blueprint IaC untuk Web Service API, Celery Worker, dan Redis.

---

## 2. Langkah Deployment di Render

1. Push repository ke GitHub/GitLab.
2. Di **Render Dashboard**, pilih **New + -> Blueprint** (menggunakan `backend/render.yaml`) atau buat **Web Service** manual dengan:
   - **Root Directory**: `backend`
   - **Runtime**: Python 3
   - **Build Command**: `./build.sh`
   - **Start Command**: `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 3 --timeout 120`
   - **Health Check Path**: `/api/health/`
3. Tambahkan **Render Key Value / Managed Redis** (atau Redis eksternal) untuk broker Celery `REDIS_URL`.
4. Buat **Background Worker** dengan Root Directory `backend`:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `celery -A config worker -l info`

---

## 3. Environment Variables Wajib di Render

Isi seluruh secret melalui **Render Environment** (jangan commit `.env` ke Git):

- `DJANGO_SETTINGS_MODULE=config.settings.production`
- `DJANGO_SECRET_KEY=<random-50+-chars>`
- `DEBUG=False`
- `ALLOWED_HOSTS=kometa-api.onrender.com`
- `FRONTEND_URL=https://kometa-ubl.vercel.app`
- `CORS_ALLOWED_ORIGINS=https://kometa-ubl.vercel.app`
- `DB_ENGINE=oracle`
- `ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN` (dan `ORACLE_WALLET_DIR` / `ORACLE_WALLET_PASSWORD` jika memakai mTLS Autonomous DB)
- `REDIS_URL=rediss://...`
- `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS=True`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`
- `QR_HMAC_SECRET=<random-secret>`
- Konfigurasi Object Storage eksternal (`STORAGE_BACKEND=s3`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_STORAGE_BUCKET_NAME`, `AWS_S3_ENDPOINT_URL`, `AWS_S3_REGION_NAME`).

---

## 4. Penyimpanan File Permanen (Wajib)

**PERINGATAN**: Filesystem container Render bersifat **ephemeral** (hilang setiap restart/deploy ulang).

- Untuk production, **wajib** mengaktifkan `STORAGE_BACKEND=s3` (kompatibel dengan Oracle Cloud Object Storage S3-Compatibility API, Cloudflare R2, atau AWS S3) agar lampiran surat (`LetterAttachment`), logo organisasi (`Organization`), dan PDF arsip tersimpan permanen.
- Pastikan bucket dikonfigurasi private; file diunduh melalui endpoint terotorisasi `/api/letters/<id>/attachments/<att_id>/download/` dan `/api/letters/<id>/pdf/`.

---

## 5. Inisialisasi Referensi Dasar & Superuser Production

Jalankan satu kali melalui **Render Shell** setelah deploy pertama sukses (hanya mengisi tabel referensi `Role` dan `OrganizationCategory`, tanpa data dummy operasional):

```bash
python manage.py init_reference_data
python manage.py createsuperuser
```

Jika `createsuperuser` belum dijalankan, halaman login frontend akan menampilkan form **Setup Pertama Kali** sekali pakai untuk membuat akun Administrator pertama sebelum mengunci endpoint bootstrap secara permanen.

