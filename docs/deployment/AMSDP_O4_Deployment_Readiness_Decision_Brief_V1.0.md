# AMSDP — O-4 Deployment Readiness: Decision Brief V1.0

**Status: ASSESSMENT ONLY. Nothing in this brief has been executed.** No commit, stage, push, merge, build, migration,
restart, host change, database operation, `.env`/Compose edit or product-code edit was performed while writing it, and
no working-tree change was discarded. Every figure below was read this session (2026-11-30) and the command that produced
it is named.

| | |
|---|---|
| Subject | Deploying the approved **O-3** fix (`/track/<token>` is a page again) and deciding what, if anything, to migrate |
| Predecessor | `docs/testing/AMSDP_Wave7_Live_Readonly_Verification_Record_V1.0.md` §7 **F-2**; register **§39** |
| Decision owner | Product Owner — **O-4 is not approved**; this brief asks for it |
| Author | Implementation agent (assessment), following `.clinerules` §2 routing and §11 placement |
| Written to | `docs/deployment/` (subject: deployment readiness). No collision: the filename did not exist |

---

## 1. What is being decided

O-4 as previously worded bundled two independent changes. The evidence says they should be **separated**, because one is
a 2-file frontend commit and the other commits a large unfinished wave.

| Option | Contents | Blast radius | Closes |
|---|---|---|---|
| **O-4a — minimal (recommended)** | commit 2 frontend files, rebuild **only** the `frontend` image on the host, recreate that one container | one image, one container, **no database change** | F-2 becomes observable → VERIFIED-able |
| **O-4b — schema advance (separate decision)** | additionally commit the 2 untracked migrations **and** the uncommitted code that consumes them (37 untracked + 14 modified backend files, 26 untracked frontend paths), rebuild backend images, backup then `alembic upgrade b8e4c1a7d930` | the eight backend services, the database of record, a large uncommitted wave | F-1, and MP-09/MP-13 become verifiable |
| **O-4c — full tree** | deploy everything uncommitted | not recommended: 33 modified + 148 untracked paths, none reviewed as a release | — |

**The migrations are not required by O-4a.** The tracking page reads `/api/v1/track/<token>` from the appointment
service, whose tracking tables (`tracking_tokens`, `tracking_rate_buckets`) already exist at the deployed revision
`e1b7c4a9d236` — `tracking_rate_buckets` is created *by* that revision. The two pending migrations add
`queue_entries.priority_*` and `appointments.is_overbook` / `overbook_reason`, which **no part of the tracking journey
reads**. Deploying them without their consumer code would add seven columns that nothing writes.


---

## 2. Current state — measured, not remembered

### 2.1 Workstation (this repository, `E:\amsdp`)

| Fact | Value | How |
|---|---|---|
| Branch / HEAD | `hackathon-mvp` @ **`32ae59a`** | `git branch --show-current`, `git log --oneline -3` |
| Staged | **0 files** | `git diff --cached --name-only \| Measure-Object -Line` |
| Modified (tracked) | **33** | `git diff --name-only \| Measure-Object -Line` |
| Untracked | **147** at the time of measurement — **148** once this brief existed (it is untracked too) | `git ls-files --others --exclude-standard \| Measure-Object -Line` |
| The O-3 change | `frontend/next.config.js` (+8/−2), `frontend/tests/next-config-rewrites.test.mjs` (+67/−10) | `git diff --numstat -- <files>` |
| Foreign work in those files | none — each file's diff contains only the O-3 hunks | reviewed hunk by hunk |
| Alembic revision files in tree | **21** (19 tracked at `32ae59a` + 2 untracked) | directory listing + `git status` |
| `.md` under `docs/` | 215 | `Get-ChildItem docs -Recurse -Filter *.md` |

### 2.2 Ubuntu host (`192.168.68.108`) — read-only over SSH this session

| Fact | Value | How |
|---|---|---|
| Repository of record | `/home/shomonrobie/amsdp`, branch `hackathon-mvp`, HEAD **`32ae59a`** | `git rev-parse --abbrev-ref HEAD`, `git rev-parse --short HEAD` |
| Working tree | **dirty = 2**, both **untracked documents**, no code, no migration: `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md` | `git status --porcelain` |
| `frontend/next.config.js` on the host | **unmodified** — the O-3 fix is *not* there | `git status --porcelain -- frontend/next.config.js` → empty |
| Migration files on the host | **19** — the two pending migrations are *not* there | `ls backend/alembic/versions/*.py \| wc -l`; `git status --porcelain -- backend/alembic/versions` → empty |
| Running frontend image | `amsdp-frontend:latest`, id **`b00a1aaadf6a`**, 1.61 GB, **2 days old** | `docker compose images frontend` |
| Running frontend build id | **`Pk4biChrNDCE7MirGh61l`** | `docker compose exec -T frontend cat .next/BUILD_ID` |
| Free disk on `/` | 485 G of 938 G (46 % used) | `df -h /` |
| Host `frontend/node_modules` | **present** — `next` 14.2.35, 100 top-level packages, mtime 2026-11-16 | `grep version node_modules/next/package.json`; `ls node_modules \| wc -l`; `stat -c %y` |
| Container `next` | 14.2.35 (same) | `docker compose exec -T frontend grep version node_modules/next/package.json` |
| `AMSDP_PUBLIC_BASE_URL` | **not set** — not in the host `.env`, not in either Compose file, not in `.env.example` | `grep AMSDP_PUBLIC_BASE_URL .env` → rc 1; `Select-String docker-compose*.yml` → no match |

