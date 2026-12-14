# KOMETA — Sistem Korespondensi & Persetujuan Organisasi Kemahasiswaan
**Universitas Budi Luhur**

Aplikasi web full-stack multi-user untuk pengelolaan surat kemahasiswaan, birokrasi persetujuan berjenjang per kategori KBOM (`Himpunan`, `BEM Fakultas`, `UKM`, `Komunitas`), tanda tangan QR per pejabat & verifikasi publik kriptografis, notifikasi email otomatis berbasis giliran aktif, kalender peminjaman fasilitas, serta analitik eksekutif dengan ekspor PDF & Excel (`.xlsx`).

---

## Struktur Proyek

```text
KOMETA/
├── frontend/                  # Aplikasi React + Vite + TypeScript siap deploy ke Vercel
├── backend/                   # Aplikasi Django + DRF + SimpleJWT + Celery + Swagger siap deploy ke Render
├── database/                  # Mermaid ERD, SQL inisialisasi MariaDB 10.11 & Oracle OCI, dokumentasi migrasi
├── docs/                      # 10 panduan lengkap instalasi, deployment, API, workflow, email, QR, testing
├── src/ & server.ts           # Live AI Studio preview bundle (React + Express + SQLite fallback)
├── README.md
└── KOMETA_DEPLOYMENT_CHECKLIST.md
```

---

## Teknologi Utama

- **Frontend**: React 19, Vite, TypeScript, React Router, CSS Prototype14 (Light & Dark mode, ID & EN), `qrcode`, `jsqr`, `xlsx`.
- **Backend**: Python 3.11+, Django 5.2, Django REST Framework, `djangorestframework-simplejwt`, `django-cors-headers`, `drf-spectacular` (Swagger/OpenAPI), `Celery` + `Redis`, `ReportLab` (PDF), `OpenPyXL` (Excel `.xlsx`), `qrcode` + `Pillow`.
- **Database**:
  - Development: **MariaDB 10.11** (`DB_ENGINE=mariadb`)
  - Production: **Oracle Database pada OCI** (`DB_ENGINE=oracle`, driver `oracledb`)
- **Hosting Target**: **Vercel** (`frontend/`) & **Render** (`backend/`).

---

## Quick Start Lokal

Lihat panduan lengkap di [`docs/installation.md`](docs/installation.md).

1. **Database**: Jalankan `database/mariadb/01_init.sql` pada MariaDB 10.11 lokal.
2. **Backend**:
   ```bash
   cd backend
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   python manage.py migrate
   python manage.py init_reference_data
   # Opsional: buat akun Admin via CLI, atau langsung via layar Setup Pertama Kali di browser
   python manage.py createsuperuser
   python manage.py runserver 0.0.0.0:8000
   ```
3. **Frontend**:
   ```bash
   cd frontend
   npm install
   cp .env.example .env
   npm run dev
   ```

### Clean Initialization (Tanpa Akun Seed / Data Dummy)
Aplikasi dimulai dari kondisi **nol data operasional** (belum ada akun pengguna, organisasi KBOM, unit, pejabat, fasilitas, template operasional, workflow, maupun surat):
- Saat pertama kali dibuka dengan database kosong, layar **Setup Pertama Kali** (`POST /api/auth/bootstrap-admin/`) mengizinkan pembuatan **1 akun Administrator pertama** secara atomik (endpoint otomatis terkunci permanen setelah Admin pertama terdaftar), atau gunakan `python manage.py createsuperuser`.
- Setelah masuk sebagai **Admin**, bangun seluruh master data operasional dari nol melalui dashboard Admin: Unit & Pejabat Kampus, Fasilitas Kampus, Organisasi KBOM & Anggota, Pengguna, Template Surat, serta Alur Persetujuan.

---

## Dokumentasi Lengkap

- [`docs/installation.md`](docs/installation.md) — Instalasi MariaDB 10.11, Django, Celery/Redis, Vite
- [`docs/deployment_vercel.md`](docs/deployment_vercel.md) — Deployment Frontend ke Vercel
- [`docs/deployment_render.md`](docs/deployment_render.md) — Deployment Backend & Worker ke Render
- [`docs/deployment_oracle.md`](docs/deployment_oracle.md) — Deployment Oracle OCI & Wallet/TLS
- [`docs/api_documentation.md`](docs/api_documentation.md) — Spesifikasi REST API & Swagger
- [`docs/workflow_documentation.md`](docs/workflow_documentation.md) — Birokrasi KBOM, 4 Lembar Pengesahan, Sequential & Parallel
- [`docs/email_documentation.md`](docs/email_documentation.md) — Email SMTP Turn-Based & Outbox Idempotency
- [`docs/qr_documentation.md`](docs/qr_documentation.md) — QR Persetujuan Per Pejabat & Verifikasi Final
- [`docs/testing_documentation.md`](docs/testing_documentation.md) — Suite Pengujian Otomatis & Batasan Lingkungan
- [`docs/troubleshooting.md`](docs/troubleshooting.md) — Penanganan Masalah Umum
- [`database/database_documentation.md`](database/database_documentation.md) — ERD & Migrasi MariaDB -> Oracle
