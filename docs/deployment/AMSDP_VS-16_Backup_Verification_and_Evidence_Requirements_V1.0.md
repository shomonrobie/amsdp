# AMSDP — VS-16 — Backup Verification and Evidence Requirements (V1.0)

| | |
|---|---|
| **Document** | `docs/deployment/AMSDP_VS-16_Backup_Verification_and_Evidence_Requirements_V1.0.md` |
| **Version / date** | 1.0 · 2026-12-17 |
| **Work package** | **VS-16** — release, deployment, monitoring, rollback and Product Owner acceptance (**preparation only**) |
| **Authorisation** | `.clinerules` §15.4 C (*verify the target database identity … create the backup by the established procedure (`_tools/pg_backup.sh`); verify the archive; record its size and SHA-256; keep it outside the Git working tree and protect it. **If backup verification fails, do not deploy.***); Task List §VS-16 P6/P8 |
| **Author** | Cline (agent), on the Windows development workstation |
| **Status** | **PREPARED — NOT EXECUTED.** No backup was taken for VS-16 yet; the procedure below is the one the deployment window will run |

---

## §1 — The gate this document defines

A backup is the first thing the deployment window does and the first thing that can stop it. The procedure is
the established one, recorded for the previous migration in
`docs/deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_Deployment_and_Live_Verification_Record_V1.0.md` §3.
It is **not** a restore test: a dump that decompresses is a dump of the right database taken at the right moment;
whether it *restores* is a separate drill (`_tools/pg_restore_test.sh`) needing a scratch database and its own
approval (`.clinerules` §13.5) — and that limit is stated, not hidden.

---

## §2 — Procedure — run on the Ubuntu host, `cd /home/shomonrobie/amsdp`

