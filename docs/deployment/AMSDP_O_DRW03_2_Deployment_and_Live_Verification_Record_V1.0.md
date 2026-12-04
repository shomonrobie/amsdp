# AMSDP — O-DRW03-2 Deployment and Live Verification Record V1.0

| | |
|---|---|
| **Version** | 1.0 |
| **Date of execution** | 2026-12-04 (+06). The backup that opened the window is stamped `20261204-185750` (18:57:50 +06, §4) and the rebuilt containers report `StartedAt 2026-12-04T13:01:25Z` = 19:01:25 +06 (§10), so the run spans that interval; no clock time later than that is asserted |
| **Work package** | **O-DRW03-2** — organization-wide dashboard scope for `org_admin` (org-wide default, gated branch selector, labelled active scope, server-side tenant boundary) plus the **D-W3-F1** and **D-W3-F2** corrections |
| **Code deployed** | `061d07fe2b6b48b3bb8136b923cb3fbc5e92725f` (= `origin/hackathon-mvp` = the workstation's `HEAD`) |
| **Host before the merge** | `99d13ab` (the DR-WORK-03 deployment tip), clean tracked tree |
| **Host** | Ubuntu development/demo host `192.168.68.108`, repository of record `/home/shomonrobie/amsdp` |
| **Images rebuilt** | **two**: `appointment`, `frontend`. Seven backends and `db` were **not** rebuilt (§3, §6) |
| **Database** | `amsdp` — **not migrated, not seeded, not reset, not dropped**. Revision stays `c9a2f4b8d1e7` |
| **Status** | **DEPLOYED and VERIFIED** — 176/176 API checks and 67/67 real-browser checks pass against the live stack, with screenshots (§7, §8). **Not ACCEPTED**: acceptance is the Product Owner's act (`.clinerules` §7) |
| **Authorisation** | the Product Owner's Phase-2 instruction approving **D-O32-1 … D-O32-5** (readiness assessment §12) |
| **Predecessor documents** | `AMSDP_O_DRW03_2_Deployment_Readiness_Assessment_V1.0.md` (the scope executed here), `AMSDP_DR_WORK_03_Deployment_and_Live_Verification_Record_V1.0.md` (the procedure followed), `AMSDP_DR_SCOPE_02_Deployment_and_Live_Verification_Record_V1.0.md` |

---

## 1. What was authorised, and what ran

### 1.1 The five decisions, as approved

| ID | Decision | As approved | Executed |
|---|---|---|---|
| **D-O32-1** | Authorise the deployment and its window — bundle, fast-forward, backup, tags, two rebuilds, API and browser verification | **APPROVED** | Yes — §2, steps 1–12 |
| **D-O32-2** | Two images (`appointment` + `frontend`) rather than nine, on the import-closure proof | **APPROVED** | Yes — exactly two images rebuilt; the other seven containers keep their `StartedAt` from 2026-12-03 (§10) |
| **D-O32-3** | Take a fresh, verified backup although nothing writes | **APPROVED** | Yes — `amsdp_amsdp_20261204-185750.sql.gz`, `gzip -t` and sha256 recorded (§4) |
| **D-O32-4** | Verification depth: API **and** real browser, with screenshots | **APPROVED** | Yes — §7 (176 checks) and §8 (67 checks, 9 screenshots) |
| **D-O32-5** | Confirm the verification's own `request.denied` rows are expected; nothing deletes them afterwards | **APPROVED** | Yes — 62 rows across the verification window, **itemised in §9**; zero non-denial rows written |

Owner's standing instructions, all honoured: verify the five owner artefacts and their hashes first; use the
**verified bundle and fast-forward**, never `git pull`; preserve `.env`, the database revision, all tenant data and
the `db` container; **do not migrate, seed, reset or write** to the application database; **arm the rollback tags
before rebuilding**; stop and roll back on an unexpected database change, owner-file collision, security
regression or failed health check; keep IMPLEMENTED, TESTED, DEPLOYED, VERIFIED and ACCEPTED distinct.

### 1.2 What ran, in the documented order

The twelve gated steps of the readiness assessment §11, all of them:

1. bundle `99d13ab..hackathon-mvp` created on Windows and `git bundle verify`-ed;
2. `scp` to `/tmp/odrw032/`;
3. preserve (five artefacts + `.env` re-hashed) then `git fetch` + assert `FETCH_HEAD` = `061d07f` + `merge --ff-only`;
4. confirm `HEAD`, tracked tree and artefacts;
5. fresh backup, `gzip -t` + sha256;
6. prove no migration (`alembic_version`, zero Alembic paths in the merged range);
7. arm `pre-odrw032` rollback tags for `appointment` and `frontend`;
8. rebuild exactly those two images and `up -d --no-deps`;
9. deployed-code proof: the eight markers plus two controls re-read **inside** the containers;
10. live API verification with real principals (§7);
11. live browser verification with real Chromium and screenshots (§8);
12. this record, the register and the Docs Index.

Every shell script was authored on the workstation, normalised CRLF→LF, `bash -n` syntax-checked, `py_compile`-ed
where it was Python, and `scp`-ed — never pasted through a PowerShell→SSH command line, which mangles quoting.

### 1.3 Nothing outside that scope happened

No migration, no `downgrade`, no seed, no `--reset`, no `DROP`, no schema change. No `.env` edit. No `db`
rebuild, restart, recreate or tag. No `compose down`, no volume removal. No compose-file edit. No change to the
PostgreSQL exposure decision (PO-10). No audit row deleted or rewritten. No queue-action change, no reseeding,
nothing combined with DR-WORK-04. Nothing ACCEPTED.

---

## 2. Git — the transport, the merge, and the owner's artefacts

| Fact | Value |
|---|---|
| Transport | `git bundle` created on Windows for `99d13ab..hackathon-mvp`, `git bundle verify`-ed, `scp`-ed to `/tmp/odrw032/odrw032.bundle` |
| Fetch | `git fetch /tmp/odrw032/odrw032.bundle hackathon-mvp`; `FETCH_HEAD` asserted equal to `061d07f` **before** any merge |
| Merge | `git merge --ff-only FETCH_HEAD` — a fast-forward, no history rewrite, no conflict, no rescoped file |
| Host `HEAD` now | `061d07fe2b6b48b3bb8136b923cb3fbc5e92725f` |
| Host branch | `hackathon-mvp` |
| Tracked modifications | **0** (`git status --porcelain --untracked-files=no` → empty) |
| Untracked | exactly the three owner artefacts — `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/` — never committed, never touched |

**The five owner artefacts, hashed before and after** (final values, read back at the end of the run):

| Path | sha256 | Equals the readiness §4 value |
|---|---|---|
| `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md` | `86303a93863b6f8b45fd66a689cb013e5a9eb123954ae006268a2f34e4850779` | **yes** |
| `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md` | `dad1578769b8fb3e50e2f23b1beca049acf5a538061a44dee2465d30d81a4950` | **yes** |
| `docs/qwaiting/qmatic_onboarding` | `e6366d3bb8360b9a1c70a969ada60c8c30b16c6ce1869ebc0ba152d0f8a01272` | **yes** |
| `docs/qwaiting/qwaiting-dashboard-1.png` | `6d2cf762589da1fa0ef0ac5eccef40e545bc287cd9fea19904c44cae7dd5b086` | **yes** |
| `docs/qwaiting/qwaiting-dashboard-2.png` | `49ff666b284f18d7ade1545c36b840ea90fb6c025c2fe3539fc70bd4e433cda2` | **yes** |

`.env`: **312 bytes**, mtime `2026-12-03 00:32:40 +0600` — byte-identical in size and mtime to the readiness
assessment §4 record, i.e. **not read, not written, not replaced**. No secret was printed anywhere in this phase.

---

## 3. Images — what was rebuilt, and what was armed for rollback

| Service | Rollback tag `pre-odrw032` | Image before (what was running) | Image after `latest` | Rebuilt |
|---|---|---|---|---|
| `appointment` | `sha256:5b5d472570eb12fda2e11880255fd87745645d16fa0a69c0516b2b76e417b2f2` (built 2026-12-03 20:55) | `5b5d472570eb` — the readiness §8 value | `sha256:68bd683d4f31e65f73bd3b9e6c3776be97585beabb10c187e00505dbc8158594` (2026-12-04 18:58:16 +06) | **yes** |
| `frontend` | `sha256:4338b9355c4bef7dc2b86b615f2d1b9f521d5c0a8d9376dbddba27e99aed8ecf` (built 2026-12-03 20:58) | `4338b9355c4b` — the readiness §8 value | `sha256:7d99d16d3d30fbf237ad4bb1566d63f448d6761aab1188d1d95efbc5fa06fa24` (2026-12-04 19:00:19 +06) | **yes** |
| `identity`, `organization`, `patient`, `doctor`, `scheduling`, `queuing`, `audit` | untouched | — | unchanged | **no** (D-O32-2) |
| `db` (`postgres:16-alpine`) | never tagged | — | unchanged | **no** |

Two independent confirmations that the tags are honest:

* `appointment:pre-odrw032` = `5b5d4725…` and `frontend:pre-odrw032` = `4338b935…` are **exactly** the image IDs the
  readiness assessment §8 recorded as running before this deployment. The tag captured the pre-deploy image, not a
  later one.
* For both services, `running = latest` (`latest_matches_running=yes`) — the container is running the image this
  build produced, not a stale layer cache.

Rollback is therefore a single command pair and stays armed:

```
docker tag amsdp-appointment:pre-odrw032 amsdp-appointment:latest && \
docker tag amsdp-frontend:pre-odrw032    amsdp-frontend:latest    && \
docker compose -p amsdp up -d --no-deps appointment frontend
```

**R-1 holds**: `frontend` and `appointment` must always roll back **together** — the rebuilt page calls the scope
response only the rebuilt `appointment` serves.

---

## 4. Backup

| Fact | Value |
|---|---|
| File | `/home/shomonrobie/amsdp-backups/amsdp_amsdp_20261204-185750.sql.gz` |
| Size | **1,787,349 B** (previous: 1,785,942 B — growth consistent with audit rows only) |
| Integrity | `gzip -t` → OK |
| sha256 | `fc9b94e184a6db924efc7731055292841ae719f5c155c02f7bd3a4d06e8d16ee` |
| Taken | 2026-12-04 18:57:50 (+06), **before** the first build (18:58:16) |

No other file was created under `backups/`; the 2026-12-03 backup is preserved beside it.

---

## 5. No migration, and the no-change proof

`alembic_version.version_num` = **`c9a2f4b8d1e7`** before and after — the same revision DR-SCOPE-02, DR-WORK-01,
DR-WORK-03 and the readiness assessment recorded. Confirmed twice: in the merge step and again at the end of the
run. The merged range contains **zero** Alembic paths (`git diff --name-only 99d13ab..061d07f` names no
`alembic/` or `migrations/` path), and `alembic upgrade head` was never run because no Alembic runtime exists in
these images.

Row counts, readiness baseline → end of run (all-tenant totals, read through `psql` on the host):

| Table | Baseline (readiness §7, 2026-12-04) | Final | Delta |
|---|---|---|---|
| `organizations` | 421 | 421 | **0** |
| `branches` | 268 | 268 | **0** |
| `staff_users` | 1,748 | 1,748 | **0** |
| `doctor_branches` | 15 | 15 | **0** |
| `appointments` | 2,384 | 2,384 | **0** |
| `queue_entries` | 51 | 51 | **0** |
| `audit_events` | 20,828 | **20,890** | **+62 — all `request.denied`, itemised in §9** |

A mid-run checkpoint (`post.out`, after the API passes but before the browser passes) read `audit=20884`, i.e.
**+56**; the browser sessions' own refusals supplied the remaining **+6**. Both numbers are consistent with §9 and
neither is quoted from memory.

`non_denial_rows_today=0`: **not one** row of any other action was written today. No business data was created,
updated or deleted by the deployment or by either verification harness. Branch switches today: **0**, so no
session was moved by any verification step.

---


## 6. Deployed-code proof — the markers, read inside the containers

`markers.sh`, run after `up -d --no-deps` completed and both containers reported healthy. Every probe is executed
**inside** the running container, so a healthy container cannot masquerade as a deployed one (readiness §6).

| # | Probe (in the container) | Before | Required | **Read back** | Verdict |
|---|---|---|---|---|---|
| m1 | `appointment`: `grep -c branch_in_organization /app/common/branch_scope.py` | 0 | 2 | **2** | ✅ |
| m2 | `appointment`: `grep -c require_organization_branch /app/common/branch_scope.py` | 0 | 1 | **1** | ✅ |
| m3 | `appointment`: `grep -c scope_kind /app/appt_filters.py` | 0 | 1 | **1** | ✅ |
| m4 | `appointment`: `grep -c scope_kind /app/dashboard.py` | 0 | 3 | **3** | ✅ |
| m5 | `appointment`: `grep -c scope_kind /app/worklist.py` | 0 | 4 | **4** | ✅ |
| m6 | `frontend`: files naming `dashboard-scope` under `/app/.next` | 0 | ≥1 | **3** | ✅ |
| m7 | `frontend`: files naming `defaultBranchScope` under `/app/.next` | 0 | ≥1 | **2** | ✅ |
| m8 | `identity`: `grep -c branch_in_organization /app/common/branch_scope.py` | 0 | **0, unchanged** | **0** | ✅ — the seven un-rebuilt backends were genuinely left alone |
| m9 | `appointment`: `grep -c '"scope": scope_kind' /app/dashboard.py` | 0 | ≥1 | **1** | ✅ the field is published, not merely computed |
| m10 | `appointment`: `grep -c '"scope": scope_kind' /app/worklist.py` | 0 | ≥1 | **2** | ✅ both worklist routes publish it |
| c1 | *control* `appointment`: `grep -c permitted_branches /app/worklist.py` | 3 | 3 | **3** | ✅ the grep reads the file it claims to |
| c2 | *control* `appointment`: `grep -c branch_permitted /app/common/branch_scope.py` | 1 | 1 | **1** | ✅ ditto |

The two controls are the D-W3-F2 rule in action: they must **not** change, and they did not, so an all-zero marker
reading cannot be an artefact of a wrong path. Marker 8 is the negative control for scope: had any other service
been rebuilt, it would have flipped to 2.

---
## 7. Live API verification — 176 checks, 0 failures

`api.py`, run against the live stack over HTTP as **real principals** issued by `identity`. Every expected figure is
read from the deployed database **at run time** with the same read; nothing is hard-coded, so demo-data drift
cannot make the suite pass vacuously.

**Result of the recorded run: `total=176 passed=176 failed=0`** (`PASS 153`, `INFO 23` — the `INFO` rows are
measurements, not assertions), **exit code 0**, log `var/odrw032/evidence/api.out`.

| Group | Rows | What it asserts on the live stack |
|---|---|---|
| **A** | 26 | `/dashboard/today` as `org_admin`: **opens organisation-wide with no branch named**, `scope='organization'`, `scoped_branch_id` empty, the total equals the org-wide SQL, `doctor_scope` is null, the six tiles equal the SQL status histogram, the queue figures equal the queue SQL, and the per-doctor rows sum to the total |
| **B** | 30 | `/worklist/upcoming` as `org_admin` (the 90-day window equals SQL, `by_branch` groups are all organization branches and sum to the window) **and** `/dashboard/today` named for each of the six branch rows in turn — status, branch total = SQL, `scope='branch'`, and `scoped_branch_id` echoing the named branch — closing with B9: the branch defaults **sum** to the organization default (13). The duplicate Uttara row (`907face5…`) is exercised as its own branch |
| **C** | 39 | `/worklist/day` and `/worklist/upcoming` named per branch: status, `day_total` agreeing with that branch's dashboard, `scope='branch'`, **every returned row inside the named branch**, upcoming groups confined to it — then the org-wide day worklist (C7 `day_total` = organization SQL, C8 `scope='organization'`, C9 no `scoped_branch_id`) |
| **D** | 8 | `/dashboard/period` and `/dashboard/audit`: status, and **no `scope` label by design** — asserted as intentional key-absence (D2, D4 are `INFO` key-set measurements) — with the enforcement asserted behaviourally (D2b, D6b) and a named-branch audit read returning only that branch's rows |
| **E** | 21 | **Refusal identity**: foreign branch, unknown branch, a **blank** `branch_id`, and a malformed id — across `/dashboard/today`, `/worklist/day`, `/dashboard/period`, `/dashboard/audit` and `/worklist/upcoming`. The five foreign refusals are byte-identical to each other, the five unknown likewise, foreign and unknown are indistinguishable, blank is answered as omitted (E6 with the echo key normalised; E6a: statuses agree), a malformed id is a 404 and not a 500, a branch-scoped role with a blank branch stays on her own branch — plus the denial accounting itself (E10 one line per row, E10b count = the delta) |
| **F** | 18 | The per-role matrix: single-branch doctor (own scope, own day, `doctor_scope` names only himself, foreign branch → 404), receptionist (**narrowed server-side**, her own branch, foreign branch → 404), multi-branch doctor (his assignments only, opens on his token's branch), assistant (branch-scoped, **not** organisation-wide) |
| **G** | 13 | The boundaries and the earlier packages' regressions: unauthenticated `/dashboard/today` and `/appointments` → **401** (G1, G2); DR-SCOPE-02 — a foreign `branch_id` on the queuing read discloses **no** entries (G3/G3b, status and entry count recorded by G3c), the receptionist's own queue read still 200 (G4); DR-SCOPE-01 — a doctor reading another doctor's day → 404, the same read as `org_admin` → 200 (G5, G6); DR-WORK-01 — a doctor's upcoming groups stay inside his branches (G7); DR-WORK-03 — his overview row count, still read-only (G8, G9); and token stability (G10, G11) |
| **Z** | 21 | The SQL baseline, read at run time: facility day, the six branch rows, the org-wide and per-branch day figures, the status histogram, the 90-day pending window, the queue count, a foreign-organization branch id, the four principals signed in — then the closing reconciliation: audit total before and after, **rows this run added (14)**, denial rows added (14), refusals triggered (14), `Z10c` a full itemisation covering every denial row the run added, and `Z11` the day's action histogram |
| **total** | **176** | `PASS 153` + `INFO 23`; the 23 `INFO` rows are measurements, not assertions |


### 7.1 What the API run can and cannot prove

* The dashboard **tiles are the org-wide figures**: today the organization holds **13** appointments
  (`BOOKED 8`, `AWAITING_CONFIRMATION 3`, `CONFIRMED 2`), so the scheduled tile is **11** and the confirmed tile
  is **2** — asserted equal to SQL, not to a literal.
* The queue panels prove **equality-with-zero only**: there are **0** queue entries today in any organization
  (re-confirmed at the end of the run). This is readiness risk **R-3**, disclosed **before** the run; a non-zero
  queue figure is **not** verified live and is not claimed.
* A foreign `branch_id` on the queuing read is **not** a 404 — `/queue` filters on `organization_id` first and then
  narrows to the reachable branches, so a foreign name yields **200 with zero entries**. The property asserted is
  therefore **"no foreign data disclosed"**, not a status code. Asserting the status would have encoded a false
  specification into the harness, so G3 was rewritten to the true one.
* Scope labels exist **only** on `/dashboard/today`, `/worklist/day` and `/worklist/upcoming`.
  `/dashboard/period` and `/dashboard/audit` **enforce** the scope without labelling it; the suite asserts the
  enforcement and treats the missing label as intended.
* One principal could not be exercised with the demo password: the seeded assistant account is not reachable for a
  direct login (`SKIP`, recorded as `INFO`), so the assistant is instead asserted through the staff row the tenant
  actually holds. Anything the harness could not run is reported as `SKIP`, never as a pass.

### 7.2 Harness defects found and corrected before the run counted

Eight corrections were needed to the harness. Each was a **harness** bug, not a product defect — recorded because a
harness that silently asserts the wrong thing is worse than no harness (`.clinerules` §7):

1. the daily-status SQL grouped by position `1` over a concatenated string, collapsing every status into one
   bucket; rewritten to group by `status`;
2. a check read `totals.today`, a key the payload does not have — the real key is `today_total`;
3. `by_branch` was treated as a mapping on `/worklist/upcoming`; it is a **list of group objects**, so the check
   now indexes by `branch_id` and sums `count`;
4. `/dashboard/period` and `/dashboard/audit` were asserted to publish a `scope` label they do not publish by
   design; replaced with behavioural assertions (D2, D2b, D4, D6, D6b);
5. the doctor→branch join used `staff_users.id` instead of `staff_users.doctor_id`;
6. **E6** compared a deliberately blank `branch_id` request with an omitted one byte-for-byte, including the
   request echo of `branch_id` (`""` vs `null`); the echoed key is now stripped and everything else compared, with
   **E6a** asserting the two statuses agree;
7. **G3** expected a 404 for a foreign branch on the queue read (§7.1); rewritten to assert zero entries and no
   foreign `organization_id`;
8. **E10**'s `string_agg(… || reason …)` returned an empty string, so the itemisation printed nothing; rewritten as
   one line per row with `coalesce`, plus **E10b** (count equals the run's denial delta) and **Z10c** (a full
   itemisation at the end of the run covering the three refusals triggered *after* the E-section listing).

Because the harness changed, it was re-run from scratch after each correction; the recorded run is the final one,
whose `Z9` reconciliation asserts that the itemised rows are **exactly** that run's denial delta and nothing else.

---

## 8. Live browser verification — 67 checks, 0 failures, 9 screenshots

`ui.py` drives **real Chromium** (Playwright) against `http://192.168.68.108:3100`, signing in through the real
login form as each real principal. It reads no expected figure of its own: `ui.sh` computes every tile and window
from the deployed database and passes them in.

**Result of the recorded run: `passed=67 failed=0`**, **exit code 0**, log `var/odrw032/ui.out`.

| Session | What a human would see on the screen, and what was asserted |
|---|---|
| **U1 — `org_admin`, organisation-wide** | The dashboard opens on **"All branches"**, the scope line reads **"Organisation-wide (all branches) · 6 Branches"**, the selector offers *All branches* plus all six branch names, the six tiles equal the organization's own figures (**11 / 0 / 0 / 0 / 0 / 0 · total 13**), the upcoming windows are organisation-wide (polled for up to 8 s rather than sampled once), no alert is shown, and the day shown is the facility day |
| **U2 — `org_admin`, one branch, then another** | Choosing a branch names it in the scope line, moves the selector, and **moves all six tiles** to that branch's figures; clicking the **Booked** tile opens that branch's list with the right row count and total; switching to a second branch moves the tiles **and the already-open list** with it, and the scope line follows |
| **U3 — `org_admin` with a foreign branch planted in `sessionStorage`** | The page still opens organisation-wide, the figures are still the organization's, **no** error is shown for the ignored value, and the header picker never offers the foreign branch — a stale or hostile client-side value cannot widen or move the scope |
| **U4 — `receptionist`, with and without a planted foreign branch** | By default she is on **her own branch** with her branch's figures, and her selector offers **only** her branch. With a foreign branch planted she gets a **non-disclosing error instead of figures**: no tile, no scope line claiming a scope she was not given, the same refusal text an unknown branch produces. Clearing the stale value returns her to her branch and her figures |
| **U5 — `doctor` (single branch)** | The scope line names his assigned branch, presents **no wider scope**, the selector holds exactly that branch, there is no *All branches* choice and **no branch picker at all** for a single-branch role, and the tiles and windows are that branch's |
| **U6 — branch admin** | The same confinement as the doctor, asserted independently for the branch-admin principal |
| **U7 — the `/worklist/branches` overview** | The heading is shown, the page lists **every** organization branch, a totals row is shown, and its today / booked / checked-in / waiting totals and its 7/30/90-day windows **agree with the dashboard** |

### 8.1 Screenshots — and a hash that is itself evidence

| # | File (`var/odrw032/evidence/shots/`) | sha256 |
|---|---|---|
| 01 | `01_org_wide_dashboard.png` | `3157f5bc78b5da7b56b1fc9afafda2f6e8e750aea2aab42d2955f72e68169488` |
| 02 | `02_branch_specific_dashboard.png` | `0c719ad76a9cdc5cfc9b2e87e817e488e73f54e68f6886f86bca3d901153d3ec` |
| 03 | `03_second_branch_dashboard.png` | `44e2537300c8ce774059ea38564c6c6dc293c2694a76529d53a8dc95f502ee86` |
| 04 | `04_org_wide_with_planted_branch.png` | `3157f5bc78b5da7b56b1fc9afafda2f6e8e750aea2aab42d2955f72e68169488` |
| 05 | `05_receptionist_refused_foreign.png` | `f64e9531536f825ae9a7d16e13dabb52095d1e12028b57fa7b7ee24ceafb8999` |
| 06 | `06_doctor_unchanged.png` | `5f10bb3b998547269adc1957db75e76f752f89db40b4ea29c28450c5839fcfb4` |
| 07 | `07_branch_admin.png` | `416c575b4645c8d23b69ae72319dc28d250319bcb3f52123a9e7fe3a9b16ea4f` |
| 08 | `08_assistant.png` | `d9b62efdb01ed95b84ec1bed5c479452fec13d3335afa936070de6c5382c55bc` |
| 09 | `09_branch_overview.png` | `049a7cb4e5cfb0a31cd8ef590b8307f19833da053ec8d84b53a5d36936c08ae9` |

**01 and 04 have the identical sha256.** That is the pixel-level form of the U3 result: planting a foreign branch in
the client changed **not one pixel** of the organisation-wide dashboard, because scope is decided on the server.

Screenshot 01 visibly shows *Branch: All branches*, *Scope: Organisation-wide (all branches) · 6 Branches*, tiles
`11 / 0 / 0 / 0 / 0 / 0`, upcoming `134 / 134 / 134`, and a pending-by-branch listing across four branches.
Screenshot 05 visibly shows the receptionist's *Branch: Main Branch* with a non-disclosing error where the figures
would be — no tiles, no scope line.

### 8.2 Three harness corrections the browser pass needed

1. `PAGE_SELECT = "select[aria-label=Branch]"` matched **two** elements — the header picker in AppShell *and* the
   dashboard's own selector. Scoped to `main select[aria-label=Branch]`, so the assertion is about the page control
   it names.
2. The **expected** upcoming figures for a staff row that carries a `doctor_id` were branch-wide, but the server
   narrows such a row to that doctor. The expectation was wrong, not the product; `ui.sh` now derives expectations
   by **the same rule the server uses** (a `link()` helper applies `staff_users.doctor_id` to the branch figures).
3. The "upcoming windows" assertion sampled the rendered page **once** and could race the fetch. It now polls up to
   8 × 1 s and prints the rendered text on failure, so a failure message is diagnostic instead of a bare boolean.

One earlier `ui.sh` run aborted with a locator exception before counting any check; that run proves nothing and is
not reported as a pass. The recorded run is the third, clean one: **67/67, exit 0**.

---

## 9. The audit delta, itemised (D-O32-5)

`audit_events` grew from **20,828** to **20,890** — **+62 rows**, and **every one of them is `request.denied`**.
`non_denial_rows_today = 0`: no other action was written all day. Nothing was deleted, rewritten or "tidied"
(`.clinerules` §3 — the trail is append-only, and denials are recorded rather than swallowed). For context, this
database has accumulated **7,367** `request.denied` rows over its lifetime; today's 68 (62 from this deployment plus
6 pre-existing) are a normal fraction of that, and none of them suppresses an event.

Today's denial rows, grouped, in UTC (the deployment ran 12:57–13:20 UTC):

| Service | Actor role | Target | Reason | Rows | First → last | Cause |
|---|---|---|---|---|---|---|
| appointment | `org_admin` | `GET /api/v1/dashboard/today` | `denied status=404` | 12 | 13:04:45 → 13:08:02 | **3 per API pass × 4 passes** — a foreign branch (E1), an unknown branch (E2) and a blank `branch_id` (E6) |
| appointment | `org_admin` | `GET /api/v1/dashboard/period` | `denied status=404` | 8 | 13:04:45 → 13:08:02 | **2 per pass × 4** — foreign and unknown on the period read |
| appointment | `org_admin` | `GET /api/v1/dashboard/audit` | `denied status=404` | 8 | 13:04:45 → 13:08:02 | **2 per pass × 4** — the same pair on the audit read |
| appointment | `org_admin` | `GET /api/v1/worklist/day` | `denied status=404` | 8 | 13:04:45 → 13:08:02 | **2 per pass × 4** — the same pair on the day worklist |
| appointment | `org_admin` | `GET /api/v1/worklist/upcoming` | `denied status=404` | 8 | 13:04:46 → 13:08:02 | **2 per pass × 4** — the same pair on the upcoming worklist |
| appointment | `doctor` | `GET /api/v1/dashboard/today` | `denied status=404` | 4 | 13:04:47 → 13:08:03 | **1 per pass × 4** — a single-branch doctor naming a foreign branch |
| appointment | `doctor` | `GET /api/v1/worklist/day` | `denied status=404` | 4 | 13:04:51 → 13:08:05 | **1 per pass × 4** — the same, on the day worklist |
| appointment | `receptionist` | `GET /api/v1/dashboard/today` | `denied status=404` | 7 | 13:04:48 → 13:13:50 | **4 from the API passes + 3 from the browser pass U4** (planted `sessionStorage` value) — the later timestamps are the browser's |
| appointment | `receptionist` | `GET /api/v1/worklist/upcoming` | `denied status=404` | 3 | 13:10:31 → 13:13:50 | **browser-only** (U4, on the upcoming panel) — all three after 13:10, in the browser window |
| **subtotal — this deployment's verification** | | | | **62** | 13:04:45 → 13:13:50 | |
| appointment | `doctor` | `PATCH /api/v1/appointments/{redacted}/status` | `denied status=403` | 1 | 09:53:55 | **pre-existing** — the readiness phase's own probe, counted in the 20,822 → 20,828 baseline |
| organization | `doctor` | `GET /api/v1/branches/{demo-br-002,003,004,hq}/{facility,{redacted}}/facility` | `denied status=404` | 5 | 09:53:23 | **pre-existing** — the same phase |
| **subtotal — pre-existing today** | | | | **6** | | |
| **total today** | | | | **68** | | |

The arithmetic closes exactly, and each step of it is read from a file rather than asserted: **one API pass issues exactly
14 refusals** (`Z9` — "rows this run added: 14", `Z10` all of them denials, `Z10b` 14 refusals triggered, `Z10c` the
itemisation covering all 14); the four recorded passes therefore account for **56** = `20,884 − 20,828`, which is
exactly the delta the mid-run `post.out` measurement showed; the browser passes then added **6** (U4's planted-value
refusals on `/dashboard/today` × 3 and on `/worklist/upcoming` × 3) taking the total to **62** = `20,890 − 20,828`.
Today's 68 rows are those 62 plus the **6 pre-existing** readiness-phase probes at 09:53, so `68 − 6 = 62`. The
recorded run's own reconciliation (`E10`/`E10b`/`Z9`/`Z10c`) asserts the identity from *inside* the harness: the
itemised rows are **exactly** that run's denial delta, one row per refusal, and no refusal went unrecorded.

Every row is a refusal the Product Owner authorised in **D-O32-5**. None discloses data: each is the non-disclosing
`404` the product is designed to return for a scope the principal may not reach (`receptionist`/`doctor`), or the
byte-identical refusal pattern the harness deliberately provoked as `org_admin` to prove that foreign and unknown
branches are indistinguishable.

---

## 10. Health, containers, and what is running now

Read back at the end of the run (`/tmp/odrw032/final.out`, `var/odrw032/evidence/post.out`).

| Service | Image | Restarts | StartedAt (UTC) | Health |
|---|---|---|---|---|
| `identity` | `amsdp-identity` | **0** | 2026-12-03T15:00:06.659867362Z | healthy |
| `organization` | `amsdp-organization` | **0** | 2026-12-03T15:00:06.750716972Z | healthy |
| `patient` | `amsdp-patient` | **0** | 2026-12-03T15:00:06.639704399Z | healthy |
| `doctor` | `amsdp-doctor` | **0** | 2026-12-03T15:00:06.650222699Z | healthy |
| `scheduling` | `amsdp-scheduling` | **0** | 2026-12-03T15:00:06.636373448Z | healthy |
| **`appointment`** | `amsdp-appointment` | **0** | **2026-12-04T13:01:25.230836081Z** | healthy |
| `queuing` | `amsdp-queuing` | **0** | 2026-12-03T15:00:06.6855387Z | healthy |
| `audit` | `amsdp-audit` | **0** | 2026-12-03T15:00:06.663111359Z | healthy |
| **`frontend`** | `amsdp-frontend` | **0** | **2026-12-04T13:01:25.229028246Z** | healthy |
| **`db`** | `postgres:16-alpine` | **0** | **2026-12-03T09:01:15.840086713Z** — *unchanged* | healthy |

The seven un-rebuilt backends carry the **same** `StartedAt` as before the deployment (2026-12-03T15:00:06Z): they
were not restarted, let alone recreated. `db` has not restarted in 28 hours.

| Probe | Result |
|---|---|
| `/health` on 8110, 8111, 8112, 8113, 8114, 8115, 8116, 8117 | **200** × 8 |
| `/health/ready` on `appointment` (8115) | **200** |
| frontend `http://…:3100/` | **200** |
| frontend `http://…:3100/dashboard` | **200** |
| frontend `/login` | 404 — **not a defect**: the login form is served at `/`, and `/login` is not a route in this app. The probe was mis-named, and the browser pass signs in through `/` (U1–U7 all reach it) |

Log scan of the rebuilt services (last 200 / 120 lines, `grep -Ei 'traceback|error|exception|migrat|seed'`):
**no traceback, no exception, no migration or seed activity** in either container — both scans return zero matches.
Disk: `938G` total, `435G` used, **`456G` free (49 %)** on `/`, ample for the images and the new backup.

---

## 11. The evidence standard — what is claimed, and what is not

`.clinerules` §7: IMPLEMENTED = code exists and is reachable; TESTED = named tests pass in this tree; VERIFIED = a
second, independent artefact confirms it; ACCEPTED = the Product Owner has signed it. A green suite does not make
something VERIFIED, and documentation does not prove implementation.

| Status | Object | Evidence |
|---|---|---|
| **IMPLEMENTED** | O-DRW03-2 at `061d07f` — org-wide default, gated selector, labelled scope, tenant boundary | merged onto the host and running in the rebuilt containers (markers m1–m10, §6) |
| **TESTED** | the package's own suites (511-line backend module, 206-line frontend module); 116 passed on `amsdp_test` on 2026-12-04 | recorded in the implementation record; **not re-run in this window** (readiness §12 notes it as optional and adds nothing) |
| **DEPLOYED** | `appointment` and `frontend` rebuilt from `061d07f` and serving traffic | §3 image IDs (`latest` = running), markers flipped from the `99d13ab` column to the `061d07f` column, `StartedAt` 2026-12-04T13:01:25Z |
| **VERIFIED** | the live behaviour: scope semantics, refusals, per-role matrix, rendering | **two independent artefacts**: `api.py` 176/176 over HTTP against the live stack (§7) and `ui.py` 67/67 in real Chromium with 9 screenshots (§8), plus SQL read-backs (§5, §9) and container inspection (§10) |
| **VERIFIED (negative)** | the un-rebuilt services were not touched | marker m8 = 0, seven `StartedAt` values unchanged, image list unchanged (§6, §10) |
| **NOT VERIFIED** | queue panels against non-zero data | 0 queue entries today (R-3); the check proves equality-with-zero only (§7.1) |
| **NOT VERIFIED** | the assistant's own login | no reachable assistant credential in the demo tenant; recorded as `SKIP`/`INFO`, and the assistant is verified through the staff row the tenant holds (§7.1) |
| **NOT RE-RUN** | the five-module PostgreSQL batch on `amsdp_test` | not re-run by decision (readiness §12); nothing in the deployment changes the tree it tested |
| **NOT CLAIMED** | Q-3 non-doctor multi-branch, O-DRW03-1 branch-switch reason, Q-5 travel/conflict | out of scope by instruction; untouched |
| **ACCEPTED** | — | **nothing.** Acceptance is the Product Owner's act, and this record does not anticipate it |

Every number in §5, §7, §8, §9 and §10 was read from the deployed system **during this run**. Nothing is quoted
from memory, from the readiness assessment, or from an earlier deployment.

---

## 12. Deviations and disclosures

| # | Item | Handling |
|---|---|---|
| 1 | The frontend JSX for the dashboard had **never been machine-compiled on this workstation** (R-6) | It compiled inside the image build (`npm run build`, which runs **before** `up -d --no-deps`); the browser pass then saw it rendered. Both are now evidence, not an assumption |
| 2 | The API harness needed **eight** corrections and the browser harness **three** (§7.2, §8.2) | All were harness defects, corrected and re-run; the recorded runs are the final, clean ones. Reported rather than quietly fixed, because a harness asserting the wrong thing is a silent liability |
| 3 | An earlier `ui.sh` run aborted before counting any check | Not counted, not reported as a pass |
| 4 | `/login` returns 404 | The probe name was wrong, not the app: the login form is at `/`. Disclosed in §10 rather than dropped from the output |
| 5 | A foreign `branch_id` on `/queue` yields 200 with zero entries, not 404 | The harness now asserts **no disclosure** instead of a status code (§7.1). The product's behaviour is unchanged and correct |
| 6 | `/dashboard/period` and `/dashboard/audit` publish no `scope` label | By design; the suite asserts enforcement plus the label's absence, and the absence is documented rather than treated as a gap |
| 7 | The demo organization has **six** branch rows, one a duplicate Uttara row (R-2) | Disclosed, not fixed; the scope line says "6 Branches" and the screenshots show it |
| 8 | 62 `request.denied` rows now sit in the append-only trail | Authorised by **D-O32-5**, itemised in §9, and **retained** — nothing was deleted or suppressed |
| 9 | `git status` shows three untracked owner artefacts on the host | Never committed, never modified — exactly as before the deployment (§2) |
| 10 | The `var/odrw032/` evidence tree is **gitignored** (`.gitignore` line 50) and so is **not** in the commit that publishes this record | Preserved on the workstation and on the host's `/tmp/odrw032/`, and itemised in §15 so a reviewer can re-run the harnesses rather than trust a summary. Disclosed so that no reader concludes the raw logs are in the repository: the durable artefacts are this record, register §82 and the Docs Index revision |

---

## 13. Governance and skill compliance (`.clinerules` §6)

**Documents read and applied** (per §4 routing and the Docs Index): `AMSDP_O_DRW03_2_Deployment_Readiness_Assessment_V1.0.md`
(the scope executed), `AMSDP_DR_WORK_03_Deployment_and_Live_Verification_Record_V1.0.md` (the procedure),
`AMSDP_DR_SCOPE_02_Deployment_and_Live_Verification_Record_V1.0.md`, and `.clinerules` §3, §7, §9, §11, §12, §13,
§14 together with the business rules for the tenant boundary and denial semantics.

**Skills: none installed.** Verified as before: there is no `.clinerules/skills/`, `.claude/skills/` or repo
`skills/` directory in this workspace, so no skill was used and none is claimed. The governance documents above are
the substitute, exactly as `.clinerules` §5 requires.

| Requirement | How it was met |
|---|---|
| §3 secrets never logged | the demo password is read from the gitignored `.env` inside the harness and never printed; no token, DSN or key appears in any output copied into this record |
| §3 server-side enforcement; 404 not 403 | §7 E-section: foreign and unknown branches give **byte-identical 404s**; nothing discloses existence with a 403 |
| §3 tenant key is `organization_id` | C-section: no foreign branch in the permitted set, no foreign `organization_id` in any returned row; no second tenant column introduced |
| §3 append-only audit; denials recorded | §9: +62 rows, all `request.denied`, none deleted; `non_denial_rows_today = 0` |
| §3 forward-only idempotent migrations | no schema change exists in this package; `alembic_version` unchanged at `c9a2f4b8d1e7` (§5) |
| §3 no unverified capability claimed | §11 separates IMPLEMENTED / TESTED / DEPLOYED / VERIFIED / NOT VERIFIED / ACCEPTED and names the three things **not** verified |
| §9 execution boundaries | every host action was a documented, authorised step; no destructive Git command, no `compose down`, no volume operation, no test suite pointed at `amsdp` |
| §11 documentation placement | this record is written to `docs/deployment/` — the subject folder for a deployment record — and indexed in `AMSDP_Docs_Index_V1.0.md`; no owner-controlled document was modified |
| §12 read before acting | the readiness assessment and the two predecessor records were read **before** any host command, and figures were quoted from files opened in this session |
| §13 database access | every database read went through `docker compose exec db psql` on the Ubuntu host; `127.0.0.1:5433` on Windows was never treated as evidence; nothing was migrated, seeded or reset |
| §14 git authority | the host merge was a fast-forward from a verified bundle; this phase commits **only** this record, in its own focused commit |

**Honest limits of this section:** no skill was available to load, so this is governance-document compliance and not
skill compliance; and the suites named under TESTED were not re-run in this window by decision — they are reported,
not re-executed.

---

## 14. Rollback — armed, and how to use it

Nothing in this run gave a reason to roll back: every invariant held (§5, §9, §10) and both verification harnesses
passed clean. The escape hatch stays armed:

```
docker tag amsdp-appointment:pre-odrw032 amsdp-appointment:latest && \
docker tag amsdp-frontend:pre-odrw032    amsdp-frontend:latest    && \
docker compose -p amsdp up -d --no-deps appointment frontend
```

**Roll both back together** (R-1): the rebuilt page calls the scope response only the rebuilt `appointment` serves.
`db` is not part of any rollback — no data was written by the deployment, so no data needs restoring; the backup of
§4 exists for the append-only audit rows, which are **retained rather than reverted** (§3).

---

## 15. Where this is recorded

| Artefact | Location |
|---|---|
| This record | `docs/deployment/AMSDP_O_DRW03_2_Deployment_and_Live_Verification_Record_V1.0.md` |
| Work-package register entry | `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§82** |
| Docs Index entry | `docs/governance/AMSDP_Docs_Index_V1.0.md` |
| Readiness assessment it executed | `docs/deployment/AMSDP_O_DRW03_2_Deployment_Readiness_Assessment_V1.0.md` |
| Implementation record | `docs/implementation/AMSDP_DR_WORK_03_Org_Wide_Dashboard_and_Test_Contract_Corrections_V1.0.md` |
| Raw harness logs | `var/odrw032/evidence/api.out`, `var/odrw032/evidence/ui.out`, `var/odrw032/evidence/post.out`, `var/odrw032/evidence/final.out`, `var/odrw032/evidence/markers.out` — copied back from the host's `/tmp/odrw032/` and re-read on the workstation |
| Screenshots | `var/odrw032/evidence/shots/01…09_*.png` (§8.1) — **all nine re-hashed on the workstation** and identical to the values in §8.1 |
| Harness sources (reproducible) | `var/odrw032/{api.py,ui.py,ui.sh,markers.sh,post.sh,final.sh,health.sh,logs.sh,q.sql,results.sh,groups.sh}` |

**Committed, and preserved-but-not-committed.** This record, register **§82** and Docs Index **Revision 124** were
published in **`c593669`** (3 files, **+665/−0**, pushed `061d07f..c593669`) under `.clinerules` §14, and the commit
that records that SHA carries nothing but the sentence you are reading and its two equivalents. The `var/odrw032/`
tree named in the last three rows is **not** committed: it sits under the gitignored `var/` (`.gitignore` line 50)
and stays a scratch tree on the workstation and on the host, so this record — not a log excerpt — is what a reader is
asked to trust, and every figure in it is traceable to a named file or command.

**Status of the package, stated once more:** O-DRW03-2 is **IMPLEMENTED, TESTED, DEPLOYED and VERIFIED**. It is
**not ACCEPTED** — that word belongs to the Product Owner, and no part of this record presumes it.