### 2.3 Deployment and database

| Fact | Value | Source |
|---|---|---|
| Deployed `alembic_version` | **`e1b7c4a9d236`** | recorded 2026-11-30 in Wave 7 record §6 (one `SELECT version_num` inside the `db` container over SSH). **Not re-read this session** — that is a database read O-4 has not authorised |
| Head of the **committed** tree (`32ae59a`) | **`e1b7c4a9d236`** — identical to the deployed value | Wave 7 §6 (19 tracked migration files) |
| Head of the **working tree** | **`b8e4c1a7d930`** | §3 below, computed twice, offline |
| Deployment ↔ database | **in step**; the only gap is the working tree's two untracked migrations (F-1) | Wave 7 §6 |
| Services | **10** containers: `db`, eight backend services (`identity`, `organization`, `patient`, `doctor`, `scheduling`, `appointment`, `queuing`, `audit`), `frontend`; frontend is the only public entry point (`3100:3000`) | `docker-compose.yml` |
| How the frontend is built | `next build` compiles the rewrites into `.next/routes-manifest.json`; image built by `frontend/Dockerfile` (`npm install` → `COPY . .` → `npm run build` → `npm start`) | file reads |

---

## 3. The Alembic graph — resolved, and the "two-headed" statement withdrawn

### 3.1 Enumeration (offline; no database, no `alembic` command against a server)

Every `backend/alembic/versions/*.py` was parsed for its `revision` and `down_revision` literals — 21 files — and the
graph was built twice, by two independent readers: the repository's own
`scripts/que-006-w3-voice-config/check_migration_graph.py`, and a scratch enumerator under `%TEMP%`
(`amsdp_graph_audit2.py`, outside the repository).

| Property | Value |
|---|---|
| Revision files | **21** |
| Base (no parent) | **`5f3fce6757cf`** (`initial_schema`) — one base |
| **Heads** | **`b8e4c1a7d930`** — **exactly one** |
| Merge revisions (multi-parent) | **one**: `a9c4e1f7b2d8` ← `('b3d7e91f6a24', 'f8a2b3c4d5e6')` |
| Dangling parents | none |
| Reachability | all 21 revisions are ancestors of the head; nothing unreachable |
| Fork point | `e6c1a9b3d5f8` has two children (`f7d2b4c6e8a1`, `f8a1b2c3d4e5`), rejoined by the merge at `a9c4e1f7b2d8` |

**The tail, which is what O-4 cares about, is linear:**

```
e1b7c4a9d236  tracking_rate_buckets        ← deployed revision, and head of the committed tree
   └── f2c8d1a4b907  queue_entries.priority_*      (untracked)
          └── b8e4c1a7d930  appointments.is_overbook / overbook_reason   (untracked)  ← working-tree head
```

Both pending revisions declare exactly one parent and exactly one child-less successor; they are a **valid linear
chain**, not conflicting heads. `alembic upgrade` to `b8e4c1a7d930` is a two-step advance from a database at
`e1b7c4a9d236`.

### 3.2 The discrepancy, explained

Three statements existed and only two were right.

| Statement | Where | Verdict |
|---|---|---|
| "single head" | register §28/§29 (`alembic heads` → `b8e4c1a7d930`), Wave 7 §6 ("21 revision files, **one** head") | **Correct** |
| "single head" for the *committed* tree | Wave 7 §6 (19 files → `e1b7c4a9d236`) | **Correct** — same graph, two files fewer |
| "the graph is two-headed" | the O-3 completion narrative (chat), carried into how O-4 item (c) was worded ("named revision, not `head`, the graph is two-headed") | **Wrong.** Withdrawn here |

Two mechanisms produce that false reading, and it is worth naming both because the second one bit *this* session:

1. **A stale narrative in the repository.** `a7c3f19d2b64_add_queue_announcement_deliveries.py` lines 9–18 record a real
   two-head state during the QUE-006 trial on 2026-11-22 (`a9c4e1f7b2d8` and `c4d8e2a91f60`, after branching from an
   already-merged ancestor) and the reparenting that fixed it. That is **history**, not the current graph: today
   `a7c3f19d2b64.down_revision = 'a9c4e1f7b2d8'`, and lines 16–18 of the same docstring say the reparenting "restores a
   single linear chain and one head". Reading the warning without the resolution yields "two heads".
2. **A parser that misses a two-line tuple.** `a9c4e1f7b2d8.down_revision` is a tuple split across two lines:

   ```python
   down_revision: Union[str, Sequence[str], None] = ('b3d7e91f6a24',
                                                    'f8a2b3c4d5e6')
   ```

   A line-oriented reader that captures only the first line sees `('b3d7e91f6a24',)` — so `f8a2b3c4d5e6` acquires no
   child, and the graph reports **two heads** (`b8e4c1a7d930`, `f8a2b3c4d5e6`) and **zero** merges. That is exactly what
   my first enumerator printed this session, before the parse was corrected to span the tuple; the corrected run prints
   one head and one merge. The repository's `check_migration_graph.py` gets the head count right but prints its chain
   with a duplicated tail, so it is reliable for "how many heads" and not for "what is the order".

