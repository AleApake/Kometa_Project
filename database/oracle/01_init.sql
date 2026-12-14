-- KOMETA Oracle Database (OCI Autonomous / BaseDB) Initialization Script
-- Execute as ADMIN / SYSDBA on the OCI Pluggable Database before running `python manage.py migrate`.

CREATE USER kometa_prod IDENTIFIED BY "CHANGE_ME_STRONG_ORACLE_PASSWORD"
  DEFAULT TABLESPACE DATA
  TEMPORARY TABLESPACE TEMP
  QUOTA UNLIMITED ON DATA;

GRANT CREATE SESSION TO kometa_prod;
GRANT CREATE TABLE TO kometa_prod;
GRANT CREATE SEQUENCE TO kometa_prod;
GRANT CREATE VIEW TO kometa_prod;
GRANT CREATE PROCEDURE TO kometa_prod;
GRANT CREATE TRIGGER TO kometa_prod;
GRANT CREATE TYPE TO kometa_prod;

-- Recommended session/parameter verification on OCI Autonomous Database:
-- Ensure NLS_LENGTH_SEMANTICS = CHAR and compatible Oracle Instant Client / python-oracledb thin mode.
ALTER SESSION SET NLS_DATE_FORMAT = 'YYYY-MM-DD HH24:MI:SS';
ALTER SESSION SET NLS_TIMESTAMP_TZ_FORMAT = 'YYYY-MM-DD HH24:MI:SS TZH:TZM';
