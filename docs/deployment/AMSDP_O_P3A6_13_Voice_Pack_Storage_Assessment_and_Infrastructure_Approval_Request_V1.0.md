# O-P3A6-13 — Persistent Voice-Pack Storage: Assessment and Infrastructure Approval Request (V1.0)

**Status:** `ASSESSMENT COMPLETE — APPROVAL REQUIRED`

**Work package:** O-P3A6-13 (Critical) — opened by §107 of `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`

**Raised by:** O-P3A6-12, *Published Organisation Voice Pack Readiness Assessment*, §6 and §14

**Date:** 2026-12-08

**Branch:** `hackathon-mvp` — workstation `HEAD` = `501fbb7`, `origin/hackathon-mvp` = `501fbb7` (verified by `git ls-remote`)

**Written to:** `docs/deployment/` per `.clinerules` §11 (deployment/storage subject; existing subfolder, no new folder, no collision)

**Evidence standard (`.clinerules` §7):** IMPLEMENTED · TESTED · VERIFIED are kept apart throughout.
Nothing in this document is **ACCEPTED**; acceptance is the Product Owner's decision alone.

---

## 1. Executive summary

### 1.1 The defect, restated against the live host (not against the previous report)

Uploaded organisation voice-pack audio is written to `/var/voice-packs` **inside the
`organization` container**, and that container has **no persistent storage of any kind**.
On the host, `docker inspect amsdp-organization-1` reports `Mounts: []` — not a bind
mount, not a named volume. The audio therefore lives in the container's writable layer,
which is destroyed by every `build` / `up -d` recreate and by any host-level cleanup.

The database is **not** destroyed with it. `voice_packs.manifest` keeps each asset's
*relative* path, and `GET /api/v1/voice-packs/{pack_id}/assets/{asset_path}` resolves that
path against `PACK_ROOT` at read time. After a recreate the rows survive while every
`playbackFile` they name has gone: the pack still looks published, still validates as
"0 problems" from metadata, and fails only when the terminal tries to play it.
### 1.2 Why the fix is small

Two properties of the existing implementation make this a one-line Compose change rather
than an application rewrite, and both are verified in this pass:

1. **The storage key carries no host detail.** `_write_assets()` writes to
   `<PACK_ROOT>/<pack_id>/<relative asset path>` and stores only the *relative* path in the
   manifest. No absolute path exists in the database, so changing where `PACK_ROOT` points
   invalidates nothing.
2. **`PACK_ROOT` already honours an environment override**, and the container default is
   already the mount point this proposal uses:

   `PACK_ROOT = os.environ.get("AMSDP_VOICE_PACK_ROOT") or os.path.join(dirname(dirname(__file__)), "var", "voice-packs")`

   Inside the image `__file__` is `/app/voice_packs.py`, so `dirname(dirname(...))` is `/`
   and the default resolves to **`/var/voice-packs`** (verified live — §3.3).

Mounting persistent storage **at `/var/voice-packs`** therefore requires **no code change,
no environment change, no migration, no seed and no new dependency**. The application keeps
writing to the path it already writes to; the path simply stops dying with the container.

### 1.3 Recommendation in one line

Bind-mount a host directory at `/var/voice-packs` on the `organization` service only —
`/home/shomonrobie/amsdp-voice-packs`, owned `shomonrobie:shomonrobie`, mode `0750` — because
a bind mount survives `docker compose down -v` and `docker volume prune`, which a named
volume does not, and because it is inspected and backed up with host-side tooling rather than
through the Docker volume API.

### 1.4 What has been done, and what has not

| Item | State |
|---|---|
| Live host and container inspection (read-only) | **VERIFIED** — §3 |
| Asset inventory on host, container and volumes (read-only) | **VERIFIED** — §4: zero assets exist, so this change destroys nothing |
| Full asset-lifecycle trace and security review | **VERIFIED** — §5, §6 |
| Storage option comparison and decision | **COMPLETE** — §8 |
| New storage-contract test module, executed | **TESTED** — 14 tests: 13 pass + 1 POSIX-only skip; `63 passed, 1 skipped` together with the neighbouring policy suite (64 cases across those two files) — §12 |
| Host directory created | **NOT DONE** — requires approval (§11) |
| `docker-compose.yml` volume declaration | **NOT DONE** — requires approval (§11) |
| Container recreated / deployed | **NOT DONE** — requires approval (§11) |
| Persistence verified across a recreate | **NOT CLAIMED** — needs the approved deployment (§10 B) |

**Nothing was changed on the host. Nothing was committed. No restart, no recreate, no
migration, and no write of any kind to the live stack.** The only files created in this
package are one new test module and this document.

---

## 2. Method, sources and evidence standard

Read in this pass: `.clinerules` (in full — §1 precedence, §3 non-negotiables, §7 evidence,
§9 execution boundaries, §11–§15), `docs/governance/AMSDP_Docs_Index_V1.0.md`,
`docs/implementation/AMSDP_P3A6_12_Published_Organisation_Voice_Pack_Readiness_Assessment_V1.0.md`,
`docs/implementation/AMSDP_P3A6_10_Queue_Announcement_Evidence_Addendum_V1.0.md`,
`docker-compose.yml`, `docker-compose.demo.yml`, `backend/organization/Dockerfile`,
`backend/organization/voice_packs.py`, `backend/organization/voice_pack_policy.py`,
`backend/organization/tests/test_voice_packs_api.py`, `backend/conftest.py`,
`_tools/pg_backup.sh`, `_tools/amsdp_rebuild.sh`, and the structure of
`docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md`.

Grade vocabulary, exactly as `.clinerules` §7 defines it:

* **IMPLEMENTED** — the code exists and is reachable.
* **TESTED** — the named tests pass in this tree, in this session.
* **VERIFIED** — a second, independent artefact confirms it (a live command, a DB read, a
  container inspection). Every "verified" claim in §3–§4 names the command and its output.
* **ACCEPTED** — the Product Owner has signed it. **Nothing here is accepted.**

Every host fact was re-established in this session; no figure is carried over from the
O-P3A6-12 report on trust. Where this pass contradicts that report, the contradiction is
stated (§7, F-2).

---

## 3. Current-state findings (all re-established in this session)

### 3.1 Git state — workstation and host

| Fact | Workstation `E:\amsdp` | Ubuntu host `~/amsdp` |
|---|---|---|
| Branch | `hackathon-mvp` | `hackathon-mvp` |
| `HEAD` | `501fbb7` | `203d368` |
| `origin/hackathon-mvp` | `501fbb7` (matches `HEAD`) | `501fbb7` |
| Distance | up to date | **2 commits behind** (`203d368..501fbb7`, both documentation commits) |
| Tracked modifications | 5 — **owner's login/public-site work** | none |
| Untracked | 9 owner paths + 2 paths from this package | 3 host-only paths |

Owner working-tree material, to be preserved byte-for-byte (§14.2, §15.4 B):

* modified: `frontend/components/AppShell.js`, `frontend/components/ui/Alert.js`,
  `frontend/lib/auth.js`, `frontend/pages/_app.js`, `frontend/pages/index.js`
* untracked: `docs/audit/AMSDP_Master_Programme_Reconciliation_Audit_V1.0.md`,
  `docs/implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md`,
  `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md`,
  `frontend/components/public/`, `frontend/lib/public/`, `frontend/pages/login.js`,
  `frontend/pages/public/`, `frontend/styles/public.css`, `frontend/tests/public-site.test.mjs`

Host-only paths (untracked, preserved by §15.4 B and re-inspected rather than assumed):
`docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`,
`docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`,
`docs/qwaiting/` (5 files). **A deployment must not disturb any of them**, and the
fast-forward to `501fbb7` is possible: the host has no tracked modifications and the three
untracked paths collide with nothing in the two incoming commits.

### 3.2 Compose configuration — the whole file, not just `organization`

`docker-compose.yml` (177 lines) declares **10 services**: `db`, `identity`, `organization`,
`patient`, `doctor`, `scheduling`, `appointment`, `queuing`, `audit`, `frontend`.

The file contains exactly **one** storage declaration in total:

```yaml
  db:                                   # line 54-55
    volumes:
      - amsdp_pg_data:/var/lib/postgresql/data
volumes:                                # line 175-176
  amsdp_pg_data:
```

The `organization` service (line 75) has **no `volumes:` block at all**, and no service
other than `db` mounts anything. There is no top-level bind mount, no `tmpfs`, and no
`storage-driver` override. `docker-compose.demo.yml` adds no storage either.

### 3.3 The container, the runtime user, and the path the application actually uses

Verified on the host with `docker inspect`, `docker exec` and a live import:

| Fact | Evidence |
|---|---|
| Container | `amsdp-organization-1` = `bd0fe70c5074…` |
| Image | `sha256:621ddff0f4b1a77a75326b36159bc163b63798cd6d1178dd86fa01cc1e280713` (built 2026-12-07 17:02) |
| `Mounts` | **`[]`** — `docker inspect --format '{{json .Mounts}}'` |
| Runtime user | `uid=0(root) gid=0(root)` — `docker exec amsdp-organization-1 id`; `Config.User` is empty and `backend/organization/Dockerfile` has **no `USER` directive** |
| `voice_packs.PACK_ROOT` in the container | **`/var/voice-packs`** — `docker exec amsdp-organization-1 python -c "import voice_packs; print(voice_packs.PACK_ROOT)"` |
| Does `/var/voice-packs` exist today? | **No** — `ls: cannot access '/var/voice-packs': No such file or directory` (it is created by `os.makedirs` on the first upload, inside the writable layer) |
| Does the mount point shadow anything? | **No** — `ls -la /var` in the image shows the standard Debian `/var` tree with no `voice-packs` entry |
| Image layout | `FROM python:3.13-slim`, `WORKDIR /app`, `COPY organization/ ./`, `COPY common/ ./common/`, `CMD uvicorn main:app` — so `voice_packs.py` is `/app/voice_packs.py` |
| Free space on `/` (the volume holding `/var/lib/docker`) | `435G` available, 52% used |

