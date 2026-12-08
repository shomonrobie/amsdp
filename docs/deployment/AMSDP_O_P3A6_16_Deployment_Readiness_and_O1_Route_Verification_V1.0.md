# AMSDP — O-P3A6-16 Deployment Readiness and O-1 Route Verification (V1.0)

**Work package:** O-P3A6-16.
**Date:** 2026-12-08.
**Author:** Cline (agent), Windows workstation `E:\amsdp`.
**Governing authority:** `.clinerules` §13 (environment and database access), §14 (publication), §15 (standing
deployment authority), §7 (evidence standard), §11 (document placement); procedure of record
`docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` Amendments **A-1** (§13) and
**A-2** (§14).
**Subject:** the readiness of the R-2 / O-1 change (`f9b74fe`, Docs Index Revision 161, register §115) for deployment,
and the execution of its nine PostgreSQL-backed route tests — which the implementation report recorded as
**unexecuted**.

---

## 1. Scope, and what this document is not

The task's seven items, and where each is answered:

| # | Task item | Answered in |
|---|---|---|
| 1 | Diagnose the SSH failure, read-only | §2 |
| 2 | Modify no key, credential, firewall rule or host configuration | §1.2, §8 |
| 3 | Verify host commit and published remote commit | §3 |
| 4 | Run the nine O-1 route tests against `amsdp_test`, with the existing guard | §4 |
| 5 | Execute the negative control at route level | §4.3 |
| 6 | Inspect the deployment dependency and backup requirement | §5, §6 |
| 7 | Produce a deployment checklist, deploy and restart nothing | §7 |

### 1.2 What was deliberately not done

**Nothing was deployed.** No service was built, rebuilt, restarted or recreated; no image was tagged; no `git merge`,
`fetch`-into-working-tree, checkout or stage happened on the host; no migration, seed, reset, restore or drop ran
anywhere; no `.env`, credential, SSH key, firewall rule or host configuration was read *into a file*, written, or
changed. The host was read with `git rev-parse`, `git status`, `git stash list`, `docker compose ps`, `docker compose
ls`, `docker compose exec … printenv | sha256sum`, `ls`, `gzip -t` and nothing else.

The PostgreSQL work ran **only** against `amsdp_test` on `192.168.68.108:5433`, through the existing guard
(`_tools/amsdp_test_db_env.ps1` + `backend/conftest.py`), which refuses any database whose name does not match
`amsdp*_test` and re-proves the connected database identity from inside the connection before the first test
(§4.1). `amsdp` and `amsdp_demo` were **opened for no read and no write** in this session.

---

## 2. T1 — the SSH diagnosis

### 2.1 What was reported, and what is true

The R-2 report (register §115) recorded the transport as broken: `_tools/amsdp_test_db_env.ps1` could not read
`/home/shomonrobie/amsdp/.env`, `ssh` exited **255**, and nine route tests stayed unexecuted for that reason.

**That failure does not reproduce today, on any of the paths involved.** Eleven `ssh` invocations, all
`BatchMode=yes -o ConnectTimeout=10` against `shomonrobie@192.168.68.108`, all exited **0**:

| Probe | Result |
|---|---|
| `ping -n 2 192.168.68.108` | 2 sent, 2 received, **0 % loss** (13 ms, 56 ms, TTL 64) |
| `Test-NetConnection … -Port 22` | TCP connect to 22 succeeded |
| `ssh … true` | **exit 0** |
| `ssh -v … true` | `debug1: Connection established.`; `identity file …/id_ed25519 type 3` (key present, key auth) |
| `'echo stdin-ok' \| ssh … 'bash -s'` | printed `stdin-ok`, **exit 0** — the exact `bash -s`-over-stdin mechanism `amsdp_test_db_env.ps1:103` uses |
| `ssh … 'test -f …/.env && … ; grep -c POSTGRES_PASSWORD= …/.env'` | `env-file-present`, count **1** |
| `ssh … 'cd ~/amsdp && git rev-parse …'` | host `hackathon-mvp` @ `c251b6e` (§3) |
| `ssh … 'docker compose ls'`, `'… ps -a'` | project `amsdp` **running(10)** (§3.3) |
| `ssh … 'docker compose exec -T … printenv … \| sha256sum'` | identical digests in two containers (§5.3) |
| `. ..\_tools\amsdp_test_db_env.ps1 -Verify` (×3, dot-sourced) | credential read, probe printed `connected database = amsdp_test; alembic revision = d1a4c7e92b38` |

