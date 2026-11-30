# AMSDP — F-5a: Public Tracking Base URL — Preparation and Verification Report

> **Task ID:** `AMSDP-F5A-PUBLIC-TRACKING-BASE-URL-PREPARATION-2026-11-30`
> **Date:** 2026-11-30 · **Version:** V1.0 · **Status:** preparation complete — **nothing applied**
> **Prepared for:** Product Owner review and approval
> **Location:** `docs/deployment/` (§11 of `.clinerules`; subject = deployment configuration)
> **Predecessor:** `docs/deployment/AMSDP_O4_Deployment_Readiness_Decision_Brief_V1.0.md` §13 **F-5** (this report
> answers F-5's open item **F-5a** and supplies the exact change P-8 anticipated)
> **Product Owner confirmation recorded here:** `http://192.168.68.108:3100` is reachable from other computers
> and mobile phones on the AMSDP demo network (owner-confirmed 2026-11-30, not inferred from a localhost result).

---

## 1. Purpose and what this report does not do

F-5 recorded that the printed QR could not possibly work from a phone, because the appointment service falls back
to `http://localhost:3100` and no deployment mechanism supplied anything else. F-5a is the preparation of that one
setting: confirm the code path, confirm the exact value produces `http://192.168.68.108:3100/track/<token>`, choose
the minimum configuration mechanism, and give the Product Owner a change that is ready to apply and ready to verify.

**Not done, deliberately** (the boundaries of this task): the Ubuntu `.env` was **read only** (key names, no values)
and **not modified**; no Compose file was modified; no container was rebuilt, recreated, restarted or stopped; no
QR was generated or printed; no database was queried, written or migrated; nothing was staged, committed or pushed;
every pre-existing working-tree change was left exactly as it was. The only repository change is a **test addition**
(§10), which adds coverage and alters no behaviour.

## 2. Correction to the task's file reference

The task names `backend/appointment/tracking_tokens.py`. **No such file exists.** The module is
`backend/common/tracking_tokens.py` — it lives in `common/` precisely because both the appointment service and the
queuing service use token lifecycle helpers. `backend/appointment/tracking.py` is the *consumer*, not the owner of
the URL builder. All citations below use the real paths.

## 3. Every reference to `AMSDP_PUBLIC_BASE_URL`, and every consumer of the URL

| Site | Code | What it does |
|---|---|---|
| `backend/common/tracking_tokens.py:32-34` | `DEFAULT_PUBLIC_BASE_URL = "http://localhost:3100"` | the development fallback — "a deployment sets the environment variable" |
| `backend/common/tracking_tokens.py:41-44` | `public_base_url()` | `os.environ.get("AMSDP_PUBLIC_BASE_URL", "").rstrip("/")`, falling back to the default when empty |
| `backend/common/tracking_tokens.py:57-63` | `tracking_url(raw_token, base=None)` | the **one** builder: `f"{base.rstrip('/')}/track/{raw_token}"` |
| `backend/appointment/tracking.py:180-186` | `_tracking_url()` | delegates to `tracking_url()` — the URL returned by `POST /appointments/{id}/tracking-token` (`:224`) |
| `backend/appointment/tracking.py:321-340` | `GET /track/{token}/qr` | `qr_png(tracking_url(token))` at `:338` — **the string encoded into the printed QR** |
| `backend/queuing/slip.py:294-299` | `qr_url = "/api/v1/track/" + raw_token + "/qr"` | **relative on purpose** — the slip never builds or reads a base URL (verified: 0 occurrences of `tracking_url`, `public_base_url` or `AMSDP_PUBLIC_BASE_URL` in that file) |

**Conclusion (the blast radius).** Exactly **one service** decides what every printed code encodes: `appointment`.
The slip's QR URL is relative, so the browser resolves it against whatever host it already used, and the frontend
proxy serves that path. Nothing in the frontend reads the variable either — `NEXT_PUBLIC*` appears nowhere in
`frontend/` except one historical architecture note, and `frontend/pages/track/[token].js` calls a relative
`/api/v1/track/...`.

**Two secondary, non-QR sites** (recorded, deliberately not changed — outside F-5a's scope): the constant itself, and
`backend/seed/seed_demo.py:1082`, which prints `Login URL: http://localhost:3100/` as a console hint after seeding.
That hint is cosmetic; it is not part of any QR or page.

## 4. Does the confirmed value generate the required URL? Yes — by test, not by inspection

The builder removes trailing slashes from the base **twice** (in `public_base_url()` and again in `tracking_url()`),
so a configured value cannot produce `//track/` or `/track/track/`. With `AMSDP_PUBLIC_BASE_URL=http://192.168.68.108:3100`:

```
tracking_url("<43-char token>")  ==  http://192.168.68.108:3100/track/<43-char token>
```

This is asserted (not eyeballed) in §10's regression tests, including the four trailing-slash variants, the
path-prefix case (`https://demo.example/amsdp/` → `…/amsdp/track/<token>`, prefix preserved), the unset case
(development default) and the empty/`"/"`/`"///"` cases (development default, never `""/track/<token>`).

**Read at call time, not import time.** `public_base_url()` consults `os.environ` on every call. This is not a
style note; it is the reason §8 needs *no rebuild*, and it is what makes a mistaken setting correctable by
recreating a container.


## 5. Why setting `.env` alone does nothing — and what the minimum change is

This is the part that makes F-5a a *configuration* task rather than a one-line `.env` edit.

- The `.env` file in the project directory is read by Docker Compose for **interpolation** of `${VARIABLE}`
  placeholders that appear in the Compose files. Compose does **not** forward `.env` wholesale into containers.
- A container's environment is exactly what its service declares — here, the two keys in the `x-backend-env` anchor
  (`docker-compose.yml:27-33`): `AMSDP_DATABASE_URL` and `AMSDP_JWT_SECRET`. Every backend service points at that
  anchor (`environment: *backend-env`).
- Consequently `AMSDP_PUBLIC_BASE_URL` is invisible to the appointment service today, even if a `.env` line existed:
  nothing references it. `grep` over both Compose files and `.env.example` returns **no occurrence**, and that
  absence is why an operator had no hint the setting existed.
- Host `.env` inspection (2026-11-30, **names only, no values read or copied**): **7** assignments —
  `POSTGRES_PASSWORD` and the six `AMSDP_DEMO_PASSWORD_*` entries. `AMSDP_PUBLIC_BASE_URL`: **0** occurrences.
  This independently confirms F-5 from the deployment side.

**Therefore two parts are required**, and no more:

1. **declare** the variable in `docker-compose.yml` on the `appointment` service, so the container receives it;
2. **set** the value in the host `.env`, so Compose interpolates the confirmed address.

### The two placements, and why the per-service one is recommended

| Option | Change | Containers recreated by `up -d` | Assessment |
|---|---|---|---|
| **A — per service (recommended)** | `appointment` only: `environment: *backend-env` becomes a merged mapping with `<<: *backend-env` plus the new key | **1** (appointment) | Smallest blast radius; matches the fact that only this service reads the variable; the merge-key form is already used in this file (`<<: *healthcheck-defaults`) |
| B — the shared anchor | one key added to `x-backend-env` | **8** (every backend) | One definition for the whole tier, but hands a tracking setting to seven services that never read it, and recreates the entire API tier |

**Option A is what this report proposes.** B is recorded because it is defensible — if a future service ever prints
an absolute URL, one place would already hold the value. Choosing B is a Product Owner decision, not a technical
necessity.

## 6. The exact change, ready to apply

### 6.1 `docker-compose.yml` — one block inside `services.appointment` (currently line 129)

Replace this single line:

```yaml
    environment: *backend-env
```

with:

```yaml
    environment:
      # F-5a: the absolute base URL encoded into every printed QR code. The
      # slip draws a *relative* /api/v1/track/<token>/qr, so this is the only
      # service that needs it; unset keeps the development default.
      <<: *backend-env
      AMSDP_PUBLIC_BASE_URL: ${AMSDP_PUBLIC_BASE_URL:-http://localhost:3100}
```

One line removed, six added (three comments, three code); net **+5** lines. The `${VAR:-default}` form keeps today's
behaviour byte-for-byte when the value is unset, so this edit is inert on its own.

### 6.2 Host `.env` on the Ubuntu PC — **prepared, not applied**

One added line:

```
AMSDP_PUBLIC_BASE_URL=http://192.168.68.108:3100
```

No quoting is needed (`:` and `/` are not shell-special in a POSIX assignment, and `_tools/*.sh` source this file).
The value is the owner-confirmed address; it is not a secret.

### 6.3 `.env.example` — proposed addition (tracked file, inert)

Append after the JWT block, so the next operator learns the setting exists:

```
# --- Public tracking base URL (QR codes on printed slips) -------------------
# Absolute address a *phone* can reach. Every slip's QR encodes
# "<this value>/track/<token>". Unset falls back to the development default
# http://localhost:3100, which no phone can open.
# AMSDP_PUBLIC_BASE_URL=http://<host-ip>:3100
```

## 7. How the proposed Compose diff was validated without applying it

Applying the diff was out of bounds, so the candidate was validated as a **copy**, outside the repository:

1. A throw-away builder in `%TEMP%` read `docker-compose.yml` read-only and wrote the candidate with the single
   appointment block replaced (the change quoted in §6.1). The repository file was not touched.
2. The candidate was copied to the host's `/tmp` and parsed by the **real** Compose on the host (version
   `2.40.3+ds1-0ubuntu1`):
   `docker compose -f /tmp/<candidate>.yml --project-directory . config --no-interpolate` — parsed, empty stderr.
   `--no-interpolate` was chosen deliberately: a plain `config` prints the resolved database DSN and signing key,
   and those must not travel (`.clinerules` §3, §12).
3. The resolved model was then read with PyYAML 6.0.2 on the host, printing **key names only**:

   ```
   services: 10
   services_with_var: ['appointment']
   appointment keys: ['AMSDP_DATABASE_URL', 'AMSDP_JWT_SECRET', 'AMSDP_PUBLIC_BASE_URL']
   queuing keys: ['AMSDP_DATABASE_URL', 'AMSDP_JWT_SECRET']
   ```

   This is the proof that matters: the YAML merge key preserves both inherited keys, the new key lands in **exactly
   one** service, and no other service changes.
4. The **demo overlay** was validated the same way (`-f <candidate> -f docker-compose.demo.yml`): 1 occurrence, empty
   stderr — so the change propagates to the `amsdp_demo` project through Compose's per-service merge and does not
   break it.
5. All `/tmp` scratch files were deleted (verified: 0 remaining). Nothing was written inside `/home/shomonrobie/amsdp`.

**Not validated, and stated as such:** the interpolated result (deliberately avoided, step 2), and the running stack —
no container was recreated, so "the container actually receives the value" remains unproven until §8 runs.



## 8. Does the appointment service need recreating or rebuilding? Recreating — not rebuilding

Three facts decide this, and all three are code, not opinion:

1. **No application code changes.** The fix is configuration only; the image would be identical.
2. **The value is read at call time** (`tracking_tokens.py:43` calls `os.environ.get` on every URL built), so it is
   not baked into the image at build time — unlike the frontend's rewrites, which are compile-time artefacts.
3. **A changed `environment:` block is baked into the container's *configuration*, not just its process.** So
   `docker restart` is **not** sufficient: the same container comes back with the same old environment. Compose must
   **recreate** it.

The exact command, run from `/home/shomonrobie/amsdp` (project `amsdp`, which is what `docker compose ps` currently
reports — all ten services):

```bash
docker compose up -d --no-deps appointment
```

- `--no-deps` keeps `db` and the other seven backends untouched (appointment's only dependency, `db`, is already
  healthy), so the health gating in the file cannot pull in unrelated services.
- **No `--build`.** A rebuild changes nothing about this setting and costs minutes.
- For the demo project the same file plus overlay — the overlay inherits the key through Compose's per-service merge
  (§7 step 4):

```bash
docker compose -p amsdp_demo -f docker-compose.yml -f docker-compose.demo.yml up -d --no-deps appointment
```

Then, and only then, is "the container receives the value" a fact rather than an expectation:

```bash
docker compose exec -T appointment printenv AMSDP_PUBLIC_BASE_URL
# expected: http://192.168.68.108:3100
docker compose ps appointment        # expected: healthy (start_period 20s, interval 10s)
```

## 9. Live verification procedure (for the Product Owner to run, or to authorise)

Each step names what it needs. **V1–V3 write nothing.** V4–V5 are business writes (they issue a token and append
audit rows) and need approval. V6–V7 are the acceptance steps and additionally need the O-4a frontend image, because
the phone page itself is only reachable once the `/track/:path*` rewrite is gone.

| # | Step | Expected | Writes? |
|---|---|---|---|
| **V1** | `docker compose exec -T appointment printenv AMSDP_PUBLIC_BASE_URL` | `http://192.168.68.108:3100` — exactly, no trailing slash | no |
| **V2** | `docker compose exec -T appointment python -c "from common.tracking_tokens import tracking_url; print(tracking_url('X'*43))"` | `http://192.168.68.108:3100/track/XXX…X` (43 X's) — the string a QR would encode, produced *inside* the container | no |
| **V3** | From a machine on the demo network: `curl -s -o /dev/null -w '%{http_code}\n' http://192.168.68.108:3100/track/` | an HTTP status from the Next.js app (`404` page is fine) — **not** `000`/connection refused | no |
| **V4** | `POST /api/v1/appointments/{id}/tracking-token` for an appointment with **no active token** (else `409`) | `201`; `tracking_url` starts with `http://192.168.68.108:3100/track/` | **yes** |
| **V5** | Print a slip with `issue_qr: true` for a queue entry whose appointment has no active token, then `GET /api/v1/track/{raw}/qr` | the payload's `qr_url` is relative (`/api/v1/track/<raw>/qr`); the image is a PNG | **yes** |
| **V6** | Scan the printed slip with the phone's **own camera** app | opens `http://192.168.68.108:3100/track/<long token>`; doctor, branch, date, time, status, "now serving", "patients ahead" and the `≈` estimate render; no patient name or number anywhere | no |
| **V7** | From another LAN machine: `curl -s http://192.168.68.108:3100/api/v1/track/<raw>` | `200` JSON — the page's data request reaches the appointment service through the proxy | no |
| **V8** | Re-open an *older* slip printed before this change | its QR still encodes `localhost` and will **not** open on a phone. Expected: F-5a fixes **new** slips only (§11 R1) | no |

**The one subtlety that can be mistaken for failure.** A **reprint cannot produce a QR.** When an appointment already
has an active token, `qr_plan` answers `issue: False, qr_unavailable: "already_issued"`
(`backend/queuing/slip.py:105-121`, asserted by `test_an_already_issued_token_is_never_replaced`) — deliberately: a
card already in a patient's pocket must keep working. So V5 needs an entry whose appointment has **no active token**:
a fresh check-in, or an appointment whose token was revoked. Reprinting the *same* slip to inspect the new host shows
no QR and proves nothing.

## 10. Regression test added — and proof it has teeth

**File:** `backend/tests/test_wave3_qr_workflow.py` — the module that already owns *what the QR encodes*, and
**database-free** by design: the whole module runs without PostgreSQL, so it can be executed on this workstation,
which cannot reach the host database (`.clinerules` §13).

**Five tests, new section §1b (lines 117–201):**

| Test | Property pinned |
|---|---|
| `test_the_public_base_url_is_read_from_the_environment_on_every_call` | the value comes from `AMSDP_PUBLIC_BASE_URL`, re-read per call (hence: recreate, not rebuild) |
| `test_the_qr_encodes_the_configured_host_and_not_the_development_default` | the matrix for the configured host differs from the `localhost` matrix — the F-5 regression itself |
| `test_a_trailing_slash_cannot_duplicate_a_path_segment` | `base`, `base/`, `base//` each yield `/track/<token>` exactly once; an `/amsdp` path prefix is preserved |
| `test_an_unset_or_blank_base_url_falls_back_to_the_development_default` | unset, empty, `/`, `///` → the documented default, never `""/track/<token>` |
| `test_only_the_appointment_service_reads_the_public_base_url` | the slip's `qr_url` stays **relative** and `slip.py` reads no base URL — the blast-radius fact from §3 |

Also changed: one import line, and a docstring note recording what this section can and cannot prove (it cannot prove
the *host* passes the variable — that is a Compose fact, verified by V1).

**One fact the commit plan must not miss:** `backend/tests/test_wave3_qr_workflow.py` is **untracked** in this tree
today (`git status --porcelain` → `??`), as it has been since it was written for W3.3. A future commit that stages only
the O-4 files would leave this regression test behind, so nothing would guard the setting it was written for.


**Results (this tree, 2026-11-30):**

```
python -m pytest tests/test_wave3_qr_workflow.py -q --no-header -p no:cacheprovider
33 passed in 1.01s          # baseline before the change: 28 passed in 1.49s
```

**Proof the new tests are not tautological.** A throw-away pytest plugin **outside the repository** (in
`C:\Users\Public\`, deleted afterwards) rebound `public_base_url` to the development default, simulating the F-5 defect
without editing the product file — which matters, because `backend/common/tracking_tokens.py` already carries
pre-existing uncommitted work and must not be mutated for a test:

```
-p amsdp_f5a_mutation_plugin -k 'public_base_url or trailing_slash or development_default or configured_host'
3 failed, 2 passed, 28 deselected
FAILED test_the_public_base_url_is_read_from_the_environment_on_every_call
FAILED test_the_qr_encodes_the_configured_host_and_not_the_development_default
FAILED test_a_trailing_slash_cannot_duplicate_a_path_segment
```

The two survivors are the *fallback* assertions (`development_default`, and the slip-source check), which are
correctly indifferent to that mutation. Re-running without the plugin: **33 passed**. The plugin file was deleted and
its absence verified.



## 11. Risks, rollback, and what stays open

| # | Risk | Why it matters | Mitigation / status |
|---|---|---|---|
| **R1** | **Old paper does not become valid.** Every slip already printed encodes `localhost`. | A verifier who scans the slip in their hand after applying F-5a sees a failure and concludes the change did not work. | Stated in V8. F-5a fixes *new* slips; at least one slip must be printed after the change (P-8 already said so). |
| **R2** | The host address changes (DHCP, different network). | Every newly printed QR becomes dead; the value lives in one line. | `.env` + recreate; revert is the same one line. Cheap by design. |
| **R3** | A trailing slash is typed into `.env`. | Would produce `//track/` if the code were naive. | Cannot: the base is right-trimmed in two places, and `test_a_trailing_slash_cannot_duplicate_a_path_segment` pins it. |
| **R4** | Someone sets a *path prefix* (`…:3100/amsdp`) believing it is supported. | The builder preserves the prefix correctly (tested), but the frontend proxy does not serve that prefix → 404s. | Documented here; the value to set is the bare origin. |
| **R5** | `docker compose up -d` **without** `--no-deps` while other Compose edits are pending. | Would recreate every drifted service, not just this one. | §8 uses `--no-deps appointment`. |
| **R6** | Someone runs `docker restart appointment` instead of recreating it. | The container returns with the **old** environment; the change appears to have failed. | Stated in §8 point 3. `up -d` recreates on config drift. |
| **R7** | **Silent fallback in production.** Unset → `localhost`, with no warning — unlike `tracking_pepper()`, which raises outside development (`tracking_tokens.py:125-132`). | A future deployment can print unusable QRs and nothing says so. | **Proposed, not implemented** (outside this task's scope): a startup warning, or a refusal when `AMSDP_ENV != development`. Open item **O-F5a-1**. |

**Rollback** (any time, seconds, no data change): remove or correct the `.env` line, then
`docker compose up -d --no-deps appointment`. To remove the mechanism entirely, revert the §6.1 block to
`environment: *backend-env` and recreate once more. No migration, no schema, no audit row, no image to rebuild.

**Open items carried forward**

- **O-F5a-1** production guard for the silent `localhost` fallback (§11 R7) — decision needed, not implemented.
- **O-F5a-2** Option A vs Option B (§5) — recommended A; B remains available.
- **O-F5a-3** `.env.example` addition (§6.3) — proposed; a tracked file, so it is a normal (unstaged) edit when accepted.
- **O-F5a-4** `backend/seed/seed_demo.py:1082` prints a `localhost` login hint. Cosmetic, unrelated to QRs, **not
  changed** — recorded so it is not mistaken for F-5a work.
- **F-5 itself stays open** until V6 passes on a real phone. This report makes F-5 *prepared*, not fixed.


## 12. Approvals required from the Product Owner

Nothing below has been done. Each is a separate act, and approval of one is not approval of the next
(`.clinerules` §13.5).

| # | Act | Impact | Needs |
|---|---|---|---|
| **A-1** | Choose **Option A** (per-service, §5) or Option B (shared anchor) | A recreates 1 container; B recreates 8 backend containers | decision |
| **A-2** | Apply §6.1 to `docker-compose.yml` on the Ubuntu host (or push it from Git first — the host tree is the repository of record; O-4 P-1/P-3 already cover the transport) | file change; inert until A-3 | approval |
| **A-3** | Add the §6.2 line to the host `.env` | one line; no secret touched, no existing key altered | approval |
| **A-4** | Run `docker compose up -d --no-deps appointment` | 1 container recreated; appointment APIs blip for seconds; **no** rebuild, no data change, no migration | approval |
| **A-5** | Run V1–V3 (read-only verification) | none | approval to execute |
| **A-6** | Run V4/V5 (issue one tracking token / print one slip) | **business writes**: one token row, one or more audit rows appended (append-only, never removed) | approval to execute |
| **A-7** | Run V6/V7 on a phone | none, but **needs the O-4a frontend image deployed first**, or the page is not reachable and the scan cannot be judged | sequencing |
| **A-8** | Decide O-F5a-1 (production guard) and whether to apply §6.3 | code, if pursued | decision |

**Recommended sequence:** A-1 → A-2 (with O-4's P-1…P-4, so one trip to the host does both) → A-3 → A-4 → A-5 → A-6 →
A-7. V4/V5 can be deferred, but then V6 needs its slip printed at a later visit.

## 13. Governance and skill compliance

**Documents read for this task.** `docs/governance/AMSDP_Docs_Index_V1.0.md` (navigation index, §12 of `.clinerules`:
read first, unsolicited); `.clinerules` §4 rows *Docker, deployment, ports, infrastructure* and *Multi-tenant data /
database* — both resolved to §13 (environment and database access) and to the runbook, not to an installed skill;
`docs/deployment/AMSDP_O4_Deployment_Readiness_Decision_Brief_V1.0.md` (F-5, P-8, §13–§14); the Wave 3 token-slip
report's acceptance rows for the tracing this change relies on
(`docs/implementation/AMSDP_Wave3_Token_Slip_and_QR_Implementation_Report_V1.0.md` §7); the operator checklist
`docs/operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md` (P1, §3.2) — V6 is written to feed it directly.

**Skills.** None installed in this workspace (`.clinerules` §5: verified — no `.clinerules/skills/`, no `.claude/skills/`,
no repo `skills/`). No skill was used or claimed; the governance documents above were the governing material, as §4
requires when a slot is empty.

**Non-negotiables touching this task (`.clinerules` §3).** *Secrets never travel:* the host `.env` was read for **key
names only** — no value, and specifically not the database password — and `docker compose config` was run with
`--no-interpolate` for the same reason; nothing from the credential document appears here. *No ad-hoc schema change:*
no migration is involved — the change is one environment variable, and none of the pending Alembic revisions is
touched. *Audit is append-only:* V4/V5 append rows and remove none; they are flagged as writes precisely because they
do. *Do not claim unverified capability:* §7 states what was not validated (interpolation, the running container) and
§9 keeps every live step unclaimed until executed.

**Evidence standard (`.clinerules` §7).**

| Item | Level | Artefact |
|---|---|---|
| URL formation from the confirmed value, trailing-slash handling, fallback | **TESTED** | 5 tests, 33 passed; mutation proof in §10 |
| The Compose diff parses, merges correctly, lands on `appointment` only, survives the demo overlay | **VERIFIED** | Compose 2.40.3 on the host + PyYAML key-name dump (§7) |
| The host `.env` does not set the variable (F-5 cause) | **VERIFIED** | names-only read, 7 keys, 0 matches (§5) |
| The container actually receives the value | **NOT VERIFIED** — IMPLEMENTED config only | needs A-4; V1 is the check |
| A phone can open a newly printed slip's QR | **NOT VERIFIED** | needs A-6/A-7 and O-4a |
| F-5 closed | **NO** | prepared, not fixed (§11) |

**Boundaries honoured.** Host `.env` and all Compose files unmodified; no container rebuilt, recreated, restarted or
stopped; no QR generated or printed; no database read or written; nothing staged, committed or pushed; pre-existing
working-tree changes untouched (`backend/common/tracking_tokens.py` was deliberately **not** edited for the mutation
test). Scratch artefacts — three throw-away scripts in `C:\Users\Public\` (candidate builder, resolved-model checker,
mutation plugin), one candidate Compose file in `%TEMP%`, and six files under the host's `/tmp` — were deleted, and
their absence verified.

**Where this document was written.** `docs/deployment/AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md`, per
`.clinerules` §11 (subject-match: deployment configuration). Registered in
`docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 91) and recorded in
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§41). No migration, no file moved.

---

**End of report.** The change is ready. The host is untouched. F-5 remains open until a phone opens a slip printed
after this configuration is applied.

> **Superseded — read §14.** The paragraph above closed the *preparation* phase and was true when it was written. The same
> day the Product Owner approved A-1…A-5 and they were executed: the configuration is now **applied and verified** on the
> Ubuntu host (V1–V3), the change is still uncommitted, and **F-5 remains open**. §14 is the current state; this closing
> paragraph is kept as the preparation-phase record.


---

## 14. Application record — 2026-11-30 (Product Owner approval, A-1…A-5 executed)

This section records what was **actually done** under the Product Owner's approval of A-1 (Option A), A-2 (Compose change
on Ubuntu), A-3 (host `.env`), A-4 (recreate `appointment`) and A-5 (read-only V1–V3). Sections 1–13 are left exactly as
prepared; where an executed fact contradicts a prepared statement, the correction is stated here and cross-referenced
(§14.5 corrects the §9 V2 command, which **could not** work against the running image).

**Nothing outside A-1…A-5 was done.** No appointment, queue entry or tracking token was created; no token issued; no
slip printed; V4–V5 not run; V6–V7 not run; O-4a not deployed; nothing committed or pushed; no migration, reset, seed or
schema change; `docker-compose.demo.yml` and `.env.example` untouched; O-F5a-1 not decided; only `appointment` was
recreated (no other service restarted, rebuilt or stopped).

### 14.1 Pre-application verification (the reviewer's checklist)

Executed read-only before any change. The gate question was *"does the live configuration match the reviewed proposal?"* —
it does, after one difference was explained and dismissed as non-material.

| Check | Result |
|---|---|
| The live appointment block is the reviewed "before" state | **Matches.** `sed -n '123,134p'` on the host shows `environment: *backend-env` at line 129, exactly as §6.1 assumed |
| The host Compose file is the same file as the reviewed one | **Identical content, different line endings.** Host SHA-256 `b1675b23c5868df6a43320c30f8d2eb4beb5d6de9f2697b506baa3d7f02dfa2e` (6,244 B, 172 lines, LF). Windows copy: 6,416 B (CRLF); with `\r` removed it hashes to the **same** `b1675b23…` and the same 6,244 B — so the 172-byte gap is one CR per line, nothing else. Not a discrepancy; recorded because the raw hashes differ |
| Only `appointment` is affected | **Confirmed** before and after: the diff is one hunk at line 129 inside `services.appointment` (§14.4) |
| Existing environment variables survive | **Confirmed** in the resolved model before recreating (10 services; 1 occurrence of the new key), and in the container afterwards (V1 plus the unchanged image; the two inherited keys are what the service already used) |
| No secret is exposed | **Held.** `.env` was read for key **names** only (7 keys: `POSTGRES_PASSWORD` + six `AMSDP_DEMO_PASSWORD_*`); `docker compose config` was never printed — only `--quiet` (parse) and two `grep -c` counts; `docker inspect` printed **env names only**, never values; no credential appears in this record |
| `.env` will receive only the approved setting | **Confirmed** absent before (`grep -c '^AMSDP_PUBLIC_BASE_URL=' .env` → `0`), appended once, and proved afterwards to be the only change (§14.4) |
| Rollback is recorded | **Yes** — §14.3 |
| No unrelated working-tree change is included | **Yes.** Host repo before: 3 untracked entries, all pre-existing (`..env.swp`, `AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`); `docker-compose.yml` and `.env.example` were clean. After: `docker-compose.yml` modified (this change) and the same 3 untracked entries, untouched |
| Stack state before | Project `amsdp`, **10/10 services `Up 4 hours (healthy)`**; Compose `2.40.3+ds1-0ubuntu1` (the same version §7 validated with) |

### 14.2 Rollback artefacts

Written **outside** the repository (`/home/shomonrobie/f5a_rollback`, mode `700`) so they can never be staged or
committed, and they add nothing to `git status`:

| Artefact | SHA-256 | Size / mode |
|---|---|---|
| `docker-compose.yml.f5a-bak` | `b1675b23c5868df6a43320c30f8d2eb4beb5d6de9f2697b506baa3d7f02dfa2e` | 6,244 B |
| `dotenv.f5a-bak` (`.env` copy — contains credentials) | `72a5f08a893cdedf8e5cfbee81b1106ad15243746d4d9f98f8443240cf87674a` | 469 B, mode `600` |

Container identity recorded for rollback, **before** the recreation:

```
name=/amsdp-appointment-1  ref=amsdp-appointment  image_id=sha256:9638b1215dc50f27421b3f9ab6d367f8776d728bbf4598e69b5842a8b731ab07
cid=325b9f0c6ea35d016c7ea86b7d200dc3aa2f0c25006c1a1271a690a7b34e7be3
created=2026-11-26T16:05:59Z  started=2026-11-30T06:25:43Z  restarts=0  policy=unless-stopped
env names: AMSDP_DATABASE_URL, AMSDP_JWT_SECRET  (+ base-image PATH/LANG/GPG_KEY/PYTHON_VERSION/PYTHON_SHA256)
```

**Rollback (not executed):** restore the two backups over `docker-compose.yml` and `.env`, then
`docker compose up -d --no-deps appointment` — the image is unchanged, so nothing else is needed. The `.env` backup should
be deleted once this change is accepted (`.clinerules` §3: a copy of credentials is a liability, not an asset).

### 14.3 The two changes, applied

**A-2 — `docker-compose.yml`** (`/home/shomonrobie/amsdp`), exact diff, one hunk:

```diff
@@ -129 +129,6 @@ services:
-    environment: *backend-env
+    environment:
+      # F-5a: the absolute base URL encoded into every printed QR code. The
+      # slip draws a *relative* /api/v1/track/<token>/qr, so this is the only
+      # service that needs it; unset keeps the development default.
+      <<: *backend-env
+      AMSDP_PUBLIC_BASE_URL: ${AMSDP_PUBLIC_BASE_URL:-http://localhost:3100}
```

Byte-for-byte it is the block quoted in §6.1 — no reformatting, no other hunk. File: `b1675b23…` 6,244 B → **`d0b1374109411aa093e646be2ca66add6e539d5b885de587f67e1449af12bf7a` 6,553 B** (+309 B, +5 lines
→ 177). The write was performed by a self-checking script that refused to run unless **exactly one** `  appointment:`
line, **exactly one** `    environment: *backend-env` inside that block, **no** CR bytes and **no** pre-existing
`AMSDP_PUBLIC_BASE_URL` were found (dry run printed first, then `--apply`). A second run would abort rather than
double-apply.

**A-3 — host `.env`**, one appended line, nothing else touched:

```
AMSDP_PUBLIC_BASE_URL=http://192.168.68.108:3100
```

Proved to be the *only* change without printing any other value: `head -n -1 .env | sha256sum` →
`72a5f08a893cdedf8e5cfbee81b1106ad15243746d4d9f98f8443240cf87674a`, which is **exactly** the pre-change `.env` hash in
§14.2. Sizes 469 B → 518 B (+49, the length of the line and its newline); 11 → 12 lines; exact-line count `1`; whole-file
SHA-256 now `b3c0e350b26f658eb23fb19c23cb85d7d5fbbd4a63ad8367d0d6179a2cf9a87a`. The file already ended in `0a` (`tail -c 1`
→ `0a`), so no stray concatenation was possible.

**Parse and resolution before touching the container.** `docker compose config --quiet` → `PARSE_OK` (exit 0, no output).
Resolved model: **10 services**, the literal `AMSDP_PUBLIC_BASE_URL` appears **exactly once**, i.e. on `appointment`
only — the merge-key inheritance worked in the live file exactly as §7 proved on the candidate.

### 14.4 A-4 — recreation, and V1–V3

**A-4.** `docker compose up -d --no-deps appointment` →

```
Container amsdp-appointment-1  Recreate
Container amsdp-appointment-1  Recreated
Container amsdp-appointment-1  Starting
Container amsdp-appointment-1  Started
```

Exactly one container. **No `--build`, no `docker restart`.** The image is provably unchanged — same image ID before and
after — which is the clean evidence that this was runtime configuration, not a deployment:

```
before: cid=325b9f0c…  image_id=sha256:9638b1215dc50f27421b3f9ab6d367f8776d728bbf4598e69b5842a8b731ab07  started=2026-11-30T06:25:43Z
after : cid=ff0c6e86…  image_id=sha256:9638b1215dc50f27421b3f9ab6d367f8776d728bbf4598e69b5842a8b731ab07  started=2026-11-30T10:55:36Z
        created=2026-11-30T10:55:27Z  restarts=0  status=Up (healthy)
```

**V1 — PASS.** Inside the container: `printenv AMSDP_PUBLIC_BASE_URL` →
`http://192.168.68.108:3100` — exactly, no trailing slash, no other variable printed.

**V2 — PASS, on the deployed code path (see §14.5 for the correction).** With a synthetic token of 43 `X`s, executed
inside the container:

```
env_value           : http://192.168.68.108:3100
_tracking_url(token): http://192.168.68.108:3100/track/XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
token_len           : 43
starts_with_expected: True      ends_with_token: True      contains_localhost: False
fallback_when_unset : http://localhost:3100/track/XXX…   (in-process only)
trailing_slash_trim : http://192.168.68.108:3100/track/XXX…   (value given a trailing slash, in-process only)
restored_in_process : http://192.168.68.108:3100/track/XXX…
```

The two `os.environ` lines were **in-process only** — a throw-away interpreter, no container configuration changed,
nothing persisted; they exist to show the fallback and the `rstrip("/")` path still behave as §4 documented. No real
token existed in that process, no database call was made.

**V3 — PASS for reachability, with an important distinction.** From the **Windows workstation** (a LAN client):

| Request | Result | Reading |
|---|---|---|
| `GET http://192.168.68.108:3100/` | `200`, `text/html` | the frontend is up and reachable from the LAN |
| `GET http://192.168.68.108:3100/track/` | `308`, `Location: http://192.168.68.108:3100/track` | the Next.js app answers (trailing-slash normalisation), **not** a connection failure |
| `GET http://192.168.68.108:3100/track/` + 43 synthetic `X` | `404`, `content-type: application/json`, **`server: uvicorn`** | the path is proxied **to the appointment service**, which rejects the unknown token as JSON |

The third row is the O-4a/rewrite situation visible in HTTP: the frontend still rewrites `/track/:path*` to the backend,
so the *page* does not render. That is **not** an F-5a failure and must not be read as one: F-5a's claim is that the URL
the service **encodes into a QR** now points at the LAN address (V1+V2), and that the LAN host is reachable at all
(V3 — `/` = `200`, `/track/` = `308`, no `000`/refused). **Configuration verification ends here.** End-to-end QR
verification (does a phone open a printed slip?) remains unrun: V4–V5 (business writes) and V6–V7 (phone + O-4a) are
still ahead, and V6 additionally needs the frontend image from O-4a.

### 14.5 Correction to §9 — the V2 command in this report would not have worked

Recorded because it was found by execution, and because leaving it uncorrected would send the next verifier into a false
negative.

**§9's V2 command was:**
`python -c "from common.tracking_tokens import tracking_url; print(tracking_url('X'*43))"`. Run in the container it
fails: `ImportError: cannot import name 'DEFAULT_PUBLIC_BASE_URL' from 'common.tracking_tokens'`. The reason is not a
typo — it is that **two implementations of URL formation exist in this project right now**:

| Where | Implementation | State | In the running image? |
|---|---|---|---|
| `backend/appointment/tracking.py:96-100` | `_tracking_url(raw_token)` — `os.environ.get("AMSDP_PUBLIC_BASE_URL", "").rstrip("/")`, fallback `http://localhost:3100` | **committed** (host repo clean at `32ae59a`) | **yes** — this is what V2 exercised |
| `backend/common/tracking_tokens.py:34,41-44,57-63` | `DEFAULT_PUBLIC_BASE_URL`, `public_base_url()`, `tracking_url()` | **uncommitted** in the Windows working tree | **no** — the image carries the older 51-line module, which has no such names |

So the deployed container **does** read the variable at call time (§14.4 V2), and the uncommitted refactor **also** reads it
at call time (§4 of this report; the 5 tests in §10 target it). Both are correct for F-5a; only the invocation differs.
Consequences recorded:

- **The correct deployed-code V2 command** is
  `docker compose exec -T appointment python -c "import tracking; print(tracking._tracking_url('X'*43))"`
  (or the stdin-script form actually used here). The §9 row is superseded by this paragraph; it was **not** rewritten,
  because the preparation record should show what was proposed.
- **O-F5a-9 (new):** the two implementations must converge before O-4a deploys, otherwise the image deployed for the phone
  journey and the code the unit tests cover are different files. This is not a defect in either; it is a divergence
  between the committed tree and the working tree, and it belongs to whoever lands the W3.x refactor.
- The new tests in `backend/tests/test_wave3_qr_workflow.py` §1b remain valid — they test the **working-tree**
  implementation, which is the one that will ship once committed. They do **not** test the deployed `_tracking_url`, and
  this record does not claim they do.

### 14.6 Service health and observed regression

| Check | Result |
|---|---|
| `docker compose ps appointment` | `Up (healthy)`, `0.0.0.0:8115->8005/tcp` |
| `GET 127.0.0.1:8115/health/ready` on the host | `200` |
| Restart count after recreation | `0` |
| `docker compose logs --since=10m appointment` filtered for `error|traceback` | **0 lines** |
| Other nine services | untouched — `Up 5 hours (healthy)` each; only `appointment` shows `created … about a minute ago` |
| `docker compose config --quiet` after the change | `PARSE_OK` |
| Observed regression | **None.** No 5xx, no readiness flap, no other container affected |

### 14.7 Status after this run — the ladder, kept honest

| Item | Level now | Basis |
|---|---|---|
| The configuration change | **IMPLEMENTED** (host `docker-compose.yml`) + **applied** (host `.env`, container recreated) | §14.3, §14.4 |
| The container receives the value | **VERIFIED** | V1 + unchanged image ID |
| The service encodes the LAN URL for a synthetic token | **VERIFIED** (deployed code path) | V2 |
| The LAN host answers on `3100` from another machine | **VERIFIED** (reachability only) | V3, three exact HTTP results |
| The regression tests guard the setting | **TESTED** | 33 passed; mutation proof (§10) |
| A newly printed slip's QR opens on a phone | **NOT VERIFIED** | needs V4 (issue a token — a business write), V5 (print), V6 (phone), plus O-4a for the page itself |
| F-5 | **still OPEN** — narrowed, not closed | F-5's claim is the phone journey; only its configuration half now stands on evidence |

**Explicitly not claimed:** that the complete QR journey works. The page route still returns the appointment service's
JSON `404` (§14.4 V3), because the frontend rewrite fix is O-4a's, not F-5a's. Accepting F-5a means accepting the
configuration; it does not move F-5 to ACCEPTED.

### 14.8 Open items raised by the application

| # | Item | Why it matters |
|---|---|---|
| **O-F5a-5** | The **demo** project (`amsdp_demo`, `docker-compose.demo.yml`) was **not** updated — out of scope by instruction. Its `appointment` container still falls back to `http://localhost:3100` | any slip printed in the demo project still encodes `localhost`; it needs the same `.env` line (the overlay inherits the Compose block, §7 step 4) |
| **O-F5a-6** | The change lives **only on the host**. The Windows working-tree `docker-compose.yml` was deliberately left at its reviewed, unapplied state | host and Windows copies now differ by this hunk; it must be committed from the tree that carries it (or ported) before O-4a deploys, or a `git checkout` on the host would silently revert the setting |
| **O-F5a-7** | Host repo now shows `M docker-compose.yml` (this change) and **3 pre-existing untracked entries**, none touched | the change is uncommitted by instruction ("do not stage, commit or push"); it is not lost, but it is not durable across a checkout either |
| **O-F5a-8** | A stale Vim swap file `..env.swp` exists in the repo root (untracked, pre-existing, dated today); no `vim` process was running | if someone later recovers that swap file over `.env`, the approved line could be silently dropped. Left untouched; flagged |
| **O-F5a-9** | Two URL-formation implementations (§14.5) | converge before O-4a, or the tested code and the deployed code stay different files |
| **O-F5a-1, O-F5a-4** | unchanged from §11 | production guard for the silent `localhost` fallback; cosmetic `localhost` hint in `backend/seed/seed_demo.py:1082` |

### 14.9 Governance and skill compliance for the application run

- **Authority.** Only A-1…A-5, as scoped in the approval; §4's exclusion list was treated as a hard boundary and every item
  on it was left undone (O-F5a-5 records the one exclusion with a consequence worth stating).
- **Documents applied.** `.clinerules` §13 (the two machines, `docker compose exec` over SSH, names discovered not assumed,
  read-only discovery before operating — §13.4 followed literally: `docker compose ps`, container/image identity, `.env` key
  names; **no** database access, so no `alembic_version` read was needed or made); §11/§12 for where this record is written
  and registered; §3 non-negotiables; §7 evidence levels (§14.7).
- **Secrets never travelled.** `.env` was read for key names only; `docker compose config` was never printed (only
  `--quiet` and two `grep -c` counts); `docker inspect` printed env **names** only; the `.env` backup is mode `600`, outside
  the repo; the only line ever echoed from `.env` is the non-secret URL this change added. No credential appears in this
  document.
- **Skill use.** None installed (`.clinerules` §5); none claimed. The governance documents were the governing material.
- **Boundaries honoured.** One container recreated; no rebuild; no other service restarted or stopped; no token issued, no
  slip printed, no appointment or queue entry created; no QR generated; no database read or written; no migration; not
  staged, committed or pushed; pre-existing working-tree changes untouched; scratch scripts deleted on both machines
  (host `/tmp/f5a*` → 0, `C:\Users\Public\f5a_*` → 0).
- **Where this record lives.** Appended to this document (§14) by Product Owner instruction; registered as **Revision 92**
  of `docs/governance/AMSDP_Docs_Index_V1.0.md` and **§42** of
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`. No file moved; no migration-manifest entry arises.

**End of application record.** Configuration is applied and verified on the host; the phone-facing half of F-5 is still
open, and the page route still belongs to O-4a.





---

## 15. O-F5a-9 resolved — one authoritative URL builder, and what deployment parity now requires

**Act of 2026-11-30: code, tests and records only.** §14's closing paragraph remains the end of the *application* record.
This section records the follow-up the register asked for — inspect both implementations, choose one, pin it with tests,
and state what a future deployment must carry. **Nothing was deployed, restarted, rebuilt, migrated or committed**, no
container or database was touched, and no appointment, token, queue entry or slip was created (§15.7).

### 15.1 Root cause — a refactor in flight, not a mistake in either file

There were never two competing designs in one tree. There were two points in the **same** refactor, one committed and one
not:

| | Committed (`HEAD` = `32ae59a`, what the running image carries) | Uncommitted Windows working tree |
|---|---|---|
| URL rule | `backend/appointment/tracking.py:96-100` — `_tracking_url()` read `AMSDP_PUBLIC_BASE_URL`, `rstrip("/")`, fallback `http://localhost:3100`, then `f"{base}/track/{raw_token}"` | `backend/common/tracking_tokens.py` — `DEFAULT_PUBLIC_BASE_URL` `:34`, `public_base_url()` `:41`, `is_plausible_raw_token()` `:59`, `tracking_url(raw, base=None)` `:69` |
| Callers | `:278` `qr.add_data(_tracking_url(token))`; the issuance response | `appointment/tracking.py:186` `return tracking_url(raw_token)`; `:338` `qr_png(tracking_url(token))` |
| QR encoder | inline `qrcode.QRCode` (`:274-282`) | `common.qr.qr_png` (W3.3) |
| In the image? | **yes** | **no** — the image's `common/tracking_tokens.py` is the older 51-line module with no URL names |

The extraction exists because the **staff token slip** (W3.2) needed to draw a QR that resolves to the *same* patient page:
one slip, one page, one URL rule. It is the right change; it simply had not been committed when F-5a configured the host,
so the configuration was verified against the older of the two. **O-F5a-9 is therefore a commit/deployment gap wearing a
code-divergence costume** — resolving it is a matter of one implementation plus the commit that carries it, not a rewrite.

### 15.2 The authoritative implementation — chosen on properties, not on the better name

**`backend/common/tracking_tokens.py` — `public_base_url()` / `tracking_url()`.** Five verified reasons, in the order they
decide it:

1. **No import cycle, in the direction chosen.** `common/tracking_tokens.py` imports only `hashlib`, `hmac`, `os`,
   `secrets`, `datetime` and `.models` — **0** service imports (measured). `appointment/tracking.py` → `common.*` is a
   one-way edge. Making `appointment` authoritative and having `queuing/slip.py` import it would make one service import
   another, which is the coupling `common/` exists to prevent.
2. **Both caller classes already live on it.** The slip imports `existing_token_status` and `issue_tracking_token_row` from
   the same module; URL formation belongs beside token issuance, not beside one service's HTTP routes.
3. **The deprecation direction is already written in the code.** `_tracking_url`'s docstring names the shared builder and
   its body is `return tracking_url(raw_token)` — the working tree had already decided this; this section ratifies it.
4. **The tests are there.** `tests/test_wave3_qr_workflow.py` §1b targets the shared builder, and
   `tests/test_queue_slip.py:300-309` asserts the delegation in the appointment module.
5. **The HTTP surface does not change.** `TrackingCreateResponse.tracking_url` and the QR payload are the same strings.

**Functional equivalence — verified state by state** (the superseded rule replayed against the shared builder, §15.4):

| `AMSDP_PUBLIC_BASE_URL` | `HEAD` `_tracking_url` result | shared builder result | equal |
|---|---|---|---|
| unset | `http://localhost:3100/track/<t>` | same | ✅ |
| `""` | `http://localhost:3100/track/<t>` | same | ✅ |
| `"/"` | `http://localhost:3100/track/<t>` | same | ✅ |
| `http://192.168.68.108:3100` | `…:3100/track/<t>` | same | ✅ |
| `http://192.168.68.108:3100/` and `…//` | `…:3100/track/<t>` | same | ✅ |
| `https://demo.example/amsdp/` (path prefix) | `…/amsdp/track/<t>` | same | ✅ |
| **`"   "` (whitespace only)** | `   /track/<t>` — **broken** | `http://localhost:3100/track/<t>` | fixed, §15.3 |

Trailing-slash and path-prefix handling are preserved by construction: `rstrip("/")` strips **only** trailing slashes, so a
proxy prefix survives. Token semantics and the QR payload format are untouched — the payload is still
`<base>/track/<raw token>` and nothing else.

### 15.3 The source change, exactly

The consolidation itself (**delegation**) already existed uncommitted in the Windows tree; the only new source change was
one expression and its docstring, because a *blank-looking* value was the one state the two implementations disagreed on:

```diff
--- a/backend/common/tracking_tokens.py
+++ b/backend/common/tracking_tokens.py
@@ def public_base_url() -> str:
-    """The configured public base URL, without a trailing slash."""
-    base = os.environ.get("AMSDP_PUBLIC_BASE_URL", "").rstrip("/")
+    """The configured public base URL, without surrounding space or trailing slash.
+
+    The **only** reader of ``AMSDP_PUBLIC_BASE_URL`` in the backend - asserted by
+    ``tests/test_wave3_qr_workflow.py`` §1c, not merely intended.  ...
+
+    An absent, blank or whitespace-only value is the documented development
+    default.  Surrounding whitespace is stripped for the same reason a trailing
+    slash is: a stray space in a compose ``.env`` line would otherwise encode
+    ``" http://host/track/<token>"`` into the QR, i.e. a URL no phone can open.
+    """
+    base = os.environ.get("AMSDP_PUBLIC_BASE_URL", "").strip().rstrip("/")
     return base or DEFAULT_PUBLIC_BASE_URL
```

`.strip()` before `.rstrip("/")` can only change a value that carries surrounding whitespace — never a valid URL — and it
makes "blank" mean what the report has always claimed it means. No other product line changed.

For completeness, the delegation this section ratifies (already in the tree, `HEAD` → working tree, restricted to URL
formation):

```diff
--- a/backend/appointment/tracking.py
+++ b/backend/appointment/tracking.py
@@ def _tracking_url(raw_token: str) -> str:            # HEAD :96
-    base = os.environ.get("AMSDP_PUBLIC_BASE_URL", "").rstrip("/")
-    if not base:
-        base = "http://localhost:3100"
-    return f"{base}/track/{raw_token}"
+    """Delegates to the one builder in ``common.tracking_tokens``. ..."""
+    return tracking_url(raw_token)                      # working tree :186
```
…and `tracking_qr` now encodes `qr_png(tracking_url(token))` (`:338`) instead of an inline `qrcode.QRCode` (`HEAD` `:274-278`).
**Stale imports and duplicates: none remain.** `os` is still imported deliberately — `tracking.py:302` reads
`AMSDP_AVG_SERVICE_MINUTES`, a different variable — and `_tracking_url` is kept on purpose: it is the seam §14.4 V2 was
verified through and `test_queue_slip.py:307` asserts its body. `hashlib`, `hmac`, `secrets`, `generate_raw_token`,
`datetime`/`timezone` and the `Patient` import were already removed by the W3 refactor.

### 15.4 Tests and results — real runs, no database

Four tests were added as `test_wave3_qr_workflow.py` §1c, and one existing module was re-run unchanged.

| # | Test | What it establishes | Result |
|---|---|---|---|
| 1 | `test_the_shared_module_is_the_only_reader_of_the_public_base_url` | walks every `.py` outside the test trees; the set of files mentioning `AMSDP_PUBLIC_BASE_URL` is **exactly** `{"common/tracking_tokens.py"}` | **PASS** |
| 2 | `test_the_appointment_module_builds_no_url_of_its_own` | the service module contains no `AMSDP_PUBLIC_BASE_URL`, no `localhost:3100`, no `f"{base}/track/{raw_token}"`, and does contain `return tracking_url(raw_token)` | **PASS** |
| 3 | `test_the_deployed_seam_and_the_shared_builder_agree` | the deployed seam and the shared builder emit the same string for **8** states: unset, `""`, `"   "`, `"/"`, configured, `//`, padded, path prefix | **PASS** |
| 4 | `test_the_tracking_url_is_the_base_plus_the_path_plus_the_token` | `base` + `/track/` + token, one `/track/`, no query, no fragment, both entry points identical | **PASS** |

- `python -m pytest tests/test_wave3_qr_workflow.py -q` → **37 passed in 1.15s** (was 33; +4).
- `python -m pytest tests/test_queue_slip.py -q` → **35 passed in 1.31s** (unchanged; it carries the delegation assertion).
- **No PostgreSQL, no `amsdp` database, no service container was involved.** `test_queue_slip` builds an in-process
  `sqlite://` engine; nothing else opens a connection. The DB-backed modules remain **unexecuted** by rule (§13.5).

**Proof the new tests are not tautological** — both checks were run, and both are recorded here because a green suite on
its own proves only that the assertions currently hold:

1. **Discrimination against the superseded code.** The `HEAD` text of `appointment/tracking.py` contains
   `AMSDP_PUBLIC_BASE_URL` (1 occurrence) and its own `f"{base}/track/{raw_token}"` (1 occurrence); the working tree
   contains 0 of the first. Tests 1 and 2 therefore **fail** against `HEAD` and pass against the tree — that is what makes
   them a regression guard rather than a restatement.
2. **Mutation against the superseded rule.** The `HEAD` implementation was patched over `public_base_url` in a throwaway
   process (product files untouched, script deleted afterwards) and the parity state table was replayed: **7 states agree,
   1 mismatches — the whitespace-only case**, producing `"   /track/AAAA…"`. Test 3 catches exactly that mutation.

### 15.5 Deployment parity — the commit that carries this is **not** a two-file commit

Tested code and built code converge only if the next appointment image is built from the tree that holds the consolidation.
The set below was **measured**, not assumed: every `common.*` import of `appointment/tracking.py` was resolved against
`HEAD` with `git cat-file -e`.

| File | `git status` | Present at `HEAD`? | Why it must ship together |
|---|---|---|---|
| `backend/common/tracking_tokens.py` | `M` | yes (51 lines, **no** URL names) | the authoritative `public_base_url()` / `tracking_url()` |
| `backend/appointment/tracking.py` | `M` | yes (inline `_tracking_url`, `:96-100`) | the delegating seam and the `qr_png(tracking_url(token))` call |
| `backend/common/qr.py` | `??` | **no** | imported by `tracking.py` (`qr_png`) |
| `backend/common/pii.py` | `??` | **no** | imported by `tracking.py` (`identity_leaks`) |
| `backend/common/queue_view.py` | `??` | **no** | imported by `tracking.py` (`ACTIVE_QUEUE_STATUSES`, `serving_entry`) |
| `backend/common/queue_tokens.py` | `M` | yes | token formatting shared with the slip |
| `backend/common/models.py` | `M` | yes | model state the new code reads |
| `backend/appointment/main.py` | `M` | yes | service wiring for the PQT router |
| `backend/queuing/slip.py` | `??` | **no** | the second caller class (relative QR target, deliberately) |
| `backend/tests/test_wave3_qr_workflow.py` | `??` | **no** | the four parity tests (§15.4) |
| `backend/tests/test_queue_slip.py` | `??` | **no** | the delegation assertion (`:300-309`) |

**The decisive point:** committing only the two URL files produces an image whose `appointment` service **cannot import** —
`common.qr`, `common.pii` and `common.queue_view` do not exist at `HEAD`. So "land the consolidation" means landing the W3
commit set coherently; a partial commit is worse than none. (`backend/seed/seed_demo.py:1082` also prints a hardcoded
`http://localhost:3100` login hint — cosmetic, a console message, **not** a URL builder; recorded, unchanged.)

Two configuration artefacts are deliberately **outside** this set: the host `docker-compose.yml` and `.env` line from §14.
Those set *environment*; the image supplies *code*. Parity needs both, and neither substitutes for the other.

### 15.6 Verifying the running container's implementation — after a deployment, never now

No rebuild was performed and no container was recreated by this task. When the coherent commit is deployed, the following
read-only probes prove that the container executes the tested implementation (recorded here so the verification is not
improvised later):

1. **The seam shipped.** `docker compose exec -T appointment python -c "import tracking; print('common.tracking_tokens' in (tracking._tracking_url.__doc__ or ''))"`
   → `True`. `HEAD`'s docstring describes an inline rule and answers `False`.
2. **The §9 command becomes valid.** `docker compose exec -T appointment python -c "from common.tracking_tokens import tracking_url; print(tracking_url('X'*43))"`
   currently raises `ImportError`; after deployment it prints `http://192.168.68.108:3100/track/XXX…`. That success is
   itself the proof that the image now carries the tested module.
3. **One reader in the image.** Scan the shipped `common/*.py` inside the container for `AMSDP_PUBLIC_BASE_URL` → expect
   exactly **1** file.
4. **Same bytes as the tested commit.** Compare the in-image module hash with the committed blob —
   `docker compose exec -T appointment sha256sum /app/common/tracking_tokens.py` against `git hash-object` /
   `Get-FileHash` of that file at the built commit. Line endings must be normalised (the host checkout is LF), the same
   CRLF caveat §14.1 already recorded for `docker-compose.yml`.
5. **Record the commit, not the moment.** Capture `git rev-parse HEAD` next to the image ID in the deployment report, so
   "tested code = built code" is checkable rather than asserted. Re-run the 37 tests on that commit.
6. **Re-run V1/V2 unchanged.** V1 is an environment fact and cannot regress from this change; V2's output must stay
   `http://192.168.68.108:3100/track/<token>`.

**Interim honesty:** until that build happens the container still runs `HEAD`'s inline `_tracking_url`, which is
**equivalent for every non-whitespace state** (§15.2 table). F-5a's V1–V3 verdict therefore stands; what remains open is
*which file the tests cover*, not whether the configured value reaches the QR.

### 15.7 Boundaries honoured, and the outstanding items recorded but not implemented

- **Source touched:** exactly two files — `backend/common/tracking_tokens.py` (one expression + its docstring) and
  `backend/tests/test_wave3_qr_workflow.py` (four tests, §1c). No other product file was edited.
- **Host untouched:** no `.env` change, no `docker-compose.yml` change, no `docker compose` verb at all — no recreate, no
  restart, no rebuild, no image build. The container still runs image `sha256:9638b121…`, the configuration from §14 stands.
- **No data of any kind:** no appointment, tracking token, queue entry or slip created, modified or read; no database access;
  no migration; the DB-backed test modules were **not** run (§13.5).
- **Git:** nothing staged, committed, pushed or stashed; no destructive verb. The host repository still shows
  `M docker-compose.yml` from §14, untouched by this task, and every pre-existing untracked file in both trees is preserved.
- **Scratch:** one throwaway script under `C:\Users\Public\` for the mutation proof, deleted after use (verified absent).

Recorded, **not** implemented — each remains exactly as §14 left it:

| # | Item | Action taken here |
|---|---|---|
| **O-F5a-5** | the **demo** project (`amsdp_demo` / `docker-compose.demo.yml`) still falls back to `http://localhost:3100` | **none** — demo deployment configuration deliberately unchanged |
| **O-F5a-6** | the Compose change lives only on the host; the Windows `docker-compose.yml` remains at its reviewed, unapplied state | **none** — the divergence is stated, not closed |
| **O-F5a-7** | host configuration is uncommitted (`M docker-compose.yml`) | **none** — no commit by instruction |
| **O-F5a-8** | stale `..env.swp` in the host repo root could silently revert `.env` if recovered | **none** — file not deleted, not read, not recovered |

### 15.8 Status, and what this does and does not claim

**O-F5a-9 — split verdict, because it has two halves:**

| Half | Status | Evidence |
|---|---|---|
| **Code divergence** (two URL rules) | **RESOLVED — IMPLEMENTED + TESTED** | one reader (`§15.4` test 1), no second rule in the service (`test 2`), parity across 8 states (`test 3`), 37 + 35 tests pass, mutation-proven |
| **Deployment convergence** (image built from the tested tree) | **OPEN** | needs the coherent commit (§15.5) and a rebuild — neither is authorised, so neither was done. The container still runs `HEAD`'s inline rule |

- **F-5a:** configuration IMPLEMENTED + applied + **VERIFIED (V1–V3)** — unchanged by this task and **not** upgraded. The
  expansion of the test suite does not make the phone journey verified.
- **F-5:** remains **OPEN**. The QR journey is **not** verified: no camera, no real token, no printed slip, no phone.
- **ACCEPTED:** nothing. Acceptance is the Product Owner's act.
- **Next approvals, unchanged:** **A-6** for V4/V5 (business writes); **A-7** plus **O-4a** for V6/V7 (frontend image, phone).

**Governance and skill compliance.** `.clinerules` §13 (no database access, names discovered not assumed, connectivity is
not a blocker), §3 (secrets: none read, written or echoed; denies nothing falsified), §7 (evidence levels — the code half is
TESTED, the deployment half is recorded as unexecuted rather than green), §9 (no git disruptions; one shared uncommitted
file edited at a single expression, disclosed here), §11/§12 (this record appended to an existing document in its ratified
folder; registered, no migration). Skill use: **none installed** (§5), none claimed. Documents applied: this report, the
Docs Index, the Work Package Execution Register, `.clinerules` §13.

**Where this record lives.** Appended to this document (§15) — no new file, no collision, nothing moved. Registered as
**Revision 93** of `docs/governance/AMSDP_Docs_Index_V1.0.md` and **§43** of
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`. No migration-manifest entry arises.

---

## 16. Deployment execution, 2026-11-30 — configuration converged, O-F5a-9 closed, O-3 verified in the image

**§16.1 What was authorised.** The Product Owner's execution order of 2026-11-30 ("Deploy AMSDP Tracking
Journey — F-5a + O-3") authorises: rebuild and recreate **`appointment` and `frontend` only**; the confirmed
public base URL `http://192.168.68.108:3100`; image convergence for O-F5a-9; the O-3 routing correction; and
nothing else — no other service recreated or restarted, no database act of any kind. This section records what
was done under that authorisation. §1–§15 are unchanged.

### §16.2 Source state, and how it reached the host

| Commit | Content | Published |
|---|---|---|
| `7f1eaf0` | the host-only Compose edit reconciled into `docker-compose.yml` (+6/−1) plus `backend/tests/test_deploy_config.py` (181 lines, 5 tests) | `d14d10a..7f1eaf0` |
| `37b4dba` | `backend/appointment/cancellation.py` dual-mode import (incident I-1, §16.5) plus `backend/tests/test_service_import_modes.py` (85 lines, 2 tests) | `7f1eaf0..37b4dba` |

**Transport deviation — recorded, not hidden.** The host has working SSH keys but **no agent**, so a batch
`git fetch` from the host fails with `git@github.com: Permission denied (publickey)`. Rather than change the
host's remote, credentials or key handling, the **identical published objects** were transported as a
`git bundle` created from `refs/heads/hackathon-mvp` on the Windows workstation (`git bundle verify`:
"The bundle records a complete history"), copied with `scp`, and fetched into
`refs/remotes/origin/hackathon-mvp`. Because the bundle carries the same objects, every SHA is unchanged and
the host update remains a **fast-forward**: `32ae59a → 7f1eaf0 → 37b4dba`, `git merge-base --is-ancestor`
holds for each step, and no history was rewritten.

**The host's uncommitted Compose edit was not lost.** Before touching it, both sides were hashed:
host working file `7ff039b51757573b8c86fb4c740340cbf3893c67`, Windows working file the same, and the incoming
commit's blob (`origin/hackathon-mvp:docker-compose.yml`) the same again. The working-tree copy was therefore
redundant with the commit, `git checkout -- docker-compose.yml` removed only that redundancy, and the commit
restores byte-identical content. No host work was discarded, reset, cleaned or stashed.

**Pre-existing host files.** The host carried **two** untracked documents (the earlier record said three; the
tree is the truth) — `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md` and
`docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`. Neither path exists in the
incoming commits (checked with `git ls-tree`), so the fast-forward could not overwrite them; both survive
untracked and untouched.

**Repository/host parity, proven.** After the fast-forward the host `docker-compose.yml` contains the §14
block, the host tree is clean apart from those two untracked files, and the authoritative parse
`docker compose config` resolves the variable **exactly once**:

```
AMSDP_PUBLIC_BASE_URL: http://192.168.68.108:3100     (grep -c over docker compose config → 1)
```

The host `.env` is unchanged and still carries the approved value — line 12,
`AMSDP_PUBLIC_BASE_URL=http://192.168.68.108:3100`. No other `.env` value was read, printed or changed.

### §16.3 The Compose change, in full

```diff
@@ -126,7 +126,12 @@ services:
       dockerfile: appointment/Dockerfile
     restart: unless-stopped
     ports: ["8115:8005"]
-    environment: *backend-env
+    environment:
+      # F-5a: the absolute base URL encoded into every printed QR code. The
+      # slip draws a *relative* /api/v1/track/<token>/qr, so this is the only
+      # service that needs it; unset keeps the development default.
+      <<: *backend-env
+      AMSDP_PUBLIC_BASE_URL: ${AMSDP_PUBLIC_BASE_URL:-http://localhost:3100}
     depends_on: *db-gate
```

Nine services and `x-backend-env` are unchanged. `backend/tests/test_deploy_config.py` pins the contract
without PyYAML (not a dependency of this repository): appointment merges `*backend-env` instead of replacing
it, the injected value and its development default, **one** injection across all ten services and the shared
anchor, and — deliberately — the still-open O-F5a-5 gap in `docker-compose.demo.yml`, which is untouched by
this deployment.

### §16.4 Build contexts: the O-4 hazard, measured

No `.dockerignore` exists anywhere in the repository, and both Dockerfiles copy their whole context
(`COPY appointment/ ./`, `COPY . .`). Measured in the host's working tree at build time:
`frontend/node_modules` **312 MB**, `frontend/.next` **60 MB**, and at least five `__pycache__` directories
under `backend/`. Building from that tree would have baked all of it into the images.

Both images were therefore built from a **clean git worktree at the exact commit** —
`git worktree add /tmp/amsdp-f5a-build <sha> --detach` — verified clean (`git status --porcelain` = 0,
`__pycache__` count = 0, `node_modules` absent). The frontend build context that reached the daemon was
**6.688 MB** instead of hundreds.

| Image | Built from | Image ID |
|---|---|---|
| `amsdp-appointment:latest` | worktree at `37b4dba` | `sha256:6c367fc68367c78196b81ea8db3395a4de26c5d95512f86f3d018fd1fb89680a` |
| `amsdp-frontend:latest` | worktree at `7f1eaf0` | `sha256:342bdbc461fd382a2d090014a1de688cc8bf98a0f8c3fe0a36ff65a3a2c7ced6` |

The frontend was built first, at `7f1eaf0`; the only later commit (`37b4dba`) touches
`backend/appointment/cancellation.py` and adds a backend test, so **no frontend file differs** between the
two commits. Both images are reproducible from the published branch with `docker build -f <svc>/Dockerfile`
against the worktree — not from an arbitrary dirty tree.

### §16.5 Incident I-1 — the first appointment image could not start, and why no test saw it

The appointment image built from `7f1eaf0` passed every pre-serving check **except the one that mattered**, and
crashed on first start:

```
File "/app/main.py", line 82, in <module>
    from cancellation import (LATE_CANCELLATION_CAPABILITY, ...
File "/app/cancellation.py", line 35, in <module>
    from .attendance import parse_hhmm
ImportError: attempted relative import with no known parent package
```

**Root cause — two import modes, one file missing the fallback.** `appointment/Dockerfile` copies `appointment/`
into `/app` and runs `uvicorn main:app`, so in the image every module is **top-level**; the suite imports the
same files as the **`appointment` package**. `main.py:40` documents the consequence in its own comment ("copied
into its image and run as both a package and a top-level module") and carries try-relative/except-absolute
pairs; `reports.py:84` does the same. `cancellation.py` carried **only** the relative form — the single
deviation. Every test imports the package, so the suite was green while the image could not start: a genuine
regression, caught by deployment rather than by any test.

**Fix, and its proof.** `cancellation.py` now carries the same pair as its siblings (`from .attendance` with
`from attendance` as the `ImportError` fallback); `parse_hhmm` resolves to the same function either way, so no
behaviour changed. `backend/tests/test_service_import_modes.py` imports the service **the way the image does**,
in a subprocess (the two modes must never share an interpreter) and pins the package mode as well. The test is
discriminating, not decorative: run against the pre-fix file from `HEAD` it fails with exactly the
`ImportError` above; after the fix it passes. Published as `37b4dba`, image rebuilt (`6c367fc…`), container
healthy on the **third** health poll.

**Impact and rollback.** `appointment` was unhealthy from `12:21:18Z` (first recreate) until
`12:24:49Z` (the fixed container's start). `frontend` was unaffected and healthy throughout. The recorded
rollback images (`amsdp-appointment:pre-f5a` = `9638b1215dc5`, `amsdp-frontend:pre-f5a` = `b00a1aaadf6a`, plus
the previous container IDs `ff0c6e86fce3` and `612e51c98687`) were **not** needed and remain available.

### §16.6 Pre-serving image checks

**Appointment (`6c367fc…`).** `public_base_url` and `tracking_url` are present in `common.tracking_tokens`; the
variable has **exactly one reader**, `/app/common/tracking_tokens.py:55`; the service's seam is
`/app/tracking.py:180-186` → `return tracking_url(raw_token)`; runtime default is `http://localhost:3100` with
the variable unset and `http://192.168.68.108:3100` with it set; the image imports flat (`import main` →
"AMSDP Appointment Service").

**Frontend (`342bdbc…`).** `/app/next.config.js` carries **22** rewrite rules — the same count as the tested
`frontend/next.config.js` — with **no** `/track` source and `/api/v1/track/:path*` present; the compiled page
`/app/.next/server/pages/track/[token].html` exists. Correction to an earlier assumption, recorded honestly:
`.next/routes-manifest.json` in this build carries **no** rewrite arrays, because `next start` resolves config
rewrites at runtime — so the shipped `next.config.js`, not the manifest, is the artefact to check.

### §16.7 Live verification

| # | Check | Result |
|---|---|---|
| 1 | container health | appointment `healthy`, frontend `healthy` |
| 2 | effective `AMSDP_PUBLIC_BASE_URL` in the container | `http://192.168.68.108:3100` |
| 3 | `tracking_url()` on a synthetic 43-character token, in the running container | `http://192.168.68.108:3100/track/aaa…` (43 `a`s) |
| 4 | localhost in that URL | `False` |
| 5 | `GET /` | `200 text/html` |
| 6 | `GET /track/x` | `200 text/html`, Next.js page (`_next/static/css/…`), no `uvicorn`/`not found` text |
| 7 | `GET /track/<synthetic token>` | `200 text/html` |
| 8 | `GET /api/v1/track/<synthetic token>` | `404 {"detail":"not found"}` with `server: uvicorn` — reaches the appointment service |
| 9 | `GET /api/v1/track/<synthetic token>/qr` | `404 {"detail":"not found"}` with `server: uvicorn` — the QR route is reached |
| 10 | `alembic_version` before / after | `e1b7c4a9d236` / `e1b7c4a9d236` — **unchanged** |
| 11 | other eight services recreated? | **no** — `StartedAt` for `identity, organization, patient, doctor, scheduling, queuing, audit, db` is identical before and after (`diff` empty) |

A `404` on 8 and 9 is the correct answer for a synthetic token, and is the proof that routing reaches the
service rather than the Next 404 page. The live read-only probe (`_tools/amsdp_live_readonly_check.py`) now
reports `/track/x` as **served** by `track/[token].js` — F-2 closed — with its single remaining finding the
deliberate F-1 schema drift; see §13 of the Wave 7 record.

**Human QR verification is not done.** Nine tracking tokens are `active` in `tracking_tokens`, but the table
stores only `token_hash` and `token_prefix`, so **no raw token can be recovered from the database** and no
existing slip could be reconstructed from it. A printed slip must be scanned by a phone on the demo network, and
issuing a fresh token is a business write that remains unapproved (**A-6** not granted). The journey is
therefore verified **to the routing and URL boundary**, not end to end.

### §16.8 What this closes, and what it does not

| Item | Status after deployment |
|---|---|
| **F-5a** (public tracking URL in the config) | configured, applied, **image-verified**: the container generates `http://192.168.68.108:3100/track/<token>` |
| **O-F5a-9** deployment half (image from the tested tree) | **CLOSED** — image `6c367fc…` built from `37b4dba`, one reader verified inside it |
| **O-3** (frontend routing) | **VERIFIED in the deployed image** — `/track/x` serves the page, `/api/v1/track` proxies to `uvicorn` |
| **O-F5a-6** (Compose change lived only on the host) | **CLOSED** — committed as `7f1eaf0`; repository and host at parity |
| **O-F5a-7** (host configuration uncommitted) | **CLOSED** — host tree clean, `HEAD` = remote = `37b4dba` |
| **O-F5a-5** (demo project falls back to `localhost`) | **OPEN** — `docker-compose.demo.yml` deliberately untouched; pinned by a test |
| **O-F5a-8** (stale `..env.swp`) | **not found** at this deployment's read; **not** removed by this task, so the observation is recorded without claiming the file's history |
| **F-1** (deployed schema predates the tree) | **OPEN, expected** — `e1b7c4a9d236` vs `b8e4c1a7d930`; the two pending migrations stay unapplied (no database act is authorised) |
| **F-5** (the printed-QR phone journey) | **OPEN** — needs a printed slip and a physical phone scan |
| **ACCEPTED** | **nothing** — acceptance remains the Product Owner's act |

**Governance and skill compliance.** `.clinerules` §14 (explicit paths staged, staged diff reviewed, no secrets,
no force-push, fast-forward only, deviations recorded rather than package boundaries faked), §13 (host access
over SSH; ports and `.env` discovered not assumed; no database creation, migration, reset, seed or drop;
read-only `SELECT`s only; PostgreSQL-backed modules reported **unexecuted**), §3 (no secret, token or `.env`
value echoed — the synthetic token is `a`×43 and no real token appears in this record), §7 (IMPLEMENTED, TESTED
and VERIFIED kept distinct; the phone journey is not called verified), §9 (no destructive git verb; the one
discarded file was proven byte-identical to the commit that replaces it), §11/§12 (append to an existing
document in its ratified folder; index and register updated in the same act). Skills: **none installed** (§5),
none claimed.

**Tests actually run in this task.** `backend/tests/test_deploy_config.py` **5 passed**;
`backend/tests/test_service_import_modes.py` **2 passed** (plus the pre-fix discriminating run that fails);
`frontend/tests/next-config-rewrites.test.mjs` **12 pass / 0 fail**; a DB-free backend subset across
`test_deploy_config`, `test_service_import_modes`, `test_attendance_cancellation_contract`,
`test_wave3_qr_workflow`, `test_collection_purity` → **88 passed**, with `test_tracking_tokens.py`'s 17
database-backed tests **not run** (no approved test database, §13.5).

**Where this record lives.** Appended as §16 of this document — no new file, no collision, nothing moved.
Registered as **Revision 95** of `docs/governance/AMSDP_Docs_Index_V1.0.md` and **§45** of
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`. No migration-manifest entry arises.

### §17 A-6 execution attempt — the slip-QR phone journey has no eligible candidate (2026-11-30)

**A-6 was granted** by the Product Owner on 30 November 2026 for exactly one controlled synthetic
token issuance plus a printed-slip QR test. **It was not executed and nothing was written**,
because no existing record can reach the slip's QR path. The order's own §2 stop rule governs: no
patient, appointment, doctor, schedule or other business record may be created to make the test
possible; no raw token may be reused, reconstructed or guessed; and if no suitable existing
synthetic appointment is available the task **stops without writing** and reports the minimum
additional approval needed. That is what this section does.

#### §17.1 What the slip requires — read from the code, not assumed

| Requirement | Where it is enforced |
|---|---|
| the QR is minted only from a **queue entry** | `backend/queuing/slip.py:333` (`GET /api/v1/queue/{entry_id}/slip`) and `:352` (`POST /api/v1/queue/{entry_id}/slip/print`); no appointment-level slip route exists in either service |
| the entry must be **linked to an appointment** | `qr_plan` → `no_appointment` (`backend/queuing/slip.py:115-116`) |
| that appointment must hold **no active token** | `qr_plan` → `already_issued` (`backend/queuing/slip.py:119-120`); "an active token is never replaced" in `common/tracking_tokens.py:106-108` |
| caller needs a slip capability **and** `appointment.modify` | `SLIP_CAPABILITIES` (`slip.py:76-77`), `QR_ISSUE_CAPABILITY` (`slip.py:82`) |

#### §17.2 Survey of the live data (read-only `SELECT`s; no login, no writing request)

| Fact | Value |
|---|---|
| queue entries | **11** |
| queue entries with `appointment_id` set | **1** |
| tracking-token rows | **12** — **9 `active`**, all in `m9b-org` |
| audit rows, total | **20,497** |
| `queue.slip_printed` audit rows | **0** — no slip has ever been printed on this deployment |

The single appointment-linked entry is `30711903-638e-40b3-a2ce-cb96a0f26631` (token
`T-M9B-DO-001`; `m9b-org` / `m9b-br` / `m9b-doc`; 2026-11-23; position 1; `waiting`). Its
appointment `023e05ea-…155c` (`CHECKED_IN`) **already holds an active token** created
`2026-11-23 13:58:51Z`, so that entry's slip would print `qr_unavailable: already_issued`. The
other ten entries carry `appointment_id = NULL` (two are `entry_source = appointment` yet
unlinked, two are walk-ins), so their slips would print `qr_unavailable: no_appointment`.

#### §17.3 The candidate that exists, and why it is still unusable

`demo-org-001` holds **9** appointments today and **12** in the future, of which **48** (**21**
future) hold no active token; four are `CONFIRMED`/`BOOKED` and eligible for the *token* half —
e.g. `demo-appt-2026-11-30-05` (2026-11-30 10:30, `CONFIRMED`, `demo-br-001` / `demo-dr-008`).
Every one of those four has **0** queue entries. A token could be minted for any of them, but the
slip payload — and with it the printed QR the order's §4 requires a phone to scan — cannot exist
without a queue entry, and creating one is the business write the order forbids ("do not create a
patient, appointment, doctor, schedule, or other business record to make the test possible").

**Why no token was minted instead.** Issuing one through the standalone route
(`POST /api/v1/appointments/{id}/tracking-token`, `backend/appointment/tracking.py:189`) would
leave that appointment `already_issued` for ever after, because an active token is never
replaced (`common/tracking_tokens.py:106-108`). A slip printed afterwards for the same
appointment would then carry **no QR at all**. Minting before the owner chooses would destroy the
very test it was meant to enable, so the write was not performed and **A-6 remains unconsumed**.

#### §17.4 Writes performed: none

Post-check equals pre-check exactly — appointments **642**, queue entries **11**, token rows
**12** (9 `active`), audit rows **20,497**, `queue.slip_printed` **0**. No migration, seed, reset,
drop, deployment, restart, `.env` or Compose change. No login was performed and no writing HTTP
request was sent; the survey used `SELECT`s only, and it selected **no patient column**.

#### §17.5 Minimum additional approval needed — one of three, the owner's choice

| Option | What it authorises | Records written | What is tested |
|---|---|---|---|
| **A-6b — recommended** | the normal check-in of `demo-appt-2026-11-30-05` (`POST /api/v1/appointments/{id}/check-in`, `backend/appointment/main.py:1783`, allocating through `allocate_daily_token` at `:1834`), then its slip print with `issue_qr: true` | 1 queue entry + 1 `queue_sequences` counter, 1 appointment status transition, 1 tracking-token row, audit rows `appointment.checked_in` / `pqt.token_issued` / `queue.slip_printed` | the **full** journey: slip payload, printed QR, phone scan |
| **A-6c — no new queue entry** | token via `POST /api/v1/appointments/{id}/tracking-token`, plus a QR card printed from `GET /api/v1/track/{token}/qr` | 1 tracking-token row, 1 audit row | the QR content is byte-identical to a slip's — `qr_png(tracking_url(token))`, `backend/appointment/tracking.py:338` — but the slip payload and `queue.slip_printed` are **not** exercised |
| **A-6d — not recommended** | revoke then re-issue on the `m9b-org` appointment | 1 revocation, 1 token | refused by design (`already_issued`) and would invalidate a card already in a patient's hands |

Whichever option is chosen, the **physical phone scan remains an owner act**: the QR is printed
from the host's LAN address and only a phone on that network can complete step 4 of the order.

#### §17.6 What this changes in the status ledger

F-5 stays **OPEN**. The QR journey is **not** verified, the slip has **never** been printed on
this deployment (`queue.slip_printed` = 0), and nothing is **ACCEPTED**. What *is* newly
evidenced is that the two refusal branches standing in the journey's way are pinned by named,
passing, database-free tests: `backend/tests/test_queue_slip.py` — **35 passed**, and
specifically `test_an_already_issued_token_is_never_replaced` (precisely the state of the only
linked entry), `test_a_walk_in_slip_prints_the_token_alone` and
`test_a_qr_is_issued_when_everything_lines_up`.

**Governance and skill compliance.** `.clinerules` §13 (host access over SSH; container `psql`;
`SELECT`-only; no database act), §3 (no secret and no patient data read or echoed — the survey
never selected a patient column and no credential was read), §7 (IMPLEMENTED, TESTED, VERIFIED
and ACCEPTED kept distinct; the phone journey is not called verified), §2 (the mandatory §4/§12
reading was performed: this record §16, register §45, Index Revision 95, Wave 7 §13, and the code
paths cited above), §11/§12 (append to an existing document in its ratified folder; index and
register updated in the same act). Skills: **none installed** (§5), none claimed.

**Where this record lives.** Appended as §17 of this document. Registered as **Revision 96** of
`docs/governance/AMSDP_Docs_Index_V1.0.md` and **§46** of
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`. No migration-manifest entry arises.

## 18. A-6b execution attempt - 2026-11-30: refused by the deployment, zero writes

The owner-approved A-6b run was attempted through the normal workflow and **stopped at the
check-in call**, as the approval required. Full record:
`docs/implementation/AMSDP_A6b_CheckIn_and_Slip_QR_Execution_Report_V1.0.md`; register
summary: §47 of `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`.

**§18.1 What happened.** Authenticated as `receptionist` (200).
`POST /api/v1/appointments/demo-appt-2026-11-30-05/check-in` -> **503**; the appointment
service log shows `psycopg2.errors.UndefinedColumn: column appointments.is_overbook does not
exist`. An ordinary authenticated appointment **read** also returns **500**. A read-only slip
preview returns **404 `{"detail":"Not Found"}`** (route absent), and the deployed queuing
image has **no `/slip` route and no `slip.py`**. Post-state is byte-for-byte identical to
pre-state: 642 appointments, 11 queue entries (0 for this appointment), 12 tokens (9 active),
20,497 audit rows, **0** `queue.slip_printed`, appointment still `CONFIRMED` at 10:30 Dhaka.
**A-6b is unconsumed and directly re-runnable.**

**§18.2 A correction to §16 of this document.** §16 states that O-3 was verified **in the
image**. That statement holds for the `AMSDP_PUBLIC_BASE_URL` propagation and for the
`appointment` image. It does **not** hold for the stack as a whole: the `queuing` image in
the same deployment was built **2026-11-26 22:03 +06**, four days before the slip routing
landed, so the deployment carries no slip route at all, and the `appointment` image was
rebuilt after commit `4f1c18b` while the database remained at `e1b7c4a9d236`. Per-image
verification was mistaken for whole-stack verification.

**§18.3 Cross-reference defect noted, not repaired.** §16 cites "section 13 of the Wave 7
record" for the F-1 schema drift, but
`docs/implementation/AMSDP_Wave7_Blocker_Resolution_and_Verification_Readiness_Plan_V1.0.md`
ends at section 11. That document is a historical record, so the defect is recorded here
rather than silently edited.

**§18.4 What this does not change.** `AMSDP_PUBLIC_BASE_URL` is still correctly propagated
(verified read-only from the containers' own environment), and no `.env`, Compose or
credential change was made. The remaining acts - applying `f2c8d1a4b907` ->
`b8e4c1a7d930` to `amsdp` and rebuilding `queuing` - are deployment actions that need
separate Product Owner authorisation (`.clinerules` 13.5, 14.3) and are requested, not
performed. Recommended gate: a deployment is not complete until `alembic heads` equals the
database's `alembic_version` **and** every service whose code changed in the deployed commit
has been rebuilt afterwards.


## 19. The A-6b re-run after the F-1 remediation (2026-11-30)

**§19.1 What §18 asked for, and what was authorised.** §18 closed with two deployment acts awaiting
Product Owner authority: apply `f2c8d1a4b907` -> `b8e4c1a7d930` to `amsdp`, and rebuild and recreate
`queuing`. Both were authorised later on 2026-11-30, together with a re-run of A-6b unchanged. They
were performed, and the full record — backup file and SHA-256, the restore test, the two revisions, the
image IDs, the container diff, the API results and the audit rows — is
`docs/implementation/AMSDP_F1_Migration_and_Queuing_Redeploy_Remediation_Report_V1.0.md`.

**§19.2 The two parity defects of §18 are closed.** `alembic current` = `alembic heads` =
`b8e4c1a7d930`, and the `queuing` image now advertises the slip routes it lacked (`/api/v1/queue/{id}/slip`,
`…/slip/print`, `…/priority`; 16 paths in OpenAPI, up from 13). The pre-remediation image
(`8bbaf0c2d7d8`) is retained as `amsdp-queuing:pre-a6b` for rollback. Only `queuing` was recreated;
the other nine containers kept their earlier start times.

**§19.3 A third defect was found by the rebuild and fixed.** With the routes present, check-in
returned **201** but the slip routes returned **500**: `backend/queuing/slip.py` used an unguarded
`from .main import …`, which fails under the image's `uvicorn main:app` top-level import — the same
hazard `queuing/recovery.py` already guards. Fixed with the guarded dual-mode import (commit
`2392b20`), plus a source-contract regression test in `backend/tests/test_queue_slip.py`
(**36 passed**; the guard fails against the pre-fix source). The 35 earlier green tests could not have
caught it: they import `queuing.slip`, where the relative form resolves. This is the second
time a per-image green signal was mistaken for a stack-level one (§18.2 has the first).

**§19.4 A-6b, executed.** On `demo-appt-2026-11-30-05`: check-in **201** (entry
`6a2773a0-a32c-4c23-b886-3c4ebfdd0bc0`, token `T-DEMO-D-001`, position 1), slip preview **200**,
`slip/print` **200** with `audit_action=queue.slip_printed`, the QR PNG **677 B** served by
`appointment`, and the tracking page **200**. Fetched through the deployed `AMSDP_PUBLIC_BASE_URL`
(`http://192.168.68.108:3100`) rather than loopback: tracking page 200, QR 200 with a SHA-256 equal to
the saved copy, and the raw token absent from the HTML. Four audit rows were appended; the appointment
moved `CONFIRMED` -> `IN_QUEUE` at its unchanged 10:30; queue entries 11 -> 12, active tokens 9 -> 10;
appointments (642) and patients (2,963) unchanged.

**§19.5 What §19 does not claim.** The **physical print** and the **phone scan** were not performed —
they are the Product Owner's acts, and are the last two steps of A-6b. **F-5 stays OPEN** until the
scan succeeds; `AMSDP_PUBLIC_BASE_URL` behaviour on the printed slip is verified only up to the HTTP
response that a scan would produce. **O-F5a-5 remains OPEN** and untouched: `docker-compose.demo.yml`
still resolves to `localhost`, so a slip printed from the demo overlay would carry the wrong base URL.
Two new open items are raised in the remediation report: **O-F1-1** (test-suite residue organisations
visible in `amsdp`, not cleaned) and **O-F1-2** (the Ubuntu host has no GitHub credentials, so images
are built from the host's local commit, or from files delivered by `scp` with blob-hash proof).
**ACCEPTED: nothing.**

**§19.6 Correcting §18.3's cross-reference note, and keeping §18's text.** §18.3 stands as written: the
"section 13 of the Wave 7 record" reference does not resolve, and the Wave 7 document was not edited.
§18's statuses are superseded here only where §19 says so — its narrative of the refused run is
preserved unchanged.

## 20. The owner's phone scan — V6's rendering half VERIFIED from an owner-supplied screenshot (2026-11-30)

**§20.1 The artefact, and the grade it carries.** On 30 November 2026 the Product Owner supplied a
**screenshot taken on a phone** showing the public tracking page that a **scan of the generated QR** opened.
The phone is a second, independent artefact — not the workstation that produced the QR — so under
`.clinerules` §7 it is the grade that settles V6's rendering half. Two limits are stated plainly rather than
glossed:

- **The binary did not reach this workstation.** Searches of `E:\amsdp`, `E:\Temp` and every user folder that
  exists for this account found no image written during the session window; the fields in §20.2 are
  **transcribed by the owner**, and the agent has **not** opened the image. Nothing below is presented as
  agent-side image inspection. **O-F5-1** carries the pending copy (§20.5).
- **The scan medium is not asserted.** The QR existed in two places at that moment: the PNG the deployment
  served, and `E:\Temp\amsdp-a6b\qr-large.html` on the workstation screen. **Whether the phone scanned paper
  or a screen is the owner's to state, and was not stated**, so the *thermal print* stays exactly where §19.5
  left it — unverified.

**§20.2 What the screenshot shows (owner-transcribed).**

| Field | Value on the phone | Cross-check |
|---|---|---|
| Host | `192.168.68.108` | the `AMSDP_PUBLIC_BASE_URL` value — **not** `localhost` |
| Queue token | `T-DEMO-D-001` | the token A-6b issued for entry `6a2773a0-…` (§19.4) |
| Doctor | **Dr. Rezaul Karim** | the appointment's doctor |
| Branch | **Main Branch** | the appointment's branch |
| Appointment | **2026-11-30 10:30**, Bangladesh local (UTC+6) | the unchanged 10:30 (§19.4) |
| Status | **Waiting (কিউতে)** | `waiting` |
| People ahead | **0** | position 1 |
| Estimated wait | **≈ 0 minutes**, `≈` marker present | 0 ahead |

**Corroboration the agent could make without the image.** The slip HTML the deployment rendered for
`6a2773a0-a32c-4c23-b886-3c4ebfdd0bc0` (saved at `E:\Temp\amsdp-a6b\a6b_slip_….html`) contains
`T-DEMO-D-001` twice, `Main Branch`, `Rezaul` and `10:30`. The token on the phone therefore identifies the
**same queue entry A-6b created**, not an older demo slip. That corroborates the *linkage* between the
screenshot and this record; it is not an inspection of the screenshot itself.

**§20.3 The ladder after this evidence.**

| Item | Level now | Basis |
|---|---|---|
| V4 — a token issued | **VERIFIED** | A-6b: `201`, `tracking_url` on the LAN host; active tokens 9 -> 10 |
| V5 — the QR payload is the LAN base URL + token | **VERIFIED** | the page opened at `192.168.68.108` on a phone; a `localhost` payload could not open on a phone at all |
| V6 — a phone opens the page, and it renders | **VERIFIED — rendering half** | owner-supplied screenshot: doctor, branch, date, time, status, patients ahead and the `≈` estimate all present |
| V6 — `now serving`, and the absence of any patient identity | **NOT REPORTED** | neither appears in the owner's description; recorded as open, claimed neither way |
| V7 — the page's data call reaches the service | **VERIFIED** | the page renders live queue data, which only that call supplies (previously probe-only) |
| V8 — an older slip still encodes `localhost` | **expected, untested** | F-5a fixes **new** slips only (§11 R1) |
| The **physical thermal print** of the slip | **NOT VERIFIED** | §20.1: medium unasserted; `slip/print` **200** is a job accepted, never paper |
| **F-5 overall** | **still OPEN — narrowed to the print half** | the register's claim is a phone opening a **slip printed after the change** (§45.7); the print is unconfirmed |
| Owner acceptance | **ACCEPTED: nothing** | acceptance is the Product Owner's separate act |

**§20.4 What this evidence does not establish.** That thermal paper exists; that the code is readable by a
camera at 58 mm density; the refresh without reload and the rotation/zoom checks (checklist 3.5, 3.6); the
negative cases (checklist §5); the three-surface consistency checks (checklist §4). V6's two missing items
are cheap to confirm on the next scan and are recorded as open, not assumed.

**§20.5 Evidence handling — redaction, storage, hash.** A phone screenshot of this page almost certainly
carries the **raw tracking token** in its address bar, and that token is a bearer-style credential for one
appointment. `.clinerules` §3 and §12 ("secrets never travel") govern the artefact:

- Only a **redacted** copy may be committed — the token masked in the address bar and wherever else it appears.
- Intended path, inside the existing `docs/images/` tree:
  `docs/images/f5-tracking-scan/f5-phone-tracking-scan-2026-11-30-redacted.png`, its SHA-256 to be recorded
  here when it is received.
- **No placeholder, mock or reconstructed image is committed** — inventing evidence is worse than lacking it.
- Documents cite the queue token by name only (`T-DEMO-D-001`, which is printed on the slip and is not the
  secret). The raw tracking token is never transcribed: only `token_hash`/`token_prefix` exist server-side
  (register §45.7), so it is not recoverable here and must not be copied out of the screenshot into any
  document, report, log or commit message.

**O-F5-1 (new, open).** The screenshot binary is **not in this workspace**. The owner is asked to save the
redacted copy at the path in §20.5, after which the agent will hash it, record the SHA-256 here and commit it
alongside this evidence row. Until that happens the artefact's grade rests on the owner's transcription, and
is labelled as such.

**§20.6 Boundaries of this recording act.** Documentation only: no application code, no database record, no
configuration and no deployment changed; no image rebuilt; no token issued; no audit row written by this
task. `AMSDP_PUBLIC_BASE_URL` was read, not modified. **F-5 stays OPEN**, **nothing is ACCEPTED**.

## 21. The physical print half: DEFERRED by owner decision (30 November 2026)

**Authority.** The Product Owner's instruction of 30 November 2026: the thermal printer is not available, so
implementation must not wait for it; the physical print is to be recorded as **DEFERRED** rather than pending,
the successful scan and rendering stay **VERIFIED**, **F-5 stays OPEN**, and **nothing becomes ACCEPTED**.

| Level | Status before §21 | Status after §21 |
|---|---|---|
| 1. QR scan → public tracking page renders | VERIFIED (§20.3) | **VERIFIED — unchanged** |
| 2. Physical thermal print of the slip | NOT VERIFIED, awaiting the owner | **DEFERRED** — the required hardware is not available. Not a pass, not a failure, and not a withdrawal of the requirement |
| 3. F-5 overall | OPEN, narrowed to the print half | **OPEN — partially verified**: criterion 2 is deferred, so the claim cannot close on present evidence |

**What "DEFERRED" means here, precisely.** The acceptance criterion in §14.7 is unchanged: F-5's claim is a
phone opening a slip **printed after** the F-5a change. Deferral records *why its evidence cannot be produced
now* (no thermal printer); it does not state that the criterion was met, relaxed or dropped. It follows that:

- F-5 is **not VERIFIED** and **not ACCEPTED**, and neither word may be used of it while criterion 2 stands deferred;
- the owner is **not asked again** for a print confirmation while the hardware is unavailable — this deferral
  replaces the repeated request. Whoever can print later reopens the item by supplying that confirmation;
- nothing else in §20 changes: the scan evidence, the `now serving` / no-identity gaps and V8 stay as recorded.

**Open items.** **O-F5-1** (the redacted screenshot binary) remains open and is unaffected by this deferral.

<!-- §17 appended 2026-11-30; §19 appended 2026-11-30; §20 appended 2026-11-30; §21 appended 2026-11-30; §1–§16 preserved. The "End of the F-5a deployment record" marker below now closes §21. -->

**End of the F-5a deployment record.**