| # | Command | Expected |
|---|---|---|
| C1 | `git rev-parse HEAD` | the `CANDIDATE` from the deployment checklist Step A — the backup is taken with the release tree in place and before any migration |
| C2 | `docker compose -p amsdp exec -T db psql -U amsdp -d amsdp -t -A -c "select current_database(), inet_server_port()" < /dev/null` | `amsdp\|5432` — the **database identity** is confirmed inside the connection before a single byte is dumped |
| C3 | `docker compose -p amsdp exec -T db psql -U amsdp -d amsdp -t -A -c "select version_num from alembic_version" < /dev/null` | the pre-migration revision (`d1a4c7e92b38`) — recorded |
| C4 | `_tools/pg_backup.sh` | the script dumps with the `pg_dump` **inside the `postgres:16` container** (`--clean --if-exists --no-owner --no-privileges`) into `backups/amsdp_amsdp_<YYYYMMDD-HHMMSS>.sql.gz` (gitignored: `.gitignore` has `/backups/`) and prints a row-count spot check |
| C5 | `ls -l backups/amsdp_amsdp_*.sql.gz` | **one** new file with the expected timestamp; record the exact name and **size in bytes** |
| C6 | `sha256sum backups/amsdp_amsdp_<ts>.sql.gz` | record the 64-hex digest — this is the value the evidence table carries |
| C7 | `gzip -t backups/amsdp_amsdp_<ts>.sql.gz; echo $?` | `0` — the archive is intact |
| C8 | `gzip -dc <file> \| wc -l` | the line count; record it |
| C9 | `gzip -dc <file> \| grep -c '^CREATE TABLE'` | non-zero — the table count; compare with the pre-deployment table count if one was recorded |
| C10 | `gzip -dc <file> \| grep -c '^COPY public\.'` | non-zero — every table's data is in the dump |
| C11 | `gzip -dc <file> \| grep -E '^COPY public\.(organizations\|appointments\|patients\|staff_users\|branches) '` | five lines — the tenant data really is inside |
| C12 | `gzip -dc <file> \| tail -3` | the last line is **`PostgreSQL database dump complete`** — `pg_dump` writes it only after it finishes |
| C13 | `gzip -dc <file> \| grep -c 'patient_accounts'` (and `payments`) | **`0`** — a pre-migration dump (neither table exists before `D-1.e` / `D-1.i`); non-zero means the dump was taken *after* a migration — **stop and say so** |
| C14 | copy the archive off the host (the runbook's §4.4 rule: at that moment it is the only copy) | an off-host copy with the **same** `sha256` computed again at the destination. **Where it is kept is not a Git working tree** — the workstation `var/` (gitignored) or another protected location; never committed |
| C15 | `rm` anything? **No.** | the host copy stays in `backups/` until the window closes and the Product Owner says otherwise |

**Stop conditions — any one of these ends the deployment before it starts** (`.clinerules` §15.4 C):

- C2 does not answer `amsdp`;
- C7 is not `0`, or C12's completion marker is missing;
- C11 returns fewer than the five tenant tables, or C9/C10 return `0`;
- C13 is non-zero (the dump postdates a migration);
- the off-host copy's `sha256` does not equal C6.

---

## §3 — Evidence requirements (what the record must carry)

| Evidence item | How it is obtained | What must be recorded | What must **never** be recorded |
|---|---|---|---|
| Archive file name | C5 | the exact name and path | — |
| Size | C5 | bytes (and MiB for reading) | — |
| SHA-256 of the archive | C6 | the 64-hex digest; the off-host digest must be identical (C14) | — |
| Integrity | C7 | `gzip -t` exit code | — |
| Content shape | C8–C10 | line count, `CREATE TABLE` count, `COPY` block count | **any dumped row content** — the dump holds tenant data |
| Tenant data present | C11 | the five table names found (names only) | any value from a `COPY` line |
| Completion marker | C12 | the marker line | — |
| Pre-migration proof | C3, C13 | the `alembic_version` read and the `0` count for `patient_accounts`/`payments` | — |
| Off-host copy | C14 | destination label, size, re-computed SHA-256 | the path of any credential file |
| Database identity | C2 | `amsdp` and the server port | — |
| Row-count spot check | C4 output | the printed counts | — |
| **Never** | — | — | the DSN, `POSTGRES_PASSWORD`, `AMSDP_JWT_SECRET`, any token, any `.env` value (`.clinerules` §3, §12) |

The evidence block belongs in the deployment record (and the register), not in this document, which stays a
procedure.

---

## §4 — What this verification proves — and does not

- **Proves:** the dump is of database `amsdp` at the recorded revision, was taken before the migrations, is a
  complete `pg_dump` of the whole database (completion marker, table and `COPY` counts, the tenant tables
  present), decompresses without error, and has a recorded digest that the off-host copy matches.
- **Does not prove:** that the dump *restores*. A restore test needs a target database and an approval
  (`.clinerules` §13.5); `_tools/pg_restore_test.sh` exists for an owner who authorises a scratch target. Nor is
  it a substitute for the migration review: a restore is **never** part of an automatic rollback (`.clinerules`
  §15.4 F).

---

## §4.5 — Product Owner state, 2026-12-17 (`AMSDP-PO-VS16-DECISIONS-01`, `POB-39`)

- **`D-2` = NOT SCHEDULED.** No backup has been taken for `VS-16`; the gate in §1 is unexercised. When a window
  is authorised, this backup remains the **first** act and the **first** stop condition (`.clinerules` §15.4 C):
  a failed verification stops the deployment.
- The Product Owner's 2026-12-17 instruction requires the backup to record a **completion marker, table/COPY
  counts, pre-migration evidence, SHA-256 and an off-host copy** — all of which §2 and §3 already carry.
- **`D-1.f` is HELD**: if a window is later authorised the migration set is `D-1.a`–`D-1.e` (stopping at
  `c6f2a9d4e7b1`), so the pre-migration evidence is the host revision `d1a4c7e92b38` and the post-migration
  reading would be `c6f2a9d4e7b1`, not head.

---

## §5 — Governance and skill compliance (`.clinerules` §6)

- **Governance applied:** `.clinerules` §15.4 C (backup gate), §15.3 (restore/volume acts reserved), §3 and §12
  (secrets never travel), §7 (evidence standard); Task List §VS-16 P6/P8;
  `docs/deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_Deployment_and_Live_Verification_Record_V1.0.md` §3
  (the established backup procedure and the precedent evidence table); `.gitignore` (`/backups/`).
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Not done:** no backup was created, no file was written on the host, no copy was taken. Nothing in this
  document has been executed.
- **Written to:** `docs/deployment/`, registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 206) and
  in `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§160).