### 2.2 Conclusion

**No persistent transport defect exists.** The reported exit **255** is a *client-side, non-SSH-protocol* exit code:
OpenSSH returns it for a failed connection, a failed authentication, or an abort before the session is established.
No stderr from the failing invocation was retained in that session, so the specific cause cannot be reconstructed
after the fact — and this report does not pretend otherwise.

What can be stated from evidence:

- The workstation's client is **OpenSSH_for_Windows_9.5p2 / LibreSSL 3.8.2**; the key `id_ed25519` is present and
  accepted.
- The host is reachable, its SSH listener accepts TCP, and the account reads its own `.env`.
- The failure was therefore **transient or environmental at that moment** (listener not yet up after a host event,
  a momentary LAN interruption, or a session-level abort), not a configuration defect that this work package can or
  should repair. Repairing it is out of scope by task item 2, and nothing needed repair.

**Diagnostic rule for the future (read-only, in order):** `ping` → port 22 → `ssh -o BatchMode=yes
-o ConnectTimeout=10 <account>@192.168.68.108 true` → only then the procedure. A 255 with no stderr is retried once
before it is called a failure, and the second attempt's `-v` output is captured — because today's evidence is that a
single 255 says nothing durable about this host.

---

## 3. T3 — the three revisions

### 3.1 Windows workstation

| Fact | Value |
|---|---|
| Repository | `E:\amsdp`, branch `hackathon-mvp` |
| `git rev-parse HEAD` | `8cb90b50fa4974b13b9ac5dc4871a6bc082a686c` |
| `git status -sb` | `## hackathon-mvp...origin/hackathon-mvp` — level with the remote |
| Working tree | the Product Owner's in-flight public-website work and three untracked documents, **unstaged and untouched** (§5.5) |

### 3.2 Published remote

| Fact | Value |
|---|---|
| `git ls-remote origin hackathon-mvp` | `8cb90b50fa4974b13b9ac5dc4871a6bc082a686c  refs/heads/hackathon-mvp` |

Local `HEAD` **equals** the published SHA — §15.4 A's precondition holds.

### 3.3 Ubuntu host (`192.168.68.108`, `/home/shomonrobie/amsdp`)

| Fact | Value |
|---|---|
| `git rev-parse --abbrev-ref HEAD` | `hackathon-mvp` |
| `git rev-parse HEAD` | `c251b6ee10609b3e859bb772c771d61ae0ba76eb` — *"fix(queue): persist voice-pack assets across container recreation (O-P3A6-13, P1+P3 approved)"*, 2026-12-08 |
| `git status --porcelain` | three **untracked** paths only, no tracked modification: `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/` — exactly the host-only paths runbook A-2 §14.3 names |
| `git stash list` | empty |
| Ancestry | `git merge-base --is-ancestor c251b6e 8cb90b5` → **true** |

So the host is a **clean, fast-forwardable 12 commits behind** the published branch. It is not diverged, has no local
commits, and holds no stashed work.

### 3.4 What a deployment would carry — and it is not only R-2

`git rev-list --count c251b6e..8cb90b5` = **12 commits**, **30 files, 6,026 insertions / 61 deletions**. The host has
not been reconciled since **before R-1**, so the pending deployment carries four work packages, not one:

