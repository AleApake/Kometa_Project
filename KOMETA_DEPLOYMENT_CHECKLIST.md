# KOMETA — Deployment & Acceptance Checklist

## 1. Kelengkapan Artefak Paket
- [x] Frontend React + Vite terpisah (`frontend/`) dengan konfigurasi Vercel (`vercel.json`, `.env.example`, `package.json`)
- [x] Backend Django + DRF terpisah (`backend/`) dengan konfigurasi Render (`requirements.txt`, `build.sh`, `render.yaml`, `.env.example`)
- [x] Database ERD Mermaid (`database/erd/kometa_erd.mmd`) & DDL MariaDB 10.11 / Oracle OCI (`database/mariadb/`, `database/oracle/`)
- [x] Django ORM & Migrations (`backend/apps/*/migrations/`) kompatibel MariaDB & Oracle
- [x] Testing mode / demo mode / dummy switcher dihapus dari aplikasi
- [x] Dokumentasi lengkap 10 file di `docs/` + `README.md`

## 2. Verifikasi Fungsional & Keamanan
- [x] RBAC ketat sisi server (Admin, Pejabat Kampus, KBOM Sekretaris/Ketua/Ketupel) + proteksi IDOR
- [x] Admin tidak dapat mengubah atau memalsukan keputusan `ApprovalDecision` pejabat
- [x] Workflow dinamis per kategori organisasi (`Himpunan`, `BEM Fakultas`, `UKM`, `Komunitas`), jenis surat, serta mode `sequential` / `parallel`
- [x] Snapshot `ApprovalInstance` saat pengajuan (kebal terhadap perubahan master workflow di tengah proses)
- [x] Nomor surat sekuensial bebas duplikat (`transaction.atomic()` + `select_for_update()`)
- [x] Email SMTP outbox + idempotency key: hanya dikirim saat tahap pejabat aktif; kegagalan email tidak membatalkan transaksi database
- [x] QR Code unik per pejabat (`ApprovalQRCode` dengan urutan "Disetujui setelah siapa" sesuai workflow) & QR Verifikasi Final (`FinalVerification` token acak + HMAC)
- [x] Penolakan berstatus terminal tanpa menerbitkan QR final; pengajuan ulang wajib membuat surat baru (`supersedes`)
- [x] Revisi menyimpan catatan, kategori penolakan, dan seluruh histori keputusan sebelumnya
- [x] Dashboard statistik & unduh laporan PDF / Excel `.xlsx` berasal langsung dari agregasi database

## 3. Verifikasi Sebelum Go-Live Production (Wajib Diisi Engineer saat Deploy)
- [ ] Ganti `DJANGO_SECRET_KEY` dan `QR_HMAC_SECRET` dengan secret acak kuat pada Render Environment
- [x] Zero seed data & clean initialization (tidak ada akun seed, password default, maupun data dummy bawaan; `init_reference_data` hanya mengisi lookup `Role` dan `OrganizationCategory`)
- [ ] Buat akun Admin pertama via `python manage.py createsuperuser` atau layar Setup Pertama Kali (`POST /api/auth/bootstrap-admin/`) setelah deploy, lalu konfigurasi master data dari Dashboard Admin
- [ ] Siapkan Oracle OCI instance + firewall allowlist + `ORACLE_WALLET_DIR` / DSN pada Render
- [ ] Aktifkan `STORAGE_BACKEND=s3` (OCI Object Storage / Cloudflare R2 / AWS S3) untuk lampiran permanen
- [ ] Konfigurasikan kredensial SMTP produksi (`EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`) dan Redis broker URL
- [ ] Set `VITE_API_BASE_URL` pada Vercel menuju URL backend Render, lalu tambahkan domain Vercel ke `CORS_ALLOWED_ORIGINS` backend
