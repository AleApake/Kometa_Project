# Panduan Instalasi & Pengembangan Lokal — KOMETA

Dokumen ini menjelaskan langkah demi langkah menjalankan **KOMETA** secara lokal menggunakan **MariaDB 10.11**, **Redis**, **Django REST Framework**, dan **React + Vite**.

---

## 1. Prasyarat Perangkat Lunak

- **Python**: 3.11 atau 3.12 (`python3 --version`)
- **Node.js**: 20 LTS atau 22 LTS (`node --version`)
- **MariaDB Server**: 10.11 (`mariadb --version`)
- **Redis Server**: 7.x (`redis-server --version`) — opsional di mode eager development, wajib untuk Celery worker async
- **Git**

---

## 2. Setup Database MariaDB 10.11

1. Install MariaDB 10.11 (Ubuntu/Debian/macOS Homebrew/Windows Installer).
2. Jalankan service MariaDB:
   ```bash
   sudo systemctl start mariadb
   ```
3. Jalankan script SQL inisialisasi:
   ```bash
   sudo mariadb < database/mariadb/01_init.sql
   ```
   Sesuaikan password user `kometa_app` di dalam `database/mariadb/01_init.sql` sebelum produksi lokal.

---

## 3. Setup Backend Django

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` dan isi:
- `DJANGO_SECRET_KEY`: string acak minimal 50 karakter
- `DB_ENGINE=mariadb`
- `DB_NAME=kometa_db`, `DB_USER=kometa_app`, `DB_PASSWORD=...`, `DB_HOST=127.0.0.1`, `DB_PORT=3306`
- `FRONTEND_URL=http://localhost:5173`
- `CORS_ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000`
- Konfigurasi SMTP (`EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`).

Jalankan migrasi dan inisialisasi tabel referensi dasar (`Role` & `OrganizationCategory`, tanpa akun seed maupun data dummy):

```bash
python manage.py migrate
python manage.py init_reference_data
python manage.py createsuperuser  # opsional; atau buat Admin pertama langsung lewat UI
python manage.py runserver 0.0.0.0:8000
```

### Menjalankan Celery Worker (Background Email Queue)

Di terminal terpisah (dengan Redis aktif):

```bash
cd backend
source .venv/bin/activate
celery -A config worker -l info
```

Jika belum mengaktifkan worker Celery saat development lokal, atur `CELERY_TASK_ALWAYS_EAGER=True` di `backend/.env` agar tugas email tetap dieksekusi langsung melalui SMTP atau backend email yang dikonfigurasi.

---

## 4. Setup Frontend React + Vite

```bash
cd frontend
npm install
cp .env.example .env
```

Pastikan `frontend/.env` berisi:

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

Jalankan server Vite development:

```bash
npm run dev
```

Akses aplikasi pada `http://localhost:5173`.

---

## 5. Verifikasi Cepat

1. Buka `http://localhost:8000/api/health/` -> harus mengembalikan status `200 OK` beserta status koneksi database.
2. Buka `http://localhost:8000/api/docs/` -> Swagger UI OpenAPI dapat dibuka.
3. Buka frontend (`http://localhost:5173`): pada database kosong, layar **Setup Pertama Kali** tampil untuk membuat akun Administrator pertama, lalu konfigurasi Unit, Pejabat, Fasilitas, Organisasi KBOM, Pengguna, Template Surat, dan Workflow langsung dari Dashboard Admin.