| Work package | Commit(s) | Reaches production code? |
|---|---|---|
| O-P3A6-13 deployment record | `ee316df` | docs only |
| **O-P3A6-14 R-1** — record only a language the facility can speak | `439eaf5`, `7c386d0` | **yes** — `queuing` |
| **O-P3A6-15** — create a draft voice pack from the screen | `399d706`, `5cb2a52` | **yes** — `organization`, `frontend` |
| **O-P3A6-14 R-2 / O-1** — the facility's language is signed and verified | `f9b74fe`, `8cb90b5` + 3 doc commits | **yes** — `common/`, `organization`, `queuing`, `frontend` |

Files by area: `backend/common` 3, `backend/organization` 3, `backend/queuing` 2, `backend/tests` 2,
`frontend/components` 2, `frontend/lib` 4, `frontend/pages` 2, `frontend/tests` 4, `docs/**` 7.

**Two consequences that a checklist must not hide.**

1. **The R-2 report's "not deployed" state is not the only undeployed thing.** R-1's fix and O-P3A6-15's screen
   creation are also still absent from the running host. A deployment is therefore a **three-work-package**
   deployment, and the verification in §7 E has to cover all three, not only R-2's assertion path.
2. **No migration and no seed is included.** `git diff --name-only c251b6e 8cb90b5 -- backend/alembic` returns
   **nothing**, and no seed or demo-data script appears in the 30-file list. §15.3's "a routine deployment must never
   silently run a migration or a seed" is satisfiable: there is nothing to run. The database revision the host serves
   today (`d1a4c7e92b38`) is the revision the deployed code expects.

---

## 4. T4 and T5 — the nine route tests, and the negative control, executed

### 4.1 The guard that was used, and what it proved

`_tools/amsdp_test_db_env.ps1` was dot-sourced in the working shell (not "configured"), which set
`AMSDP_DATABASE_URL`, `AMSDP_DB_HOST/PORT/NAME`, `AMSDP_ENV=development`, `TZ=UTC`, `PYTHONPATH=backend`, and the three
test-safety keys `AMSDP_TEST_MODE=destructive`, `AMSDP_TEST_TARGET=postgresql://amsdp@192.168.68.108:5433/amsdp_test`,
`AMSDP_TEST_CONFIRM=amsdp_test`. The password came from the host's gitignored `.env` over SSH into a process
environment variable and was **never printed, logged, passed as an argument or written to a file**.

Three independent proofs that the target was the dedicated test database and nothing else:

1. **Name contract, checked before a credential is fetched** — `Assert-TestDatabaseName` refuses `amsdp`,
   `amsdp_demo`, `postgres`, `template0`, `template1` by name and any name not matching `^amsdp[A-Za-z0-9_]*_test$`.
2. **In-connection identity** — `-Verify` opened the connection and printed
   `connected database = amsdp_test; alembic revision = d1a4c7e92b38`, refusing (exit 2) if `current_database()`
   disagreed with `AMSDP_DB_NAME`.
3. **Session-level guard** — `backend/conftest.py` refuses a destructive selection whose three keys are missing,
   mismatched or aimed at a protected database, and records `{target, mode}` (no secret) in a run lock so two
   destructive sessions cannot share a target.

### 4.2 The nine O-1 route tests — **9 passed**

```
cd E:\amsdp\backend
. ..\_tools\amsdp_test_db_env.ps1 -Verify
python -m pytest queuing/tests/test_queue.py -k AnnouncementLanguage -v
→ 9 passed, 94 deselected, 3 warnings in 40.38s
```

`TestAnnouncementLanguageAuthority` (7) — Bangla facility/English claim records **bn**; English facility/Bangla claim
records **en**; no assertion records **nothing**; an expired assertion records nothing and says `expired`; a tampered
one says `rejected`; a foreign organisation says `org_mismatch`; a foreign audience says `rejected`.
`TestAnnouncementLanguageClaimVocabulary` (2) — a malformed claim (`fr`, `EN`, `en-US`, `bangla`, `""`) cannot change
the recorded language; an agreement discloses no `language_claim` key at all.