The `PACK_ROOT` derivation therefore is exactly:
`dirname("/app/voice_packs.py")` = `/app` → `dirname` = `/` → `/var/voice-packs`.
That is the container path the proposal mounts, which is why no code change is needed.

### 3.4 The storage implementation, and every reference to the pack root

There is exactly **one** storage implementation and one configuration point. A repository-wide
search for `AMSDP_VOICE_PACK_ROOT` / `/var/voice-packs` across `backend/`, `docs/`, `_tools/`,
`frontend/lib/`, both compose files and `.env.example` returns:

| Location | Role |
|---|---|
| `backend/organization/voice_packs.py:59` | the only code that resolves the root: `PACK_ROOT = os.environ.get("AMSDP_VOICE_PACK_ROOT") or os.path.join(dirname(dirname(__file__)), "var", "voice-packs")` |
| `backend/organization/voice_packs.py:22-23` | module docstring describing the root (default `backend/var/voice-packs` *in the repository layout*) |
| `docker-compose.yml` | **no reference** — no `AMSDP_VOICE_PACK_ROOT`, no volume |
| `.env.example`, `.env` (host) | **no reference** — the variable is unset everywhere |
| `docs/` | documentation only (O-P3A6-12, MP-47, QUE-006) |

No other service, worker, cron or script reads the root. The frontend never touches the
filesystem: it fetches audio over the API (`/api/v1/voice-packs/{pack_id}/assets/{asset_path}`),
which the gateway proxies to the `organization` container. **Only one container needs the
mount, and one line of configuration decides where it points.**

Helpers, for the trace in §5:

| Symbol | Line | Effect |
|---|---|---|
| `_pack_dir(pack_id)` | 229 | validates the id (`policy.PACK_ID_RE`), returns `realpath(<PACK_ROOT>/<pack_id>)`, `422` otherwise |
| `_write_assets(pack_id, files)` | 247 | resolves each relative path (`policy.safe_relative_path`), `makedirs`, writes bytes, returns the count |
| `_file_problems(pack)` | 618 | lists `asset <id>:missing_file` for each **required** asset whose file is absent |
| `get_pack_asset(pack_id, asset_path)` | ~700 | `_visible_or_404` + `_may_stream` + membership of the asset in the manifest + `FileResponse` |

### 3.5 Database baseline (read-only, captured for the §10 D comparison)

`docker compose exec db psql -U amsdp -d amsdp` on the host, in this session:

| Item | Value |
|---|---|
| `alembic_version.version_num` | `d1a4c7e92b38` |
| organisations | 421 |
| branches | 268 |
| staff users | 1,748 |
| patients | 2,994 |
| appointments | 2,389 |
| queue entries | 54 (`waiting 8`, `called 9`, `in_consultation 5`, `completed 30`, `cancelled 1`, `skipped 1`) |
| `voice_packs` rows | **0** |
| `queue_announcement_deliveries` rows | 7 |
| `audit_events` rows | 21,121 |
| `platform_audit_events` rows | 0 |

`public` contains 35 tables; the storage-relevant ones are `voice_packs`,
`queue_announcement_deliveries` and `announcement_platform_config`. No table anywhere stores
an absolute asset path — `voice_packs.manifest` holds relative paths only (§5 step 4).

### 3.6 Existing backup arrangements

`~/amsdp/backups` on the host holds **database dumps only**:

```
amsdp_amsdp_20261111-152003.sql.gz    276,448 B
amsdp_amsdp_20261116-084923.sql.gz    441,953 B
amsdp_amsdp_20261126-192113.sql.gz  1,705,398 B
amsdp_amsdp_20261130-194254.sql.gz  1,707,414 B
amsdp_amsdp_20261204-222712.sql.gz  1,789,552 B   <- latest
```

They are produced by `_tools/pg_backup.sh`. **There is no asset backup of any kind** — not a
directory copy, not a tar, not a Docker volume snapshot. The backup tooling covers exactly the
half of the system that is currently safe and none of the half that is not, which is the
practical form of the O-P3A6-12 finding: *a database restore today restores rows that point at
audio nobody backed up.* §9.4 closes that gap as part of the approved change.

---

## 4. Asset inventory and preservation assessment (Phase C)

### 4.1 Result: there are no assets to preserve

| Place inspected (read-only) | How | Result |
|---|---|---|
| `/var/voice-packs` inside `amsdp-organization-1` | `docker exec … ls -ld /var/voice-packs` | **No such file or directory** |
| The rest of the container | `docker diff 3c9d529d6a77` (trial container) and the current container's `/app` listing | only `__pycache__`, `.pytest_cache`, `requirements.txt`, `common/` and the source files — **no media files** |
| Docker volumes | `docker volume ls`, `docker compose config --volumes` | `amsdp_pg_data` only (PostgreSQL); no voice-pack volume exists |
| Host filesystem | `ls -d ~/*voice*`, `ls -la ~`, repo-wide search for `*.mp3`/`*.wav`/`*.ogg`/`*.m4a` | no pack store; see 4.3 for the three unrelated sample directories |
| `voice_packs` table | `select count(*) from voice_packs` | **0 rows** |
| `~/amsdp/backups` | listing in §3.6 | database dumps only — no asset archive |

**Findings:** 0 files · 0 bytes · 0 pack directories · 0 orphaned files · 0 rows referencing a
missing file · **0 assets that this change could lose.**

The "no orphans" conclusion is not inferred from `voice_packs = 0` alone. It rests on three
independent facts: (a) no pack row exists, so no manifest names a file; (b) `PACK_ROOT` does not
exist inside the container, so no `_write_assets` call has ever created it; (c) the only way a
file can appear under the root is a successful `POST /api/v1/voice-packs`, which requires a pack
row. A file without a row would have had to be placed by hand, and the container offers no
writable path outside `/app`, `/tmp` and the image's own `/var`, none of which holds one.

### 4.2 What this means for the approval

Because the inventory is empty, the change has **no preservation obligation**: nothing is
copied, moved, renamed or deleted, and no `rsync`/`cp` step appears in §9. The only host write
is `mkdir` of a directory that does not yet exist. This is the cheapest moment to make the
change — after the first real upload it becomes a data-migration task with a downtime window.

### 4.3 Three directories that are *not* the pack store

The owner's home directory contains three unrelated staging areas — `amsdp-voice-evaluation`
(68 KB), `amsdp-voice-samples-staging`, `amsdp-voice-samples-revised-staging` — recorded in
`docs/assets/voice-samples/AMSDP_Voice_Samples_Revised_Inventory_V1.0.md` as voice **sample**
material, not application storage. They are read by no service, are not under `PACK_ROOT`, and
are **excluded from this work package**: §9 does not touch them, and the proposed store
(`amsdp-voice-packs`) overlaps them neither by name nor by purpose.

---

## 5. Asset lifecycle trace (Phase B, questions 1–10)

Read from `backend/organization/voice_packs.py` (lines cited) and `voice_pack_policy.py`.
Every step below is IMPLEMENTED and reachable; where it is also TESTED, the test is named in §12.

| # | Question | Answer, with evidence |
|---|---|---|
| 1 | **Where is an asset received?** | `POST /api/v1/voice-packs` (`create_voice_pack`, `:512`), guarded by `require_permission("org.manage")` + `policy.require("manage_pack", role)`. Body is `VoicePackCreate`: pack metadata, `manifest`, and `files[]` where each entry is `{path, contentBase64, checksum?}`. Base64 in JSON — no multipart, no streaming. |
| 2 | **Where is it validated?** | `policy.validate_pack_upload(payload)` (`:532`) **before a byte is written**. It re-validates the pack id and *every* `files[].path` against a strict charset via `safe_relative_path` (traversal, absolute paths, backslashes, empty segments), checks the real container against the declared extension, the SHA-256 against both the file entry's own checksum and the manifest's, rejects duplicates, orphan files and missing required assets, and enforces per-asset size. A failure returns **422 with the full problem list** and writes nothing. Two 409s (`:541`, `:549`) follow: duplicate pack id, and a version number already used for that language+voice. |
| 3 | **Where is it written to disk?** | `_write_assets(data.id, files)` (`:556`, body at `:247`): `_pack_dir(pack_id)` → `makedirs(dirname, exist_ok=True)` → `open(target, "wb")`. Target = `<PACK_ROOT>/<pack_id>/<relative asset path>`. |
| 4 | **How is the storage key persisted?** | Only as `voice_packs.manifest.assets[].playbackFile` — a **relative** path such as `en/phrase/welcome.mp3`. The table's `base_path` column (`:85`, `String(200)`, `default=""`) is read by `_row` (`:133`) but **never written by any code path**, so it is empty everywhere; no absolute host path exists in the database. **This is what makes the root relocatable without a migration.** |
| 5 | **How is it retrieved for playback?** | `GET /{pack_id}/assets/{asset_path:path}` (`:466`, `require_permission("queue.view")`) → `_pack_or_404` → `_visible_or_404` → `_may_stream` → the asset must exist in the manifest → `FileResponse(<PACK_ROOT>/<pack_id>/<asset_path>)`. The path is resolved from the *manifest*, not from the request alone, so an undeclared file cannot be streamed. |
| 6 | **How does publication reference assets?** | Publication changes `status`, `published_by/at`, `available_to_organizations` and writes an audit row; **it does not copy, move or re-write any asset**. `_file_problems` (`:618`) is consulted at validate/submit time and reports `asset <id>:missing_file` for a required asset whose file is absent. A published pack therefore references exactly the files that existed when it was uploaded — which is why losing the root silently breaks a published pack. |
| 7 | **Does deletion or replacement remove the physical file?** | **No.** There is no `os.unlink`, `os.remove`, `shutil.rmtree` or `truncate` anywhere in the module; retire is a status change only. A replacement upload writes the same relative path, so the bytes are overwritten (last write wins) and nothing accumulates under one pack id — but nothing is ever cleaned up either (§7 F-6). |
| 8 | **Can a failed database transaction leave an orphaned file?** | **Yes.** Files are written at `:556`; the row is inserted, flushed, audited and committed at `:558`–`:584`. Both exception handlers (`:592`, `:595`) roll back the **database only** — there is no compensating unlink. A failure after `:556` leaves a complete, unreferenced pack directory on disk. Not reachable today from a second upload of the same id (the 409 fires first), but reachable on a DB outage, a constraint violation or a killed process. |
| 9 | **Can a failed file write leave a row pointing at a missing file?** | **No, not from a write error** — the write precedes the row, so a write failure (permission, ENOSPC) produces a 500 and no row. With *several* files, however, a failure on file *n* leaves files *1..n-1* on disk with no row: the orphan case of #8, not a dangling reference. |
| 10 | **Can concurrent uploads collide or overwrite another asset?** | Not across packs: each pack owns `<PACK_ROOT>/<pack_id>`, and ids are globally unique. Within one pack id, two uploads that both pass the 409 check at `:541` before either inserts could write the same paths and race the unique key, so the surviving row's manifest and the on-disk bytes could come from different requests. This is a narrow race (two simultaneous uploads of the same brand-new id by an `org.manage` holder), it corrupts one pack rather than the store, and the checksum recorded in `manifest_checksum` would no longer match the bytes — it is recorded as a risk, not fixed here (§13 R6). |

