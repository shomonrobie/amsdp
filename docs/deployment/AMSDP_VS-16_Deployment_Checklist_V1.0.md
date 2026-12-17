# AMSDP — VS-16 — Deployment Checklist (V1.0)

| | |
|---|---|
| **Document** | `docs/deployment/AMSDP_VS-16_Deployment_Checklist_V1.0.md` |
| **Version / date** | 1.0 · 2026-12-17 |
| **Work package** | **VS-16** — release, deployment, monitoring, rollback and Product Owner acceptance (**preparation only**) |
| **Authorisation** | `AMSDP-PO-STANDING-VS05-16-AUTH-01`; `.clinerules` §15 (standing routine deployment authority, §15.3 reserved acts, §15.4 A–F); Task List §VS-16 P4/P8 |
| **Author** | Cline (agent), on the Windows development workstation |
| **Status** | **PREPARED — NOT EXECUTED.** Nothing was fetched, fast-forwarded, rebuilt, restarted, migrated or changed on the Ubuntu host to produce this document. |
| **Blocking decisions** | Every `D-1.a` … `D-1.i` in `docs/plan/AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0.md`; **`D-2`** (window, backup, rollback demonstration) |
| **PO answers (2026-12-17)** | `D-1.a`–`D-1.e` **APPROVED** · `D-1.f` **HOLD** · `D-1.g`–`D-1.i` **APPROVED but unreachable** · `D-2` **NOT SCHEDULED** · `D-3` approved and implemented · `D-4` deferred. **Nothing in this checklist is runnable today** — see §11 |

---

## §1 — What this is, and when it may be run

The executable form of `.clinerules` §15.4 A–F for releasing the published tree to the Ubuntu development/demo
host. It **stops at the first gate whose decision has no recorded answer**; nothing below is a standing
invitation.

| Gate | State at preparation | What it must say before §4 can run |
|---|---|---|
| `GATE-DEPLOY` (`.clinerules` §15) | standing, for *routine* deployment | nothing — it covers the rebuild/restart, not the schema |
| **`D-1.a` … `D-1.i`** | **unanswered** | a per-migration answer (checklist §6.2 runs only the approved ones) |
| **`D-2`** | **unanswered** | the window and the confirmation that the backup (§5) and the rollback demonstration (`AMSDP_VS-16_Rollback_Procedure_V1.0.md`) are to be performed |
| `GATE-PROTECTED-FE` (`D-3`) | open | not required for this checklist — the protected files are untouched by the candidate |
| `GATE-PO-ACCEPT` (`D-4`) | open | needed only after the evidence exists |

The candidate revision is **whatever `git ls-remote origin hackathon-mvp` answers on the day of the deployment**.
At preparation time that was `f1c55997bd1561b2ccc0c4efb3882d56d65cfd77`; this preparation work package publishes a
further commit before any deployment, so the SHA is read again in Step A and written into every `CANDIDATE`
slot below. **No SHA is carried forward from this document.**

---

## §2 — Verified state at preparation (read-only, 2026-12-17)

| Fact | Value | How it was read |
|---|---|---|
| Windows HEAD / `origin/hackathon-mvp` | `f1c55997bd1561b2ccc0c4efb3882d56d65cfd77` both | `git rev-parse HEAD`; `git ls-remote origin hackathon-mvp` |
| Windows working tree | two pre-existing untracked entries (`_tools/wpa1_routes.tsv`, a stray PowerShell-fragment-named file) — **not ours, not committed** | `git status --porcelain` |
| Host HEAD | `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` on `hackathon-mvp` | `git rev-parse HEAD`, `git branch --show-current` over SSH |
| Host ↔ candidate | **68 commits behind**, `90a081fb` is an **ancestor** of the candidate (`git merge-base --is-ancestor` exit **0**) → **fast-forward only**, no divergence | host `rev-parse` + local `merge-base`/`rev-list --count` |
| Host has the candidate object? | **No** (`git cat-file -e <CANDIDATE>^{commit}` → not found) — the host must `git fetch` first (`.clinerules` §15.2 item 2) | ssh read |
| Host working tree | **zero tracked modifications**; three untracked host-only paths still present: `docs/deployment/AMSDP_O1_Persistent_Netfilter_Recovery_Proposal_V1.0.md`, `docs/deployment/AMSDP_Readiness_Recovery_and_Authorised_Migration_Run_V1.0.md`, `docs/qwaiting/` | `git status --porcelain` over SSH |
| Services | **10 / 10 `Up (healthy)`** — `db`, `identity`, `organization`, `patient`, `doctor`, `scheduling`, `appointment`, `queuing`, `audit`, `frontend` | `docker ps --filter label=com.docker.compose.project=amsdp` |
| Host database `amsdp` revision | **`d1a4c7e92b38`** | `select version_num from alembic_version` in `db` |
| Business-record baseline | `organizations=422`, `branches=268`, `staff_users=1749`, `doctors=605`, `patients=2994`, `appointments=2407`, `queue_entries=49`, `audit_events=21310` | one `select … count(*)` per table (read-only; evidence file `var/vs16_host_counts_baseline.txt` on the workstation) |
| Images the candidate affects | **all eight backend images** — `backend/common/**` changed since `90a081fb` (18 files, including `log_redaction.py`) — **and** `frontend` (VS-14 pages, CSS, `i18n.js`) | `git diff --name-only 90a081fb..HEAD -- backend/common frontend` |