**These nine tests are the ones the R-2 report recorded as unexecuted (register §115 "Not executed"). That sentence is
now superseded: they have executed at route level, against a real PostgreSQL, and passed.** The claim path exercised
is the production dependency chain — real JWT → role → capability → tenant/branch scope → stored queue entry → the
`queue_announcement_deliveries` row → the append-only audit event.

### 4.3 The negative control, executed in isolation — **1 passed**

```
python -m pytest queuing/tests/test_queue.py -k "test_a_claim_with_no_assertion_records_nothing" -v
→ 1 passed, 102 deselected in 4.22s
```

`test_a_claim_with_no_assertion_records_nothing` — docstring *"The negative control: no proof, no language — and never
the claim."* A terminal that posts `language: "en"` at a Bangla facility with **no** assertion gets `201`, the row holds
`""`, the audit event holds `language == ""` and `language_attestation == "missing"`, and the claim survives only as
`language_claim == "en"`. This is what makes O-1 a tested behaviour rather than a code-structure claim: the pre-R-2
code would have written `"en"`.

### 4.4 Regression on the same surface — **23 passed**

```
python -m pytest queuing/tests/test_queue.py -k Announcement -q
→ 23 passed, 80 deselected, 3 warnings in 84.81s (0:01:24)
```

That is the two R-2 classes plus `TestAnnouncementAudit` and the rest of the announcement selection, so **R-1's
behaviour is intact under R-2** at route level: completion is recorded only after final playback, each outcome is
distinguished, unknown outcomes are rejected and left `requested`, settled outcomes are not rewritten, repeated reports
are idempotent, outcomes are tenant-scoped, and an announcement failure cannot block the queue.

---

## 5. T6a — the deployment dependency

### 5.1 The affected images are eight backends plus the frontend, **not two**

R-2's production change lands in `backend/common/` (a new module, plus a docstring in `models.py` and in
`announcement_language.py`). `_tools/amsdp_rebuild.sh` states the consequence in its own header:

> *"backend/common/ is copied into ALL eight backend images, so a change there must rebuild all eight — the usual way
> a stale image gets 'verified'."*

Every backend image is built with `COPY common/ ./common/` (`backend/queuing/Dockerfile:6`,
`backend/organization/Dockerfile:6`, and the same line in the other six). A change confined to `common/` therefore
changes **all eight** backend images even though only `organization` and `queuing` change behaviour. The affected set:

| Image | Why | Rebuild |
|---|---|---|
| `identity`, `patient`, `doctor`, `scheduling`, `appointment`, `audit` | carry `common/` — new file + changed docstrings | **yes** (content, not behaviour) |
| `organization` | `announcement_config.py` mints the assertion | **yes** |
| `queuing` | `announcements.py` verifies and records | **yes** |
| `frontend` | `lib/announcements/*`, `components/queue/QueueAnnouncements.js`, `pages/queue.js`; `frontend/Dockerfile:6` runs `npm run build` at build time, so a JS change is only live after a rebuild | **yes** |
| `db` | untouched by every commit in the range | **never** |

`_tools/amsdp_rebuild.sh` with no arguments derives this set itself; `_tools/amsdp_rebuild.sh --check` is the
read-only "what changed, what would rebuild" mode, and `--verify` probes the running stack without changing it.
Naming the services explicitly (`… organization queuing frontend`) would be **wrong** for this range, because `common/`
reaches the other six images.

### 5.2 No dependency, no environment, no compose change

`pyjwt>=2.8.0` is already pinned in **both** `backend/organization/requirements.txt:6` and
`backend/queuing/requirements.txt:6`, so the assertion needs no new package and **no `pip` change to any image**. No
commit in the range touches `docker-compose.yml`, `.env`, `.env.example`, a Dockerfile or a requirements file, so the
running configuration is already the configuration the new code expects.

