# KOMETA Relational Database Documentation

## 1. Engine Strategy (Environment-Driven)
KOMETA enforces strict separation between development and production databases via Django ORM (`DB_ENGINE` environment variable):
- **Development (`DB_ENGINE=mariadb`)**: MariaDB 10.11 (`django.db.backends.mysql` via `mysqlclient` / `PyMySQL` shim), UTF-8 (`utf8mb4`), strict mode enabled.
- **Production (`DB_ENGINE=oracle`)**: Oracle Database on Oracle Cloud Infrastructure (OCI), using `django.db.backends.oracle` powered by `oracledb` (Thin Mode or Thick Mode with OCI Wallet/mTLS).
- **Offline Unit Testing (`DJANGO_TEST_SQLITE=1`)**: Used strictly for CI/sandbox automated unit test runs when a live MariaDB/Oracle daemon is absent. Production explicitly rejects SQLite in `config/settings/production.py`.

## 2. Entity Inventory (27 Models)
1. `Role` (`km_role`): `admin`, `pejabat`, `kbom`.
2. `User` (`km_user`): Email login, PBKDF2 password hash, `kbom_role` (`sekretaris` | `ketua` | `ketupel`), linked `Organization` / `CampusOfficial`.
3. `OrganizationCategory` (`km_org_cat`): `HIMA`, `BEM`, `UKM`, `Komunitas`.
4. `Organization` (`km_org`): KBOM entity with unique `code` (used in letter numbering), `faculty_unit`, secretariat contact, and logo file path.
5. `OrganizationMember` (`km_org_member`): Roster linked optionally to a `User` account (`Ketua Umum`, `Sekretaris Umum`, `Ketua Pelaksana`, `Sekretaris Pelaksana`, `Anggota`).
6. `CampusUnit` (`km_unit`): Faculties, Directorates, Bureaus, Lembaga Kemahasiswaan, Pembina.
7. `CampusOfficial` (`km_official`): Campus officials holding signing or Tertuju authority.
8. `LetterTemplate` (`km_template`): 9 official KBOM letter types (`I`, `P`, `N`, `S`, `E`, `R`, `T`, `H`, `U`) + admin-added templates.
9. `TemplateField` (`km_tpl_field`): Dynamic custom fields (`fields`) and letter-specific questions (`questions`).
10. `ApprovalWorkflow` (`km_workflow`): Per-org (and category default) chain + `allowed_target_ids` + per-type BEM U overrides.
11. `ApprovalWorkflowStage` (`km_wf_stage`): Ordered stage supporting `sequential` or `parallel` approval mode.
12. `ApprovalWorkflowApprover` (`km_wf_approver`): Official(s) assigned to a workflow stage.
13. `Letter` (`km_letter`): Core correspondence entity with unique `nomor`, `status`, `reject_category`, `sekretaris_sig_code`, `supersedes` self-FK.
14. `LetterContent` (`km_letter_content`): Dynamic JSON `form_data`, `rendered_body`, and `extra_body`.
15. `LetterAttachment` (`km_attachment`): Persistent file metadata/storage path (`file`) and structured interactive tables (`tabel`).
16. `LetterNumberSequence` (`km_num_seq`): Row-locked (`SELECT ... FOR UPDATE`) atomic sequence per `(org, year)` or global year counter preventing duplicate `nomor`.
17. `ApprovalInstance` (`km_apr_inst`): Immutable snapshot created at submission so admin workflow edits never mutate in-flight or historical letters.
18. `ApprovalStep` (`km_apr_step`): Snapshot stage (`ketupel`, `ketua`, `tahap2`) with `mode` (`sequential`/`parallel`), `status`, `activated_at`, `completed_at`.
19. `ApprovalDecision` (`km_apr_dec`): Slot decision (`setuju`, `revisi`, `tolak`) with `reject_category`, mandatory note on revise/reject, timestamp, and signer FK.
20. `ApprovalQRCode` (`km_apr_qr`): Unique QR record per approved slot storing `sig_code`, signer identity, `approval_order`, and `approved_after_text` derived from actual workflow order.
21. `FinalVerification` (`km_final_ver`): Unguessable token + HMAC-SHA256 signature issued strictly when all workflow steps reach `SELESAI`.
22. `Notification` (`km_notif`): In-app notification inbox per User/Org/Official.
23. `EmailLog` (`km_email_log`): Outbox pattern with unique `idempotency_key`, `pending` / `sent` / `failed`, `retry_count`, `error_message`.
24. `AuditLog` (`km_audit_log`): Immutable security & workflow audit trail.
25. `Facility` (`km_facility`): Campus venues (`Aula Budi Luhur`, `Auditorium Grha Mahardhika`, etc.).
26. `FacilityBooking` (`km_fac_booking`): Time-slot reservation created only when a letter reaches `SELESAI`.
27. `CalendarEvent` (`km_cal_event`): Approved campus schedule entry visible on the master-detail calendar.

## 3. MariaDB & Oracle Compatibility Rules
- Every `db_table` identifier is `<= 24` characters (`km_*`) to remain compatible with all Oracle identifier length limits.
- All text columns avoid Oracle reserved words (`number`, `date`, `comment`, `level`, `order`, `mode` -> mapped to `nomor`, `start_date`, `note`, `stage_order`, `approval_mode`).
- Sequence assignment (`LetterNumberSequence`) and approval decisions wrap `transaction.atomic()` with `select_for_update()`.

## 4. Migration Procedure: MariaDB (Dev) to Oracle (OCI Production)
1. Provision OCI Autonomous Database or Oracle BaseDB and execute `database/oracle/01_init.sql`.
2. Download the OCI Wallet (if mTLS is required) and extract it to a secure mount path (`/etc/kometa/wallet` on the Render/worker host) or provide `ORACLE_DSN` + `ORACLE_PASSWORD` + `ORACLE_WALLET_PASSWORD`.
3. Set production environment variables (`DB_ENGINE=oracle`, `ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN`, `ORACLE_WALLET_DIR`, `ORACLE_WALLET_PASSWORD`).
4. Apply ORM schema migrations cleanly onto Oracle:
   ```bash
   python manage.py migrate --noinput
   ```
5. To transfer existing reference/master data from MariaDB to Oracle cleanly using Django serialization (never raw dialect dumps):
   ```bash
   # On MariaDB dev environment:
   python manage.py dumpdata accounts organizations officials templates workflows calendar.Facility --indent 2 > kometa_master_export.json

   # On Oracle prod environment (after migrate):
   python manage.py loaddata kometa_master_export.json
   ```
6. Reset Oracle identity sequences if explicit PKs were imported via `loaddata`:
   ```bash
   python manage.py sqlsequencereset accounts organizations officials templates workflows letters approvals notifications calendar | python manage.py dbshell
   ```