The migration review is a separate document
(`docs/plan/AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0.md`); its §2 holds the
read-only pre-apply queries (including the duplicate-active-queue-entry check that is the one query able to stop
a migration).

---

## §3 — Record to fill in as you go

| Slot | Value |
|---|---|
| Date / operator | 2026-12-17 · Cline (agent), operator under `AMSDP-PO-DEPLOY-EXECUTE-2026-12-17-01` |
| `CANDIDATE` (SHA from Step A) | `8c3ed174757c1fccbc0025d109e208b76deed099` — delivered as the verified bundle `var/amsdp_release_8c3ed17.bundle` (2,276,570 B, SHA-256 `c5055e25…dca014d`), per §12 row B3 |
| `HOST_BEFORE` (SHA from Step B) | `90a081fb171e0d5bf826dc6b1bf767b2506e1b1d` |
| Backup file, size, SHA-256 | `backups/amsdp_amsdp_20261217-220212.sql.gz` · 1,829,848 B · `e170ac9a7d6fb38db755dabfa407da30a1fd0a9a7d9650db25003a408fa2e565` |
| Migrations approved and applied (`D-1.x` list) | `D-1.a` … `D-1.i` — all nine applied, one revision at a time |
| `alembic_version` before → after | `d1a4c7e92b38` → `a7c4f1e93b58` (35 → 46 tables) |
| Images rebuilt | nine: appointment, audit, doctor, frontend, identity, organization, patient, queuing, scheduling (`db` **not** rebuilt) |
| Evidence file names written | `docs/deployment/AMSDP_Release_8c3ed17_Ubuntu_Deployment_Execution_Record_V1.0.md`; host backup above; off-host copy `var/amsdp_amsdp_20261217-220212.sql.gz` (gitignored) |

*Filled in during the 2026-12-17 window — see §13 for the outcome.*

---

## §4 — Step A — verify the source (`.clinerules` §15.4 A)

| # | Command (Windows, `E:\amsdp`) | Expected |
|---|---|---|
| A1 | `git rev-parse --show-toplevel; git branch --show-current` | `E:/amsdp`; `hackathon-mvp` |
| A2 | `git status --porcelain` | only the two pre-existing untracked entries; **no** tracked modification. Anything else → **stop** |
| A3 | `git fetch origin` | exit 0 |
| A4 | `git ls-remote origin hackathon-mvp` | `<CANDIDATE>  refs/heads/hackathon-mvp` |
| A5 | `git rev-parse HEAD` | equals `<CANDIDATE>`; if not, **stop** — do not deploy an unpublished tree (§14.1) |
| A6 | `git log -1 --format='%H %s' <CANDIDATE>` | the release commit of this work package |

---

## §5 — Step B — inspect and preserve the host (`.clinerules` §15.4 B)

All commands on the Ubuntu host, `cd /home/shomonrobie/amsdp`.