### 5.3 The one runtime coupling: both services must share the signing secret

The organisation service **signs** the assertion and the queue service **verifies** it with the platform secret
borrowed from `common.auth`. If the two containers held different secrets, every claim would record `""` with
`language_attestation: "rejected"` — a silent, total failure of O-1 that no health check would notice.

The coupling is satisfied **by configuration**: `docker-compose.yml:27` defines `x-backend-env: &backend-env` carrying
one `AMSDP_JWT_SECRET: ${AMSDP_JWT_SECRET:-dev-synthetic-key-replace-in-prod}`, and both services take it whole —
`organization` at line 81 (`environment: *backend-env`) and `queuing` at line 153. There is no per-service override
anywhere in the file.

**Proved on the running host, without printing the secret** (SHA-256 of the variable's value, first 16 hex):

```
docker compose -p amsdp exec -T organization printenv AMSDP_JWT_SECRET | sha256sum | cut -c1-16  → 4d8a3c0136e3f50c
docker compose -p amsdp exec -T queuing      printenv AMSDP_JWT_SECRET | sha256sum | cut -c1-16  → 4d8a3c0136e3f50c
```

Identical. The precondition holds **today**, and §7 E repeats the same digest comparison **after** the deployment,
because recreating a container is the moment a divergent secret would appear.

### 5.4 The voice-pack bind mount must survive the recreate

`docker-compose.yml:88` mounts `../amsdp-voice-packs:/var/voice-packs` into `organization` (O-P3A6-13). Recreating
that service is routine and the bind mount survives it; the host directory exists (`drwxr-x--- shomonrobie`,
`/home/shomonrobie/amsdp-voice-packs`) and is currently **empty** — no pack audio is on disk to lose. It is checked
after the deployment rather than assumed, because O-P3A6-13 exists precisely because a previous recreate lost it.

### 5.5 The Product Owner's uncommitted work does **not** deploy

The Windows working tree holds uncommitted public-website work (`frontend/components/AppShell.js`, `ui/Alert.js`,
`lib/auth.js`, `pages/_app.js`, `pages/index.js`, new `public/` directories, `styles/public.css`,
`tests/public-site.test.mjs`) and three untracked documents. **A deployment builds the images from the host's Git
tree**, so none of that work can reach the host — it is not in any published commit. It also means the deployed
frontend is *not* byte-identical to the Windows working tree, which is correct and expected, and must not be reported as
a discrepancy.

### 5.6 Untracked host files cannot be overwritten

The three host-only untracked paths do not exist in `8cb90b5`'s tree (`git ls-tree -r --name-only 8cb90b5` matches none
of them), and the range contains **no deletions** (`git diff --name-status` has no `D` entry). A fast-forward therefore
cannot overwrite or remove them.

---

## 6. T6b — the backup requirement

`_tools/pg_backup.sh` is the procedure of record (runbook A-2 §14.4). Read for the checklist:

| Fact | Value |
|---|---|
| Container | `AMSDP_DB_CONTAINER`, default **`amsdp-db-1`** — the host's actual container name is `amsdp-db-1` (`docker compose ps`), so the default is correct |
| Database | `AMSDP_DB_NAME`, default **`amsdp`** — the development/demo database of record |
| Dumper | `pg_dump` **inside** the `postgres:16-alpine` container, so dumper and server versions cannot diverge |
| Format | `--clean --if-exists --no-owner --no-privileges` plain SQL, gzipped, timestamped `backups/amsdp_amsdp_<TS>.sql.gz` |
| Credential | `POSTGRES_PASSWORD` sourced from `.env`; never printed, never passed as an argument, never quoted in a report |
| What it does **not** do | no restore, no drop, no truncate — a dump only |

