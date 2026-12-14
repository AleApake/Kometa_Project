-- KOMETA MariaDB 10.11 Initialization Script
-- Untuk pengembangan lokal gunakan MariaDB 10.11 lokal, atau pada Layerbase gunakan kredensial & database `kometa_db` / user `kometa_django` dari dashboard Layerbase.

CREATE DATABASE IF NOT EXISTS kometa_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- Pada instance MariaDB lokal (bukan managed rootless Layerbase), buat user aplikasi:
CREATE USER IF NOT EXISTS 'kometa_django'@'localhost' IDENTIFIED BY 'CHANGE_ME_STRONG_PASSWORD';
CREATE USER IF NOT EXISTS 'kometa_django'@'127.0.0.1' IDENTIFIED BY 'CHANGE_ME_STRONG_PASSWORD';
CREATE USER IF NOT EXISTS 'kometa_django'@'%' IDENTIFIED BY 'CHANGE_ME_STRONG_PASSWORD';

GRANT ALL PRIVILEGES ON kometa_db.* TO 'kometa_django'@'localhost';
GRANT ALL PRIVILEGES ON kometa_db.* TO 'kometa_django'@'127.0.0.1';
GRANT ALL PRIVILEGES ON kometa_db.* TO 'kometa_django'@'%';

FLUSH PRIVILEGES;

USE kometa_db;
SET SESSION sql_mode = 'STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION';