**The recommendation survives the correction, for a better reason.** Name the revision because `head` is a *moving*
target that changes meaning as soon as another migration lands, and because an operator who runs `upgrade head` on a
tree they have not read is applying whatever that tree happens to contain. `b8e4c1a7d930` pins the deployment. It is not
needed because the graph is multi-headed — it is not.

---

## 4. What deploying O-3 actually requires

The change is a **build-time** artefact, not a runtime setting:

* `next.config.js` rewrites are compiled by `next build` into `.next/routes-manifest.json`; `next start` reads that file.
  The O-3 correction was already proved to change that file — the compiled manifest of the local build carries **22**
  rewrites with `/track/:path*` **absent** and `/api/v1/track/:path*` **present** (register §39).
* Therefore **restarting the `frontend` container is not enough**. The image must be **rebuilt**, or the container will
  keep serving the rewrites it was built with.
* **Only the `frontend` service is affected.** No backend file is in the O-3 change; no database change is needed; the
  Compose file is not touched.
* The page itself (`pages/track/[token].js`) is already in the running image — Wave 7 §5 read the deployed
  `pages-manifest.json` and found `/track/[token]` → `pages/track/[token].html`, and `[token].html` in the container.
  F-2 is purely a routing rule in front of a page that is already there.

---

## 5. The exact deployment commit

### 5.1 Files to commit — two, and only two

| Path | Change | Why it belongs |
|---|---|---|
| `frontend/next.config.js` | +8 / −2 — the `/track/:path*` rewrite removed, replaced by a comment citing F-2 / O-3 / 2026-11-30 | the fix itself |
| `frontend/tests/next-config-rewrites.test.mjs` | +67 / −10 — tracking test now requires API + `/qr` proxying; new F-2 pin; new derived invariant that no rewrite may capture a page route | the regression guard that makes the fix testable, and would have caught F-2 |

`git diff --numstat` on the pair reports exactly `8 2` and `67 10` — one hunk each, nothing foreign.

### 5.2 Files that must remain excluded

| Category | Count | Why excluded |
|---|---|---|
| Modified tracked files | **33** — 14 frontend, 14 backend, 4 docs, 1 other | unreviewed as a release; includes `backend/common/models.py`, `appointment/main.py`, `tracking.py` — schema- and behaviour-bearing |
| Untracked paths | **147** — 37 backend, 26 frontend, 75 docs, 9 other (148 including this brief) | backend: the unfinished MP-09/MP-13/attendance/reporting wave **and its tests**; frontend: pages deliberately absent from the image today (`/queue-settings`, `/schedule-blocks`, `/doctor-mobile-policy`, `/slip/x`), committing them would silently change the page inventory the probe measures |
| `backend/alembic/versions/f2c8d1a4b907_*.py`, `b8e4c1a7d930_*.py` | 2 | **not needed by O-4a**; they belong to O-4b, with their consumer code (§6) |
| This brief and the docs edited under O-3 | — | documentation is not part of the deployed artefact; keeping it out keeps the deployment diff auditable |

### 5.3 Staging restricted to the approved files

```bash
# from the repository root, on the workstation
git diff -- frontend/next.config.js frontend/tests/next-config-rewrites.test.mjs   # re-read: only the O-3 hunks
git status --porcelain | Measure-Object -Line                                      # 181 before staging (33 + 148)
git add -- frontend/next.config.js frontend/tests/next-config-rewrites.test.mjs    # pathspec, never "git add -A"
git diff --cached --stat                                                           # MUST be exactly: 2 files changed
git diff --cached                                                                  # review the staged text itself
git status --porcelain                                                             # exactly two staged entries; 179 untouched
```

`git add` with an explicit pathspec is the safeguard: the 33 modified and 147 untracked paths stay exactly as they are.
`.clinerules` §9 forbids `git reset --hard`, `git clean -fd`, `git stash` and `git checkout .` — rollback of a mistaken
staging step is `git restore --staged <path>`, never a tree-wide reset.

### 5.4 Intended commit contents and verification of the commit

```bash
git commit -m "fix(frontend): stop /track/:path* shadowing the tracking page (F-2)

The rewrite to the appointment service matched /track/<token> before Next
resolved pages/track/[token].js, so every tracking URL answered the service's
JSON 404 (Wave 7 F-2). The API rewrite /api/v1/track/:path* is unchanged, so
data and QR proxying are unaffected.

Owner decision O-3, 2026-11-30. Guarded by the tracking rewrite test and a new
invariant: no rewrite may capture a page route."
```

| Check after commit | Expected |
|---|---|
| `git show --stat --oneline HEAD` | exactly 2 files, +75 / −12 |
| `git show --name-status HEAD` | `M frontend/next.config.js`, `M frontend/tests/next-config-rewrites.test.mjs` |
| `git status --porcelain \| Measure-Object -Line` | 179 (33 modified + 148 untracked, minus the 2 now committed) |
| `git diff HEAD~1 -- frontend/next.config.js` | one hunk; `/api/v1/track/:path*` present and unchanged |
| Frontend suite, re-run at the commit | 712 tests / 710 pass / 0 fail / 2 skipped, exit 0 (register §39) |
| `npm run build` | exit 0, 14 static pages, compiled manifest has 22 rewrites and no `/track/:path*` |

**Getting the commit onto the host** — one of two routes, both needing approval:

1. **Git transport (preferred, runbook §7):** `git push` to the branch, then on the host
   `git -C /home/shomonrobie/amsdp pull --ff-only`. Safe today: the host's HEAD is `32ae59a` (the commit's parent) and
   its only local changes are **two untracked documents**, which `--ff-only` does not touch. Requires push authority.
2. **No-push transport:** `git bundle create o4.bundle HEAD~1..HEAD` on the workstation, copy it over SSH, then on the
   host `git fetch /tmp/o4.bundle HEAD && git merge --ff-only FETCH_HEAD`. Writes nothing to origin; still a host write.
   Note the bundle path is outside the repository; the repository itself is only fast-forwarded.

---

## 6. The migrations: are they needed, are they safe, and what is the target

### 6.1 Are they required by the O-3 build? No.

| Question | Answer |
|---|---|
| Does `/track/<token>` need a schema change? | **No.** The page calls `/api/v1/track/<token>` (already proxied) against `tracking_tokens` (exists), and the endpoint's rate limiter against `tracking_rate_buckets` — **created at `e1b7c4a9d236`, already deployed** |
| Does the QR image path need one? | **No** — `/api/v1/track/<token>/qr` renders from the same row |
| Do the two pending migrations touch anything the journey reads? | **No** — `queue_entries.priority_*` (five columns) and `appointments.is_overbook` / `overbook_reason` (two columns) |
| So what happens if O-4a ships alone? | the columns are never created, nothing reads them, F-1 stays open and the probe keeps reporting it — by design |

**Consequence to state plainly:** applying the two migrations *without* their consumer code closes F-1's cosmetic drift
and creates seven columns that no deployed code writes. Applying them *with* the consumer code means deploying 37
untracked backend files and 14 modified ones. That is O-4b, and it is a different decision from fixing F-2.

### 6.2 Are the files safe and complete?

| Property | `f2c8d1a4b907` (queue priority) | `b8e4c1a7d930` (overbooking) |
|---|---|---|
| Parent | `e1b7c4a9d236` (deployed) | `f2c8d1a4b907` |
| DDL | 5 additive columns on `queue_entries` | 2 additive columns on `appointments` |
| Existing rows | untouched — `priority_level` is `NOT NULL DEFAULT 0`, i.e. "not priority", the truthful reading | untouched — `is_overbook` is `NOT NULL DEFAULT false` |
| Existing columns/constraints/indexes | none altered, none dropped | none altered; the `slot_allocations` uniqueness guarantee is deliberately **not** relaxed |
| Idempotent | yes — `has_table` guard, then `add_column` only when `inspector.get_columns` lacks the name | same pattern |
| Forward-only / downgrade | forward-only; downgrade drops only its own five columns, audit trail untouched | forward-only; downgrade drops only its own two columns, audit trail untouched |
| Table rewrite on PostgreSQL 16 | none — a constant `DEFAULT` on `ADD COLUMN` is metadata-only since PG 11 | same |
| Contract test in the tree | `backend/tests/test_queue_priority_contract.py` asserts both literals | `backend/tests/test_overbooking_contract.py` asserts both literals |
| Applied anywhere yet? | no — the docstring says so, and nothing in the record contradicts it | no |

Both carry the honest caveat in their own docstrings: authored where PostgreSQL (B-5) was unavailable, never run against
a live database, "must be applied by the approved deployment process (`alembic current` first, `_tools/pg_backup.sh`
before any upgrade)". §7.2 is that process.

### 6.3 The named target

**`b8e4c1a7d930`** — the single head today, two steps from the deployed `e1b7c4a9d236`. Named, never `head`, because
`head` is a moving target (§3.2). If the Product Owner prefers the smaller step, **`f2c8d1a4b907`** is the intermediate
named revision (priority only, overbooking left for later); the chain permits stopping there.

**No target is established by this brief.** It is a Product Owner decision inside O-4b, and `head` is explicitly **not**
proposed as one.

---

## 7. Deployment sequence

### 7.1 O-4a — frontend only (recommended; no database change)

Run on the host in `/home/shomonrobie/amsdp`.

| Step | Action | Expected | Abort if |
|---|---|---|---|
| 0 | record the rollback point: `docker compose images frontend`, then `docker tag b00a1aaadf6a amsdp-frontend:pre-o4` | an image tagged `pre-o4` exists | a `pre-o4` tag already exists |
| 1 | transport the commit (§5.4); `git log --oneline -1`; `git status --porcelain` | new commit is HEAD; the host still shows only its 2 untracked docs | anything else on the host changed |
| 2 | read the file on the host: `grep -n 'track/:path' frontend/next.config.js` | `/track/:path*` **absent**, `/api/v1/track/:path*` **present** | the old rule is still there |
| 3 | `docker compose build frontend` | `npm run build` succeeds; exit 0 | build fails → the running container is untouched; stop |
| 4 | prove it **inside the new image before serving it**: `docker compose run --rm --no-deps frontend grep -c '"/track/:path\*"' .next/routes-manifest.json` → **0**; the same for `"/api/v1/track/:path\*"` → **1**; `docker compose run --rm --no-deps frontend cat .next/BUILD_ID` | counts as stated; new build id ≠ `Pk4biChrNDCE7MirGh61l` | a non-zero `/track/:path*` count → **do not** serve the image |
| 5 | `docker compose up -d --no-build frontend` | container recreated; healthcheck (`fetch('/')`) passes within ~30 s | healthcheck failing → roll back (§9) |
| 6 | the verification checklist (§10) | A-1 … A-7 pass | — |

