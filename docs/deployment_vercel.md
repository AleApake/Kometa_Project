# Panduan Deployment Frontend ke Vercel — KOMETA

Frontend KOMETA dibangun menggunakan **React 19 + Vite + TypeScript + Tailwind CSS** di folder `frontend/` dan dikonfigurasi untuk domain Vercel **`https://kometa-nine.vercel.app`**.

---

## 1. File Konfigurasi yang Tersedia

- `frontend/vercel.json`: Aturan SPA rewrite ke `/index.html` serta header keamanan (`X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy: camera=(self)` untuk pemindaian QR).
- `frontend/.env.example`: Mendefinisikan `VITE_API_BASE_URL`.
- `frontend/vite.config.ts`: Build output ke `dist/`.

---

## 2. Langkah Menghubungkan Repository GitHub Baru ke Vercel

1. Push repository KOMETA hasil revisi ke repository GitHub baru Anda.
2. Di **Vercel Dashboard**, buka project **`kometa-nine`** (atau **Add New Project**) -> hubungkan ke repository GitHub baru tersebut.
3. Atur **Project Settings -> General**:
   - **Root Directory**: `frontend`
   - **Framework Preset**: Vite
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
4. Atur **Project Settings -> Environment Variables**:
   - `VITE_API_BASE_URL`: URL publik backend Render Anda + `/api` (tanpa trailing slash), contoh format:
     ```text
     https://<nama-service-render>.onrender.com/api
     ```
5. Klik **Redeploy** agar bundle Vite membaca nilai `VITE_API_BASE_URL` yang baru.

---

## 3. Sinkronisasi CORS & CSRF di Render

Pastikan di **Render Dashboard -> Environment** untuk backend terpasang:
- `FRONTEND_URL=https://kometa-nine.vercel.app`
- `CORS_ALLOWED_ORIGINS=https://kometa-nine.vercel.app`
- `CSRF_TRUSTED_ORIGINS=https://kometa-nine.vercel.app`

---

## 4. Verifikasi Pasca-Deploy

1. Buka `https://kometa-nine.vercel.app` -> pastikan tampilan **Setup Pertama Kali** (atau Login) terbuka tanpa error console.
2. Periksa DevTools -> tab **Network** bahwa request API mengarah ke `<BACKEND_URL>/api/...` dengan status HTTP `200`/`201` dan header CORS valid.
3. Uji direct reload pada `#/verifikasi` serta kamera/unggah gambar QR scanner.