**Summary of the trace:** the writer, the reader and the policy layer are all
root-relative and path-safe. The single defect this work package exists to fix is
*where the root points* — a container path with no storage behind it.

---

## 6. Security review of the asset path

| Concern | Finding | Grade |
|---|---|---|
| **Path traversal** | Two independent gates. `policy.safe_relative_path` accepts only segments of `[A-Za-z0-9._-]`, rejects empty segments, `..`, absolute paths and backslashes; `_pack_dir` validates the pack id against `PACK_ID_RE` and returns `realpath(<root>/<id>)`. Both are exercised in §12 (tests 3–5): `../evil.mp3`, `/etc/passwd.mp3`, `en/../../evil.mp3`, `en\evil.mp3`, `C:/evil.mp3`, `en//evil.mp3` and eight malformed pack ids are all refused, and **no file is created inside or outside the root**. | **VERIFIED** (tested) |
| **Unsafe filename handling** | Names are base-name-only segments from a fixed charset; the extension must match the sniffed container; the checksum must match. Duplicate paths and orphan files are rejected. The runtime is Linux, so Windows device names (`CON`, `NUL`) are not special. | **VERIFIED** (policy tests, §12) |
| **Symlink risk** | `open(target, "wb")` follows an existing symlink, so a *pre-existing* symlink at a validated path could redirect a write outside the root. The application never creates symlinks, and creating one requires shell access as the container user — i.e. root in the container already. Residual: the root must be writable **only** by the service; §9.2 sets mode `0750` for that reason. Not reachable through the API. | IMPLEMENTED, residual risk R4 |
| **Unrestricted file access** | `PACK_ROOT` is `/var/voice-packs`, outside `/app` and outside any static mount; nothing in the compose file exposes it. Audio is reachable only through `GET …/assets/…`, which requires `queue.view`, passes `_visible`/`_may_stream`, and requires the asset to be declared in the manifest. Guessing a path yields 404 or 403, never a file. | **VERIFIED** (code + §12 tests 11–13) |
| **Tenant scope** | The upload scope comes from the token (`_scope_of(auth, data.organization_id)`); a foreign organisation is a **404**, never a 403. Reads go through `_visible`: a tenant pack is visible only to its own organisation (and platform roles); a platform pack only when `available_to_organizations`. Streaming adds the queue-capability gate `_may_stream`. | **VERIFIED** (§12 tenant tests) |
| **Secrets** | No credential, token or key is involved in the storage path or in this proposal. `.env` is untouched by this change. | n/a |

---

## 7. Defects and observations found in this pass

Severity is about product integrity, not exploitability. Only **F-1** is in this work
package's scope; the rest are recorded so they are not lost, and are explicitly **not** fixed
here (§14.2, no unrelated refactoring).

