# Panduan Deployment Frontend ke Vercel — KOMETA

Frontend KOMETA dibangun menggunakan **React + Vite + TypeScript** di folder `frontend/` dan dikonfigurasi agar siap di-deploy ke **Vercel**.

---

## 1. File Konfigurasi yang Tersedia

- `frontend/vercel.json`: Menyediakan aturan rewrite SPA agar seluruh route React Router (`/dashboard`, `/surat/...`, `/verifikasi/...`) mengarah ke `/index.html`, serta header keamanan dasar (`X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy` untuk akses kamera scanner QR).
- `frontend/.env.example`: Berisi variabel `VITE_API_BASE_URL`.
- `frontend/vite.config.ts`: Build output ke `dist/`.

---

## 2. Langkah Deployment di Vercel Dashboard

1. Push repository ke GitHub / GitLab / Bitbucket.
2. Login ke **Vercel** -> **Add New Project** -> pilih repository KOMETA.
3. Atur **Root Directory** menjadi:
   ```
   frontend
   ```
4. Pastikan **Build & Development Settings**:
   - **Framework Preset**: Vite
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
5. Tambahkan **Environment Variables** pada Vercel Project Settings:
   - `VITE_API_BASE_URL`: URL publik backend Render Anda + `/api`, contoh:
     ```
     https://kometa-api.onrender.com/api
     ```
   *(Jangan menggunakan trailing slash setelah `/api` dan jangan pernah hardcode `localhost`.)*
6. Klik **Deploy**.

---

## 3. Penyesuaian Wajib di Backend Render

Setelah Vercel memberikan domain produksi (misalnya `https://kometa-ubl.vercel.app`), perbarui environment variable di Render Web Service (`backend`):

- `FRONTEND_URL=https://kometa-ubl.vercel.app`
- `CORS_ALLOWED_ORIGINS=https://kometa-ubl.vercel.app`
- `CSRF_TRUSTED_ORIGINS=https://kometa-ubl.vercel.app`

Tanpa mengaktifkan domain Vercel di `CORS_ALLOWED_ORIGINS`, browser akan memblokir permintaan API dan autentikasi JWT.

---

## 4. Verifikasi Pasca-Deploy

1. Buka `https://<domain-vercel>/login` dan pastikan aset dimuat tanpa error 404.
2. Buka `https://<domain-vercel>/verifikasi/<token-valid>` dan pastikan rewrite SPA bekerja pada direct reload (`F5`).
3. Uji login dan periksa tab Network di DevTools bahwa permintaan mengarah ke `https://<domain-render>/api/...`.