Observed on the host today: `backups/amsdp_amsdp_20261208-111612.sql.gz`, **1,810,927 bytes**, and `gzip -t` on it
returned **gz-ok** — so the procedure produces a readable archive, not merely a file of the right size.
`/home/shomonrobie/amsdp-backups` exists outside the working tree (created 2026-12-07), which is where A-2 §14.4
requires the copy to live: `backups/` is gitignored but still inside the repository, and only the outside copy survives
a mistake made in the tree.

**Why the backup is required for this deployment at all, given that it carries no migration.** §15.4 C is
unconditional, and here it is also substantive: R-2 changes *what an existing column receives* —
`queue_announcement_deliveries.language` starts holding facility resolutions instead of terminal claims, and R-1
changes which value the resolver returns. Neither is reversible by redeploying the previous image, because rows written
after the deployment keep the new meaning. The dump is the only route back to the pre-deployment data, which is exactly
why the safeguard is not waived on the grounds that "there is no DDL".

`_tools/voice_pack_backup.sh` covers the bind-mounted pack directory separately; today's archive
(`voice_packs_20261208-112110.tar.gz`, 130 bytes) is an **empty** archive, consistent with the empty directory in §5.4.

---

## 7. T7 — the deployment checklist (nothing here was executed)

To be followed with runbook A-2 §14.2–14.7 open beside it. Each step names its **stop condition**; a stop condition
ends the deployment, and the answer to a stop is a report — never `reset --hard`, `clean`, `rebase` or `force-push`.

### A — Preconditions (Windows)

- [ ] `git rev-parse --abbrev-ref HEAD` → `hackathon-mvp`; `git status --porcelain` reviewed: the owner's uncommitted
      public-site work is **expected**, and is confirmed unrelated to this range (§5.5). Do not stage it.
- [ ] `git rev-parse HEAD` **=** `git ls-remote origin hackathon-mvp` **=** the SHA to deploy (`8cb90b5…` at the time
      of writing).
- [ ] Every package in the range already has green, recorded tests: R-2's nine route tests and the 23-test announcement
      regression (§4); R-1's and O-P3A6-15's suites as their own reports recorded them.
- [ ] **Stop** if HEAD ≠ the published SHA, or if any file in the range is uncommitted.

### B — Reconcile the host (fast-forward only)

- [ ] `ssh shomonrobie@192.168.68.108`, `cd ~/amsdp`; record `git rev-parse HEAD` (expected `c251b6e`), `git status
      --porcelain` (expected: the three known untracked paths, nothing tracked), `git stash list` (expected: empty).
- [ ] `git fetch --prune origin`; `git log --oneline -5 origin/hackathon-mvp`.
- [ ] `git merge --ff-only origin/hackathon-mvp`; `git rev-parse HEAD` must now equal the SHA from A.
- [ ] **Stop** if `--ff-only` refuses, if a tracked file is modified, or if an untracked file would be overwritten
      (§5.6 says none is). Preserve `docs/qwaiting/` and the two host-only `docs/deployment/` files byte-for-byte.

### C — Back up before changing anything

- [ ] `docker compose -p amsdp exec db psql -U amsdp -d amsdp -c "select current_database(), inet_server_port();"`
      → `amsdp`, `5432` (identity proved in-connection, not assumed). Record `select version_num from
      alembic_version;` → expected `d1a4c7e92b38`.
- [ ] `_tools/pg_backup.sh`; record path, byte size and `sha256sum`.
- [ ] `gzip -t` the archive; copy it to `~/amsdp-backups/`; run `_tools/voice_pack_backup.sh`.
- [ ] **Stop** if the dump or its verification fails. A backup never read back is not a backup.

### D — Deploy the affected images only

- [ ] Record `docker compose -p amsdp ps` and every container's `RestartCount`.
- [ ] Tag the images about to be replaced: `docker tag amsdp-<svc> amsdp-<svc>:pre-<short-sha>` for **all nine**
      (eight backends + frontend, §5.1).
- [ ] `_tools/amsdp_rebuild.sh` — it derives the affected set, waits for real readiness and verifies. Do **not** name
      only `organization queuing frontend`.
