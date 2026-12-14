# Panduan Instalasi & Pengembangan Lokal — KOMETA

Dokumen ini menjelaskan langkah menjalankan **KOMETA** secara lokal menggunakan **MariaDB 10.11** (lokal atau **Layerbase**), **Django REST Framework**, dan **React + Vite**.

---

## 1. Prasyarat Perangkat Lunak

- **Python**: 3.11 atau 3.12 (`python3 --version`)
- **Node.js**: 20 LTS atau 22 LTS (`node --version`)
- **MariaDB Client / Server**: 10.11 (`mariadb --version`)
- **Git**

---

## 2. Setup Database MariaDB 10.11

- **Menggunakan Layerbase (`cedar.cloud.layerbase.dev:31262`)**: Pastikan IP jaringan lokal Anda diizinkan jika ada IP allowlist, lalu gunakan `DB_NAME=kometa_db`, `DB_USER=kometa_django`, dan `DB_PASSWORD` pada `backend/.env`.
- **Menggunakan MariaDB 10.11 Lokal**:
  ```bash
  sudo systemctl start mariadb
  sudo mariadb < database/mariadb/01_init.sql
  ```
  Ganti password placeholder di `database/mariadb/01_init.sql` dan sesuaikan `DB_HOST=127.0.0.1` khusus di `backend/.env` lokal (`development`).

---

## 3. Setup Backend Django

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` (jangan commit ke Git) dan isi `DB_PASSWORD`, `SMTP_PASS`, `DJANGO_SECRET_KEY`, `JWT_SECRET`, serta `QR_HMAC_SECRET`.

Jalankan migrasi dan inisialisasi tabel referensi dasar (`Role` & `OrganizationCategory`, tanpa akun seed maupun data dummy):

```bash
python manage.py migrate
python manage.py init_reference_data
python manage.py createsuperuser  # opsional; atau buat Admin pertama lewat layar Setup Pertama Kali
python manage.py runserver 0.0.0.0:8000
```

---

## 4. Setup Frontend React + Vite

```bash
cd frontend
npm install
cp .env.example .env
```

Untuk pengembangan lokal, set `frontend/.env` menjadi:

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

1. Buka `http://localhost:8000/api/health/` -> harus mengembalikan `{"status": "ok", "database": true, "engine": "mysql"}`.
2. Buka `http://localhost:8000/api/docs/` -> Swagger UI OpenAPI dapat dibuka.
3. Buka `http://localhost:5173`: pada database kosong, layar **Setup Pertama Kali** tampil untuk membuat akun Administrator pertama, lalu konfigurasi Fakultas/Unit, Pejabat, Fasilitas, Organisasi KBOM, Pengguna, Template Surat, dan Workflow dari Dashboard Admin.
