# KOMETA Relational Database Documentation (Layerbase MariaDB 10.11)

## 1. Engine Strategy
KOMETA menggunakan **MariaDB 10.11 (Layerbase)** melalui Django ORM (`django.db.backends.mysql` dengan driver `PyMySQL` + `cryptography`), charset `utf8mb4`, `STRICT_TRANS_TABLES`, `DB_CONNECT_TIMEOUT=10`, `DB_CONN_MAX_AGE=60`, `CONN_HEALTH_CHECKS=True`, dan `TIME_ZONE=Asia/Jakarta`:
- **Production / Staging (Render -> Layerbase)**: MariaDB 10.11 pada `cedar.cloud.layerbase.dev:31262`, database `kometa_db`, user `kometa_django`, password disuntikkan melalui environment variable `DB_PASSWORD`. `production.py` menolak `DB_HOST=localhost`/`127.0.0.1`.
- **Offline Automated Test (`DJANGO_TEST_SQLITE=1`)**: Digunakan **hanya** untuk menjalankan test suite otomatis di lingkungan CI/kontainer tanpa daemon MariaDB aktif.

## 2. Entity Inventory (27 Models)
1. `Role` (`km_role`): `admin`, `pejabat`, `kbom`.
2. `User` (`km_user`): Email login, PBKDF2 password hash, `kbom_role` (`sekretaris` | `ketua` | `ketupel`), linked `Organization` / `CampusOfficial`.
3. `OrganizationCategory` (`km_org_cat`): `HIMA`, `BEM`, `UKM`, `Komunitas`.
4. `Organization` (`km_org`): KBOM entity with unique `code` (used in letter numbering), `faculty_unit`, secretariat contact, and logo file path.
5. `OrganizationMember` (`km_org_member`): Roster linked optionally to a `User` account (`Ketua Umum`, `Sekretaris Umum`, `Ketua Pelaksana`, `Sekretaris Pelaksana`, `Anggota`).
6. `CampusUnit` (`km_unit`): Faculties, Directorates, Bureaus, Lembaga Kemahasiswaan, Pembina.
7. `CampusOfficial` (`km_official`): Campus officials holding signing or Tertuju authority.
8. `LetterTemplate` (`km_template`): Official KBOM letter types (`I`, `P`, `N`, `S`, `E`, `R`, `T`, `H`, `U`) + admin-added templates.
9. `TemplateField` (`km_tpl_field`): Dynamic custom fields (`fields`) and letter-specific questions (`questions`).
10. `ApprovalWorkflow` (`km_workflow`): Per-org (and category default) chain + `allowed_target_ids` + per-type BEM U overrides.
11. `ApprovalWorkflowStage` (`km_wf_stage`): Ordered stage supporting `sequential` or `parallel` approval mode.
12. `ApprovalWorkflowApprover` (`km_wf_approver`): Official(s) assigned to a workflow stage.
13. `Letter` (`km_letter`): Core correspondence entity with unique `nomor`, `status`, `reject_category`, `sekretaris_sig_code`, `supersedes` self-FK.
14. `LetterContent` (`km_letter_content`): Dynamic JSON `form_data`, `rendered_body`, and `extra_body`.
15. `LetterAttachment` (`km_attachment`): Persistent file metadata/storage path (`file`) and structured interactive tables (`tabel`).
16. `LetterNumberSequence` (`km_num_seq`): Row-locked (`SELECT ... FOR UPDATE`) atomic sequence per `(org, year)` preventing duplicate `nomor`.
17. `ApprovalInstance` (`km_apr_inst`): Immutable snapshot created at submission so admin workflow edits never mutate in-flight or historical letters.
18. `ApprovalStep` (`km_apr_step`): Snapshot stage (`ketupel`, `ketua`, `tahap2`) with `mode` (`sequential`/`parallel`), `status`, `activated_at`, `completed_at`.
19. `ApprovalDecision` (`km_apr_dec`): Slot decision (`setuju`, `revisi`, `tolak`) with `reject_category`, mandatory note on revise/reject, timestamp, and signer FK.
20. `ApprovalQRCode` (`km_apr_qr`): Unique QR record per approved slot storing `sig_code`, signer identity, `approval_order`, and `approved_after_text`.
21. `FinalVerification` (`km_final_ver`): Unguessable token + HMAC-SHA256 signature issued strictly when all workflow steps reach `SELESAI`.
22. `Notification` (`km_notif`): In-app notification inbox per User/Org/Official.
23. `EmailLog` (`km_email_log`): Outbox pattern with unique `idempotency_key`, `pending` / `sent` / `failed`, `retry_count`, `error_message`.
24. `AuditLog` (`km_audit_log`): Immutable security & workflow audit trail.
25. `Facility` (`km_facility`): Campus venues.
26. `FacilityBooking` (`km_fac_booking`): Time-slot reservation created only when a letter reaches `SELESAI`.
27. `CalendarEvent` (`km_cal_event`): Approved campus schedule entry visible on the master-detail calendar.

## 3. Aturan Kompatibilitas MariaDB 10.11 & Migration
- Seluruh model menggunakan Django ORM standar dengan `BigAutoField` dan `utf8mb4`.
- Penugasan nomor surat (`LetterNumberSequence`) dan keputusan persetujuan (`ApprovalDecision`) dibungkus `transaction.atomic()` + `select_for_update()`.
- Jalankan migrasi dan lookup dasar tanpa data dummy:
  ```bash
  python manage.py migrate --noinput
  python manage.py init_reference_data
  ```

## 4. Backup & Restore Layerbase MariaDB
```bash
# Backup logical ke file SQL terkompresi:
mariadb-dump -h cedar.cloud.layerbase.dev -P 31262 -u kometa_django -p \
  --single-transaction --routines --triggers kometa_db | gzip > kometa_backup_$(date +%F).sql.gz

# Restore:
gunzip -c kometa_backup_YYYY-MM-DD.sql.gz | mariadb -h cedar.cloud.layerbase.dev -P 31262 -u kometa_django -p kometa_db
```
