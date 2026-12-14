# KOMETA — Deployment & Acceptance Checklist (Layerbase MariaDB + Render + Vercel)

## 1. Kelengkapan Artefak Paket
- [x] Frontend React + Vite terpisah (`frontend/`) siap deploy ke Vercel (`vercel.json`, `.env.example`, `package.json`)
- [x] Backend Django + DRF terpisah (`backend/`) siap deploy ke Render (`requirements.txt`, `build.sh`, `render.yaml`, `.env.example`)
- [x] Konfigurasi & DDL **Layerbase MariaDB 10.11** (`database/erd/kometa_erd.mmd`, `database/mariadb/01_init.sql`) tanpa sisa konfigurasi Oracle
- [x] Django ORM & Migrations (`backend/apps/*/migrations/`) kompatibel penuh dengan MariaDB 10.11 (`utf8mb4`, `STRICT_TRANS_TABLES`)
- [x] Zero seed data & clean initialization (tanpa akun demo, password default, maupun data dummy)
- [x] Dokumentasi lengkap di `docs/` (termasuk `deployment_layerbase.md`, `deployment_render.md`, `deployment_vercel.md`, `environment_variables.md`) + `README.md`

## 2. Verifikasi Fungsional & Keamanan
- [x] RBAC ketat sisi server (Admin, Pejabat Kampus, KBOM Sekretaris/Ketua/Ketupel) + proteksi IDOR
- [x] Bootstrap Admin pertama atomik (`POST /api/auth/bootstrap-admin/`) yang otomatis terkunci permanen setelah Admin pertama terdaftar
- [x] Workflow dinamis per kategori organisasi (`Himpunan`, `BEM Fakultas`, `UKM`, `Komunitas`), jenis surat, serta mode `sequential` / `parallel`
- [x] Nomor surat sekuensial bebas duplikat (`transaction.atomic()` + `select_for_update()`)
- [x] Email SMTP outbox + idempotency key (`SMTP_HOST`/`SMTP_PORT`/`SMTP_USER`/`SMTP_PASS`/`SMTP_FROM`)
- [x] QR Code unik per pejabat (`ApprovalQRCode`) & QR Verifikasi Final (`FinalVerification` token acak + HMAC)
- [x] `production.py` mewajibkan `DJANGO_SECRET_KEY`, `JWT_SECRET`, `QR_HMAC_SECRET`, dan melarang `DB_HOST=localhost`

## 3. Verifikasi Saat Deploy Production (Wajib Diisi & Diuji di Render/Vercel/Layerbase)
- [ ] Isi `DB_PASSWORD` (Layerbase user `kometa_django`) dan `SMTP_PASS` (Gmail App Password `jalerbelajar@gmail.com`) di **Render Dashboard -> Environment**
- [ ] Verifikasi `DJANGO_SECRET_KEY`, `JWT_SECRET`, dan `QR_HMAC_SECRET` ter-generate/terisi di Render Environment
- [ ] Deploy Web Service Render (`./build.sh` -> `gunicorn`), catat URL publik Render, lalu isi `BACKEND_URL` di Render
- [ ] Uji endpoint `https://<backend-render>/api/health/` mengembalikan `{"status": "ok", "database": true, "engine": "mysql"}`
- [ ] Pasang `VITE_API_BASE_URL=https://<backend-render>/api` pada Vercel Project (`https://kometa-nine.vercel.app`) dan hubungkan ke repository GitHub baru, lalu **Redeploy**
- [ ] Buka `https://kometa-nine.vercel.app`, buat akun Admin pertama, uji CRUD, pengajuan & persetujuan surat, QR scan, email SMTP nyata, upload/download dokumen, serta persistensi setelah restart Render
- [ ] *(Opsional disarankan)* Aktifkan `STORAGE_BACKEND=s3` (Cloudflare R2 / AWS S3) untuk penyimpanan lampiran permanen melampaui redeploy Render