- [ ] **Never** `down -v`; **never** restart or recreate `db`; **no** `alembic upgrade`, **no** seed, **no** `.env`
      edit, **no** volume or network operation, **no** data cleanup.
- [ ] **Stop** if the build fails, or if any step appears to want a migration — this range has none (§3.4).

### E — Verify, then record

- [ ] `git rev-parse HEAD` on the host = the SHA from A.
- [ ] All ten containers `running` with health passing; `RestartCount` unchanged except for the nine deliberate
      recreates; `db` still `Up … (healthy)` at its original age.
- [ ] `alembic_version` still `d1a4c7e92b38`; `/home/shomonrobie/amsdp-voice-packs` still exists after the
      `organization` recreate.
- [ ] **Shared-secret digest unchanged and still equal in both containers** (§5.3): `printenv AMSDP_JWT_SECRET |
      sha256sum` in `organization` and `queuing` → both `4d8a3c0136e3f50c…`. **A mismatch fails the deployment**:
      every announcement would then record `""` with `language_attestation: "rejected"`.
- [ ] `curl -fsS http://127.0.0.1:<8110-8117>/health/ready` for every backend, `curl -fsS http://127.0.0.1:3100/` for
      the frontend, and `docker compose logs --tail=100 <svc>` on each rebuilt service: no tracebacks, no unexpected
      denials.
- [ ] **Read-only R-2 live proof (permitted):** `GET` the published pack from `organization` and confirm the response
      carries **five** fields including a non-empty `language_attestation`; inspect the token and confirm `iss` is
      `organization`, `aud` is `queuing.announcement`, and `exp − iat` is 900 s.
- [ ] **R-2 live proof by claim — needs separate approval (§15.3).** Posting a claim writes a queue entry, a
      `queue_announcement_deliveries` row and an audit event on the **demo** database, i.e. live business records.
      Until that is explicitly approved, the route-level evidence is §4's nine tests plus the read-only check above, and
      the deployment is reported as *deployed and health-verified* — **not** as *O-1 behaviour verified live*.
- [ ] Business-record counts re-read and compared with the values noted in C; an unexpected audit or business-record
      write is a **failed** deployment, not a footnote.
- [ ] Record in the deployment record and the register: SHA, services rebuilt, image tags kept, backup path/size/SHA-256,
      health and readiness results, `alembic_version`, counts before/after, restart counts, and the exact commands.

### F — Rollback, if E fails

- [ ] Images first: `docker tag amsdp-<svc>:pre-<short-sha> amsdp-<svc> && docker compose -p amsdp up -d --no-deps
      --force-recreate <svc>`.
- [ ] Or commits: publish a `git revert` from Windows and deploy that revert through A–E.
- [ ] **Never** make a database restore, drop, recreate or volume operation part of the rollback. Verify health and
      readiness again, then report the exact failure with its evidence.

---

## 8. What this document does not establish

1. **The R-2 change is not deployed.** The host runs `c251b6e`, twelve commits behind. O-1 is **not** live, and the
   demo queue still records the terminal's claim. This work package produced readiness evidence, not a deployment.
2. **O-1 is not VERIFIED in the §7 sense.** The route tests are executed (§4) and the signing/verification coupling is
   proved to hold on the running host (§5.3), but no live claim has been posted against a deployed build, because that
   writes demo business records and needs its own approval (§7 E). The accurate summary is: **IMPLEMENTED / TESTED
   (route level, executed) / dependency-verified / NOT VERIFIED live / NOT ACCEPTED.**
3. **The 255 was not root-caused**, only shown not to persist (§2.2). No log survived the original failure, and this
   report will not invent one. If it recurs, capture `ssh -v` stderr at the time.
4. **No frontend build was run on the workstation.** `npm run build` executes inside the image build
   (`frontend/Dockerfile:6`), and running it locally would compile the owner's uncommitted public-site work into a
   result that is irrelevant to the deployment (§5.5). The frontend's readiness evidence is its own test suites plus the
   successful image build at deployment time.
