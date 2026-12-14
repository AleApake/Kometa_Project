# Panduan Konfigurasi & Deployment Oracle Database (OCI) — KOMETA

Dokumen ini menjelaskan konfigurasi database production **KOMETA** pada **Oracle Cloud Infrastructure (OCI)** menggunakan driver resmi Python `oracledb` (tanpa Oracle Instant Client melalui *Thin Mode* atau dengan mTLS Wallet).

> **Catatan Kejujuran Pengujian**: Koneksi langsung ke instance OCI production belum dijalankan dalam environment sandbox ini karena tidak terdapat kredensial/wallet OCI aktif. Seluruh DDL, parameter driver, dan konfigurasi environment berikut disiapkan agar siap diuji terhadap instance OCI Anda.

---

## 1. Pembuatan Database di OCI

Anda dapat memilih **Oracle Autonomous Transaction Processing (ATP)** (Free Tier / Dedicated) atau **Oracle Base Database Service**:

1. Masuk ke OCI Console -> **Oracle Database** -> **Autonomous Transaction Processing**.
2. Klik **Create Autonomous Database**:
   - Workload type: **Transaction Processing**
   - Deployment type: **Shared Infrastructure** (atau Serverless)
   - Database version: **19c** atau **23ai**
   - Admin password: simpan di password manager (jangan di source code).
3. Pada bagian **Network Access**:
   - Untuk keamanan optimal, pilih **Secure access from allowed IPs and VCNs only** dan tambahkan outbound static IP address dari **Render Web Service** serta IP administrator.
   - Jika menggunakan Base DB pada VCN private/public, buka **VCN Security List / Network Security Group (NSG)** pada port **1521** (atau **1522** untuk mTLS) hanya dari IP Render/VPN.

---

## 2. Driver Oracle (`python-oracledb`) & Konfigurasi Wallet / TLS

Django 5.2 mendukung library `oracledb>=2.4.0` secara bawaan.

### Opsi A — TLS Tanpa Wallet (One-Way TLS, disarankan untuk Render)
1. Di OCI ATP Console -> **Network** -> aktifkan **Allow mutual TLS (mTLS) = Disabled (Allow TLS)**.
2. Klik **DB Connection** -> salin connection string TLS (port `1521`), misal:
   ```
   (description=(retry_count=20)(retry_delay=3)(address=(protocol=tcps)(port=1521)(host=adb.ap-singapore-1.oraclecloud.com))(connect_data=(service_name=xxxxx_kometa_tp.adb.oraclecloud.com))(security=(ssl_server_dn_match=yes)))
   ```
3. Set `ORACLE_DSN` di Render ke string descriptor tersebut (atau host:port/service).

### Opsi B — Mutual TLS (mTLS dengan Wallet)
1. Unduh **Client Credentials (Wallet)** ZIP dari OCI Console -> **DB Connection**.
2. Ekstrak ke secret mount / volume Render (mis. `/etc/secrets/oracle_wallet`), JANGAN commit ke Git.
3. Set environment variables di Render:
   ```env
   DB_ENGINE=oracle
   ORACLE_USER=KOMETA_APP
   ORACLE_PASSWORD=<password_kometa_app>
   ORACLE_DSN=kometa_tp
   ORACLE_WALLET_DIR=/etc/secrets/oracle_wallet
   ORACLE_WALLET_PASSWORD=<wallet_password>
   ```
   `backend/config/settings/production.py` secara otomatis mengonfigurasi `OPTIONS={"config_dir": ..., "wallet_location": ..., "wallet_password": ...}` untuk `oracledb` Thin Mode.

---

## 3. Pembuatan User & Hak Akses Aplikasi

Login sebagai `ADMIN` ke OCI Database Actions / SQL Developer Web dan jalankan `database/oracle/01_init.sql`:

```sql
CREATE USER KOMETA_APP IDENTIFIED BY "<STRONG_PASSWORD>"
  DEFAULT TABLESPACE DATA
  TEMPORARY TABLESPACE TEMP
  QUOTA UNLIMITED ON DATA;

GRANT CREATE SESSION, CREATE TABLE, CREATE VIEW, CREATE SEQUENCE, CREATE TRIGGER, CREATE PROCEDURE TO KOMETA_APP;
```

*(Jangan menggunakan akun `ADMIN` untuk koneksi harian aplikasi.)*

---

## 4. Menjalankan Migration ke Oracle

Setelah environment variables production terpasang (dari mesin yang memiliki akses jaringan ke OCI atau Render Shell):

```bash
export DJANGO_SETTINGS_MODULE=config.settings.production
python manage.py check --database default
python manage.py migrate
python manage.py init_reference_data
python manage.py createsuperuser
```

Lihat pula bagian **Prosedur Migrasi Data dari MariaDB ke Oracle** pada `database/database_documentation.md`.

---

## 5. Backup & Recovery

1. **Automated Backups (OCI ATP)**: Autonomous Database melakukan backup otomatis harian dengan retensi 60 hari. Pastikan fitur ini aktif di menu **Backups**.
2. **Logical Export (`expdp` / Data Pump)** ke OCI Object Storage untuk arsip periodik:
   - Buat credential Object Storage di Oracle (`DBMS_CLOUD.CREATE_CREDENTIAL`).
   - Ekspor skema `KOMETA_APP` ke bucket arsip secara berkala.
3. **Recovery / Point-in-Time Restore**: Gunakan fitur **Restore** pada OCI Console atau `impdp` dari dump file Data Pump. Untuk lampiran file PDF/dokumen, aktifkan versioning bucket pada OCI Object Storage.
