# Daftar Environment Variables — KOMETA (Render & Vercel)

Dokumen ini merangkum seluruh environment variables yang wajib dikonfigurasi langsung melalui dashboard **Render** (Backend Django) dan **Vercel** (Frontend React/Vite). **Jangan pernah menyetor nilai rahasia asli ke GitHub atau chat.**

---

## 1. Backend Django (Render Dashboard -> Environment)

| Variabel | Status | Nilai / Contoh Pengisian | Keterangan |
|---|---|---|---|
| `DJANGO_SETTINGS_MODULE` | Wajib | `config.settings.production` | Memaksa konfigurasi keamanan & validasi production |
| `DEBUG` | Wajib | `False` | Jangan aktifkan `True` di production |
| `TIME_ZONE` | Wajib | `Asia/Jakarta` | Zona waktu penomoran surat & audit log |
| `DB_NAME` | Wajib | `kometa_db` | Nama database Layerbase MariaDB |
| `DB_USER` | Wajib | `kometa_django` | User database Layerbase MariaDB |
| `DB_PASSWORD` | **Rahasia (User)** | *(isi di Dashboard Render)* | Password user `kometa_django` dari Layerbase |
| `DB_HOST` | Wajib | `cedar.cloud.layerbase.dev` | Hostname Layerbase MariaDB (bukan `localhost`) |
| `DB_PORT` | Wajib | `31262` | Port TCP eksternal Layerbase MariaDB |
| `DB_CONNECT_TIMEOUT` | Wajib | `10` | Timeout koneksi DB (detik) |
| `DB_CONN_MAX_AGE` | Wajib | `60` | Umur koneksi persisten Django ORM (detik) |
| `DB_SSL_MODE` | Opsional | `""` / `required` | Set `required` jika Layerbase mewajibkan TLS |
| `DB_SSL_CA` | Opsional | `/etc/secrets/ca.pem` | Isi hanya jika Layerbase memberi file sertifikat CA |
| `DJANGO_SECRET_KEY` | **Rahasia (Auto/User)** | *(50+ karakter acak)* | Render `generateValue: true` atau isi random string |
| `JWT_SECRET` | **Rahasia (Auto/User)** | *(64+ karakter acak)* | Signing key terpisah untuk SimpleJWT (`HS256`) |
| `QR_HMAC_SECRET` | **Rahasia (Auto/User)** | *(32+ karakter acak)* | Kunci HMAC verifikasi QR keaslian surat |
| `FRONTEND_URL` | Wajib | `https://kometa-nine.vercel.app` | Origin frontend untuk CORS, CSRF & tautan email/QR |
| `BACKEND_URL` | **Wajib (Setelah Deploy)** | `https://<service>.onrender.com` | URL publik Render Web Service (otomatis masuk `ALLOWED_HOSTS` & `CSRF_TRUSTED_ORIGINS`) |
| `ALLOWED_HOSTS` | Wajib | `.onrender.com` | Host yang diizinkan menerima HTTP request |
| `CORS_ALLOWED_ORIGINS` | Wajib | `https://kometa-nine.vercel.app` | Origin frontend yang diizinkan memanggil API |
| `CSRF_TRUSTED_ORIGINS` | Wajib | `https://kometa-nine.vercel.app` | Origin terpercaya untuk Proteksi CSRF |
| `CELERY_TASK_ALWAYS_EAGER` | Wajib | `True` *(atau `False` jika memakai worker Redis)* | `True` mengirim email SMTP langsung dari outbox |
| `SMTP_HOST` | Wajib | `smtp.gmail.com` | Server SMTP |
| `SMTP_PORT` | Wajib | `587` | Port STARTTLS |
| `SMTP_USE_TLS` | Wajib | `True` | Aktifkan STARTTLS |
| `SMTP_USER` | Wajib | `jalerbelajar@gmail.com` | Akun pengirim SMTP |
| `SMTP_PASS` | **Rahasia (User)** | *(App Password Gmail)* | Buat via Google Account -> Security -> App Passwords (16 karakter) |
| `SMTP_FROM` | Wajib | `KOMETA UBL <jalerbelajar@gmail.com>` | Identitas pengirim pada email notifikasi |
| `STORAGE_BACKEND` | Opsional | `local` *(atau `s3` untuk bucket permanen)* | Gunakan `s3` agar unggahan bertahan antar redeploy Render |

---

## 2. Frontend React/Vite (Vercel Dashboard -> Settings -> Environment Variables)

| Variabel | Status | Nilai / Contoh Pengisian | Keterangan |
|---|---|---|---|
| `VITE_API_BASE_URL` | **Wajib** | `https://<service-render>.onrender.com/api` | URL backend Render diakhiri `/api` tanpa trailing slash |

---

## 3. Daftar Konfigurasi yang Masih Menunggu Saat/Setelah Provisioning

1. **Nilai `BACKEND_URL` (Render) & `VITE_API_BASE_URL` (Vercel)**: Didapat otomatis setelah Web Service Render dibuat pertama kali.
2. **Kredensial Rahasia di Render Environment**: `DB_PASSWORD`, `SMTP_PASS` (Gmail App Password), serta secret acak `DJANGO_SECRET_KEY`, `JWT_SECRET`, `QR_HMAC_SECRET`.
3. **Konfirmasi SSL/TLS Layerbase**: Apakah endpoint `cedar.cloud.layerbase.dev:31262` mewajibkan `DB_SSL_MODE=required` / CA certificate atau menerima koneksi TCP standar.
4. **Object Storage Permanen (Opsional/Disarankan Production)**: Kredensial `STORAGE_BACKEND=s3` (Cloudflare R2 / AWS S3) apabila lampiran dokumen harus bertahan melampaui siklus redeploy container Render.