Step 4 is what makes this decision-grade: the choice to serve the image is taken on the **compiled routing table inside
the image**, not on a build exit code. `docker compose run` starts a throw-away container with no published port and no
dependencies — it is not a service restart and it is not part of the stack.

### 7.2 O-4b — migrations (only if separately approved)

Run on the host, `backend/` context.

| Step | Action | Expected |
|---|---|---|
| 0 | `docker compose exec db psql -U amsdp -d amsdp -c "select version_num from alembic_version;"` | `e1b7c4a9d236` — **if it differs, stop**: the premise has changed |
| 1 | `../_tools/pg_backup.sh` | `backups/amsdp_amsdp_<timestamp>.sql.gz` written, with its row-count spot check printed |
| 2 | prove the dump is usable (`_tools/pg_restore_test.sh`, or `gzip -t` on the file) | the archive is readable — an untested backup is a hope |
| 3 | `alembic upgrade b8e4c1a7d930` (the runbook's `alembic upgrade` path, with `AMSDP_DATABASE_URL` from the host `.env`) | two revisions: `e1b7c4a9d236 → f2c8d1a4b907 → b8e4c1a7d930` |
| 4 | `select version_num from alembic_version;` plus column checks | `b8e4c1a7d930`; `queue_entries.priority_level` and `appointments.is_overbook` present |
| 5 | `docker compose up -d --build <services whose code changed>` | rebuilt, healthy |
| 6 | probe with `--ssh` | assertion 4 passes |

`AMSDP_DATABASE_URL` is read from the host `.env` at run time; its value never appears in a report, a log or a commit
(`.clinerules` §3).

**Order matters.** Backup → prove the backup → migrate → verify the revision → rebuild services. Migrating after a code
deploy leaves new code running against a schema it does not have; migrating first is harmless here only because both
migrations are purely additive.

### 7.3 Which services need rebuilding or restarting, and why

| Service | O-4a | O-4b | Reason |
|---|---|---|---|
| `frontend` | **rebuild + recreate** | as O-4a | rewrites are compiled into `.next/routes-manifest.json` at build time (§4) |
| eight backend services | untouched | rebuild those whose code changed (`appointment`, `queuing`, `organization`, …), restart | their images also run `COPY . .`, so a rebuild takes whatever is in the build context — which is why O-4b must start from a clean tree, not this working tree |
| `db` | untouched | **not rebuilt** | the migration runs as a client; the database container is not replaced |

---

## 8. A latent hazard in the rebuild path (found while preparing this brief)

`frontend/Dockerfile` is:

```dockerfile
FROM node:22-alpine
WORKDIR /app
COPY package.json .
RUN npm install
COPY . .
RUN npm run build
```

There is **no `frontend/.dockerignore`**, and the host has **`frontend/node_modules`** (100 top-level packages,
`next` 14.2.35, mtime **2026-11-16**). So `COPY . .` executes *after* `npm install` and overlays the host's
13-day-old dependency tree onto the freshly installed one. Two consequences:

1. **The build is not reproducible from the commit alone** — it also depends on host state that git does not track.
2. The dependency that matters most agrees today (`next` 14.2.35 on host, in the running container, and in the
   committed `package-lock.json`), so the hazard is **latent, not active**. It becomes active the moment
   `npm install` resolves anything newer than 2026-11-16 and the overlay reverts it — a silent difference between the
   image and the lockfile.

Mitigations, in order of preference:

| | Action | Cost |
|---|---|---|
| **M1 (recommended)** | Build from a **pristine copy of the commit**, not the working tree: `git archive <commit> \| tar -x -C /tmp/amsdp-o4` on the host, then `docker build -t amsdp-frontend:latest /tmp/amsdp-o4/frontend` and `docker compose up -d --no-build frontend`. An archive carries no `node_modules`, so the build is exactly the commit. | one temp directory outside the repository; no repo, Compose or Dockerfile change |
| **M2 (follow-up)** | Add `frontend/.dockerignore` containing `node_modules` and `.next` (and `tests`, optionally). Prevents recurrence for every future build. | a third file in the deployment commit — **beyond the approved O-3 scope**, so it needs its own nod |
| **M3 (later)** | `COPY package.json package-lock.json` + `npm ci` in the Dockerfile. | a product-file change; defer to a build-hygiene work package |

**Not** proposed: `rm -rf frontend/node_modules` on the host. It is a deletion on the host to make a build behave, and
`.clinerules` §3/§9 put that behind explicit authorisation for a specific act.

Disk is not a constraint: 485 G free, and the current image is 1.61 GB. `npm install`/`npm ci` needs registry access at
build time — the host had it two days ago, and a failure there is a *stop before serving*, not a broken deployment.

---

## 9. Risks, safeguards and rollback

| # | Risk | Likelihood | Impact | Safeguard |
|---|---|---|---|---|
| R-1 | Rebuild imports the host's stale `node_modules` (§8) | medium | image differs from the commit in ways nobody wrote down | M1 (build from an archive of the commit); verify `next` version inside the new image |
| R-2 | Build succeeds but the tree is not the one approved | low | F-2 not fixed, wasted window | §7.1 step 2 (grep on the host file) and step 4 (grep the compiled manifest **inside the image**) |
| R-3 | Page served, but `/api/v1/track` broken | very low | tracking dead while the page looks fine | A-3/A-4 below; the API rewrite is untouched in the diff and pinned by a test |
| R-4 | Probe still exits `1` and is read as "the fix failed" | **high** | a wrong conclusion in the record | §10.3 — exit `1` with exactly the F-1 finding is the **expected** outcome of O-4a alone |
| R-5 | Tracking rate limit (10 requests / 60 s per client IP) trips during verification | low | a `429` mistaken for a defect | keep tracking requests to ≤ 10 in any minute from one IP |
| R-6 | Unknown well-formed tokens now render the page's error card instead of the service's JSON `404` | certain (intended) | a visible behaviour change | disclosed in register §39 and Wave 7 §7 F-2; it is the purpose of the fix |
| R-7 | The host tree is not what it was when this brief was written | low | a fast-forward is not clean | step 1 re-reads `git status --porcelain` and expects exactly the two untracked docs |

### 9.1 Rollback — O-4a (frontend only)

```bash
# host
docker tag amsdp-frontend:pre-o4 amsdp-frontend:latest
docker compose up -d --no-build --force-recreate frontend
docker compose exec -T frontend cat .next/BUILD_ID     # expect Pk4biChrNDCE7MirGh61l again
```

Recovery time is one recreate; the database was never touched, so **there is no data to restore and no synthetic demo
row is at risk**. This is the strongest argument for splitting O-4a from O-4b.

### 9.2 Rollback — O-4b (schema)

| Step | Command | Consequence |
|---|---|---|
| 1 | `alembic downgrade e1b7c4a9d236` | drops the seven added columns and any **values** stored in them; `audit_events` is append-only and untouched |
| 2 | rebuild/restart the backend services at the previous commit | the code that reads the columns is gone with the columns |
| 3 | if a *failed* migration left partial state: restore the §7.2 backup (`psql` from the dump) | last resort; the dump is `--clean --if-exists`, so it replaces objects |

### 9.3 The demo data

Synthetic, but **not disposable** (`.clinerules` §13.5). The two migrations add columns with constant defaults and
rewrite no row; the demo's organisations, patients, appointments and queue entries are unaffected. O-4a touches no
database at all. The backup step exists because "additive" is a claim about the DDL, not a licence to migrate the
database of record without one.

---

## 10. Live verification — exact steps and the values that decide them

All automated checks are anonymous `GET`s plus read-only container/file reads. **No credential, no login, no write** —
the same posture as the Wave 7 probe.

### 10.1 Automated (A)

| # | Check | Command | Pass value |
|---|---|---|---|
| **A-1** | 10 containers healthy; frontend answers | `python _tools/amsdp_live_readonly_check.py --host 192.168.68.108` | `8/8` backend services healthy, frontend root `HTTP 200` |
| **A-2** | build identity is the new image | probe prints `buildId=`; then `docker compose exec -T frontend cat .next/BUILD_ID` | both equal **and** ≠ `Pk4biChrNDCE7MirGh61l` (the 2-day-old image's id) |
| **A-3** | the compiled routing table inside the **serving** image | `docker compose exec -T frontend grep -c '"/track/:path\*"' .next/routes-manifest.json` → **0**; `… grep -c '"/api/v1/track/:path\*"' …` → **1**; `docker compose exec -T frontend node -p "require('/app/.next/routes-manifest.json').rewrites.length"` → **22** | `0 / 1 / 22`. **Keep the surrounding quotes in the pattern.** The bare string `/track/:path*` is a *substring* of `/api/v1/track/:path*` and occurs **twice** in this build's manifest (source + destination of the API rule), so an unanchored grep would report the removed rule as present. Anchored-and-quoted, `grep -c` is right here *because* the manifest is one minified line: 0 = absent, 1 = present |
| **A-4** | `/track/<token>` is the **page**, not the service | `curl -sS -D - -o track.html http://192.168.68.108:3100/track/x` then `grep -o '"page":"/track/\[token\]"' track.html \| wc -l` | `HTTP 200`; `content-type: text/html`; **no** `server: uvicorn`; one `"page":"/track/[token]"` (Next's own `__NEXT_DATA__`) |
| **A-5** | `/api/v1/track/<token>` still reaches the appointment service | `curl -sS -D - http://192.168.68.108:3100/api/v1/track/x` | `server: uvicorn` and a JSON body (the service's `404` for an unknown token) — the API rewrite is intact |
| **A-6** | a **real** token works end-to-end in the API (optional) | take the raw token from a printed slip, then `curl -sS -D - http://192.168.68.108:3100/api/v1/track/<token>` and `…/track/<token>/qr -o qr.png` | `200` + JSON payload; `200` + `image/png` |
| **A-7** | database revision is the intended one | `docker compose exec db psql -U amsdp -d amsdp -c "select version_num from alembic_version;"` | O-4a: **`e1b7c4a9d236`**, unchanged. O-4b: **`b8e4c1a7d930`** |
| **A-8** | no regression on the rest of the frontend | probe page inventory, plus `docker compose ps` | see §10.3 for the exact counts; every container `healthy`, no restart loop |

**A-6 cannot be done from the database.** `TrackingToken` stores `token_hash` (SHA-256 + pepper) and an 8-character
`token_prefix` only — raw tokens are **not recoverable**. The only sources are a printed slip, its QR, or the response
of the appointment-slip endpoint. A-5 is therefore the check that proves the API path without needing a valid token.

**Rate limit:** tracking endpoints allow 10 requests per 60 s per client IP (in-process counter). Keep A-4…A-6 to a
handful of requests, and do not run the probe and the QRs in the same minute.

### 10.2 Human (H) — phone, manual, not automatable

| # | Step | Pass value | Status today |
|---|---|---|---|
| **H-1** | scan the QR on a **printed** appointment slip with a phone on the same LAN | the phone opens `/track/<token>` and the appointment card renders | **blocked by F-5 (§11)** — the QR encodes `http://localhost:3100` |
| **H-2** | with the slip in hand, type `http://192.168.68.108:3100/track/<token>` on the phone | the page renders, and the appointment details appear (not the error card) | possible after O-4a; proves the *page* on a phone, not the QR content |

H-2 is a weaker check than H-1 and must be reported as such: it verifies the page and the API, not the printed QR.

### 10.3 What the probe will say — before and after, so nothing is misread

The probe derives its page inventory from the **`frontend/pages` directory of the tree it is run from** and its expected
revision from the **migration files of that same tree**. That is why the same deployment can score differently from two
checkouts.

| Run from | After | assertion 3 (`/track/x`) | assertion 4 (schema) | exit |
|---|---|---|---|---|
| workstation (23 routes: 19 tracked + 4 untracked pages) | today | `absent (404)` | FAIL — deployed `e1b7c4a9d236`, tree head `b8e4c1a7d930` | **1**, one finding (F-1) |
| workstation | O-4a | **`served (200)`**, 19 served / 4 absent | FAIL — unchanged, same reason | **1**, one finding (F-1) |
| host tree (19 routes, no untracked pages) | O-4a | `served`, 19 served / 0 absent | **PASS** — host tree head `e1b7c4a9d236` = deployed | **0** |
| either | O-4b | `served` | PASS | **0** |

So: **exit `1` with exactly one F-1 finding is the expected, correct result of O-4a** when measured from the
workstation, and it is not a failure of the fix. The clean `exit 0` that proves the deployed stack consistent with
itself is obtained by running the same probe **from the host tree**. Report both, label which tree produced which.

---

## 11. New finding **F-5** — the printed QR points at `localhost`, so the phone journey cannot pass

Recorded here because it decides H-1, and because it changes what "fixing F-2" can claim.

| Evidence | Value |
|---|---|
| `backend/common/tracking_tokens.py:32-34` | `DEFAULT_PUBLIC_BASE_URL = "http://localhost:3100"` — used when `AMSDP_PUBLIC_BASE_URL` is unset |
| `tracking_tokens.py:41-44` | `public_base_url()` returns `os.environ.get("AMSDP_PUBLIC_BASE_URL", "")` or that default |
| `tracking_tokens.py:57-63` | `tracking_url()` builds `f"{base}/track/{raw_token}"` — the string that is encoded into the QR |
| Host `.env` | `grep AMSDP_PUBLIC_BASE_URL .env` → **rc 1, unset** |
| `docker-compose.yml`, `docker-compose.demo.yml`, `.env.example` | **no mention of `AMSDP_PUBLIC_BASE_URL`** — Compose forwards only `AMSDP_DATABASE_URL` and `AMSDP_JWT_SECRET` through `x-backend-env` |

**Consequence:** every slip printed by the deployed stack encodes `http://localhost:3100/track/<token>`. A phone that
scans it resolves `localhost` to *itself* and fails — regardless of O-3. So the journey the fix exists to restore is
still not demonstrable end-to-end from a printed slip, and **H-1 must be reported as blocked rather than failed**. It
is not a defect O-3 introduced; F-2 hid it, because nothing ever reached the page.

Options, none taken here:

| Option | Act | Approval needed |
|---|---|---|
| **F-5a** | add `AMSDP_PUBLIC_BASE_URL: ${AMSDP_PUBLIC_BASE_URL:-http://192.168.68.108:3100}` to the appointment service's environment (or to `x-backend-env`) and recreate that container; slips printed afterwards carry a LAN URL | **a Compose/config change — explicitly outside this task's boundary**, and it needs its own owner decision |
| **F-5b** | leave the stack alone; verify the page on the phone by typing `http://192.168.68.108:3100/track/<token>` (H-2), and record the QR content as an open defect | none, but the QR journey stays unverified |
| **F-5c** | set only the host `.env` | **insufficient** — Compose does not forward the variable, so the container never sees it |

Recommendation: O-4a now; F-5 recorded in the risk register; F-5a as a separate, tiny, separately-approved change, after
which one slip can be reprinted and H-1 attempted.

---

## 12. Approvals required — one row per act, none pre-granted

| # | Act | Covers | Not covered by it |
|---|---|---|---|
| **P-1** | stage exactly two files and commit (§5.3–5.4) | a local commit | pushing, and anything on the host |
| **P-2** | **push** the commit to origin (or authorise the bundle route instead) | code transport | any host write |
| **P-3** | on the host: `git pull --ff-only` (or fetch the bundle) | the host repository reaching the commit | building, restarting |
| **P-4** | on the host: `docker compose build frontend` (+ M1 build-from-archive if chosen) | one image build | serving it |
| **P-5** | on the host: `docker compose up -d --no-build frontend` | recreating **one** container | backend services, `db` |
| **P-6** | verification: run the probe (anonymous GETs) and the four read-only container/database reads of §10.1 (A-2, A-3, A-7) | measurement | any write |
| **P-7** | *(separate)* O-4b: commit the two migrations **and** their consumer code, backup, `alembic upgrade b8e4c1a7d930`, rebuild backends | the schema advance | anything else |
| **P-8** | *(separate)* F-5a: the Compose/env base-URL change and reprint one slip | a printable, scannable QR | — |
| **P-9** | *(owner-manual)* phone on the same LAN, camera, a printed slip | H-1/H-2 | — |

Still forbidden after every approval above: `git reset --hard`, `git clean`, `git stash`, `git checkout .`; any
`alembic downgrade` not covered by a rollback decision; seeding or resetting the demo database; editing `.env`
credentials; touching the 33 modified and 147 untracked paths that form the rest of this tree.

---

## 13. What this brief does not claim

* **The deployed revision was not re-read.** `e1b7c4a9d236` is the value recorded on 2026-11-30 in Wave 7 §6; reading it
  again is a database read O-4 has not authorised. It is cited, not re-measured.
* **No probe was run, no build was made, no migration was executed, no container was touched**, in this session. The
  Wave 7 numbers are cited from the record; the O-3 test/build numbers are cited from register §39.
* **No browser and no phone were involved.** H-1/H-2 are planned, not performed.
* **O-4b is not assessed to completion.** Whether the 37 untracked backend files and 14 modified ones form a coherent,
  deployable release is a separate review; this brief only says the migrations are additive, idempotent and linear.
* **`head` is not proposed as a target**, and no target is established — that is a Product Owner decision inside O-4b.
* **Nothing here is VERIFIED or ACCEPTED** in the `.clinerules` §7 sense. The fix is IMPLEMENTED and TESTED; the brief is
  an assessment.

---

## 14. Governance and Skill Compliance

| Domain (`.clinerules` §4) | Governance applied | Skill |
|---|---|---|
| Docker / deployment / infrastructure / ports | **§13** (two machines, ports, correct DB access, `docker compose` reads), runbook Amendment A-1, `docker-compose.yml`, `frontend/Dockerfile` | none installed |
| Database schema / migrations / integrity | `saas-multitenant-data.md` §4–5 (adapted), Alembic chain, `.clinerules` §3 "forward-only, idempotent", §13.5 | none installed |
| Frontend routing | `saas-frontend-ux.md` (adapted), the rewrite contract test, register §39 | none installed |
| Documentation | §11 (written to `docs/deployment/`), §12 (index updated in the same task) | none installed |

* **Skills:** no skill package is installed in this workspace (§5). The compliance route was the governance documents
  above; no skill usage is claimed.
* **§3 non-negotiables:** no secret was read, echoed or written — the host `.env` was queried for the *presence* of one
  non-secret key only, and SSH used the agent's existing key with `BatchMode=yes` (no password on any command line); no
  audit row was written, rewritten or deleted; no schema change was made; nothing in §2 puts the UI forward as a safety
  boundary — the anonymous-refusal measurements are the external check.
* **§9 execution boundaries:** read-only file, git and SSH inspection plus three read-only container reads
  (`cat .next/BUILD_ID`, `grep` inside the image, `docker compose images`). One throw-away enumerator under `%TEMP%`
  (`amsdp_graph_audit2.py`) — outside the repository. **Nothing was staged, committed, pushed, built, migrated,
  restarted or edited on the host.**
* **§7 evidence standard:** every figure names its command and the machine it ran on. Figures taken from earlier records
  are labelled as cited, not re-measured (§13). The two figures carried in from the O-3 narrative were **re-measured and
  corrected** here: the diffstat became `+8/−2` and `+67/−10`, and the "two-headed graph" claim was withdrawn (§3.2).

---

## 15. Reproduction — the read-only commands behind this brief

```powershell
# workstation
git branch --show-current; git log --oneline -3
git diff --cached --name-only | Measure-Object -Line
git diff --name-only | Measure-Object -Line
git ls-files --others --exclude-standard | Measure-Object -Line
git diff --numstat -- frontend/next.config.js frontend/tests/next-config-rewrites.test.mjs   # 8 2 / 67 10
.venv\Scripts\python.exe scripts\que-006-w3-voice-config\check_migration_graph.py            # heads: b8e4c1a7d930
.venv\Scripts\python.exe $env:TEMP\amsdp_graph_audit2.py                                     # 1 head, 1 merge, 0 dangling
```

```bash
# host — read-only
cd /home/shomonrobie/amsdp
git rev-parse --abbrev-ref HEAD; git rev-parse --short HEAD; git status --porcelain
git status --porcelain -- frontend/next.config.js -- backend/alembic/versions
ls backend/alembic/versions/*.py | wc -l
docker compose images frontend
docker compose exec -T frontend cat .next/BUILD_ID
grep version frontend/node_modules/next/package.json
docker compose -f docker-compose.yml exec -T frontend grep version node_modules/next/package.json
df -h /
grep AMSDP_PUBLIC_BASE_URL .env        # rc 1 = unset; no other .env key was read
```

---

**End of O-4 decision brief.** Nothing was executed; `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §39 and
the docs index carry the cross-references. O-4 remains **unapproved**.