| # | Command | Expected / stop condition |
|---|---|---|
| B1 | `git rev-parse HEAD; git branch --show-current` | `90a081fb…` (or the `HOST_BEFORE` this checklist records); `hackathon-mvp`. A different branch → **stop** |
| B2 | `git status --porcelain` | **no tracked change**; exactly the three untracked host-only paths of §2. Any tracked change → **stop** and report — never `reset --hard`, never `clean -fd` |
| B3 | `git fetch origin hackathon-mvp` | exit 0 (this is the authorised fetch of §15.2 item 2; it updates remote-tracking refs only) |
| B4 | `git merge-base --is-ancestor HEAD <CANDIDATE>; echo $?` | `0` — fast-forward is possible. Non-zero → **stop**: the host has diverged |
| B5 | `git rev-list --count HEAD..<CANDIDATE>` | `68` at preparation; a different number is **not** a failure by itself — record it |
| B6 | `docker ps --filter label=com.docker.compose.project=amsdp --format '{{.Names}} {{.Status}}'` | 10 lines, `(healthy)`; record the `Up …` ages |
| B7 | `docker inspect --format '{{.RestartCount}}' amsdp-<service>-1` (×10) | record as the **pre-deployment restart baseline** |
| B8 | `docker compose -p amsdp exec -T db psql -U amsdp -d amsdp -t -A -c "select version_num from alembic_version" < /dev/null` | `d1a4c7e92b38` (or the value this checklist records) |
| B9 | the §2 baseline count query, re-run | must equal the §2 figures; any drift is recorded before it is explained |
| B10 | `git merge --ff-only <CANDIDATE>` | **only after `D-1`/`D-2` are answered and §6 (backup) has passed**. Fast-forward to `<CANDIDATE>`; then `git rev-parse HEAD` = `<CANDIDATE>` |

> The `< /dev/null` on every `docker compose exec … psql` call is not cosmetic: without it `psql` reads the
> remainder of a piped script from stdin.

> **Transport amendment (2026-12-17, §12 below).** Row **B3** cannot run on the host as written: the host has no
> GitHub credential (`git fetch origin` → `Permission denied (publickey)`), so the candidate is delivered as a
> verified Git bundle over the existing SSH path instead. The sequence is in the readiness report §G.3 — `scp` the
> bundle, `sha256sum`, `git bundle verify`, `git fetch /tmp/<bundle> hackathon-mvp` (lands in `FETCH_HEAD`), then
> **B4** `merge-base --is-ancestor` and **B10** `merge --ff-only` exactly as written. **B3's replacement does not
> change B4 or B10.** §11's `HOLD` disposition for `D-1.f` is likewise superseded by §12.

---

## §6 — Step C — back up, verify, then deploy (`.clinerules` §15.4 C–D)

**§6.1 Backup — the gate.** The full procedure and evidence requirements are in
`docs/deployment/AMSDP_VS-16_Backup_Verification_and_Evidence_Requirements_V1.0.md`. In short:
`_tools/pg_backup.sh` on the host → record the file name, size and SHA-256 → `gzip -t` → decompress and confirm
the `PostgreSQL database dump complete` marker, a table count, and `COPY` blocks for `organizations`,
`appointments`, `patients`, `staff_users`, `branches` → keep the archive outside the Git working tree, and take
an off-host copy. **If any verification step fails, do not deploy** (§15.4 C).

**§6.2 Migrations — only the approved revisions, in chain order.** Evaluated only if at least one `D-1.x` is
answered *yes*; each *no* stops the chain there. The procedure is the one recorded for `d1a4c7e92b38`
(`docs/deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_Deployment_and_Live_Verification_Record_V1.0.md`
§2–§4): Alembic runs from the **host venv** (`backend/` directory, `.venv/bin/alembic`), with the DSN assembled
in-process from the host `.env` — never printed, never passed on a command line — and the upgrade is run
**one approved revision at a time** (`alembic upgrade <rev>`), not `head`, so each step is its own recorded act:

```bash
cd /home/shomonrobie/amsdp/backend
../.venv/bin/alembic current                      # must equal the previous revision
../.venv/bin/alembic heads                        # one head: a7c4f1e93b58
../.venv/bin/alembic upgrade <the approved rev>   # one line: "Running upgrade <prev> -> <rev>"
../.venv/bin/alembic current                      # must equal <rev>
```

