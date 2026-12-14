# Panduan Konfigurasi & Deployment Layerbase MariaDB 10.11 — KOMETA

KOMETA menggunakan **MariaDB 10.11 pada Layerbase** sebagai database relasional utama untuk development terhubung maupun production pada **Render**.

---

## 1. Detail Koneksi Layerbase MariaDB 10.11

Konfigurasi yang telah diselaraskan di `backend/config/settings/base.py`:

| Parameter | Environment Variable | Nilai Konfigurasi |
|---|---|---|
| Engine | *(otomatis)* | `django.db.backends.mysql` (driver `PyMySQL` + `cryptography`) |
| Hostname | `DB_HOST` | `cedar.cloud.layerbase.dev` |
| Port | `DB_PORT` | `31262` |
| Nama Database | `DB_NAME` | `kometa_db` |
| Username | `DB_USER` | `kometa_django` |
| Password | `DB_PASSWORD` | *(diisi langsung pada Render Environment — jangan simpan di Git)* |
| Connect Timeout | `DB_CONNECT_TIMEOUT` | `10` detik |
| Connection Pooling | `DB_CONN_MAX_AGE` | `60` detik (`CONN_HEALTH_CHECKS=True`) |
| Zona Waktu | `TIME_ZONE` | `Asia/Jakarta` |
| Charset & SQL Mode | *(otomatis)* | `utf8mb4` & `STRICT_TRANS_TABLES` |

---

## 2. Konfigurasi SSL/TLS & Akses Jaringan dari Render

1. **Akses Eksternal / Firewall Allowlist**:
   - Pada dashboard Layerbase, pastikan akses TCP eksternal ke port `31262` diizinkan untuk koneksi dari **Render Web Service** (atau *public/authorized networks* sesuai kebijakan Layerbase).
2. **SSL/TLS Mode (`DB_SSL_MODE` / `DB_SSL_CA`)**:
   - **Tanpa SSL paksa** (default): kosongkan `DB_SSL_MODE` dan `DB_SSL_CA`.
   - **Wajib SSL tanpa file CA khusus**: set `DB_SSL_MODE=required`.
   - **Wajib SSL dengan CA certificate**: simpan isi atau file CA di secret mount Render lalu set `DB_SSL_CA=/etc/secrets/layerbase-ca.pem`.

---

## 3. Uji Koneksi, Migration & Inisialisasi Bersih

Setelah memasang `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DJANGO_SECRET_KEY`, `JWT_SECRET`, dan `QR_HMAC_SECRET`:

```bash
cd backend
export DJANGO_SETTINGS_MODULE=config.settings.production
python manage.py check --database default
python manage.py migrate --noinput
python manage.py init_reference_data
# Buat Admin pertama via CLI atau langsung melalui form Setup Pertama Kali di browser
python manage.py createsuperuser
```

---

## 4. Backup & Restore

```bash
# Backup logical harian/berkala:
mariadb-dump -h cedar.cloud.layerbase.dev -P 31262 -u kometa_django -p \
  --single-transaction --routines --triggers kometa_db | gzip > kometa_db_$(date +%F).sql.gz

# Restore:
gunzip -c kometa_db_YYYY-MM-DD.sql.gz | mariadb -h cedar.cloud.layerbase.dev -P 31262 -u kometa_django -p kometa_db
```