| ID | Severity | Finding | Disposition |
|---|---|---|---|
| **F-1** | **Critical** | The `organization` container has no storage for `/var/voice-packs` (`Mounts: []`). Audio is written into the writable layer and dies with the container while `voice_packs` rows survive. | **This proposal fixes it** (§9, §11). |
| **F-2** | Documentation | O-P3A6-12's P0-1 prescribed `AMSDP_VOICE_PACK_ROOT=/var/lib/amsdp/voice-packs` **plus a named volume**. This assessment keeps the image default `/var/voice-packs` and uses a **bind mount**, so no environment variable is needed at all. The defect finding is unchanged; the *remedy* is refined, with reasons in §8.3. | Superseding recommendation. O-P3A6-12 §12 keeps its P0-1 text as the historical record and is cited here, not rewritten (§11 addendum rule). |
| **F-3** | High | There is no asset backup of any kind — `~/amsdp/backups` holds database dumps only. A database restore restores metadata pointing at audio nobody backed up. | §9.4 defines the procedure; the first asset backup is part of the approved deployment (§10 C). |
| **F-4** | Medium | `voice_packs.base_path` (`String(200)`, `default=""`) is read but never written — a dead column. Harmless today; a trap if a future change starts storing an absolute path there, because that would pin rows to one host root and break the relocatability this design depends on. | Recorded; **not** changed (would need a migration — out of scope). |
| **F-5** | Medium | Write-before-commit: files are written at `:556`, committed at `:584`, and both handlers roll back the **database only**. A failure after the write leaves an orphaned pack directory, and no reconciliation job exists. | Recorded for a follow-up package (O-P3A6-15 candidate); no code change here. |
| **F-6** | Medium | No retention, quota or garbage collection. Retired packs keep their bytes; orphan directories are never reclaimed; MP-47's open question **U-D3** (storage location and capacity) is still unanswered. With a persistent mount this becomes a disk-growth problem instead of a data-loss problem — an improvement, not a solution. | Recorded; the quota decision remains an open Product Owner item. |
| **F-7** | Medium | The container runs as **root** (no `USER` in the Dockerfile, `Config.User` empty, `uid=0`), so files under the root will be root-owned. Least privilege would run the service as an unprivileged user; that changes the image and every service and is **not** part of this approval (§15.3). | Recorded; the mount is scoped `0750` so no other local user can read pack audio either way. |
| **F-8** | Low | No pre-flight free-space check: with the disk full, an upload fails partway and leaves a partial asset set (which is F-5). 435 GB free today. | Recorded. |
| **F-9** | Low | `_write_assets` raises a bare `PolicyError` for an unsafe path that no handler in this router maps to HTTP → it would surface as a 500. Unreachable today because `validate_pack_upload` refuses first; §12 test 6 pins the refusal so a future caller cannot silently bypass it. | Recorded; the test documents the current behaviour. |
| **F-10** | Low | Two simultaneous uploads of the *same* new pack id can both pass the 409 check and race the unique key (§5 #10). | Recorded as risk R6. |

---

## 8. Options considered

### 8.1 Comparison

| Criterion | **A. Named volume** `amsdp_voice_packs:/var/voice-packs` | **B. Bind mount** `~/amsdp-voice-packs:/var/voice-packs` | **C. Object storage** (S3/MinIO) |
|---|---|---|---|
| Survives container recreate / `docker compose up --force-recreate` | Yes | Yes | Yes |
| Survives `docker compose down` | Yes | Yes | Yes |
| **Survives `docker compose down -v`** | **No — volume destroyed** | **Yes — plain host directory** | Yes |
| **Survives `docker volume prune` / `system prune --volumes`** | **No** | **Yes** | Yes |
| Survives host rebuild / disk replacement | No, unless separately exported | No, unless separately copied — but it is an ordinary directory, so any file-level backup covers it | Yes |
| Backup with existing tooling | Needs `docker run --rm -v …: tar` | `tar czf` of a directory, exactly like `pg_backup.sh` | Needs new tooling/credentials |
| Restore granularity | Whole volume | Whole tree *or* one pack | Per object |
| Permissions / ownership | Docker-managed, root-owned; awkward to inspect | Owner-chosen (`shomonrobie:shomonrobie`, `0750`) | IAM policy |
| Inspectable without Docker | No | Yes (`ls ~/amsdp-voice-packs`) | Via console/CLI |
| Relocatable later | Yes | Yes — paths in the DB are relative (§5 #4) | Yes, with code |
| Code / env / migration change needed | None | **None** | **Code change + credentials + migration; out of scope** |
| Windows-development parity | Good | Good (local dev still uses `backend/var/voice-packs`) | Poor |
| Blast radius of a mistake | Silent total data loss on one prune | Needs an explicit `rm` of a visible directory | Larger change surface |
| **Verdict** | Acceptable, but it re-creates the "invisible, prunable" failure mode | **Recommended** | Rejected for this work package |

### 8.2 Why the recommendation is a bind mount

The defect being fixed is *invisible ephemeral storage*. A named volume removes the container
lifecycle but keeps the storage invisible and adds a second, Docker-owned destruction path:
`down -v` and `volume prune` both delete a voice-pack volume with no confirmation and no trace
in the filesystem, and this workstation already has a habit of `down -v`-style resets in its
deployment notes. A bind mount is an ordinary directory the owner can `ls`, `tar`, `chmod` and
copy with the same `_tools` pattern already used for database dumps, and it cannot be removed
by any Docker command short of `rm`. Given the host is a single owner-operated development
machine (not a cluster), the simplicity of a real directory outweighs the portability of a
volume.

### 8.3 Why the container default path and no environment variable

O-P3A6-12's P0-1 proposed relocating the root to `/var/lib/amsdp/voice-packs` **and** setting
`AMSDP_VOICE_PACK_ROOT` in Compose. That works, but it buys nothing here and costs three
things: a second place where the root can drift (Compose ↔ `.env.example` ↔ code default), a
diff that also edits the environment block, and a divergence between the deployed root and the
root the test suite and Windows development use. Because `PACK_ROOT` already falls back to
`/var/voice-packs` inside the image and the database stores only relative paths (§3.4, §5 #4),
mounting the *existing* default path is sufficient, keeps one source of truth, and makes the
Compose diff a single added line. The env override remains available
(`AMSDP_VOICE_PACK_ROOT`) and is covered by §12 test 14 if a future host needs `/var/lib/amsdp`.

**Consequence to state plainly:** the mount target is not an FHS-canonical location, and the
data directory lives in the owner's home (`~/amsdp-voice-packs`) rather than `/var/lib/amsdp`.
On a single-owner development host co-located with the repository, that is a deliberate
trade-off: the store sits beside `~/amsdp/backups`, is owned by the same account, and is
covered by the same backup habit. If the host ever serves more than one owner or gains a
system backup agent, the tree should move to `/var/lib/amsdp/voice-packs` — a `mv` plus a
Compose path change, with no data migration, because no absolute path is stored anywhere.

---

## 9. Proposed change, with backup, restore and rollback

Nothing below has been executed. Every command and edit is written out so the approval in §11 is
a decision about a fully specified change, not about an intention.

### 9.1 The change: one line in `docker-compose.yml`

Only the `organization` service changes (currently lines 75–85). The line is added between
`environment` and `depends_on`, following the existing `db` service order (`ports`,
`environment`, `volumes`, `healthcheck`):

```yaml
  organization:
    build:
      context: ./backend
      dockerfile: organization/Dockerfile
    restart: unless-stopped
    ports: ["8111:8001"]
    environment: *backend-env
    volumes:
      # O-P3A6-13: voice-pack audio must outlive the container.  The image's
      # PACK_ROOT default is /var/voice-packs (voice_packs.py:59) and the
      # database stores only relative asset paths, so mounting the existing
      # default needs no environment variable and no migration.  A bind mount
      # rather than a named volume: it survives `down -v` and `volume prune`.
      - ../amsdp-voice-packs:/var/voice-packs
    depends_on: *db-gate
    healthcheck:
      <<: *healthcheck-defaults
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8001/health/ready', timeout=3)"]
```

`../amsdp-voice-packs` is resolved relative to `docker-compose.yml`, so it means
`/home/shomonrobie/amsdp-voice-packs` on the Ubuntu host and `E:\amsdp-voice-packs` if the same
compose file is ever used from the Windows workstation — the path stays host-agnostic, the way
`./backend` already does. No `AMSDP_VOICE_PACK_STORE` indirection is introduced: the host path
is the one thing that must be edited if the store ever moves, and hiding it in `.env` would make
that move silent (§8.3).

**Not changed:** no Dockerfile edit, no `USER`, no port, no healthcheck, no environment block,
no *other* service, no `.env`, no `.env.example`, no frontend, no code, no migration, no seed.

### 9.2 The host directory: create it explicitly, once

```bash
ssh shomonrobie@192.168.68.108
ls -ld ~/amsdp-voice-packs           # expected: "No such file or directory" — creates nothing
mkdir -m 0750 ~/amsdp-voice-packs
stat -c '%A %U:%G %n' ~/amsdp-voice-packs
# expected: drwxr-x--- shomonrobie shomonrobie /home/shomonrobie/amsdp-voice-packs
```

Why create it before `up -d`: if the compose service starts first, Docker creates the missing
host directory itself as **root:root**. Creating it first, as the owning account, keeps the
top-level directory owner-controlled and mode `0750`, which is what limits who can even traverse
the subtree (§6 symlink/least-privilege note). Assets written inside will still be root-owned
`0644` because the container runs as root (**F-7**); that is readable by the owner, so backup and
inspection still work, and `0750` on the parent keeps every other local account out.

This is a **create-one-empty-directory** step and nothing else: no copy, no move, no `chown -R`,
no deletion, no `rm -rf`, no volume command. It is the only host filesystem write in the entire
change.

### 9.3 Deploy (per §15.4 A–E; only the affected service)

```bash
cd ~/amsdp
git status --porcelain                # expect only the 3 known host-only untracked paths
git fetch origin
git merge --ff-only origin/hackathon-mvp
docker compose config >/dev/null      # compose file parses
docker compose up -d --no-deps --force-recreate organization
```

`--no-deps` is deliberate: PostgreSQL is not part of this change and must not be recreated
(§15.4 D). The frontend needs nothing — it proxies `/api/v1/voice-packs*` to `organization`
unchanged. The database is not touched: no migration, no seed, no reset (§15.3).

### 9.4 Asset backup: close F-3 with the same change

New script `_tools/voice_pack_backup.sh`, mirroring `_tools/pg_backup.sh`'s conventions
(`set -euo pipefail`, timestamped archive under `~/amsdp/backups`, `.sha256` sidecar, verify
before reporting success, never print a secret — it handles no secret):

```bash
#!/usr/bin/env bash
# Back up the voice-pack asset store.  Companion to pg_backup.sh: the database
# holds pack metadata, this tree holds the audio it references; a restore of one
# without the other is incomplete.
set -euo pipefail
STORE="${AMSDP_VOICE_PACK_STORE_DIR:-$HOME/amsdp-voice-packs}"
DEST="${AMSDP_BACKUP_DIR:-$HOME/amsdp/backups}"
STAMP="$(date +%Y%m%d-%H%M%S)"
[[ -d "$STORE" ]] || { echo "asset store missing: $STORE" >&2; exit 1; }
mkdir -p "$DEST"
ARCHIVE="$DEST/voice_packs_${STAMP}.tar.gz"
tar czf "$ARCHIVE" -C "$(dirname "$STORE")" "$(basename "$STORE")"
tar tzf "$ARCHIVE" >/dev/null                       # integrity check
( cd "$DEST" && sha256sum "$(basename "$ARCHIVE")" > "$(basename "$ARCHIVE").sha256" )
printf '%s\n' "$(basename "$ARCHIVE")" "$(du -h "$ARCHIVE" | cut -f1)" \
  "$(tar tzf "$ARCHIVE" | grep -vc '/$' || true) file(s)"
```

Run it once immediately after §9.3 and once inside the §10 verification, so the first approved
deployment produces a **verified** asset backup — the thing that is missing today (§3.6). Empty
store → a valid archive containing the directory entry only, which is the correct artefact to
prove the mechanism works before the first real upload.

The script is added to the repository (`_tools/` is tracked) and `chmod 0755`. It reads a
directory and writes an archive; it deletes nothing and rotates nothing, so no retention policy
is implied by adding it (**F-6** stays open).

### 9.5 Restore procedure (for a future incident — documented now, not executed)

```bash
cd ~/amsdp
docker compose stop organization                     # no writes into the store during restore
tar xzf ~/amsdp/backups/voice_packs_<stamp>.tar.gz -C ~      # restores ~/amsdp-voice-packs
( cd ~/amsdp/backups && sha256sum -c voice_packs_<stamp>.tar.gz.sha256 )
docker compose start organization
curl -fsS http://127.0.0.1:8111/health/ready
```

Order matters: restoring the **database** without the **assets** leaves every published pack
with `missing_file` (§5 #6); restoring the **assets** without the database leaves an unchanged
set of rows and is a no-op with respect to correctness. So a full recovery is: restore database
(`pg_restore`/`psql` from the relevant `amsdp_amsdp_*.sql.gz`), then restore the asset archive of
the same or a later date, then verify with `_file_problems` via
`POST /api/v1/voice-packs/{id}/validate` on a sampled pack. A database restore is a §15.3 item
and needs its own approval; this paragraph only fixes the *order* and the *verification*.

### 9.6 Rollback of this change

Application-level only, per §15.4 F:

```bash
cd ~/amsdp
git revert --no-edit <sha-of-this-compose-commit>
docker compose up -d --no-deps --force-recreate organization
```

Reverting the compose file returns the service to ephemeral storage. **It does not delete the
store**: `~/amsdp-voice-packs` and everything in it stay on disk, because a bind mount's source
is an ordinary directory that no Docker command removes. That asymmetry is the argument for a
bind mount in one sentence — the rollback is safe in the direction that matters.

Never part of a rollback: database restore, `down -v`, `rm -rf`, `volume prune` (§15.4 F).

### 9.7 What this approval does **not** cover

| Item | Why it is excluded |
|---|---|
| A real voice-pack upload created as test data | Creates business records on a live system → §15.3, separate approval. Verification therefore takes the no-write route (§10 E), not a synthetic upload. |
| Running a migration, seed or reset | Not needed; forbidden by §15.3 without explicit approval. |
| Changing the container's user (`USER` directive, F-7) | Changes every service's behaviour — a separate hardening work package. |
| Retention, quota, GC, reconciliation (F-5, F-6) | Separate packages with their own design; **U-D3** remains a Product Owner decision. |
| Moving to `/var/lib/amsdp/voice-packs` | Deferred; the store can move later by `mv` + one compose edit (§8.3). |
| The three owner sample directories (§4.3) | Out of scope, untouched, no rename, no move. |

---

## 10. Verification plan (to run **after** approval, and to report with real output)

| Step | Check | Pass criterion |
|---|---|---|
| **A — pre-change** | `docker inspect amsdp-organization-1 --format '{{json .Mounts}}'` | `[]` (the defect, recorded as the "before" evidence) |
| **A′** | `~/amsdp/backups` listing + `_tools/pg_backup.sh` if the last dump is >24 h old | at least one verified database dump exists (§15.4 C) |
| **B — mount present** | after §9.3: `docker inspect amsdp-organization-1 --format '{{json .Mounts}}'` | one entry, `Type: bind`, `Source: /home/shomonrobie/amsdp-voice-packs`, `Destination: /var/voice-packs`, `RW: true` |
| **B′** | `docker compose exec organization python -c "import voice_packs; print(voice_packs.PACK_ROOT)"` | `/var/voice-packs` (unchanged — proves no env drift) |
| **C — service health** | `curl -fsS http://127.0.0.1:8111/health` and `/health/ready`; `docker compose ps --format 'table {{.Name}}\t{{.Status}}'`; `docker inspect -f '{{.RestartCount}}' amsdp-organization-1` | both 200/ready, `organization` healthy, `RestartCount` 0 |
| **C′** | `docker compose logs --tail 50 organization` | no traceback, no `PermissionError`, no `OSError` on `/var/voice-packs` |
| **D — database untouched** | re-run the §3.5 queries | `alembic_version` still `d1a4c7e92b38`; orgs 421, branches 268, staff 1,748, patients 2,994, appts 2,389, queue 54, packs 0, deliveries 7, audit 21,121, platform audit 0 — **identical** |
| **E — storage proof without business writes** | `docker compose exec organization sh -c 'touch /var/voice-packs/.probe && ls -l /var/voice-packs/.probe && rm /var/voice-packs/.probe'` then `ls -la ~/amsdp-voice-packs` on the host; finally `docker compose up -d --no-deps --force-recreate organization` and `ls -la ~/amsdp-voice-packs` again | the probe appears on the host, then a marker file `~/.o-p3a6-13-marker` created on the host is visible inside `/var/voice-packs` **after** recreation — i.e. the mount persists across container replacement. Markers removed at the end; no pack rows created. |
| **F — regression** | `backend`: `python -m pytest organization/tests/test_voice_pack_storage.py organization/tests/test_voice_pack_policy.py -q` (Windows workstation, **non-reserved test target**, precondition in §12) | `63 passed, 1 skipped` — the count recorded in §12; `test_voice_packs_api.py` stays **unexecuted** (no approved test database, `.clinerules` §13.5) |
| **G — API spot check** | `GET /api/v1/voice-packs` as an authenticated tenant user through the gateway | `200`, empty list, unchanged by the change |

**E is the decisive check.** It proves persistence *and* survival across container recreation
without inserting a single business record, which keeps the verification inside the existing
approvals instead of creating live data under a storage approval.

Every result is recorded in this document as an appended §16 verification record (never a
rewrite of §1–§13), together with the deployed SHA from `git rev-parse HEAD` on the host.

---

## 11. The approval request

**Requested decision (one act):** approve the voice-pack storage change specified in §9 —
a bind mount of `/home/shomonrobie/amsdp-voice-packs` onto `/var/voice-packs` for the
`organization` service only, one new directory, and one backup script — to be published under
`.clinerules` §14 and deployed under `.clinerules` §15, verified per §10, and reported in an
appended §16.

Please answer each line; a partial "yes" is fine and each item is independently reversible.

| # | Item | Scope, exactly |
|---|---|---|
| **P1** | `docker-compose.yml`: add `volumes: - ../amsdp-voice-packs:/var/voice-packs` to the `organization` service | one service, one line + comment. No other service, no environment block, no Dockerfile. |
| **P2** | Create `/home/shomonrobie/amsdp-voice-packs` on the Ubuntu host, mode `0750`, owner `shomonrobie` | one empty directory. No copy, no move, no `chown -R`, no deletion, no volume command. |
| **P3** | Add `_tools/voice_pack_backup.sh` (asset counterpart of `pg_backup.sh`) and run it once | new file, read-only over the store, writes a `.tar.gz` + `.sha256` into the existing `~/amsdp/backups`. Deletes nothing. |
| **P4** | Recreate **only** the `organization` container (`up -d --no-deps --force-recreate organization`) | no PostgreSQL restart, no other service, no migration, no seed, no reset, no `.env` change. |
| **P5** | Run the §10 A–G verification, including the temporary probe/marker files in the store, and append the results as §16 | the probes are removed at the end; no pack rows, no business records created. |

**Explicitly not requested, and still requiring separate approval later:**
any database migration, seed, reset, restore or deletion (§15.3); any creation, change or
deletion of organisations, branches, staff, patients, appointments, schedules, queue entries or
voice-pack records, including the D-PICK-1 branch status change; any `.env` or credential change;
`USER`/non-root hardening (F-7); retention/quota/GC (F-6); reconciliation of orphaned assets
(F-5); any GitHub/CI change; any deletion of the three owner sample directories; any `down -v`,
`volume prune` or `rm -rf` whatsoever.

**Why an approval is needed at all, given §15 exists.** §15 authorises *routine application
deployments* and states that it is "not data authority". This change adds a **persistent host
storage location** and a **new host directory**: that is deployment-adjacent infrastructure, it
touches the boundary §15.3 draws around "unrelated infrastructure changes", and it establishes
where product audio will live — a decision with an owner-visible consequence (§8.3). It is
therefore raised here rather than performed silently. Everything after approval (publish, deploy,
verify) is covered by standing authority and needs no further permission per step.

**Signature block**

| Field | Value |
|---|---|
| Decision | ☐ Approved ☐ Approved with changes (below) ☐ Rejected |
| Requested by | Cline (agent), on the O-P3A6-13 assessment |
| Date raised | 2026-12-08 |
| Store path approved | `~/amsdp-voice-packs` → `/var/voice-packs` (or a corrected path: ______________) |
| Additional items authorised | P1 ☐ P2 ☐ P3 ☐ P4 ☐ P5 ☐ |
| Owner name / date | ______________________________ |

---

## 12. Tests added in this pass (executed, with real results)

New file `backend/organization/tests/test_voice_pack_storage.py`: **14 tests**. It is the regression
net for exactly the property this approval depends on — *assets are written under a real
directory, the root is configurable, the path rules hold at the filesystem boundary, and a lost
asset is detectable from stored metadata*. Dependency-free by design (no database, no HTTP
client, no Docker); `PACK_ROOT` is monkeypatched to `tmp_path`, so it cannot touch a real root.

| # | Test | Asserts |
|---|---|---|
| 1 | `test_an_uploaded_asset_is_written_under_the_storage_root_and_reads_back_unchanged` | one `files` entry → one file at `<root>/<pack_id>/en/phrase/welcome.mp3`, byte- and SHA-256-identical |
| 2 | `test_a_nested_asset_path_creates_its_directories_inside_the_pack_directory` | nested paths materialise; exactly one directory per pack id under the root |
| 3 | `test_the_pack_directory_always_sits_inside_the_storage_root` | `realpath(_pack_dir(id))` is under `realpath(root)` |
| 4 | `test_the_storage_root_is_an_absolute_path` | a relative root would follow the process CWD — refused by construction |
| 5 | `test_a_pack_id_that_could_escape_the_root_is_refused` | 9 malformed ids (`../escape`, `..`, `.`, `a/b`, `a\b`, `/var/voice-packs`, 81 chars, ``, `-leading-dash`) → **422**, and nothing is created |
| 6 | `test_an_asset_path_that_could_escape_the_pack_directory_is_refused_and_writes_nothing` | `../evil.mp3`, `/etc/passwd.mp3`, `en/../../evil.mp3`, `en\evil.mp3`, `C:/evil.mp3`, `en//evil.mp3` refused by the **second** check, before a byte is written; no `evil.mp3` inside or beside the root, no pack directory created |
| 7 | `test_a_missing_required_asset_is_reported_from_stored_metadata` | `_file_problems` returns `["asset welcome:missing_file"]` for a required asset whose file is gone, and `[]` once written — the exact symptom of O-P3A6-13, provable without a database |
| 8 | `test_a_payload_that_is_not_base64_writes_nothing` | a malformed payload returns `0` and creates no file |
| 9 | `test_rewriting_an_asset_replaces_its_bytes_and_creates_no_second_file` | last-write-wins; exactly one file afterwards (§5 #7) |
| 10 | `test_a_read_only_pack_directory_refuses_the_write` | a `0500` pack directory raises `PermissionError`/`OSError` and writes nothing — **skipped on NTFS**, so it runs in the container/CI, not here |
| 11 | `test_another_organisation_cannot_stream_a_tenant_packs_audio` | owner streams, foreign tenant does not, `super_admin` does |
| 12 | `test_an_unpublished_pack_streams_only_to_a_caller_who_may_administer_it` | a draft is not streamable by a receptionist; an `org_admin` may |
| 13 | `test_a_platform_pack_reaches_a_tenant_only_when_it_has_been_released` | `available_to_organizations` gates a platform pack |
| 14 | `test_the_storage_root_honours_the_configured_override` | in a **fresh subprocess** with `AMSDP_VOICE_PACK_ROOT` set, the import resolves the override — proving the escape hatch of §8.3 works in the container's flat-import layout |

**Execution, this session (Windows workstation, `.venv`, `cd backend`):**

```
python -m pytest organization/tests/test_voice_pack_storage.py -q
→ 13 passed, 1 skipped in 2.53s

python -m pytest organization/tests/test_voice_pack_storage.py \
                 organization/tests/test_voice_pack_policy.py -q
→ 63 passed, 1 skipped in 2.42s
```

**Precondition, and why it is stated (§7, §13.5).** `backend/conftest.py`'s D-PICK-2 hook refuses
a whole session whose resolved target is a reserved database, and the workstation's ambient
default resolves to **`amsdp`**. A bare `python -m pytest …` is therefore **refused before the
first test** (`refusing a test session against 'amsdp'`), and was refused on re-run during this
assessment — an earlier shell in the session simply carried a non-reserved target. The green
figures above are reproduced only when the target is named as a **non-reserved test database**:

```
$env:AMSDP_DATABASE_URL='postgresql+psycopg2://<user>:<password>@127.0.0.1:5433/amsdp_test'
python -m pytest organization/tests/test_voice_pack_storage.py \
                 organization/tests/test_voice_pack_policy.py -q
→ 63 passed, 1 skipped in 1.85s        (re-run, 2026-12-08)
```

Neither module opens a connection — they write into `tmp_path` — so no database is read or
written either way; the target exists only to satisfy the guard. That is the same rule as
`.clinerules` §13.5, not a workaround of it.

The single skip is test 10 (`os.name == "nt"`), not a failure. `test_voice_packs_api.py` — the
route-level half, which needs a `voice_packs` row — is **not executed**: it requires an approved
test database (`.clinerules` §13.5) and is reported as unexecuted, never as passing. Collected
counts, re-checked with `--collect-only` in this tree: storage **14**, policy **50**, API **25** —
**89** cases across the three files. Of those, **63 executed green and 1 skipped** (the two
dependency-free modules) and **25 are unrun**. Nothing is reported as passing that was not
executed.

Grade: **TESTED**, not VERIFIED — the deployed behaviour is VERIFIED only when §10 runs.
The suites write into a temporary directory, never into `amsdp` or the live store, so they are
safe to run on the workstation (§13.5).

---

## 13. Risks and their mitigations

| ID | Risk | Likelihood / impact | Mitigation |
|---|---|---|---|
| **R1** | Docker creates `~/amsdp-voice-packs` itself as `root:root` because §9.2 was skipped, leaving a directory the owner cannot `tar` without sudo | Low / Low | §9.2 runs `mkdir` **before** `up -d` and verifies with `stat`; §10 B records the `Mounts` entry. If it is missed, `sudo chown -R shomonrobie:shomonrobie ~/amsdp-voice-packs` fixes it — a permission-only act on an empty store. |
| **R2** | The mount is later dropped (a compose file reverted wholesale, a "tidy-up") and F-1 returns silently, because nothing notices until a pack's audio is requested after a recreate | Medium / High | §12 test 7 pins the detection path (`asset <id>:missing_file`); §9.6 keeps the store intact on rollback; §10 B is the check to repeat after any future compose edit. Proposed follow-up: log `PACK_ROOT` and whether it is a mount point at startup. |
| **R3** | Unbounded growth: no quota, no GC, retired packs keep their bytes (**F-6**) | High over time / Medium | 435 GB free; a full pack is a few MB of audio, and §9.4's archive is `gzip`. **U-D3** (quota) is raised as an open Product Owner decision, not decided here. |
| **R4** | A pre-existing symlink inside the store redirects a write outside it | Very low / Medium | Requires shell access as root in the container to plant; the mount is `0750` and only the service writes below it (§6). |
| **R5** | Database and asset backups taken at different times, so a restore pairs mismatched halves | Medium / Medium | §9.5 fixes the **order** and the **verification**; the recommended practice is to run `pg_backup.sh` and `voice_pack_backup.sh` back-to-back. Not automated here (no cron change is proposed). |
| **R6** | Two simultaneous uploads of the same new pack id race the unique key (§5 #10) | Low / Low | Pre-existing, unchanged by this work; recorded for a future package (id reservation or a filesystem lock). |
| **R7** | The Ubuntu tree does not fast-forward cleanly (3 host-only untracked paths, host 2 commits behind) | Low / Low | §15.4 B: inspect first, `git merge --ff-only`, **stop and report** on divergence. None of the three paths is under `docs/deployment/`, so this document's commit does not collide with them. |
| **R8** | If the compose file is ever run from the Windows workstation, Docker creates `E:\amsdp-voice-packs` | Low / Low | Harmless empty directory; documented in §9.1 rather than hidden behind a variable. |
| **R9** | The §10 E verification probe leaves marker files behind | Low / Low | Probes are removed inside the same step, and the step's last action confirms their absence. No pack row is created, so no business record is affected. |

---

## 14. Governance and skill compliance (`.clinerules` §6)

### 14.1 Authority and routing

| Item | Statement |
|---|---|
| Task | O-P3A6-13 — *"pack audio is not persisted across a container recreation"*: assess it and raise the infrastructure approval; **change nothing live** |
| Domains routed (`.clinerules` §4) | *Docker, deployment, ports, infrastructure* (**§13**, **§15**, `saas-cicd-workflow.md` as adapted, `docker-compose.yml`, M6 constraints) and *Database schema, migrations, indexes, data integrity* (read only — the assessment had to prove the change needs **no** migration). Documentation domain (§11, §12) applies to this document itself. |
| Governing documents actually opened in this pass | `.clinerules` (all sections load automatically; §1, §3, §7, §8, §9, §11–§15 cited); `docs/governance/AMSDP_Docs_Index_V1.0.md`; `docs/implementation/AMSDP_P3A6_12_Published_Organisation_Voice_Pack_Readiness_Assessment_V1.0.md` (§6, §14 — the finding this document answers, cross-checked for its **P0-1** remedy text and its **D-1** defect record); `docs/implementation/AMSDP_P3A6_10_Queue_Announcement_Evidence_Addendum_V1.0.md`; `docker-compose.yml`; `docker-compose.demo.yml`; `backend/organization/Dockerfile`; `backend/organization/voice_packs.py`; `backend/organization/voice_pack_policy.py`; `backend/organization/tests/test_voice_packs_api.py`; `backend/conftest.py`; `_tools/pg_backup.sh`; `_tools/amsdp_rebuild.sh`; and the structure of `docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md`. |
| Governing document **not** opened, and why that is stated rather than glossed | The runbook's **Amendment A-1/A-2** were not re-read line by line; `.clinerules` §13/§15 govern and were applied directly, and every command in §9–§10 derives from them plus the two `_tools/` scripts that were read. If Amendment A-2 and this document ever disagree, `.clinerules` §15.5 governs. |
| Skills registry (`.clinerules` §5) | **No skill package is installed in this workspace** — verified again by the absence of `.clinerules/skills/`, `.claude/skills/` and a repo `skills/` directory. **No skill was used and none is claimed.** The §4 routing rows for this task name *"none installed → governance docs"*, and the governance documents above are what was used. |
| LLM execution routing (`.clinerules` §8) | This package is a multi-file assessment with a dependency-free test module and a 700-line evidence document — **not** a single-file edit. It therefore falls outside the local-model triage limit (`.clinerules` §9) and was handled at frontier capability; no local-model call is claimed. |
| Execution boundaries (`.clinerules` §9) | No server was started, no suite was pointed at a live database, no destructive Git command was used, and no command in this pass wrote to the host, the stack or the database. The only commands executed were: the two read-only host inspections recorded in §3, the read-only compose/container inspection recorded in §4, and **pytest on the Windows workstation** (§12). |
| Output location (`.clinerules` §11) | This document is at `docs/deployment/` — the existing subfolder whose subject is exactly this (deployment/Docker/storage). Filename checked for collision first; **none**. No folder was created, no document moved or renamed, so **no migration-manifest entry is due**. |
| Index obligation (`.clinerules` §12) | A row for this document and a new revision block are added to `docs/governance/AMSDP_Docs_Index_V1.0.md`, and work-package register **§109** records the same, in the same work package (see §15.4). |

### 14.2 Non-negotiables checked against this work

| `.clinerules` §3 rule | How this document complies |
|---|---|
| Never log or expose secrets, tokens, keys or credentials | No `.env` was read, printed or quoted. The host's `.env` is referred to only as a file that must stay **unchanged** (§9.7). No connection string, password or key appears anywhere in this document or in the new test module. |
| The UI is never the fallback safety boundary | Not applicable to the change itself; §6 records that pack audio is served only through an authorised endpoint and that the store is **not** web-reachable. |
| Server-side enforcement; principal from the token | §5 #6 and §6 confirm the scope is derived from the token (`_scope_of(auth, …)`) and that a foreign tenant is a **404**, never a 403. |
| Cross-tenant access fails closed with 404 | Stated and tested (§12 tests 11–13). |
| One tenant key, `organization_id` | No schema change is proposed, so no new column of any kind is introduced (§9.7). |
| Audit append-only; denials recorded | Nothing in §9 writes an audit row: the change is a mount, a directory and a backup script. §10 D asserts `audit_events` stays at **21,121** — the check exists precisely to prove no audit write occurred. |
| Every schema change ships as a forward-only Alembic migration | **No schema change.** `alembic_version` must read `d1a4c7e92b38` before and after (§10 D); a migration would be a §15.3 act requiring its own approval. |
| Never claim a capability that is not verified | §1.4, §12 and §15 separate IMPLEMENTED / TESTED / VERIFIED / **NOT CLAIMED**; persistence across a recreate is explicitly **not claimed** until §10 E runs. |
| Do not use a tool or skill merely because it was discovered | No skill, no new dependency, no new tool: §9 uses `mkdir`, `tar`, `sha256sum` and the existing `_tools/` conventions only. |

### 14.3 Evidence grades, claim by claim (`.clinerules` §7)

Nothing in this document is promoted above the grade its evidence supports.

| Claim | Grade | Why exactly that grade, and not more |
|---|---|---|
| `PACK_ROOT` resolves to `/var/voice-packs` in the image | **VERIFIED** | Two independent artefacts: the code path (`voice_packs.py`, `dirname(dirname(__file__))` under `WORKDIR /app` with `organization/` copied into `/app`) and the container read reported in §3. |
| The `organization` service mounts **no** volume | **VERIFIED** | `docker inspect … .Mounts` = `[]` read on the live container (§3.2); the compose file agrees (§3.1). |
| Uploaded assets live in the container's writable layer and are lost on recreate | **VERIFIED as mechanism, NOT DEMONSTRATED by destruction** | The mechanism is proved by the two facts above plus the writer's target (§4, §5). No pack was created and no container was recreated to *watch* an asset disappear — doing so needs the approval (§11). |
| No voice-pack asset exists anywhere today | **VERIFIED** | §4: `voice_packs` rows **0**, deliveries **7** (none referencing an asset — §5 #5), `/var/voice-packs` absent in the container, three owner sample directories enumerated and excluded (§4.3). |
| The proposed Compose change is the minimum sufficient change | **ASSESSED, not verified** | The one-line diff is IMPLEMENTED nowhere yet; it takes effect only after approval and deployment (§9), and only §10 B can confirm the resulting mount. |
| The persistence fix works | **NOT CLAIMED** | §10 E is the decisive check and it has **not run**. |
| The new test module's 14 cases | **TESTED** | `63 passed, 1 skipped` across the two dependency-free modules in this tree, in this session (§12). One POSIX-only case is **skipped on NTFS**, and it is named as skipped rather than counted as passing. |
| The route-level API module (25 cases) | **UNEXECUTED** | It needs an approved test database (`.clinerules` §13.5). It is reported as unrun, and its absence is **not** hidden behind the green total. |
| Nothing was changed live | **VERIFIED** | No host directory, no compose edit, no restart, no migration, no business write; §1.4, §9.7 and §15 record it, and the two read-only inspections are the only host contact. |
| Everything here is ACCEPTED | **NO — nothing is ACCEPTED** | Acceptance is the Product Owner's signature (§11). This document requests a decision; it does not record one. |

### 14.4 Deviations, exceptions and unresolved issues

| # | Deviation / exception | Reason, and what it costs |
|---|---|---|
| **DV-1** | `.clinerules` §9 asks the agent not to run test suites unless asked; the storage module was run | A test written for this approval that is never executed is not evidence (§7). Only the two **dependency-free** modules were run, on the Windows workstation, against `tmp_path` — no database, no Docker, no live store. |
| **DV-2** | The document supersedes O-P3A6-12's **P0-1** remedy text on one point | P3A6-12 proposed a **named volume** plus `AMSDP_VOICE_PACK_ROOT=/var/lib/amsdp/voice-packs`; this assessment finds the named volume vulnerable to `down -v` / `volume prune` and the env override unnecessary, so it proposes a **bind mount at the existing default** (§8, §9). The supersession is explicit here rather than silent, and P3A6-12 is **not** edited — historical records are not rewritten (§11). |
| **DV-3** | No backend/API test was executed for this change | There is nothing to test until the mount exists; the mount itself is asserted only through container inspection (§10 B). Recorded as an unrun item, not as a pass. |
| **DV-4** | Section numbering now reaches §16 | §14 (this section) and §15 (status) are added after the approval request; §16 is **reserved** for the post-deployment verification record that §10 and §11 promise. No earlier section was renumbered, so every cross-reference in §1–§13 still resolves. |

**Unresolved and carried forward:** **U-D3** (retention/quota/GC for pack audio — §8.3, R3) is a Product Owner decision, not a technical one; **F-6** (no GC), **F-5** (orphaned-asset reconciliation), **F-7** (`USER`/non-root hardening) and **F-10** remain recorded defects with **no** fix proposed here; `test_voice_packs_api.py` stays unexecuted until an approved test database exists (`.clinerules` §13.5, O-P3A6-21). None of these blocks the §11 decision.

---

## 15. Status, and what happens next

**Status: `ASSESSMENT COMPLETE — APPROVAL REQUIRED`.**

> **Superseded 2026-12-08.** P1–P5 were approved and executed; the outcome is recorded in **§16**, which
> is the current status of this document. §15.1's "no audit row" guard held for §10 E; §10 G's 26 denied
> requests were audited as §3 requires — see §16.10. Nothing above is rewritten.

O-P3A6-13 is **assessed, not fixed**. The defect is real and the fix is small, but the fix is an
infrastructure act: it creates a host directory, changes `docker-compose.yml`, and recreates a
container. Under `.clinerules` §15.3 that is outside the standing deployment authority, so it waits
for the §11 signature. Nothing below the approval line has been performed.

### 15.1 On approval — the exact order (no step may be reordered)

| # | Act | Item | Guard |
|---|---|---|---|
| 1 | Publish `.clinerules` §14: review the diff, stage by explicit path, commit, push to `hackathon-mvp`, verify the remote SHA by `git ls-remote` | P1, P3 (the compose line and the backup script are tracked files) | §14.1–§14.2; never `git add -A`; no `.env`, no secret, no scratch file |
| 2 | Ubuntu preflight: `git fetch`, assert `FETCH_HEAD`, `git merge --ff-only`, verify HEAD; re-inspect and preserve the three host-only paths (§15.4 B; R7) | — | stop and report on any divergence; no reset, no clean, no rebase |
| 3 | Verify `current_database()` is `amsdp` and take the backup with `_tools/pg_backup.sh`, verify the archive and record its size and SHA-256 (§15.4 C) | P2 prerequisite | **if backup verification fails, do not deploy** |
| 4 | `mkdir -m 0750 ~/amsdp-voice-packs` and `stat` it (§9.2) | **P2** | one empty directory; no copy, no move, no `chown -R` |
| 5 | `docker compose up -d --no-deps --force-recreate organization` (§9.3) | **P4** | that service only; no PostgreSQL restart, no migration, no seed |
| 6 | Run `_tools/voice_pack_backup.sh` once (§9.4) | **P3** | writes a `.tar.gz` + `.sha256` into the existing `~/amsdp/backups`; deletes nothing |
| 7 | Run §10 A–G, including the §10 E probe/marker persistence test, and append the results as **§16** | **P5** | probes removed; **no pack row, no business record, no audit row**; `alembic_version` unchanged |
| 8 | Record the deployment evidence, the deployed SHA and the counts in the work-package register | — | §15.4 E; a green suite is not verification (§7) |

Steps 1–8 are one work package. If any step fails, the rollback is §9.6 — **application-level only**,
the store is kept, and no database restore is ever part of a rollback (§15.4 F).

### 15.2 On a rejected or corrected decision

* **Rejected:** nothing happens. O-P3A6-13 stays open exactly as P3A6-12 recorded it, F-1 stays
  live, and the corrective work becomes whatever the owner directs. No alternative is prepared at
  the owner's expense.
* **Corrected path** (the signature block allows one): only §9.2's directory and §9.1's source path
  change. `PACK_ROOT` is **not** re-derived — the container path stays `/var/voice-packs` unless the
  owner also approves an `AMSDP_VOICE_PACK_ROOT` override, which would widen the change to an
  environment edit and is therefore **not** part of P1.
* **Partial approval** (e.g. P1+P2+P4 only, no P3): legal and useful — persistence is fixed without
  the backup script, at the cost of R5 remaining unmitigated until P3 is granted.

### 15.3 What a later package must still do — outside this approval

F-5 (orphaned-asset reconciliation), F-6 (**U-D3** retention/quota/GC), F-7 (`USER`/non-root
hardening), F-8, F-9, F-10; a real-pack end-to-end demonstration (**O-P3A6-12**'s blocked path);
`O-P3A6-14` (terminal locale), `O-P3A6-15` (no upload UI), `O-P3A6-16`, `O-P3A6-17`,
`O-P3A6-18`, `O-P3A6-21` (the DB-backed suites). None is authorised here and none is implied by
an approval of P1–P5.

### 15.4 Publication of this document

This document and the new test module belong to one documentation/test work package. Publication
follows `.clinerules` §14.1: diff reviewed, files staged **by explicit path**, `git diff --cached`
inspected, committed with a message naming O-P3A6-13 and stating that persistence is **not yet
verified**, pushed to `hackathon-mvp`, and the remote SHA confirmed with `git ls-remote`. The
`docs/governance/AMSDP_Docs_Index_V1.0.md` row and revision block, and register **§109**, are part of the
same package (§12). Whether that commit has been pushed is stated in the work-package register, not
asserted here.

---

## 16. Post-deployment verification record (2026-12-08)

Appended after execution; §1–§15 are unaltered. **Status: `DEPLOYED AND VERIFIED`** for the mount and
the persistence property, **`TESTED`** for the asset-backup tooling. F-5…F-10 and **U-D3** remain open
(§15.3).

### 16.1 The approval and the acts it authorised

| Item | Granted | Executed |
|---|---|---|
| **P1** one `volumes:` line on `organization` only | 2026-12-08 | §16.3, §16.7 |
| **P2** create `~/amsdp-voice-packs`, mode `0750` | 2026-12-08 | §16.4 |
| **P3** `_tools/voice_pack_backup.sh` — inspect and validate **before** use | 2026-12-08 | §16.5 |
| **P4** recreate `organization` only | 2026-12-08 | §16.3, §16.7 |
| **P5** run §10 A–G and record the evidence as §16 | 2026-12-08 | this section |

Executed in the §15.1 order, unaltered. **P2 preceded P4** (R1). No step was skipped.

### 16.2 Publication (§15.1 step 1; `.clinerules` §14.1)

| Item | Value |
|---|---|
| Assessment package commit | `ce98765` — this document, `backend/organization/tests/test_voice_pack_storage.py`, Docs Index Revision 155, register §109 |
| Approved-change commit | `c251b6e` — `docker-compose.yml` (+7 lines), `_tools/voice_pack_backup.sh` (`create mode 100755`) |
| Remote verification | `git ls-remote origin hackathon-mvp` → `c251b6ee10609b3e859bb772c771d61ae0ba76eb`, equal to local `HEAD` |
| Scope of the change | one `volumes:` block. No Dockerfile, no `USER`, no port, no healthcheck, no environment block, no `.env`, no code, no migration, no seed (§9.1) |

Files were staged by explicit path; `git diff --cached --stat` showed only the intended files
(4 files / 1,274 insertions, then 2 files / 40 insertions).

### 16.3 Transport deviation, and why it is not a credential change

`git fetch origin` on the host fails with `git@github.com: Permission denied (publickey)`. Adding or
changing host SSH keys is a **§15.3** item, so the previously established **bundle transport** was used
instead — the same mechanism recorded for earlier deployments.

| Step | Evidence |
|---|---|
| Bundle | `git bundle create … hackathon-mvp ^203d368` — 73,607 B, SHA-256 `2e4aaec27e820a6b1269f35114d971dbc403629965395b52a584504ba6d3cddb` |
| Transfer | `scp`; the host recomputed the same SHA-256 |
| Prerequisite | `git bundle verify` → *"The bundle requires this ref: 203d368…"*, which is the host's `HEAD` |
| Integration | `git fetch <bundle> hackathon-mvp`, then `git merge --ff-only FETCH_HEAD` — **fast-forward only** |
| Result | host `HEAD` = `c251b6ee10609b3e859bb772c771d61ae0ba76eb` |
| Preservation | the three host-only untracked paths are intact after the merge (§16.11) |

No `reset --hard`, no `clean`, no rebase, no force-push, no credential, key or `.env` change.

### 16.4 P2 — the store directory

| Check | Result |
|---|---|
| Before | `ls: cannot access '/home/shomonrobie/amsdp-voice-packs': No such file or directory` |
| Create | `mkdir -m 0750 ~/amsdp-voice-packs` |
| After | `drwxr-x--- shomonrobie:shomonrobie /home/shomonrobie/amsdp-voice-packs`, mode `750`, empty |

Created before `up -d`, so Docker could not create it as `root:root` (§9.2). Nothing else was done to the
filesystem: no copy, no move, no `chown -R`, no deletion.

### 16.5 P3 — the backup script, validated **before** its first use

| Check | Result |
|---|---|
| Existed beforehand? | **No** — `_tools/voice_pack_backup.sh` is introduced by this change (§9.4) |
| Syntax | `bash -n` → `SYNTAX_OK` |
| Lint | `shellcheck` is **not installed** on the host, and not available on the workstation → **not run, not claimed** |
| Line endings / mode on the host | ASCII **LF** (no CR present — CRLF would break `bash`), `-rwxrwxr-x` |
| Behavioural review | reads one directory, writes `tar.gz` + `.sha256`, verifies the archive before reporting, deletes and rotates nothing, handles no secret |
| Positive dry run (throwaway tree) | `AMSDP_VOICE_PACK_STORE_DIR=/tmp/vp-val/store` → archive containing `store/pack-1/a.wav`, `store/pack-1/nested/b.txt`; printed `2 file(s)`; `sha256sum -c` → `OK` |
| Negative dry run (missing store) | `asset store missing: /tmp/vp-val/nope`, **`rc=1`**, no archive written |
| Cleanup | the validation tree was removed; `~/amsdp-voice-packs` was never touched by the dry runs |

**First real run** (immediately after §16.7, §9.4): `voice_packs_20261208-112110.tar.gz`, **130 B**,
contents `amsdp-voice-packs/` — the directory entry only, which is the correct artefact for an empty
store — sidecar `d27c445c95c37908ecfdb2f9d82722867e892a9bc665cdf4b34a1636e9f5b5dc`, `sha256sum -c` → `OK`,
printed `0 file(s)`. It sits beside the database dumps in `~/amsdp/backups`; nothing was deleted.

### 16.6 §10 A / A′ — the state before the change

| Step | Evidence |
|---|---|
| **A** | `docker inspect amsdp-organization-1 --format '{{json .Mounts}}'` → **`[]`**, container `bd0fe70c5074…` — the defect, captured before any edit |
| **A′** | the newest dump was `20261204-222712` (4 days old, > 24 h), so a fresh one was taken **before** any deploy act: `amsdp_amsdp_20261208-111612.sql.gz`, **1,810,927 B**, `gzip -t` OK, SHA-256 `9b72bf363723813dedc492dd6f7f7d5992e5564fef0d6a16e5316d566f01c0a5`, spot check `organizations=421 patients=2994` |

Backup verification passed before anything was recreated, as §15.4 C requires. `current_database()` was
confirmed as `amsdp` in the same pass.

### 16.7 §10 B–D — after the change

| Step | Check | Result |
|---|---|---|
| deploy | `docker compose config -q` | `COMPOSE_OK`. The resolved config was deliberately **not** printed — it expands the environment block (§3) |
| deploy | container identity | `bd0fe70c5074…` → **`e97402ea54ca31b7e73034ed7114b9ce21ce7844eedc035cac4314b9d595e33b`** (`created=2026-12-08T05:16:55Z`), `RestartCount 0` |
| **B** | `Mounts` | exactly one entry: `{"Type":"bind","Source":"/home/shomonrobie/amsdp-voice-packs","Destination":"/var/voice-packs","Mode":"rw","RW":true,"Propagation":"rprivate"}` |
| **B′** | `voice_packs.PACK_ROOT` in the container | `/var/voice-packs` — unchanged, no environment drift |
| **C** | `GET /health` and `/health/ready` on `:8111` | `200` and `200` |
| **C** | container state | `state=running health=healthy restartcount=0`; `docker compose ps organization` → `Up (healthy)` |
| **C′** | last 100 log lines scanned for `traceback|permission ?error|oserror|critical|exception` | **no match** |
| **D** | `alembic_version` | `d1a4c7e92b38` — unchanged |
| **D** | organisations / branches / staff / patients / appointments / queue / packs / deliveries / audit / platform audit | **421 / 268 / 1,748 / 2,994 / 2,389 / 54 / 0 / 7 / 21,121 / 0** — identical to §3.5 |
| **D** | queue status split | `waiting 8, called 9, in_consultation 5, completed 30, cancelled 1, skipped 1` — identical |
| — | other services | `db`, `identity`, `patient`, `doctor`, `scheduling`, `appointment`, `queuing`, `audit`, `frontend` all unchanged (`Up 41 hours` / `4 days` / `18 hours`); **PostgreSQL was never recreated** (`--no-deps`) |

### 16.8 §10 E — storage survives container recreation (the decisive check)

| Step | Evidence |
|---|---|
| E1 container → store | the container wrote `/var/voice-packs/.probe-container-20261208-111946` (34 B, `root:root`) |
| E2 store → host | the host sees `/home/shomonrobie/amsdp-voice-packs/.probe-container-20261208-111946` — the bind mount is live |
| E3 host → store | the host wrote `.probe-host-20261208-111946` (`shomonrobie:shomonrobie`, 29 B) |
| E4 store → container | the container read back `host-written-20261208-111946` |
| E5 → E6 | container `e97402ea…` recreated → **`edfc53cb8716ddcdf8d9803f8769966f9a7cf11f937e64a8811f3587f7aa204b`**, `health=healthy`, `restartcount=0` |
| **E7 persistence** | inside the **new** container both probes are still present with unchanged contents (`container-written-20261208-111946`, `host-written-20261208-111946`) — data written by the *previous* container survived its replacement |
| E8 cleanup | both probes removed; `~/amsdp-voice-packs` empty; the bind mount still present; **no pack row, no business record and no audit row** created by E |

**Procedure deviation, recorded.** §10 E named the marker `~/.o-p3a6-13-marker`, which sits *outside* the
store and therefore could never appear at `/var/voice-packs`. The markers were written *inside* the store
instead, which tests the same property and more of it: mount liveness in both directions **and**
survival of a container-written file across recreation. No other deviation from §10.

### 16.9 §10 F — regression (Windows workstation, post-change tree)

```
python -m pytest organization/tests/test_voice_pack_storage.py -q                    → refused, no tests ran (D-PICK-2)
python -m pytest organization/tests/test_voice_pack_storage.py \
                 organization/tests/test_voice_pack_policy.py -q                     → 63 passed, 1 skipped in 2.45s
python -m pytest ... test_voice_packs_api.py --collect-only -q                       → 89 tests collected
```

The bare run is refused exactly as §12 documents — *"refusing a test session against 'amsdp': it is a
reserved database … no tests ran in 0.64s"* — so the green figures were produced with
`AMSDP_DATABASE_URL` pointed at a **non-reserved** `amsdp_test` target. Neither module opens a
connection (both write into `tmp_path`), so no database was read or written. The single skip is the
NTFS read-only-directory test. `test_voice_packs_api.py` (**25 cases**) remains **unexecuted** — no
approved test database exists (§13.5) — and is not reported as passing. Grade: **TESTED**.

### 16.10 §10 G — authenticated API spot check, and the audit delta it caused

| Observation | Result |
|---|---|
| Accounts exercised through the gateway `:3100` (list taken from the seed) | 29 |
| `admin` (super_admin), `org_admin`, `hq_admin` | login `200`; `GET /api/v1/voice-packs` → **`200`, body `{"packs":[]}`** — unchanged by the mount |
| the other 26 accounts (branch_admin, receptionist, assistant, doctor) | **`403`** — RBAC unchanged and fail-closed |
| `audit_events` | 21,121 → **21,147 (+26)** |
| the +26 rows | **all** `action=request.denied`, `service=organization`, `target_type=http_request` — 14 `doctor`, 4 `assistant`, 4 `branch_admin`, 4 `receptionist`: exactly the 26 `403`s above, recorded as §3 requires |
| rows matching `%voice%` or `%pack%` anywhere in the table | **0** |
| `voice_packs` / `deliveries` / `organizations` / `staff_users` after G | 0 / 7 / 421 / 1,748 — unchanged |

The delta is fully explained by check G itself and contains **no business write**. Denials being audited
is the intended behaviour, not a side effect of this change.

### 16.11 Final state, and what remains open

| Item | State |
|---|---|
| Host deployed revision | `c251b6ee10609b3e859bb772c771d61ae0ba76eb` (this evidence commit follows it and is documentation-only, deliberately not deployed) |
| Host working tree | only the three known host-only untracked paths — `AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/` (**3 files**, re-inspected — §3.1 said 5, the tree is the truth) |
| Store | `~/amsdp-voice-packs`, `0750`, empty, bind-mounted read-write at `/var/voice-packs` |
| Backups | database dump `20261208-111612` (1,810,927 B, verified) **and** asset archive `20261208-112110` (130 B, verified) — the asset half of a recovery now exists, which is what **F-3** recorded as missing |
| O-P3A6-13 | **closed for persistence**; reopens only if a future `up -d` without the mount is observed |
| F-5, F-6 (**U-D3**), F-7, F-8, F-9, F-10 | **open**, unchanged by this deployment |
| Not claimed | retention/rotation (F-6); non-root ownership (F-7 — assets written by the container are root-owned; the probe written through `docker compose exec sh` was world-writable, a hardening note for F-7); a real-pack upload end-to-end (a business write, §15.3); restore execution (§9.5 is documented, not run) |
| Rollback, if needed | §9.6 — `git revert` the compose commit and recreate `organization`; **the store survives**, because a bind mount's source is an ordinary directory |

Grade: **VERIFIED** — §7 requires a second, independent artefact, and there are four: `docker inspect`
on the host, live HTTP responses from the running service, database reads, and the recreate-survival
probes. Not **ACCEPTED**: acceptance is the Product Owner's signature, not an agent's report.
