After each revision: `select version_num from alembic_version` read **inside `psql`**, independently of Alembic.
Run the migration review's §2 pre-apply query before `D-1.f`. No seed, no reset, no `--sql` hand-editing.

**§6.3 Deploy the images — only after the approved migrations are done (or immediately, if no migration was
approved and the candidate needs none).**

| # | Command (host) | Expected |
|---|---|---|
| D1 | `_tools/amsdp_rebuild.sh --check` | read-only: lists the services the diff affects (expect the eight backends + `frontend`) |
| D2 | `_tools/amsdp_rebuild.sh --all` | rebuilds and recreates the application services; ends with the readiness ladder. **`db` is not rebuilt, no volume is touched**, never `down -v` |
| D3 | `docker compose -p amsdp ps` | 10 / 10 `Up (healthy)` |

`.env` is never edited; no credential is rotated; no seed script is run; no data cleanup is performed.

---

## §7 — Step E — verify after deployment (`.clinerules` §15.4 E)

| # | Check | Expected |
|---|---|---|
| E1 | `git rev-parse HEAD` on the host | equals `<CANDIDATE>` |
| E2 | `docker compose -p amsdp ps` | 10 / 10 `Up (healthy)` |
| E3 | `_tools/amsdp_rebuild.sh --verify` | 10 × `ok`, exit 0 |
| E4 | `curl -s http://127.0.0.1:81xx/health` for all eight backends | `{"status":"ok","service":"…"}` |
| E5 | `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:81xx/health/ready` ×8 | `200` on each |
| E6 | restart counts, `docker inspect … .RestartCount` ×10 | **unchanged** from B7 over the observation window (define the window — e.g. 10 min — in §3 and record both readings) |
| E7 | `docker compose -p amsdp logs --since=<deploy start> --tail=500` per service | **no error-level entry attributable to the deployment**; quote at most the first line of any unexpected error |
| E8 | `select version_num from alembic_version` | equals the last applied revision, or `d1a4c7e92b38` if none was approved |
| E9 | the §2 count query | **identical** to the baseline and to B9. A changed count means the deployment wrote data — **stop and report** |
| E10 | the readiness verification of `docs/operations/AMSDP_Live_Readiness_Verification_Procedure_V1.0.md` §3 | up-state checks pass; the dependency-down drill **only** if `D-2` named it |
| E11 | browser smoke check in Bangla and English at 360 px (Task List §VS-16 P11) | manual — no headless browser is installed; to be performed and recorded |

---

## §8 — Step F — roll back if the verification fails

Follow `docs/deployment/AMSDP_VS-16_Rollback_Procedure_V1.0.md` — a separate document, because a rollback is a
procedure of its own. Two rules restated here so they cannot be missed:

- **application code and images only** — `git revert`, rebuild the affected services, re-verify; **never** a
  database restore, a downgrade, a volume operation or a reset (`.clinerules` §15.4 F);
- the **failure and the recovery** are both recorded, in the register and in a deployment record.

---

## §9 — Evidence to capture (Task List §VS-16 P8)

| # | Evidence | Where it is recorded |
|---|---|---|
| 1 | published SHA + `git ls-remote` output (A4/A5) | deployment record |
| 2 | host `rev-parse HEAD` before/after (B1/B10) | deployment record |
| 3 | `/health` and `/health/ready` responses for all eight backends (E4/E5) | deployment record |
| 4 | restart counts before/after (B7/E6) | deployment record |
| 5 | log excerpt showing no error-level entry attributable to the deployment (E7) | deployment record — never a credential, never a token |
| 6 | pre/post business-record counts and `alembic_version` (B8/B9/E8/E9) | deployment record |
| 7 | backup archive size and SHA-256 (never a credential or connection string) | backup evidence record |
| 8 | the rollback transcript (if a rollback is executed) | rollback record |
| 9 | the limitations statement | `docs/demo/AMSDP_Limitations_Report_V1.0.md` is **owner-controlled — not edited**; the VS-16 additions stay in the deployment record |
| 10 | acceptance record | **only if the Product Owner signs** (`GATE-PO-ACCEPT`, `D-4`) |

---

## §10 — Governance and skill compliance (`.clinerules` §6)

