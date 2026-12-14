-- KOMETA MariaDB 10.11 Initialization Script
-- Run before executing `python manage.py migrate` in local development.

CREATE DATABASE IF NOT EXISTS kometa_dev
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- Create dedicated application user (adjust password via environment)
CREATE USER IF NOT EXISTS 'kometa_user'@'localhost' IDENTIFIED BY 'CHANGE_ME_LOCAL_PASSWORD';
CREATE USER IF NOT EXISTS 'kometa_user'@'127.0.0.1' IDENTIFIED BY 'CHANGE_ME_LOCAL_PASSWORD';
CREATE USER IF NOT EXISTS 'kometa_user'@'%' IDENTIFIED BY 'CHANGE_ME_LOCAL_PASSWORD';

GRANT ALL PRIVILEGES ON kometa_dev.* TO 'kometa_user'@'localhost';
GRANT ALL PRIVILEGES ON kometa_dev.* TO 'kometa_user'@'127.0.0.1';
GRANT ALL PRIVILEGES ON kometa_dev.* TO 'kometa_user'@'%';

FLUSH PRIVILEGES;

USE kometa_dev;
SET SESSION sql_mode = 'STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION';