5. **No live read-only pack `GET` was performed** against the host — the host does not yet run the code that emits the
   fifth field, so the check would prove nothing today. It is placed in §7 E where it becomes meaningful.

---

## 9. Governance and skill compliance

**Documents read for this task** (§12; all cited by path opened in this session):
`docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 161), `.clinerules` §13/§14/§15,
`docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` Amendments **A-1** (§13,
including §13.2's route table and §13.3's "discover before you operate") and **A-2** (§14.2–14.8),
`docs/implementation/AMSDP_R2_Authoritative_Facility_Language_Implementation_Report_V1.0.md` (register §115),
`docs/plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` (the §13.5 reconciliation),
`_tools/amsdp_test_db_env.ps1`, `_tools/pg_backup.sh`, `_tools/amsdp_rebuild.sh`, `backend/conftest.py`,
`backend/common/test_safety.py`, `docker-compose.yml`, `frontend/Dockerfile`, both backend Dockerfiles and
requirements files, `backend/queuing/tests/test_queue.py` (§1903–2039).

**Skills:** none installed in this workspace (§5 of `.clinerules` was re-verified: no `.clinerules/skills/`,
`.claude/skills/` or repo `skills/`). No skill was used, and none is claimed. Governance documents and the repository's
own tooling were the operative instructions.

**§3 non-negotiables, checked one by one:**

| Rule | How it was honoured |
|---|---|
| No secret in a log, report, argument or commit | The DB password was read over SSH into a process variable and never printed; the JWT secret was compared as a **SHA-256 digest only** (§5.3); `.env` was inspected by `grep -c`, i.e. a **line count**, never its content |
| Server-side enforcement, tenant from the token | Not modified here; the executed tests prove the claim path derives the tenant from the stored queue entry and the token, and refuses a foreign organisation with `org_mismatch` |
| Cross-tenant access fails closed with 404 | Untouched; the assertion path records nothing on `org_mismatch` rather than substituting |
| `organization_id` remains the only tenant key | No schema change of any kind (§3.4) |
| Audit append-only | The tests assert the audit gains fields; no audit row was deleted, rewritten or truncated anywhere |
| Forward-only idempotent migrations | No migration exists in the range; none was run |
| Never treat `amsdp` as disposable | Only `amsdp_test` was opened, guarded three ways (§4.1); `amsdp` was read **zero** times for data |
| No invented capability or unrun test | Every figure in §2 and §4 is output observed in this session; §8 states the gaps instead of papering over them |
| §15.3 boundary | Nothing deployed, restarted, rebuilt, migrated, seeded or restored — task item 7 asked for a checklist and that is all that §7 is |

**Evidence standard (§7):** IMPLEMENTED — yes, unchanged from register §115. TESTED — the nine route tests, the
isolated negative control and a 23-test regression, all executed and all passing on `amsdp_test`. VERIFIED — the
*preconditions* (commits, ancestry, container health, shared secret, backup readability, untracked-file safety) are
verified by independent artefacts; the *behaviour* is not verified live. ACCEPTED — no; that is the Product Owner's
decision.

**Placement (§11):** written to `docs/deployment/`, an existing subfolder matching the subject. No document was moved,
renamed or overwritten; no migration-manifest entry is required. A filename collision was checked first — this name did
not exist.

**Publication.** Staged by explicit path and reviewed with `git diff --cached` — **three files, +586 / −0, nothing
else**; the owner's uncommitted `frontend/` work, the stray root artefact and three untracked owner documents were left
alone. Published as **`158566b27f02cbb090e82696b4d829f16d3ad189`** (`8cb90b5..158566b`), confirmed on both sides with
`git rev-parse HEAD` and `git ls-remote origin hackathon-mvp`. The follow-up documentation commit adds this sentence,
because a commit cannot cite itself (Docs Index Revision 122 precedent).