- **Governance applied:** `.clinerules` §3 (no secret in any transcript), §7 (evidence standard), §13 (environment
  and database access), §14 (publication), §15.2–§15.5 (authority, reserved acts, safeguards A–F); Task List
  §VS-16 P4/P8/P11; `docs/deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md` (§5 ladder, §6
  failure table); `docs/operations/AMSDP_Operational_Runbook_V1.0.md`;
  `docs/deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_Deployment_and_Live_Verification_Record_V1.0.md`
  (the established migration procedure).
- **Skills:** none installed (`.clinerules` §5); none claimed.
- **Not done:** no fetch, fast-forward, rebuild, restart, migration, seed, reset, volume or credential act; the
  host was read only. Nothing in this document has been executed.
- **Written to:** `docs/deployment/`, registered in `docs/governance/AMSDP_Docs_Index_V1.0.md` (Revision 206)
  and in `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§160).

---

## §11 — Reconciliation with the Product Owner decisions of 2026-12-17 (`AMSDP-PO-VS16-DECISIONS-01`)

**Record:** `docs/decisions/AMSDP_POB-39_VS-16_Decisions_and_VS-14_GATE-PROTECTED-FE_Approval_Decision_Record_V1.0.md`.

| Gate / decision | State after 2026-12-17 | Effect on this checklist |
|---|---|---|
| `D-1.a` `b7f3c1a90d24` | **APPROVED** | part of the executable set **if a window is scheduled** |
| `D-1.b` `c4e7a1b93f28` | **APPROVED** | same |
| `D-1.c` `d5b9e3f1a742` | **APPROVED** | same |
| `D-1.d` `a3f7c1d9e5b2` | **APPROVED** | same |
| `D-1.e` `c6f2a9d4e7b1` | **APPROVED** | same — **the last reachable approved revision** |
| `D-1.f` `e9b4c2f7a1d3` | **HOLD** | **not executed**; its §2 duplicate-active-entry query stays its precondition if it is ever approved |
| `D-1.g` `d7c1e9f4a2b6` | APPROVED, **unreachable** | its parent is the held `D-1.f` — must not be skipped to |
| `D-1.h` `f4b2d8e6a1c9` | APPROVED, **unreachable** | same |
| `D-1.i` `a7c4f1e93b58` | APPROVED, **unreachable** | same — head is **not** a permitted target while `D-1.f` is held |
| **`D-2`** | **NOT SCHEDULED** | **Steps A–F below do not run.** No fetch or fast-forward, no migration, no rebuild or restart, no dependency-down drill. The §15.4 C backup gate and §15.4 F rollback demonstration are mandatory prerequisites of any later window |
| `GATE-PROTECTED-FE` (`D-3`) | approved, implemented, tested | the candidate now carries the two `VS-14` files — **no effect** on this checklist: they are ordinary frontend files, and `frontend` was already in the affected image set |
| `GATE-PO-ACCEPT` (`D-4`) | deferred | unchanged |

**How §6.2 is to be read now.** It said "evaluated only if at least one `D-1.x` is answered *yes*". That is no
longer the whole test: the list is fixed to the five approved revisions, in chain order, and the run
**stops at `c6f2a9d4e7b1`** — `alembic upgrade c6f2a9d4e7b1` as the last permitted step, never `head`. `D-1.g`,
`D-1.h` and `D-1.i` are **not** in the executable set. An `alembic upgrade head` on the host today would cross
the held `D-1.f` and is a **prohibited** act.

**What may run today: nothing beyond read-only inspection.** Step A (read-only source verification) and the
read-only rows of Step B are harmless; every state-changing row (B3 fetch, B10 fast-forward, §6 backup, §6.2
migration, §6.3 rebuild, §8 rollback, §7 verification against a deployment) waits for a `D-2` window. The
deployment evidence itself (Step E) has **not** been produced, so `D-4` cannot be signed.

---

## §12 — Addendum 2026-12-17: `D-1.f` hold lifted, transport amended (`AMSDP-PO-DEPLOY-PREP-2026-12-17-01`)

**This addendum supersedes §11's dispositions for `D-1.f` and for row B3 only.** The §11 text stands as the record
of the 2026-12-17 decisions made before this instruction; nothing above was rewritten (`.clinerules` §11).

| Item | §11 (before this instruction) | §12 (after) |
|---|---|---|
| `D-1.f` `e9b4c2f7a1d3` | **HOLD** — not executed | **HOLD LIFTED** |
| Executable set when a window is opened | `D-1.a` … `D-1.e`, last step `c6f2a9d4e7b1` | **`D-1.a` … `D-1.i`** in chain order; target `a7c4f1e93b58` (head), still one revision at a time, `alembic current` and a `psql` read after each |
| `alembic upgrade head` | prohibited | permitted **in the window only** |
| `D-1.f` precondition (§2 query) | required if ever approved | **still required, not waived** — re-run immediately before `e9b4c2f7a1d3`; non-zero ⇒ stop |
| `D-2` window | NOT SCHEDULED | **unchanged — NOT SCHEDULED** |
| Row B3 (host fetch) | `git fetch origin hackathon-mvp` | **amended:** the host cannot fetch (no GitHub credential). Deliver the verified bundle — readiness report §G.3 — then B4 and B10 as written |

**The procedure of record for the window is now**
`docs/deployment/AMSDP_Complete_Release_Deployment_Readiness_Report_V1.0.md` **§G** (ordered runbook) and **§H**
(16-workflow verification), whose conditions **C1–C6** (§I.2) replace nothing in §6–§11 but must all be answered
before §G begins. The decision register's §8 records the same lift
(`docs/plan/AMSDP_VS-16_Pending_Migrations_Review_and_Individual_Decision_Register_V1.0.md`).

**Status preserved: nothing has been applied.** `amsdp` remains on `d1a4c7e92b38`; the host was read, never
mutated; no window is open.

---

## §13 — Addendum 2026-12-17 (later): the window **was** opened and the release was deployed — outcome (`AMSDP-PO-DEPLOY-EXECUTE-2026-12-17-01`)

**This addendum supersedes the "nothing applied / no window" status of §12.** The §12 text stands as history;
nothing above was rewritten (`.clinerules` §11). The execution record is
`docs/deployment/AMSDP_Release_8c3ed17_Ubuntu_Deployment_Execution_Record_V1.0.md`.

| Checklist step | Outcome |
|---|---|
| Step A (source) | **PASS** — bundle SHA-256 matched (`c5055e25…dca014d`); `git bundle verify` ok; `FETCH_HEAD` import; ancestry gate exit 0; `--ff-only` to `8c3ed17…` |
| Step B (host preserved) | **PASS** — the same three host-only untracked paths before and after; no reset/clean/rebase; `origin` remote untouched (C2) |
| Step C (backup + restore) | **PASS** — `amsdp_amsdp_20261217-220212.sql.gz` 1,829,848 B, SHA-256 `e170ac9a…8fa2e565`, `gzip -t` OK, off-host copy hash-equal; `RESTORE VERIFIED — temp database dropped.` (C3) |
| Migrations `D-1.a` … `D-1.i` | **PASS** — nine revisions, one at a time, `alembic current` + `psql` after each; 35 → 46 tables; `D-1.f` precondition **0** before `e9b4c2f7a1d3` |
| Step D (rebuild) | **IMAGES REBUILT, NINE CONTAINERS RECREATED — script exit 1 on the frontend readiness probe (F-1)**; `db` not rebuilt |
| Step E (verify) | **12 of 14 checks PASS**; check 6 `/health` on the frontend **not met (F-2 — the route does not exist)**; check 12 browser smoke **not run** (Product Owner, C6) |
| Step F (rollback) | **not exercised** — C4 deferred; the documented revert-and-rebuild procedure is preserved |

**Finding F-1.** `_tools/amsdp_rebuild.sh` probes the frontend with `curl` (no `-L`) against `/` and demands
200; the release's `frontend/pages/index.js` (commit `65fc68e`) redirects `/` → `/login` with **307**. The
container healthcheck (`fetch`, follows redirects) is healthy; `--verify` reports only `frontend FAILED`. The
script was **not** changed in the window; whether to accept the deployed state and whether to amend the probe
is a Product Owner decision.

**Status words (`.clinerules` §7).** Deployed content, backup, restore verification, the nine migrations, the
nine rebuilt images and the health/data checks are **VERIFIED**; the G.8 gate is **FAILED (F-1)**; the release
is **NOT ACCEPTED**.
