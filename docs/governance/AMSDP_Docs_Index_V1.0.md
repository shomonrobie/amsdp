# AMSDP — Documentation Index (navigation)

> **Task ID:** `AMSDP-DOC-GOVERNANCE-OUTPUT-LOCATION-2026-11-10`
> **Date:** 2026-11-10 (revised 2026-11-21) · **Snapshot:** **109** markdown documents on disk, **106** of them registered below (mechanical basename check, Revision 37; re-counted in Revision 47) — **11** at the `docs/` root, **94** across the subject folders (including the 6 `architecture/saas/` documents registered in Revision 27 and the SaaS reconciliation report registered in Revision 29), and the **4** `docs/chatgpt/` planning files listed in that section (§12). Per-file sizes below; recompute with the *Maintenance* command. *(Document-count check, 2026-11-19, Revision 32: `find docs -name '*.md'` = 88; every basename on disk is named in a row except the two recorded in Revision 32's open item **O-3**. Earlier history: Revision 27 registered the six-document SaaS set → 81; Revision 28 closed **O-Y** (the `chatgpt/` count drift) at 81; Revision 29 added `governance/AMSDP_Hybrid_SaaS_Decision_Reconciliation_Report_V1.0.md` → 82; Revision 30 corrected three records in place with no row-count change, still 82; Revision 31 added `product/AMSDP_MVP_Feature_Catalogue_and_Acceptance_Checklist_V1.0.md` → 83; Revision 32 added the appointment/calendar reliability gap analysis and its remediation report → 85 registered, against 88 on disk; Revision 33 added the appointment-types/capacity/capability specification and the Q1–Q5 implementation report → **88** registered, against **90** on disk; Revision 34 added the QUE-006/OD-1 browser speech-synthesis implementation report → **89** registered, against **91** on disk, the same two documents still unregistered under O-3; Revision 35 corrected that disk figure by one — the **92**nd document is the Phase 3 queue/DQDS/QUE-006 gap analysis, on disk but unregistered, its row proposed in its own Appendix C and not applied → **89** registered, against **92** on disk.)*
> **Status:** active navigation artefact — intended to be read at the start of every task
> **Enforced by:** `.clinerules` §12 (reading) and §11 (writing)
> **Revision 2 — 2026-11-10**, task `AMSDP-DOC-GOVERNANCE-OWNER-DECISIONS-O1-O6-2026-11-10`:
> two tracked release-readiness documents relocated from the repository root into `docs/audit/`
> (owner decision O-6); AI Factory / AILI documentation registered as deliberately retained
> outside this tree (O-1); byte sizes refreshed for the eight documents whose cross-references
> were corrected (O-2); two over-broad **R** flags corrected to **—** (O-5 scope). Evidence:
> `docs/governance/AMSDP_Owner_Decisions_O1_O6_Implementation_Report_V1.0.md`.
> **Revision 3 — 2026-11-10**, task pair `AMSDP-FEATURE-BANGLANAMESENSE-MVP-2026-11-10`
> and `AMSDP-OPS-ONE-COMMAND-RESTART-2026-11-10`: two new implementation reports
> registered under `implementation/` (the index grew from 48 to 50 documents).
> The BanglaNameSense report records why it lives here and not in
> `ai_factory/docs/` (§11), and the restart report documents the one-command
> start/restart procedure now described in `README.md` §3.
> **Revision 4 — 2026-11-11**, task `AMSDP-PRECOMMIT-PUSH-READINESS-AUDIT-2026-11-11`:
> `audit/AMSDP_PreCommit_Push_Readiness_Report_V1.0.md` registered (the index grew from
> 50 to 51 documents). The report classifies every change in the working tree by owner,
> records the sensitive-data and runtime-artefact exclusions, and returns a NO-GO on a
> wholesale commit with a conditional GO on a four-commit plan.
> **Revision 5 — 2026-11-11**, task `AMSDP-PRECOMMIT-REMEDIATION-2026-11-11`:
> `audit/AMSDP_PreCommit_Remediation_Report_V1.0.md` registered (the index grew from
> 51 to 52 documents). It records the remediation of blockers B-1…B-7 — credentials
> removed from the Compose files, `_tools/` scripts and the demo seed and replaced by
> a single environment-driven pattern, artefact ignore rules, the malformed image
> asset renamed — plus three findings the predecessor audit did not cover
> (`database.py`/`alembic.ini` literal DSNs, historic exposure needing rotation, and
> the `.env`/`.env.example` contract). Behaviour preservation is proven by identical
> resolved-compose hashes for both stacks. Nothing was staged, committed or pushed.
> **Revision 6 — 2026-11-11**, task `AMSDP-FINAL-PREPUSH-DECISION-AUDIT-2026-11-11`:
> `audit/AMSDP_Final_PrePush_Readiness_Report_V1.0.md` registered — it closes D-1
> (credential rotation, verified end to end), assesses D-2 (the two mixed-ownership
> frontend files) and D-3 (the two tracked AI-Factory artefacts), verifies the twelve
> image assets, and returns a **conditional GO** with gates G-1…G-5. This revision also
> **fixes index drift found while reconciling**: two owner documents had never been
> registered — `AMSDP_Master_Feature_List_V2.5_…` (declares itself the **approved,
> active** master feature list, superseding V2.0–V2.4) and `AMSDP_Master_Feature_List_V2.4_…`
> (superseded, retained for traceability). V2.3 is therefore no longer "latest".
> The snapshot moves from 52 to **55** documents. Nothing was staged, committed or pushed.
> **Revision 7 — 2026-11-11**, task `AMSDP-FINAL-PREPUSH-CLOSEOUT-AUDIT-2026-11-11`:
> `audit/AMSDP_Final_PrePush_Decisions_and_Closeout_Report_V1.0.md` registered (the index grew
> from 55 to 56). It re-verifies D-1 from scratch, records the credential scan (382 files; the
> current database password appears in **0** of them), verifies the twelve images by SHA-256 and
> the 289 backend / 43 frontend tests, reconciles the documentation tree (56 = 56, no orphans or
> phantoms), and re-issues the first-push plan as **C-1…C-7 with explicit per-path lists**. It
> corrects the earlier record in four places — the owner-controlled set with uncommitted edits is
> **five** documents, not one (K-8); a live demo *user* password is already published in two
> tracked files (K-7/B-12); the previous plan left `README.md`, `docker-compose.yml` and
> `ai_factory/**` unassigned (K-9); and wildcard staging would have published owner documents
> (K-10). Verdict: **conditional GO**, with gates G-1…G-8. Nothing was staged, committed or pushed.
> **Revision 8 — 2026-11-12**, task `AMSDP-HACKATHON-MVP-STEP1-OWNER-DECISIONS-2026-11-12`:
> the owner decisions **G-1…G-8** were applied and verified (Step 1 of the hackathon-MVP
> close-out) — the demo `super_admin` password was **rotated** in the running database and in
> `.env`, and the four files that carried the old value or dead DSN literals were scrubbed
> (`demo/AMSDP_Hackathon_Demo_Runbook.md`, `demo/AMSDP_Demo_Credentials_V1.0.md`,
> `frontend/pages/index.js`, `security/AMSDP_M2_…md`, plus one synthetic fixture in
> `ai_factory/tests/unit/test_tools_analysis.py`); `backend/seed/seed_demo.py` now refreshes
> existing staff hashes from `.env` so a rotation propagates by re-running the seed. No document
> was created, moved or retired: the snapshot stays at **56** documents. Re-verified in the same
> task: 289 backend tests, 43 frontend tests, 5 AI-Factory analysis tests, and a 403-path secret
> scan with **0** hits for any live or legacy credential. Evidence and the re-issued Step 2 plan:
> `audit/AMSDP_Final_PrePush_Decisions_and_Closeout_Report_V1.0.md` §18. Nothing was staged,
> committed or pushed — `git diff --cached` remains empty.
> **Revision 9 — 2026-11-12**, task `AMSDP-HACKATHON-MVP-STEP2-COMMIT-PUSH-2026-11-12`:
> Step 2 executed. The 193-path plan C-1…C-7 was staged group by group, gate-checked (row count
> with `--no-renames`, **exact** set equality against the documented path list, and a secret scan
> over added lines only) and committed, then pushed: `hackathon-mvp` carries **7** commits on top
> of `eb87cac` — `261e1f4`, `8ab01d0`, `1448612`, `3cff475`, `e240bc5`, `7f39b4d`, `a0d6ded` —
> and the branch now exists on `origin` with its upstream set. Staged = 0; the 14 documented
> excluded paths remain uncommitted; 193 unique paths changed (+44,027 / −2,240).
> `audit/AMSDP_Tree_Commit_and_Push_Execution_Record_V1.0.md` is registered — the snapshot grows
> from 56 to **57** documents. It records the per-commit hashes, the three defects found in the
> *verification tooling* (not in the plan), the §18.8.10 end-state assertions, the post-push
> verification — `HEAD`, the local `origin/hackathon-mvp` ref and the remote's own
> `ls-remote` advertisement all report `a0d6ded` — and the updated R-1…R-7 register.
> **This revision and that record are committed as C-8** — message
> `docs(audit): record MVP commit and push execution`, exactly two authorised paths, created after the push. A commit
> cannot record its own hash, so verify it with `git log -1 --format=%H -- docs/audit/…Execution_Record_V1.0.md`.
> One document on disk is **not** registered here: `docs/chatgpt/AMSDP_Project_Handover_2026-11-12.md`, which appeared
> 2026-11-12 13:22 outside this task in a folder that is not among the §11 subfolders. It is left in place and
> **unregistered** rather than silently adopted (§11: uncertain-ownership files are reported, not migrated), so the
> on-disk count is 58 against the **57** registered above — an open item, not an index claim.
> **Revision 10 — 2026-11-12**, task `AMSDP-PROJECT-CONTEXT-REPORT-2026-11-12`:
> `audit/AMSDP_Project_Context_Report_V1.0.md` registered — an evidence-graded repository picture
> written for the external (ChatGPT) collaborator: §3.3/§3.4 verify the migration chain and the
> architecture against the tree (AR-1…AR-6), §4 the 14-table data model, §5 a per-capability matrix
> carrying an explicit status vocabulary, §6 the frontend rewrite seam **and the defect it produces
> (F-1: the PQT page fetches `/api/v1/track/…` while only `/track/…` is rewritten, so the page 404s)**,
> §7 risks P1-1…P3-4, §9 the document-vs-tree conflicts C-1…C-6, §10 a ranked reading list, §11 the
> re-verification protocol and owner questions Q-1…Q-6. The snapshot grows from 57 to **58**
> documents. The report re-runs nothing: every capability row is `TESTED` (reported), `IMPLEMENTED`
> (static) or `ABSENT`, and nothing is claimed as `VERIFIED`. `docs/chatgpt/AMSDP_Project_Handover_2026-11-12.md` **remains
> unregistered** — it is still an uncertain-ownership file in a folder outside §11, so the on-disk
> count is 59 against the 58 registered here (open item, not an index claim). Two owner-controlled
> documents carry uncommitted edits (`AMSDP_Master_Feature_List_V2.0_Draft.md` +118/−11,
> `architecture/AMSDP_System_Architecture_V1.0.md` +63/−11); they were **read only** and are flagged in
> the report's §9.3. Nothing was staged, committed or pushed.


> **Revision 11 — 2026-11-13**, task `AMSDP-OWNER-DECISIONS-Q1-Q6-2026-11-13`:
> the six owner decisions taken 2026-11-12 in answer to the context report's §11 questions
> are now recorded and implemented. Two new documents are registered — a **decision record**
> `decisions/AMSDP_Owner_Decisions_Q1_Q6_V1.0.md` (the first entry in `decisions/`, which
> this index previously listed as empty) and `implementation/AMSDP_Owner_Decisions_Implementation_Report_V1.0.md`
> (scope, evidence, `TESTED`/`VERIFIED` grading, deviations, open items). The snapshot grows
> from 58 to **60** documents. Implementation: an explicit platform-administration capability
> set replaced the `super_admin` wildcard and every cross-organization access is audited
> (Q-1); a shared middleware records denied requests 403/404/422 in all eight services
> (Q-2); the demo limitations report gained the corrected registration row and the manual
> tracking-link fallback (Q-3, Q-4); `.github/workflows/ci.yml` plus
> `backend/requirements-dev.txt` add the first pipeline, **unexecuted** and reported as
> `IMPLEMENTED`, not `VERIFIED` (Q-5); the two owner-controlled documents were preserved
> verbatim (Q-6). Backend suite 289 → **318 passed**; frontend build ✓ and 43 tests ✓.
> Nothing was pushed; the `docs/chatgpt/` open item of Revision 10 is unchanged.

> **Revision 12 — 2026-11-13**, task `AMSDP-CI-FIRST-RUN-FAILURE-2026-11-13`:
> the first execution of the pipeline added by Revision 11 (run `43352469508`) failed both
> jobs, and both causes are now diagnosed and reproduced locally. One new document is
> registered: `implementation/AMSDP_CI_First_Run_Failure_Investigation_V1.0.md`. The
> snapshot grows from 60 to **61** documents. Backend: the `alembic` **CLI was declared in
> no requirements file**, and `python -m alembic` is unresolvable from `working-directory:
> backend` because `backend/alembic/` (no `__init__.py`) shadows the distribution as a
> namespace package — `.github/workflows/ci.yml` now calls the console script
> (`alembic upgrade head`) and `backend/requirements-dev.txt` declares `alembic>=1.13`.
> Frontend: the committed `frontend/pages/patients.js` is the pre-refactor page, so three
> assertions in `tests/banglanamesense-integration.test.mjs` fail; the fix is the owner's
> uncommitted page refactor and was **not** committed by this task. Verified locally: the
> chain applies to a pristine database and the backend suite passes **318** on that
> chain-created schema; the frontend suite is **43/43** with the owner's page. Neither job
> is green *on a runner* yet, and nothing was pushed — see the report's §7 and §9.

> **Revision 13 — 2026-11-14**, task `AMSDP-V25-RECONCILIATION-PROPOSAL-2026-11-14`:
> one new document is registered —
> `audit/AMSDP_V25_Reconciliation_and_Decision_Register_Proposal_V1.0_DRAFT.md` — a
> **read-only proposal**: the 2026-11-13 owner decisions D-01 (two informational payment
> indicators), D-02 (Missed-Turn Recovery remains approved MVP/P0) and D-03 (BanglaNameSense
> is advisory Phase 1 scope) recorded as register-ready text, plus a reconciliation matrix
> C-01…C-09 covering Business Rules V1.1, MVP Scope V1.1, Master Feature List V2.5, the PQV
> decision, the decision register and `.clinerules`. The snapshot grows from 61 to **62**
> documents. **Nothing was applied**: no governed document, schema, endpoint, component or
> test changed, and this task's only edit to an existing file is this index entry plus this
> revision line. Each proposed replacement was located by exact single-occurrence match and
> proved to apply with `git apply --check` (rc=0 for all eight patches and for the combined
> 45,809-byte patch). The proposal carries blocking open items — **U-1** (the decision
> records are reconstructed from their effects, because no upstream decision artefact exists)
> and **U-2** (the MTR reconciliation direction follows the later 2026-11-09 approval and
> must be inverted if the owner intended a demotion) — and reviews nothing as implemented.
> Nothing was staged, committed or pushed; the pre-existing `frontend/styles/global.css`
> modification and the untracked `_tools/`, `docker-compose.demo.yml` were not touched.

> **Revision 14 — 2026-11-14**, task `AMSDP-V25-RECONCILIATION-PROPOSAL-2026-11-14` (continued):
> one new document is registered —
> `audit/AMSDP_V25_Reconciliation_and_Decision_Register_Proposal_V1.1_DRAFT.md` — which
> **supersedes V1.0 as the current review copy**; V1.0 stays on disk unmodified and is retained
> for history. V1.1 corrects all three V1.0 decision records: **D-01** is the two permitted
> informational Yes/No payment answers and settles *nothing* about storage, nullability,
> placement, permissions or migration (V1.0 wrongly required nullable columns and an Alembic
> migration); **D-02** is the `.clinerules` §1/§10 authority-reference correction (V1.0 wrongly
> made it the Missed-Turn Recovery approval and wrongly extended the change to §11); **D-03** is
> the authorisation to prepare this reconciliation material (V1.0 wrongly made it the
> BanglaNameSense Phase 1 decision). The Missed-Turn Recovery MVP/P0 approval of 2026-11-09 and
> BanglaNameSense's advisory Phase 1 status are recorded in V1.1 §3.4 as separate restated
> decisions (R-1, R-2), not attributed to D-02/D-03. V1.1 also withdraws one incorrect V1.0
> finding (there is no V2.5 §22/§25.7 cross-reference drift) and drops the patch that would have
> rewritten the historical `docs/product/AMSDP_Business_Rules_Revision_Proposal_V1.0_DRAFT.md`.
> The set is now 6 patches / 35 edits / 30 hunks / 34,079 bytes, every one proved with
> `git apply --check` (rc=0) against HEAD `c5fc646`. The snapshot grows from 62 to **63**
> documents. Still **read-only**: no governed document, code file, schema, migration, endpoint,
> component or test was modified; no test suite was run, because no code changed. Remaining
> blocking items are the owner's: **U-3/U-4** (D-01 storage, permission, interface and audit
> design — they do not block the proposal text), **U-5** (status of the superseded Business Rules
> revision draft), **U-6** (permission to apply the `.clinerules` patch, which is an owner act
> under §11) and **U-7** (final C-09 wording). **U-1 and U-2 are closed.** Nothing was staged,
> committed or pushed; `frontend/styles/global.css`, `_tools/` and `docker-compose.demo.yml`
> were not touched.
> **Revision 15 — 2026-11-15**, task `AMSDP-DEMO-DIAGNOSIS-CURRENT-STATE-AUDIT-2026-11-15`:
> one new document is registered — `audit/AMSDP_Current_State_Demo_Diagnosis_and_Feature_Audit_V1.0.md`
> — a **read-only** diagnosis of why the hackathon demo fails and staff cannot sign in: the four
> defects D1–D4 (frontend container down since 2026-11-12 with no restart policy; host-level
> container↔container forwarding dropped after two Docker daemon restarts on 2026-11-14 with `ufw`
> active; the isolated `amsdp_demo` stack never created on this host, its queue empty and its demo
> appointments stale-dated; and the `/orgs` SSR `sessionStorage` crash), proof that the six demo
> credentials are **correct** (6/6 bcrypt verifications, booleans only, no secret reproduced), the
> 64-route / 14-page / 311-test feature matrix graded IMPLEMENTED / TESTED / VERIFIED, and the
> prioritised repair plan R-1…R-10. Nothing was fixed, restarted, seeded or committed. The header
> count is also corrected in this revision: the tree held **65** documents before this entry while
> the header still claimed 61 and the revision log claimed 63 — the tree is the truth (§12) — so the
> snapshot now reads **66** after registering this document. One further file is registered for the
> first time in the new `chatgpt/` section below:
> `chatgpt/AMSDP_Hackathon_Implementation_Backlog.md`, added by the HEAD commit and never indexed;
> that folder is **not** one of the §11 subject folders, so the file is reported and left in place
> (ownership not asserted, nothing moved, no manifest entry required).
> **Revision 16 — 2026-11-15** (same task, second pass after an **owner correction**): the owner
> stated that AMSDP had been configured to start automatically, that the demo users existed and that
> sign-in had worked. Re-verification **confirmed both halves** and added **Part G** to
> `audit/AMSDP_Current_State_Demo_Diagnosis_and_Feature_Audit_V1.0.md`: the startability mechanism that
> does exist (`_tools/amsdp_stack.sh`, documented in `README.md` §3 and in the one-command restart
> report) is a **manual one-command start with no auto-healing** — the omission of `restart:` policies
> is a recorded, deliberate deferral (`deployment/AMSDP_POST_SEQ4_DEPLOYMENT_HARDENING_REPORT.md:642-643`
> and `:724`); no systemd unit, cron entry or XDG autostart exists for AMSDP; all ten containers report
> `RestartPolicy=no`; and the automation itself is **untracked** (`git ls-files _tools` → 0 files).
> The same pass **corrected four statements** in Parts A–C (frontend exit `255` was a stack-wide stop
> and a *skipped* restart, not a crash; the restart-policy omission was a documented deferral, not an
> oversight; the inference that absent audit rows prove no login was **wrong**, because `staff_login`
> writes no audit row — `backend/identity/main.py:184-219`; and journal rows read without `--utc` are
> local time, not `Z`). It also adds open items **O-G** (which command restarted nine of ten
> containers on 2026-11-14 is unattributable — the snap Docker journal is empty for those windows),
> **O-H** (`_tools/` and `docker-compose.demo.yml` uncommitted) and **O-I** (`docs/demo/` content is
> stale and, being owner-controlled, was cited but **not modified**). New evidence rows 19–26 in the
> report's F.4. File size in the table below refreshed. No document was moved, renamed or deleted.
> **Revision 17 — 2026-11-15**, task `AMSDP-AUTOSTART-AND-DEMO-LOGIN-FIX-2026-11-15`: the owner
> then instructed that the stack be made to **restart automatically with demo data so all users
> can log in**, so the read-only diagnosis was followed by a repair. One new document is
> registered — `deployment/AMSDP_Auto_Start_and_Demo_Data_Recovery_V1.0.md` — recording what
> changed and how it was verified. In outline: the real blocker was **`D2`** (the old
> `amsdp_default` bridge had lost its forwarding rules; a newly created network on the same
> daemon forwarded correctly, which isolated it to per-bridge state), fixed by **recreating the
> network** (`down`/`up`) with **no `sudo`, no `ufw` change and no firewall disabled**;
> `D1` cleared by starting the frontend; `D4` fixed in `frontend/pages/orgs.js` by adding the
> `typeof window` guard that every other page already had. Automatic restart is now two
> independent layers: `restart: unless-stopped` on all ten services in `docker-compose.yml`
> (the earlier deferral in `deployment/AMSDP_POST_SEQ4_DEPLOYMENT_HARDENING_REPORT.md:642-643`
> is explicitly superseded in that file's header, by owner instruction) and the systemd user
> unit `amsdp-autostart.service` installed by the new `_tools/install_autostart.sh`, which
> waits for the daemon, runs `_tools/amsdp_stack.sh up`, then re-runs the idempotent demo seed.
> Three new `_tools/` scripts were added (`amsdp_autostart.sh`, `install_autostart.sh`,
> `verify_demo_login.sh`). Verified live: 10/10 services `running/healthy/ok`; **6/6 demo
> accounts return `HTTP 200` with the correct role** through
> `http://localhost:3100/api/v1/staff/login`; all ten pages server-render `200`; the daemon
> restarted a failing probe container 7 times in 9 s; the boot unit ran to `status=0/SUCCESS`
> with `Linger=yes`; demo data is dated today (7 appointments, 2 queue entries); and row counts
> including `audit_events` (3,484) are **identical before and after**, so nothing was lost.
> Not verified and recorded as open items: a real crash of a production service (needs root),
> and an actual host reboot (unit state verified, reboot not performed) — **O-J**, **O-K**,
> **O-L**; the carried **O-H** (`_tools/` still untracked) and **O-I** (`docs/demo/` stale,
> owner-controlled) remain open, plus **O-M** (`frontend/styles/global.css` carries unrelated
> uncommitted work that is now inside the rebuilt image). No document was moved, renamed or
> deleted; nothing was staged or committed.
> **Revision 18 — 2026-11-15**, task `AMSDP-APPOINTMENT-CALENDAR-VIEW-2026-11-15`, owner
> instruction *"refactor বুকিং to calendar view like standard booking system"*. One new
> document is registered — `implementation/AMSDP_Appointment_Calendar_View_Implementation_Report_V1.0.md`
> — recording the refactor and its evidence. In outline: the appointment surface is now a
> **week/day grid** (`frontend/components/AppointmentCalendar.js`) over a **pure, unit-tested
> model** (`frontend/lib/calendar/grid.js`, 15 tests), with `তালিকা` preserving the old
> table, a **slot picker** that replaces free-text time entry and shows `booked/capacity`
> per slot, and a patient **type-ahead** replacing the 100-row select. Two traps were
> handled explicitly: `slot_templates[].day_of_week` is **0 = Monday**
> (`backend/seed/seed_demo.py:101`) while the display week starts **Saturday**, so
> `pythonWeekday()` and `jsDay()` are separate functions; and the real demo data contains
> off-grid times (`21:30`, `02:45`), so the row axis is the **union of slot starts and
> appointment times** — a naive slot grid would have hidden those bookings. One additive,
> backwards-compatible backend change: optional `date_from`/`date_to` on
> `GET /api/v1/appointments` (inclusive, `422` on a malformed bound, organization scoping
> unchanged, no migration). Verified: frontend **72/72** `node --test`, production build
> `exit 0`, backend appointment suite **25/25**, live window query `200` with **0 rows
> outside the range**, the old single-`date` filter still returning the same 8 rows for
> 2026-11-15, malformed bounds `422`, and the rebuilt image serving the new bundle. The
> component's **emitted markup** is also asserted, without a browser and without a new
> dependency, by server-rendering it with the SWC compiler and `react-dom/server` that
> already ship with Next (`frontend/tests/calendar-render.test.mjs`, 6 tests, report §7.4).
> Not verified and recorded as open item **O-N**: no browser session was used, so the
> rendered pixels and click paths still need a human look; plus **O-O** (seeded schedules
> cover only Mon–Thu), **O-P** (demo bookings outside clinic hours), **O-Q** (appointment
> reads remain organization-scoped, not branch-scoped) and **O-R** (an empty out-of-hours
> row still offers `+`; current behaviour pinned by a test, left for an owner decision).
> Carried **O-M**
> (`frontend/styles/global.css` untouched by this task). No document was moved, renamed or
> deleted; nothing was staged or committed.

> **Revision 19 — 2026-11-15**, task `AMSDP-FACILITY-DOCTOR-01` (frontend half), owner
> instruction to finish the redesigned facility/doctor screens on top of the already-green
> backend. One new document is registered —
> `implementation/AMSDP_Facility_Doctor_Frontend_Implementation_Report_V1.0.md` — and the
> snapshot grows from 68 to **69** documents. In outline: `/doctors` is now a real directory
> (canonical `01XXXXXXXXX` mobile, structured specialities, per-branch chamber, BMDC badge
> and verification dialog, photograph) instead of a form over one free-text speciality;
> `/schedules` is a chamber-assignment screen (weekday + half-open window + room, with the
> two 409s warned about client-side by `windowConflicts`); `/facilities` is new and renders
> the floor → department → room tree with room usage and the speciality catalogue. Two new
> pure modules carry the rules — `frontend/lib/phone.js` (mirror of
> `backend/common/phone.py`) and `frontend/lib/facility.js` (weekdays 0 = Monday, BMDC
> transitions, chamber labels, overlap/conflict logic) — and both are covered by
> `frontend/tests/facility-doctor.test.mjs` (22 tests, including JSX compilation of the three
> pages through the SWC build shipped with Next, and Bangla/English dictionary parity).
> That suite also proved the frontend proxy table complete: `PATCH`/`DELETE
> /api/v1/floors|departments|rooms|specialties/{id}` were missing from
> `frontend/next.config.js`, so facility edits and retirements would have 404'd in the
> browser while the API itself was correct; the rewrites were added and the test was shown
> to fail without them.
> Verified: frontend **93/93** `node --test`, `next build` **exit 0** with `/doctors`,
> `/facilities`, `/schedules` emitted, `alembic heads` → `f7d2b4c6e8a1` as the only head, and
> a live `amsdp-db-1` read confirming `alembic_version = f7d2b4c6e8a1`, the
> `facility_floors|departments|rooms`, `doctor_branches` and `schedule_sessions` tables, the
> doctor `bmdc_*` columns and the appointment chamber-snapshot columns. The stack was then
> **rebuilt** (`docker compose up -d --build frontend organization doctor scheduling
> appointment`) because the compose images are baked with no bind mounts, and the rebuilt
> stack was probed: all six services healthy, `/facilities`, `/doctors` and `/schedules` serve
> 200, the previously 404 facility/session/profile routes answer 401 (i.e. they now exist),
> an authenticated `org_admin` read returns 200 from the facility tree, speciality, doctors,
> sessions and registration-policy endpoints, and the frontend proxy returns FastAPI JSON
> rather than Next's HTML 404 page for the by-id facility and session routes (report §5.4).
> **Not verified and recorded as open items:** nothing rendered was checked in a browser
> (report §7.1), the backend suite was not re-run (§7.2), and the demo organisation still has
> an empty facility tree, so the screens open on their empty state (§7.8). No document was
> moved, renamed or deleted, so no manifest entry is due. The work is committed as
> `729054c`, `7f681c4` and `3875f18` on `hackathon-mvp` and pushed to `origin`.

> **Revision 20 — 2026-11-16**, task `AMSDP-FRONTEND-UX-DEMO-01` (demo readiness: the
> dialog focus defect, the shared design system, the Doctor/Facility redesigns, calendar
> polish and a realistic demo dataset). One new document is registered —
> `implementation/AMSDP_Frontend_Usability_Shared_Design_System_and_Demo_Readiness_V1.0.md`
> — and the registered row count grows from 68 to **69**. In outline: the committed
> `Modal` ran `useEffect(() => el.focus(), [onClose])`, so an inline `onClose` prop made
> every keystroke re-focus the panel and a receptionist could type exactly one character;
> `Modal` is now a thin wrapper over a Radix-based `Dialog` that focuses once on open, and
> `frontend/tests/dialog-focus.test.mjs` guards the defect class (no component or page may
> call `.focus()` inside an effect). A shadcn-style token layer plus 13 primitives replaced
> per-page inline styling; `/doctors` and `/facilities` were rebuilt on it; the appointment
> calendar was re-paletted onto the same tokens without breaking its SSR markup contract.
> `components/AppShell.js` now reads the `sessionStorage` session after mount, removing one
> React #418/#423 hydration failure; the page-level remainder is open item **O-1**.
> `backend/seed/seed_demo.py` gained a facility tree, a bilingual speciality catalogue, ten
> doctors, thirty patients, ten schedules, a rolling −3…+7-day appointment week and a
> guarded `--reset`; the development database went from 60 organisations / 596 staff / 295
> doctors / 1 632 patients to 54 / 6 / 10 / 30, and the reset **refused to delete
> `audit_events`** (4 646 rows intact), which is why 54 audit-only husk organisations
> survive — owner decision needed (**O-4**).
> Verified in this session: frontend **96/96** `node --test`, backend **216 passed** on a
> scratch `amsdp_test` database, `next build` **exit 0**, the frontend **image rebuilt** and
> serving the new UI (container healthy), `_tools/verify_demo_login.sh` **6/6**, and a
> headless-Chrome acceptance run that drove the real UI — signing in through the login
> form, typing `রহ` → `রহিম ` → `রহিম উদ্দিন` into the add-doctor dialog while asserting the
> caret stayed in the field after every chunk, then opening the facility tree, the calendar,
> a doctor's queue and a patient search: **12/12 checks pass**. Two layout defects were
> found only because that run rendered the pages — the legacy `.flex` alias in
> `styles/global.css` was silently applying `gap` and `align-items:center` to every Tailwind
> `flex` container (centring and shrink-wrapping the facility card stack and the dialog
> body), and `Field` labels inherited ambient alignment; both are fixed and both are
> recorded with before/after evidence. A jsdom-based DOM test was attempted first and
> abandoned after repeated OOM kills on this host; that is stated in the report rather than
> hidden. Nothing was moved, renamed or deleted, so no manifest entry is due. Nothing was
> staged, committed or pushed; `docs/chatgpt/` is still unregistered (carried as **O-7**).

> **Revision 21 — 2026-11-16**, task `AMSDP-SYMPTOM-01` (optional bilingual symptom
> recording and the onset question in the appointment booking form). One new document is
> registered —
> `implementation/AMSDP_Appointment_Symptoms_and_Onset_Implementation_Report_V1.0.md` —
> and the registered row count grows from 69 to **70**. In outline: a new
> `symptom_catalog` table carries 79 curated, patient-reported symptoms in both scripts
> with synonyms, category, speciality *ranking hints*, source and review status
> (`curated`, **not** clinically validated); a new `appointment_symptoms` table records
> each selected symptom as `kind = catalogue | free_text` with a booking-time **name
> snapshot**, a shape `CHECK` and two partial unique indexes for duplicate suppression;
> and `appointments` gains `symptom_onset_code` (a closed seven-answer vocabulary — never
> a forced date) plus an optional note. Migration `b3d7e91f6a24` (guarded, forward-only,
> no backfill). Two routes were added (`GET /api/v1/symptoms`,
> `GET /api/v1/symptoms/onset-options`) and the two booking payloads gained four optional
> fields; every appointment payload now carries `symptoms[]` and the onset answer.
> Reschedule and transfer copy the complaint forward while the original visit keeps its
> own rows. The browser-side search **reuses** `lib/bangla-name-sense/normalize.js` and
> adds only multi-alias lookup plus a speciality *tie-break*; nothing is pre-selected and
> neither age nor sex is passed to the picker. Verified in this session: **25** new
> appointment integration tests and **9** shipped-catalogue data tests pass, the
> appointment module is **50 passed**, the full backend suite is **389 passed / 9 failed**
> where all nine failures are a pre-existing isolation defect in
> `backend/doctor/tests/test_doctor.py` (unmodified, last committed 2026-11-12; recorded
> as the report's **O-2**), frontend **135/135** `node --test` (39 new) and `next build`
> **exit 0**. **No browser run was performed for this feature** and the running demo
> containers still carry the previous images, both stated in the report (§12). Nothing was
> moved, renamed or deleted, so no manifest entry is due. Nothing was staged, committed or
> pushed.
> While reconciling, the maintenance check found **index drift**: `find docs -type f -name
> '*.md'` reports **72** files while 69 were registered. One is the report added above
> (rows 69 → **70** in the subject trees); the other two are `docs/chatgpt/` planning
> documents that the `chatgpt/` section described as "one unregistered document".
> `AMSDP_Configurable_Multi-Sector_Architecture_Implementation_Plan.md` had never been
> mentioned at all; `AMSDP_Project_Handover_2026-11-12.md` is unregistered by an earlier
> revision on purpose. Both are now listed in that section, neither is moved or adopted,
> and the snapshot line states the on-disk total (72) with that split made explicit.

> **Revision 22 — 2026-11-16**, task `AMSDP-SYMPTOM-01`, **Phase 1 (runtime)** — no new
> document, so the registered row count stays **70**; the existing
> `implementation/AMSDP_Appointment_Symptoms_and_Onset_Implementation_Report_V1.0.md`
> gained a §18 ("Phase 1 — demo runtime rebuild and browser verification") and its row
> now records the real size, **67,128** bytes from `wc -c`. In outline: migration
> `b3d7e91f6a24` verified applied, 79 catalogue rows untouched, 5 320 audit rows intact
> and **no database reset**; `amsdp-appointment` and `amsdp-frontend` rebuilt and only
> those two containers recreated (the other seven were deliberately left running — no
> other service enforces `symptom.*` or maps the new tables, recorded as O-15); both
> healthy, `/health` and `/health/ready` 200. Verified through the **frontend proxy**
> (the browser's own path): 79 items, 79 `name_bn` and 79 `name_en`, 13 categories,
> seven onset codes, 401 unauthenticated, 403 for `include_inactive` as `receptionist`
> versus 200 as `org_admin`. Six bookings covering no symptom / one / three / free text
> / onset-only / mixed all returned **201** with the expected rows and audit metadata
> (counts, ids and the onset code — never the patient's words); an unknown symptom id
> and an invalid onset code both returned **422** without leaving a partial record. The
> shipped matcher, run against the live entries, resolves `জ্বর`→`fever`,
> `fever`→`fever` and the synonym `গা গরম`→`fever`. A **real-Chrome** run (Playwright
> 1.63 driving the installed Google Chrome) signed in through the login form and drove
> the picker by keyboard: focus sampled after every keystroke of `জ্বর` stayed in
> `book-symptoms-input`; `ArrowDown`/`Enter` added chips for Bangla, English and the
> patient's own words; chip removal returned the caret; and the booking reached the
> server as `POST /api/v1/appointments` **201** with the free text verbatim —
> **34/35 checks**, the single failure being the app-wide pre-existing React hydration
> errors (#418/#423) that also fire on `/dashboard` and `/patients` (new **O-12**). The
> detail-dialog read-back was **7/7**. O-1 and O-3 are now closed; new O-11 (Banglish
> queries do not match), O-13 (token numbers collide across doctors on one date), O-14
> (seven verification appointments left in the demo DB) and O-15 (seven images still
> carry the pre-change `common/`) are recorded for the owner. Nothing was moved,
> renamed or deleted, so no manifest entry is due; `git status` is byte-identical to
> the pre-phase snapshot, nothing staged, nothing committed, nothing pushed, `HEAD`
> still `133ce83`.

> **Revision 23 — 2026-11-16**, task `AMSDP-APPT-LIST-UX` — appointment UX refactor
> (cards, toolbar, server-paged list). **No new document**, so the registered row count
> stays **70**: the existing
> `implementation/AMSDP_Appointment_Calendar_View_Implementation_Report_V1.0.md` gained a
> §11 and its row now records the real size, **40,404** bytes from `wc -c`. In outline: the
> calendar card became a patient-first four-row card (name + token, `time · doctor`, the
> status **in words** as well as colour, the chamber snapshot), with the fourth card in a
> week cell replaced by an `আরও N` control (`chipLayout()`/`moreLabel()` in
> `lib/calendar/grid.js`, pure and tested); the ad-hoc header became `PageHeader` +
> `Toolbar`/`Filter`/`SearchInput`/`Select`/`BranchSelect` with a 300 ms debounced search
> and a clear-filters action that appears only when something is filtered; and `তালিকা`
> became a server-paged view over one new read-only route,
> `GET /api/v1/appointments/list` (search on name/mobile/token, doctor/status/branch/date
> filters, whitelisted sort with `422` on anything else, `25/50/100` pages, envelope
> `{items,total,page,limit,pages}`, branch scope from the token with a non-disclosing
> `404`), behind a new pure client model `frontend/lib/calendar/list.js`. **No scheduling,
> lifecycle or queue rule changed**; no migration; no write path added. Verified: frontend
> **146/146** `node --test` (8 new `calendar-list`, 2 new render, 1 new contract test),
> `next build` **exit 0** (`ƒ /appointments 18.5 kB`), backend appointment suite
> **76/76** (26 in the new `test_appointment_list.py`), both images rebuilt and healthy,
> live probes `200/42` rows with `pages=9`, page 2 → 17 rows, `sort=patient` → A→Z,
> `422` on bad sort/order/date/limit, `404` on an out-of-scope branch, `401` without a
> token, `q=%`/`q=_` → 0 rows, and a **real-Chrome** run of the shipped page at **22/22**
> checks (cards, `আরও 1`, sortable headers with `aria-sort`, search 25→2, clear-filters).
> One measured inconsistency is recorded as **O-S**: the grid endpoint is
> organization-scoped (41 rows over two branches) while the new list is branch-scoped
> (37 rows), because `.clinerules` §3 requires the latter — so the header now prints the
> grid count only while the calendar is visible. New **O-T** (a chip falls back to
> `#<id>` for doctors absent from `/api/v1/doctors`; demo data), **O-U** (pager digits stay
> Latin beside API-valued dates) and **O-V** (preflight off ⇒ the shared `Button` keeps the
> UA border; predates this task) are recorded; **O-N** is narrowed by the Chrome pass but
> not closed. Nothing moved, renamed or deleted, so no manifest entry is due; nothing
> staged, committed or pushed.

> **Revision 24 — 2026-11-16**, task `AMSDP-RESTART-RUNBOOK` — **one new document**, so the
> registered row count goes **70 → 71**: `deployment/AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md`
> (14,427 bytes, `wc -c`), with a new row under `deployment/`. It answers the owner's
> question *"do I have to restart the whole platform to see a code change?"*: **no for the
> change already delivered** — `amsdp-frontend-1` and `amsdp-appointment-1` were recreated after
> the code changed (up 49 min / ~1 h while the other eight had been up 11–29 h), all ten
> `healthy`, `GET /api/v1/appointments/list` without a token answers `401` (so the route is in
> the running image), `/appointments` answers `200`, and the Chrome pass was 22/22 — and **yes
> for any further change**, because the source is `COPY`ied into the images and compose mounts no
> code, so `docker compose restart` is a no-op for code and `backend/common/` forces all eight
> backend rebuilds. It ships `_tools/amsdp_rebuild.sh` (auto-detects changed services, rebuilds
> only those, waits for readiness, then verifies; `--check` and `--verify` are read-only and were
> the modes run here — the apply path was not re-run because nothing needed rebuilding). No
> schema change, no migration, no data touched; nothing staged, committed or pushed. New open
> items **O-W** (`_tools/` is untracked), **O-X** (readiness is not behavioural proof) and
> **O-Y** (this index recorded 2 `docs/chatgpt/` files; the tree holds 4 — header corrected to
> the verified **74 = 70 + 4**, and the drift left visible for the owner). `README.md` also gained
> two rows in its command table so the new script is discoverable from where restarts are already
> documented.

> **Revision 25 — 2026-11-16**, task `AMSDP-APPT-FILTER-DIAGNOSIS` — **one new document**, so the
> registered row count goes **71 → 72** and the on-disk snapshot **74 → 75**
> (72 in the `docs/` trees + 4 `docs/chatgpt/`):
> `audit/AMSDP_Appointment_Calendar_Filter_Diagnosis_V1.0.md`, with a new row under `audit/`. It
> answers the owner's question *"why doesn't the search box or the Status/Branch filter change the
> appointments on the calendar?"* with a diagnosis only: **in Week and Day view the search box and
> both pickers write only into the paged list's query state, while the grid is rendered from a
> separate `GET /api/v1/appointments` request built solely from the calendar window and the doctor**
> — measured as **0** `/appointments` requests after typing a name (chips stayed at 40) and a
> correct `GET /appointments/list?q=Tariqul&status=CANCELLED&branch_id=…` on switching to List.
> Findings F-1…F-9 (the grid endpoint has no `q`/`branch_id` and the page never sends the `status`
> the endpoint does support; grid is org-scoped while the list is branch-scoped, 47 vs 42 for a
> receptionist; the list silently clamps to the visible week; no highlighting; an unknown status
> returns `200`/0 rows; no names in the grid payload; a source-contract test that **asserts** the
> defective request shape and a therefore green 146/146 suite; Bangla-name search unverified for
> lack of data), per-filter and per-view evidence matrices, four root-cause classes, minimal
> correction options with blast radius, and two owner decisions it deliberately does not take —
> **O-AA** (should the calendar be branch-scoped like the list?) and **O-AB** (may a search leave
> the visible week?). No code, data, schema or migration was changed; the diagnosis tooling lives in
> `/tmp/amsdp_diag/` and was not committed; nothing staged, committed or pushed. New open items
> **O-Z** (filters do not reach Week/Day), **O-AC** (test-contract gap) and **O-AD** (Bengali-name
> data gap).
> **Revision 26 — 2026-11-16**, task `AMSDP-CALENDAR-FILTER-01` — **no new document**, so the
> registered row count stays **72** and the on-disk snapshot stays **75**; two registered
> documents gained an appended section (nothing moved, renamed, deleted or rewritten):
> `implementation/AMSDP_Appointment_Calendar_View_Implementation_Report_V1.0.md` (**§12**, file
> 40,404 → 67,732 bytes) and `audit/AMSDP_Appointment_Calendar_Filter_Diagnosis_V1.0.md`
> (**Part I — Resolution**, 45,613 → 50,236 bytes, plus a `RESOLVED` line in its header). The task
> implements the correction the Revision 25 diagnosis only described: the toolbar's search box and
> its **Status**/**Branch** pickers now reach **Week and Day** as well as the list, from one shared
> predicate module (`backend/appointment/appt_filters.py`) and one client filter builder
> (`buildFilterParams`), with a new counts-only `GET /api/v1/appointments/matches` date index that
> tells the calendar *where else* a search matched (`near` ordering, cap 120 + `truncated`), a
> banner with a one-click route to the nearest other date, `<mark class="appt-cal-hit">`
> highlighting on the name and the token, **422** for an unknown status or a malformed date
> instead of a silent empty grid, names joined into the grid payload (replacing the 30 per-week
> patient lookups the diagnosis measured), and `appointment.read` required on the grid route. The two decisions the diagnosis
> left open were taken as **D-1 branch-scoped** (the calendar follows the token's branch — 37 rows
> for the demo receptionist, `404` for an out-of-scope branch) and **D-2 the search may leave the
> week** (the banner says so). Evidence: frontend **167 passed / 0 failed**, backend **108 passed**,
> live API probes (10 cases incl. no-token `401`, out-of-scope `404`, `q=%` literal, unknown
> status `422`), and a real-Chrome run of **24 recorded steps across two roles** with
> `consoleErrors: []` / `failedResponses: []` — which is also what caught a sentence defect the
> counts could not (`"1 more matches on 1 other dates"`), fixed by `matchesBannerKey` plus three
> EN/BN keys. No schema change, no migration, no product rule changed; nothing staged, committed
> or pushed. New open items **O-AG** (D-1/D-2 not yet filed in `docs/decisions/`), **O-AH** (the
> 120-date index cap) and **O-AI** (cards-per-cell under a filter); **O-S**, **O-T**, **O-Z**,
> **O-AA**, **O-AB** and **O-AC** are closed, **O-AD** and **O-N** remain open.
> **Revision 27 — 2026-11-17**, task `AMSDP-HYBRID-SAAS-ARCH-2026-11-17` — **six new documents**,
> so the registered row count goes **74 → 80** (the 74 rows before included 3 `chatgpt/` planning
> files; 71 were `docs/`-tree documents, and 71 + 6 = **77** `docs/`-tree files on disk, verified
> with `find`; plus 4 `docs/chatgpt/` = **81** total on disk against **80** registered rows).
> All six live in a **new subfolder**, `architecture/saas/`, registered above as its own sub-table
> rather than as six rows in the `architecture/` table — the folder is one coordinated set, not six
> independent documents. Sizes are `wc -c`: architecture specification **57,124**, current-state
> audit **41,705**, IAM specification **41,112**, tenant/organization specification **34,421**,
> subscription/entitlement specification **33,204**, implementation roadmap **35,588**.
> What the set is: a single, mutually cross-referenced specification of the multi-tenant SaaS
> layer — the request pipeline and module keys, a corrected audit of what the tree does today
> (R-01…R-18, C-1…C-9), identity and authorisation, tenant lifecycle, subscription/entitlement
> (including the `entitlements_version` cache contract and the numeric-limit model) and a phased
> roadmap (Phases 0–5+, risk register K-1…K-11, abort criteria, requirement traceability).
> **One canonical open-item registry** — `O-SaaS-1…O-SaaS-16`, defined once in the architecture
> specification §14.3; every other document cites those ids and none mints its own.
> Nothing was implemented: **no code, schema, migration, endpoint, component, test or running stack
> was touched**, so no test suite was run and nothing is claimed as `TESTED` or `VERIFIED` from this
> task. No existing document was moved, renamed, overwritten or deleted, so no manifest entry is
> required (§11); `architecture/saas/` is a subfolder **inside** the §11 tree, not a new top-level
> output location. Nothing was staged, committed or pushed. No new index-level open item: the
> substantive ones are the sixteen `O-SaaS` entries in the architecture specification §14.3, which
> is where they belong (one registry, one place).
> **Revision 28 — 2026-11-17**, task `AMSDP-CHATGPT-REFERENCE-DOCS-ADOPTION-2026-11-17` — **no new
> document written, two existing documents newly tracked and registered**: on owner instruction the
> two remaining ChatGPT-produced reference documents in `docs/chatgpt/` were added to the repository
> — `AMSDP_Configurable_Multi-Sector_Architecture_Implementation_Plan.md` (40,267 bytes, 1,337
> lines, SHA-256 `5a988b00…ade58a3f8`) and
> `AMSDP_Connect_Proposed_Communication_and_AI_Capabilities.md` (20,944 bytes, 509 lines, SHA-256
> `4954cf81…7a7bc52e`), both self-dated 2026-11-16. Registered row count **80 → 81** while the
> on-disk snapshot stays **81** (77 `docs/`-tree rows + 4 `chatgpt/` rows), so for the first time
> **every** markdown file in `docs/` has a row. Consequences recorded rather than assumed: the
> `chatgpt/` section heading and prose were rewritten from "three documents, two unregistered" to
> "four, all registered", and a `Read when`/`Owner` cell was corrected on the multi-sector row —
> these are table corrections under §12, not a rewrite of any document's content. **O-D** is closed
> as to *ownership* (the owner supplied these files, so provenance is established) and stays open as
> to *placement* (folding the folder into `audit/` or `governance/` is still the owner's call);
> **O-Y** (the `chatgpt/` count drift, open since Revision 24) is **closed** — 4 files on disk, 4
> rows. **Nothing moved, renamed, overwritten or deleted**, so no migration-manifest entry is
> required (§11); both files were added byte-for-byte as supplied, which the SHA-256 values above
> pin. Both remain **reference material, not authority** (§1) and neither authorises implementation
> — the Connect document says so itself. Credential scan of both files (`ghp_`, `sk-`, `AKIA`,
> private-key blocks, `api_key`/`password` assignments, long `Bearer` tokens): **0** hits. **No
> code, schema, migration, endpoint, test or running stack was touched**, so no test suite was run
> and nothing is claimed `TESTED` or `VERIFIED`; no new index-level open item is raised.
> **Revision 29 — 2026-11-17**, task `AMSDP-HYBRID-SAAS-DECISION-RECONCILIATION-2026-11-17` —
> **one new document, no document moved**: all six documents of the `architecture/saas/` set were
> revised **in place to Revision 2** to reconcile them against the Product Owner's decision packet
> (`O-SaaS-1…O-SaaS-16` plus directions A1–A4), and the reconciliation report itself
> (`governance/AMSDP_Hybrid_SaaS_Decision_Reconciliation_Report_V1.0.md`, 25,554 bytes) is the one new
> file. Registered rows **81 → 82**, on-disk snapshot **81 → 82** (78 `docs/`-tree rows + 4 `chatgpt/`
> rows), so every file on disk still has a row. Only the six size cells and their *Read when* text in
> the `architecture/saas/` sub-table were updated (post-revision `wc -c`: 98,511 / 46,232 / 46,345 /
> 39,178 / 37,293 / 43,005 against 57,124 / 41,705 / 41,112 / 34,421 / 33,204 / 35,588 at Revision 27). What changed in the set, in one line each: the architecture
> specification gained the ADR register (§12), traceability (§13), the **closed** decision registry
> with verbatim rulings (§14.3) and the engineering questions `EQ-1…8` (§14.3.1); the audit kept every
> finding **verbatim** and gained correction notes only, because its questions A-1…A-5 are now decided
> and its evidence grades are untouched; IAM gained multi-membership (§8, ADR-SAAS-014 superseding 013)
> and converted its open items into an applied-rulings table; the tenant specification gained the
> second-operator suspension (O-SaaS-14) and two-approver closure with data retained by default
> (O-SaaS-16); the subscription specification gained the settled platform-audit split (O-SaaS-2 option
> A), the approved ten module keys (O-SaaS-4) and explicitly does **not** create billing columns
> (O-SaaS-6); the roadmap converted its "decisions required" gates into "decisions applied" and moved
> **multi-membership from Phase 5+ into Phase 2** (`EQ-1…3`), adding the platform-audit table (2.15) and
> the two-person primitive (3.11 → 3.12). **Two-axis status** (decision vs evidence) is used
> throughout, `PROPOSED` is now a declared synonym of `SPECIFIED`, and **no decision advanced any
> evidence grade**: no code, schema, migration, endpoint, component, test or running stack was touched,
> so no suite was run and nothing is claimed `TESTED` or `VERIFIED`. Nothing was moved, renamed,
> overwritten or deleted, so **no migration-manifest entry is required** (§11). Nothing was staged,
> committed or pushed. Index-level open items: none raised — the set's open questions are `EQ-1…8`
> (engineering) plus `EQ-7`, which is explicitly an **owner** question, both already registered in
> architecture specification §14.3.1 rather than here.
> *(Post-commit note, 2026-11-17 — the owner subsequently instructed the commit: the reconciliation
> landed as `597d9b1`, `docs(saas): reconcile the six-document SaaS set with the owner decision
> packet`, 8 files / +1,220 −346, pushed to `origin/hackathon-mvp` and verified after the push. The
> clause above recording "nothing staged, committed or pushed" is the state **at the end of that
> task**, kept as written; Revision 30 records what followed. See
> `governance/AMSDP_Hybrid_SaaS_Decision_Reconciliation_Report_V1.0.md` §M.1.)*
> **Revision 30 — 2026-11-17**, task `AMSDP-SAAS-POST-COMMIT-CORRECTION-2026-11-17` — **no new
> document, no move, no rename**: a documentation-only correction of three records in the six-document
> SaaS set and its reconciliation report. (1) **O-SaaS-15 / MFA.** The set had described operator MFA
> as `DEFERRED` with the risk "accepted for MVP" and MFA as the "first post-launch hardening item",
> which reads as optional or permanently accepted. It now separates three contexts — **hackathon MVP**
> (temporary exception, explicitly documented as a security risk, restricted to a limited authorised
> operator group), **production launch** (MFA **mandatory before any platform operator receives
> production access**) and **post-launch** (MFA already in place) — in architecture §1.5, the new
> §9.3 rule 7, §11's non-goal row, §14.3 and §14.4; IAM §13, §13.1, the new **§13.2** and §14.1; and
> the roadmap's phase table, §6.1, §8, §9.4, the new **§9.6 production-launch gate** and §14.1. No
> provider, protocol, enrolment flow, implementation status or test result was invented: MFA remains
> `NOT IMPLEMENTED` and every §9.6 gate box is unsatisfied. (2) **A3 profiles.** The report and one
> roadmap line still said "internal/dedicated"; both now state the approved set — `private`,
> `government`, `ngo`, `community`, `outreach` — as configurable presets independent of deployment
> pattern. Architecture §2.2 was already correct and was not rewritten. (3) **Commit status.** The
> report's header, §B, §E, §H, §K and §L no longer describe the reconciliation as uncommitted,
> unpushed or "sitting in the working tree"; §M records the commit, the push and this amendment as a
> subsequent documentation-only act, without rewriting the original task narrative. All three changed
> documents carry a **Revision 3** history entry (architecture §15.1/§15.3, IAM §15.1/§15.3, roadmap
> §15.1/§15.3); this index updated only their size cells, their *Read when* text, the report row and
> this revision block. **No decision, `A1–A4` direction or `EQ` question changed** (`EQ-4`, `EQ-5`,
> `EQ-7` remain open), **no document moved, renamed, overwritten or deleted** (no manifest entry,
> §11), and **no code, schema, migration, endpoint, component, test or running stack was touched**, so
> no suite was run and nothing is claimed `TESTED` or `VERIFIED`. Row count unchanged at **82**. No
> new index-level open item.

> **Revision 31 — 2026-11-17**, task AMSDP-MVP-FEATURE-CATALOGUE-2026-11-17 — **one new document**: product/AMSDP_MVP_Feature_Catalogue_and_Acceptance_Checklist_V1.0.md, a feature-level catalogue and acceptance checklist for the AMSDP Hackathon MVP. No code, schema, migration, endpoint, component, test or running stack was touched. Row count increased from 82 to 83.

> **Revision 32 — 2026-11-19**, task `AMSDP-APPT-RELIABILITY-01` — **two documents registered**:
> `audit/AMSDP_Appointment_and_Calendar_Reliability_Gap_Analysis_V1.0.md` (created by the read-only
> analysis task on 2026-11-19, which recorded its own missing index entry in its §12 and supplied the
> pending line) and `implementation/AMSDP_Appointment_and_Calendar_Reliability_Remediation_Report_V1.0.md`
> (the remediation of all 19 findings: 28 new backend tests, 9 new frontend tests, 3 grid tests, one
> production build; two findings closed only in part, with the owner decisions that would close them).
> No document was moved, renamed or deleted, so no migration-manifest entry is required. Row count
> increased from 83 to 85 registered, against 88 files on disk. **Open item O-3 (reported, not
> fixed):** two documents on disk are still unregistered — `implementation/AMSDP_QUE-006_Queue_Voice_Announcements_Catalogue_Addition_V1.0.md`
> and `governance/AMSDP_RBAC_Discovery_and_Current_State_Audit_V1.0.md`. Both belong to other
> workstreams whose work is still uncommitted; `.clinerules` §11 says documents of uncertain
> ownership are reported and left in place, so no row was invented for them here.

> **Revision 33 — 2026-11-19**, task `AMSDP-APPT-OWNER-DECISIONS-01` (documentation half, owner
> decision **Q6**) — **two documents registered, no document moved, renamed or deleted** (no
> migration-manifest entry, §11):
> `architecture/AMSDP_Appointment_Types_Capacity_and_Capability_Spec_V1.0.md` (the behavioural
> specification of Q1–Q5: appointment types and the outside-session override, the `slot_allocations`
> capacity guarantee with its stated limits, the capability catalogue and the closed delegable list,
> the check-in matrix, the grant endpoints, the audited schedule/session/policy events) and
> `implementation/AMSDP_Owner_Decisions_Q1_Q5_Appointment_Reliability_Implementation_Report_V1.0.md`
> (what was built and what the evidence for each claim is, plus open owner items O-1…O-7).
> Three existing records were **appended to, never rewritten**: the gap analysis gained
> **Appendix D** (closure status of all 19 findings — F-01 and F-18 are now closed, superseding the
> front matter's "closed only in part"), the remediation report gained **§10** (same two closures),
> and — outside this index — the RBAC audit gained a capability-catalogue delta. The size cells for
> both appended reports were refreshed and their *Read when* text updated; the predecessor's
> **open item O-3** is unchanged, so the RBAC audit and the QUE-006 catalogue addition remain
> unregistered by their own workstreams. Row count increased from 85 to **88 registered**, against
> **90** files on disk (the same two documents remain unregistered under **O-3**, which this
> revision does not touch). No product code, schema, migration, endpoint, component or test was touched
> by *this documentation task*; the suite results it cites belong to the implementation task and are
> attributed to it, not claimed here.

> **Revision 34 — 2026-11-20**, task `AMSDP-QUE-006-OD-1` — **one document registered, no document
> moved, renamed or deleted** (no migration-manifest entry, §11):
> `implementation/AMSDP_QUE-006_OD-1_Browser_Speech_Synthesis_Implementation_Report_V1.0.md`
> (the browser-native Web Speech API mechanism for QUE-006 under owner decision OD-1: the adapter,
> the approved Bangla/English content with the token-serial pronunciation rule, voice selection that
> never substitutes a language, activation/autoplay refusal detection, duplicate and overlap control,
> the `/queue` operator boundary, 49 new frontend tests with the exact command and result, and open
> items O-1…O-10 — including the room clause no queue payload can supply, the absent facility
> configuration (OD-2), the absent server-side event and audit, and the fact that **no browser or
> device playback run was performed**, so nothing is claimed VERIFIED).
> This revision also refreshes the snapshot counts in the header (90 → **91** on disk, 88 → **89**
> registered, subject-folder rows 75 → **76**). **Open item O-3 is unchanged**: the previous two
> revisions already record that `implementation/AMSDP_QUE-006_Queue_Voice_Announcements_Catalogue_Addition_V1.0.md`
> and `governance/AMSDP_RBAC_Discovery_and_Current_State_Audit_V1.0.md` remain to be registered by
> their own workstreams, and this revision does not adopt them either. No backend file, schema,
> migration, endpoint, permission or product document was touched by this task; the frontend suite
> result it cites belongs to that implementation task.

> **Revision 35 — 2026-11-20**, task `AMSDP-QUE-006-OD-1` (count correction only) — **no document
> registered, moved, renamed or deleted; no row added**. Revision 34 stated "91 on disk"; the
> measured figure is **92** (`find docs -name '*.md' | wc -l`), and the subject-folder count is
> **77**, not 76, because the 92nd document is
> `audit/AMSDP_Phase_3_Queue_DQDS_QUE-006_Gap_Analysis_V1.0.md` — on disk, but neither named nor
> registered here. It was created by task `AMSDP-PHASE-3-GAP-ANALYSIS` (read-only discovery,
> 2026-11-20), and that task deliberately supplied its own row in its **Appendix C** "for owner
> review, not applied"; this revision **does not apply it** either — an index row is the index
> owner's editorial decision, not a side effect of correcting a count. The arithmetic therefore
> reads: **89** registered + the **2** documents recorded under **O-3** + this **1** unregistered
> gap analysis = **92** on disk. **O-3 is unchanged**, and committing the two documents it names
> (done in the same push as this revision) does not register them here.
> No code, schema, migration, endpoint or test was touched. The figure is a measurement, not a
> verdict: nothing about the gap analysis is ACCEPTED by being counted. Two stale **size cells**
> were refreshed to the bytes on disk (measurements only, no text rewritten): this task's own
> report row (26,520 → **28,119**, this revision's §15.1 amendment), and
> `implementation/AMSDP_Phase_0_MVP_Scope_and_Phase_1_Operational_RBAC_Implementation_Report_V1.0.md`
> (16,394 → **41,767**, grown by that document's own Phase-1D capability record of 2026-11-18,
> which is not this task's work).

---


> **Revision 36 — 2026-11-20**, task `AMSDP-QUE-006-DOCTOR-NAME-REMOVAL-AND-AUDIO-CATALOGUE` — **two new documents registered under `implementation/`**, so the registered row count goes **89 → 91** and the on-disk snapshot stays **92**: `implementation/QUE-006_AUDIO_GENERATION_CATALOGUE.md` — complete audio generation catalogue (28 recording assets for the doctor-name-free QUE-006 announcement composition strategy), and `implementation/QUE-006_Doctor_Name_Removal_and_Audio_Catalogue_Implementation_Report.md` — implementation report covering doctor-name removal, the four approved sentences, test results, and remaining limitations. No document was moved, renamed or deleted; no migration-manifest entry is required (§11).
> **Revision 37 — 2026-11-20**, task `AMSDP-QUE-006-GEMINI-TTS-UTILITY` — **one new
> document registered under `implementation/`**: `implementation/QUE-006_Gemini_Audio_Generation_Implementation_Report.md`
> — the standalone Gemini TTS audio-generation utility in `scripts/que-006-audio/`
> (10 modules + README, no dependency added), the command runs that were actually
> executed with their observed exit codes, the honest state of the asset set
> (**1 of 28 clips on disk** — the deliberate 300 ms silent pause; the 27 spoken
> clips are not generated because `GEMINI_API_KEY` is absent), container-structure-only
> validation with no audio decoder on the machine, the declared
> `en.phrase.no-room` comma override awaiting an owner decision, and the fact that
> nothing in it is VERIFIED or ACCEPTED.
>
> **Count recheck (mechanical, not a tally).** `Get-ChildItem docs -Recurse -Filter '*.md'`
> now returns **95** documents — **11** at the `docs/` root, **80** across the subject
> folders, **4** in `chatgpt/`. Matching every disk basename against this file's text
> finds **94** named and **1** unregistered:
> `docs/AMSDP — E-Health Hackathon Concept Note & Application Summary.md`, an
> owner-controlled document (§11) that this task has no authority to register or
> annotate. The running row tally was **91** after Revision 36 and is **92** after
> this one, so the tally understates the mechanical count by two — a drift of the
> same kind already recorded for O-3, carried forward here as **open item O-4**
> rather than guessed at. The subtitle below now carries the verified 95/94 figures
> instead of the stale 92/89. No document was moved, renamed, overwritten or
> deleted; no migration-manifest entry is required (§11).
>
> **Revision 38 — 2026-11-20**, task `AMSDP-QUE-006-GEMINI-TTS-UTILITY` (continuation) —
> **no document added, moved, renamed or deleted**, so the registered row count stays
> **92** and the on-disk snapshot stays **95** (94 named, 1 intentionally unregistered;
> O-4 open). Two measurement/content refreshes only:
> `implementation/QUE-006_Gemini_Audio_Generation_Implementation_Report.md`
> (18,327 → **26,986**, grown by its own §11 Revision 2 record) and that row's
> *Read when* text, which previously stated two facts that verified runtime state has
> since contradicted: the key is no longer absent but **rejected** by Google
> (`API_KEY_INVALID`; the resolved value is 35 characters, not the 39 of an AI Studio
> key), and `ffmpeg`/`ffprobe` 9.1 **are** installed and now used, so validation is
> container-plus-codec rather than container-only. The utility gained
> `scripts/que-006-audio/lib/decode.mjs`, key-shape diagnostics (`describeKeyShape()`)
> and an `api-key-invalid` error classification; nothing was generated (still
> **1/28** clips on disk) and nothing is VERIFIED or ACCEPTED.
>
> **Revision 39 — 2026-11-20**, task `AMSDP-QUE-006-GEMINI-TTS-UTILITY` (continuation) —
> **no document added, moved, renamed or deleted**; registered rows stay **92**, on-disk
> snapshot stays **95** (O-4 still open). One measurement/content refresh: the same
> report (**26,986 → 36,519**, grown by its own §12 "Revision 3" record) and that row's
> *Read when* text. The utility is no longer Gemini-only: it now selects a provider
> (`--provider gemini|elevenlabs`, default gemini) over two new modules
> (`lib/elevenlabs-tts.mjs`, `lib/provider.mjs`) plus a shared `lib/tts-error.mjs`.
> Verified in this session: syntax of all 16 modules, the catalogue self-check, both
> dry-run paths, absence-of-key exit codes, `validate.mjs` (still 1/28), and — most
> importantly — a **live 401 from `api.elevenlabs.io` with a placeholder key**,
> classified `api-key-invalid` with `stopRun` and followed by a probe short-circuit.
> **No ElevenLabs clip was generated** (no valid key exists) and **no claim is made that
> Bangla works** on `eleven_multilingual_v2`: the documented language list returned
> HTTP 403 to this session, so the preflight probe and a native speaker remain the only
> acceptable evidence. Nothing is VERIFIED as audio and nothing is ACCEPTED.

> **Revision 40 — 2026-11-21**, task `AMSDP-QUE-006-GEMINI-TTS-UTILITY` (continuation) —
> **no document added, moved, renamed or deleted**; registered rows stay **92**, on-disk
> snapshot stays **95** (O-4 still open). One measurement/content refresh: the same
> report (**36,519 → 43,034**, grown by its own §13 "Revision 4") and that row's size
> cell. A real ElevenLabs key turned up in `.env.local`, but **under a voice-id variable
> name**, and it authenticates while being **unscoped** for every endpoint the utility
> uses (`401 missing_permissions … models_read / voices_read`) — so the run stays blocked
> on an owner action, not on code. That live data exposed and fixed three defects:
> `key-permissions` is now classified separately from a rejected key (naming the missing
> scope instead of advising a pointless re-copy), a synthesis-only least-privilege key is
> no longer hard-failed by the model/voice listing checks, and a stale 6-character
> `ELEVEN_LABS_API_KEY` can no longer silently shadow a complete key in `.env.local`
> (the resolver reports what it ignored). Also established: the `GEMINI_API_KEY` value is
> an `sk-` key, not an AI Studio key, which explains every earlier `API_KEY_INVALID`.
> **Still no ElevenLabs clip exists**; still 1/28 assets on disk; nothing VERIFIED as
> audio, nothing ACCEPTED; Bangla on `eleven_multilingual_v2` remains unclaimed.
> **Superseded 2026-11-21 by Revision 41:** 28 recordings are now on disk and 27 of
> them are standardised and technically validated — read the standardisation report
> below before trusting the "1/28" in this row.

> **Revision 41 — 2026-11-21**, task `AMSDP-QUE-006-AUDIO-FORMAT-STANDARDISATION` —
> **one document registered**: `implementation/QUE-006_AUDIO_FORMAT_STANDARDISATION_REPORT.md`
> (**42,041 bytes**), so registered rows go **92 → 93** and the on-disk snapshot
> **95 → 96**. No document was moved, renamed or deleted, and no existing document's
> content was rewritten; **open item O-4** (the index tally understating the mechanical
> document count) is unchanged and unchanged in cause.
>
> The task converted, validated and manifested the audio set under
> `frontend/public/audio/`: **27 WAV masters** (PCM 44.1 kHz/16-bit/mono) and **27 MP3
> playback files** (44.1 kHz/mono/128 kbps CBR), with all **28 originals preserved
> byte-for-byte** in `frontend/.audio-originals-backup/` and hashed in
> `ORIGINALS.json`. The manifest was rebuilt as schema
> `AMSDP-QUE-006-audio-assets/2.0` with 54 verified checksums.
>
> Two contradictions were found by inspecting the filesystem rather than the manifest,
> and both changed what could honestly be delivered. First, `bn/phrase/room-suffix.wav`
> is **byte-identical to the English silence placeholder**
> (`sha256 651d0bac16d2…`, 300 ms, `mean_volume −91.0 dB`), so
> **`bn.phrase.room-locative` (`-এ আসুন।`) has no recording anywhere** — the instructed
> rename to `room-locative.wav` was therefore **not** performed, because it would have
> made a missing Bangla clip indistinguishable from a present one. Second,
> `ffmpeg`/`ffprobe` **9.1 are installed but not on `PATH`**, which the utility now
> resolves explicitly instead of concluding the tools are absent.
>
> **Status: PARTIALLY COMPLETE — 27/28 technically validated, 1 asset missing.** No
> `humanReviewStatus` was set above `pending` and nothing is pronunciation-approved;
> `playable.integratedWithApplication` remains `false` in the manifest and in fact —
> `frontend/lib/announcements/speech-synthesis.js` is untouched and no component reads
> `audio/manifest.json`. Prerecorded-audio playback remains **unimplemented**, and this
> revision makes no claim that any recording has been listened to.
>
> **Superseded 2026-11-21 by Revision 42:** the Bangla locative recording was supplied
> and converted, so the set is **28/28** and the "no recording anywhere" statement above
> no longer describes the tree. The refusal to rename the English silence placeholder
> into the Bangla slot still stands — that decision was correct, and the real recording
> arrived separately rather than being manufactured from a placeholder.

> **Revision 42 — 2026-11-21**, task `AMSDP-QUE-006-BANGLA-LOCATIVE-CONVERSION` —
> **no document added, moved, renamed or deleted**; one existing document **updated in
> place**: `implementation/QUE-006_AUDIO_FORMAT_STANDARDISATION_REPORT.md`
> (**42,041 → 59,816 bytes**, V1.0 → V1.1 with a new §17). Registered rows stay **93**
> and the on-disk snapshot stays **96**. No migration manifest entry was required,
> because nothing was relocated and no content was rewritten — V1.0's §0–§16 are intact
> and the correction is stated in §0.1 and §17, so the earlier "missing recording"
> finding remains on record instead of being erased.
>
> The task converted the recording the owner supplied at
> `frontend/public/audio/bn/phrase/room-locative.mpeg` into the delivery contract.
> **The extension is wrong**: `ffprobe` reports container `mp3`, codec `mp3`, **48 kHz**
> mono, 1.819979 s, 44,973 bytes, `sha256 7c2c58bc…ee3cbd`, `mean_volume −22.1 dB`,
> `max_volume −4.5 dB` — real speech, and a rate that genuinely required resampling.
> Outputs: **master** `bn/phrase/room-locative.wav` (PCM 44.1 kHz/16-bit/mono,
> 160,602 B, `sha256 bc01c501…b98c`) and **playback** `bn/phrase/room-locative.mp3`
> (44.1 kHz/mono/128 kbps CBR, 30,137 B, `sha256 b15c1b16…99f4`), the MP3 encoded
> **from the validated master**, never from the source.
>
> The original is preserved unchanged in both places: the in-tree `.mpeg` still hashes
> to `7c2c58bc…ee3cbd` and its verified copy is at
> `frontend/.audio-originals-backup/bn/phrase/room-locative.mpeg` (`copied-verified`),
> taking the backup record to **29** entries. `manifest.json` was rebuilt as schema
> `AMSDP-QUE-006-audio-assets/2.0` with the entry `bn.phrase.room-locative`,
> `spokenText: "-এ আসুন।"`, `technicalValidationStatus: pass`,
> `humanReviewStatus: pending`, `playbackDerivation: encoded-from-master`, and summary
> `complete: true` (28 masters, 28 playback, 0 missing, 0 failing, **0 human-approved**).
>
> Validation ran **strict** in all three scripts, with `--allow-missing` deliberately
> not used: `validate-audio-assets.mjs` exit 0 (`28/28 pass`, `56` checksums verified,
> `29` preserved originals re-verified, CBR frame spread `0.3 kbps`),
> `validate.mjs` exit 0 (`28/28`), `rebuild-audio-manifest.mjs --check` exit 0
> ("manifest is current"). A before/after SHA-256 baseline of all 70 tree files proves
> the blast radius: **2 files added, none removed, none other modified** except
> `manifest.json`.
>
> Disclosed tool change: `lib/audio-standard.mjs` no longer declares
> `bn.phrase.room-locative` as `missing-content`, and gained an explicit
> `ORIGINAL_SOURCE_BY_ID` override (with `originalCandidatesFor()`) so the master is
> derived from the `.mpeg` rather than from our own 128 kbps playback;
> `standardise-audio.mjs` now shares that candidate list instead of duplicating it.
> **Still unimplemented and unclaimed:** prerecorded-audio playback in the frontend
> (`speech-synthesis.js` untouched, `integratedWithApplication: false`, no component
> reads the manifest), human listening review for all 28 clips (O-3), trailing-silence
> trimming (O-2, now covering this 1.15 s of silence that is **in the supplied
> recording**), and the extra `.m4a` / placeholder files in the served tree (O-7).
> O-1 (record the Bangla locative clip) is **closed**.

> **Revision 43 — 2026-11-21**, task `AMSDP-QUE-006-HUMAN-VERIFICATION-PREP` —
> **one document registered**: `implementation/QUE-006_COMPOSED_ANNOUNCEMENT_HUMAN_VERIFICATION_PREPARATION_REPORT.md`
> (**27,650 bytes**), so registered rows go **93 → 94** and the on-disk snapshot
> **96 → 97** (mechanical count `Get-ChildItem docs -Recurse -Filter '*.md'` = 97,
> re-run in this session). No document was moved, renamed, overwritten or deleted;
> **open item O-4** (the index tally understating the mechanical document count by
> two, one of them the owner-controlled hackathon concept note) is unchanged and
> unchanged in cause.
>
> The task built **human-review preparation tooling only**, entirely inside
> `scripts/que-006-audio/preview/`: **20 composed WAV samples** (5 cases × 4
> announcement patterns) that are byte-for-byte concatenations of the 28 delivered
> clips — no ffmpeg, no re-encode, no trimming; a loopback-only static server; a
> reviewer page that imports the product's own `content.js` so no wording is
> hard-coded; a CSV/Markdown review record; and a headless-Chrome harness
> (`check-page.mjs`, 12 checks over the DevTools protocol, **no new dependency**)
> that **passed 12/12, exit 0, on the current files**. Composition was proven, not
> assumed: 120/120 copied PCM ranges identical to source, 20/20 decode-verified,
> 20/20 captions equal to `buildAnnouncement()`, and `catalogueUnchanged: true`
> across 72 hashed catalogue files (`manifestSha256 f4a10872…a328c`).
>
> **Nothing is approved.** All 28 assets remain `humanReviewStatus: pending`, no
> clip was modified, no product file was touched by this task, and no commit or
> push was made. The report records the measurements that the owner has to judge —
> **Bangla clips carry 0.874–1.388 s of trailing silence each (mean 1.260 s, all 14
> of them) against 0.014–0.331 s for English**, which is why Bangla samples run
> about twice as long — and the open items that block a verdict: the room-number
> range is still an unapproved "1–999" recommendation, the junction pause is 0 ms
> by measurement rather than by decision, the `en.phrase.no-room` override is
> undecided, and no reviewer is named. Human listening (O-3 of the standardisation
> report) remains the missing evidence.
> **Revision 44 — 2026-11-21**, task `AMSDP-QUE-006-VOICE-ROADMAP` —
> **one document registered**: `implementation/QUE-006_VOICE_ANNOUNCEMENT_FUTURE_REFACTORING_AND_IMPLEMENTATION_ROADMAP.md`
> (**93,147 bytes**), so registered rows go **94 → 95** and the on-disk snapshot
> **97 → 98** (mechanical count `Get-ChildItem docs -Recurse -Filter '*.md'` = 98,
> re-run in this session). No document was moved, renamed, overwritten or deleted.
> The header snapshot line, which still read **95 on disk / 94 registered** and
> therefore understated the on-disk count by two after Revision 43, is corrected in
> this revision to **98 / 95** with the composition **11** at the `docs/` root,
> **83** across the subject folders and the **4** `docs/chatgpt/` documents
> (11 + 83 + 4 = 98). The registered tally moved by one, not by three: the two
> documents the old line failed to count were already on disk, so the remaining
> **98 − 95 = 3** difference is the pre-existing registration gap already recorded
> as Revision 32's **O-3** and Revision 43's **O-4**, unchanged in cause and in
> size by this revision.
>
> The task was **documentation and inspection only**. It records the Product
> Owner's decision that the current English and Bangla announcement output is an
> **approved DRAFT** — recordings and composition retained, no re-recording, no
> refactoring, and explicitly **not** audio-quality, pronunciation or production
> acceptance (§2) — and it classifies every QUE-006 feature with one evidence-based
> status from the seven permitted values: **two** independently verified (the audio
> catalogue's technical integrity; the isolated preview harness), **six** awaiting
> an owner decision, **nine** not implemented at all, the rest IMPLEMENTED BUT NOT
> VERIFIED. The material findings, all from this session's inspection:
> **no facility announcement configuration exists** (`organizations.config` has
> `queue_config`, `appointment_config` and `registration_policy` only), and the
> audited `appointment_config.py` route template is gated on `org.manage`, which
> **`branch_admin` does not hold** — so the approved configuration boundary cannot
> be reached without an owner decision (**POD-5**); **no room exists on a queue
> entry** (`QueueEntry`, `models.py:854-882`), so the with-room templates are
> unreachable (**POD-2**); the queue `call` action still **has no user interface**
> (QOP-001), so nothing can trigger an announcement; the speech adapter reports
> **`start`, not completion**; the **remote local-agent installation architecture has
> zero artefacts** in code or docs; and `frontend/public/audio/` holds **72 files
> against 56 manifest references**, leaving **15 unreferenced** (13 `.m4a`, one
> `.mpeg`, one mislabelled `room-suffix.wav`) for O-7.
>
> **Tests run in this task:** the four announcement suites — **53 tests, 52 pass,
> 1 skipped, 0 fail** (the skip is the JSX compile check; `next/dist/build/swc` is
> unavailable in this install). **Nothing is approved, nothing is implemented, no
> production code, asset, manifest, schema or permission was changed, and no commit
> or push was made.** Twelve Product Owner decisions (POD-1…POD-12) and the human
> listening review (O-3) remain open; the recommended next task is the isolated
> prerecorded playback engine, and it must not start without authorisation.
>
> **Revision 45 — 2026-11-21**, task `AMSDP-QUE-006-MASTER-IMPLEMENTATION` —
> **eight documents registered**, all in `implementation/`: the master plan
> (19,772 B), the W1 prerecorded-playback report (9,364 B), the W2 queue-integration
> report (9,159 B), the W3 voice-configuration report (7,519 B), the W4 room-support
> report (4,949 B), the W5 remote-installation report (7,268 B), the W6 asset
> dependency report (5,500 B) and the final implementation/verification report
> (19,529 B). Registered rows go **95 → 103** and the on-disk snapshot
> **98 → 106** (mechanical count re-run in this session:
> `Get-ChildItem docs -Recurse -Filter '*.md'` = 106), composition **11** at the
> `docs/` root, **91** across the subject folders and the **4** `docs/chatgpt/`
> documents (11 + 91 + 4 = 106). No document was moved, renamed, overwritten or
> deleted, so no manifest entry is owed; the remaining **106 − 103 = 3** difference
> is the same pre-existing registration gap recorded as Revision 32's **O-3** and
> Revision 43's **O-4**, unchanged in cause by this revision. Verified mechanically in
> this session: 103 rows whose first cell is a backticked `.md` path, resolving to 103
> distinct files, none duplicated; the three documents on disk with no row are
> `implementation/AMSDP_Phase_3_Queue_DQDS_QUE-006_Gap_Analysis_V1.0.md`,
> `implementation/AMSDP_RBAC_Discovery_and_Current_State_Audit_V1.0.md` and
> `implementation/AMSDP_QUE-006_Queue_Voice_Announcements_Catalogue_Addition_V1.0.md`.
> **Two pre-existing byte figures were also corrected** to match the tree, because the
> index must not disagree with disk: `QUE-006_AUDIO_GENERATION_CATALOGUE.md`
> (15,234 → 17,144 B) and
> `QUE-006_Doctor_Name_Removal_and_Audio_Catalogue_Implementation_Report.md`
> (18,432 → 11,809 B). Only the numbers changed — both prose descriptions were
> checked against the documents and left exactly as their authors wrote them.
>
> The task implemented part of the QUE-006 programme and, just as importantly,
> **refused to implement the rest**. Landed: a pack-driven prerecorded playback
> engine (`segments.js`, `prerecorded-audio.js`), a controller transport switch with
> browser speech demoted to an explicitly configured alternative, a `waiting → called`
> transition rule plus a fire-and-forget page seam, a configuration-precedence
> resolver with organisation isolation, and a facility-side installer agent
> (`scripts/que-006-agent/`) with checksum verification, atomic install, rollback,
> crash recovery and offline use. Verified by **108 tests: 107 pass, 0 fail,
> 1 skipped**. Not landed, and stated as such in every report: the server-side
> voice-pack domain and its migration (this host has no `pytest`/`fastapi`/
> `sqlalchemy`, so a migration could not be run or its routes denied-tested), the
> room data (POD-2), the distribution API, any asset deletion (POD-7) and any
> browser, device or disconnected-network verification. No audio file, manifest,
> approved wording, schema or permission was changed; nothing was committed,
> pushed or deployed. **QUE-006 is explicitly not implementation complete.**
>
> **Revision 46 — 2026-11-21**, task `AMSDP-QUE-006-W1-W2-REPORT-RECOVERY` —
> **two documents registered**, both in `implementation/`:
> `QUE-006_W1_PRERECORDED_PLAYBACK_ENGINE_IMPLEMENTATION_REPORT.md` (19,448 B) and
> `QUE-006_W2_QUEUE_ANNOUNCEMENT_INTEGRATION_IMPLEMENTATION_REPORT.md` (19,623 B). Registered rows go
> **103 → 105** and the on-disk snapshot **106 → 108** (mechanical count re-run in this session:
> `Get-ChildItem docs -Recurse -Filter '*.md'` = 108), composition **11** at the `docs/` root, **93**
> across the subject folders and the **4** `docs/chatgpt/` documents (11 + 93 + 4 = 108). No document
> was moved, renamed, overwritten or deleted, so no manifest entry is owed; the remaining
> **108 − 105 = 3** difference is the same pre-existing registration gap recorded as Revision 32's
> **O-3** and Revision 43's **O-4**, unchanged in cause by this revision. Verified mechanically:
> 103 rows before this revision (counting the index's own self-reference row at the `governance/`
> table, which is why the figure is 103 and not 102) resolving to 103 distinct files, none duplicated;
> the three documents on disk with no row are
> `audit/AMSDP_Phase_3_Queue_DQDS_QUE-006_Gap_Analysis_V1.0.md`,
> `governance/AMSDP_RBAC_Discovery_and_Current_State_Audit_V1.0.md` and
> `implementation/AMSDP_QUE-006_Queue_Voice_Announcements_Catalogue_Addition_V1.0.md`.
>
> **Why two new rows rather than a rename.** The Product Owner reported the W1/W2 reports missing
> after a power loss, under filenames ending `_IMPLEMENTATION_REPORT.md`; the earlier session had used
> the master plan's own convention, `QUE-006_W<n>_<NAME>_REPORT.md`. Both files existed and were
> intact, so neither was renamed: the two earlier reports stay byte-unchanged as history and the two
> new documents supersede them for naming and are self-describing about the relationship. The
> assignment's filename requirement and the master plan's §5 step 6 convention conflict; the conflict
> is recorded in both new documents and raised to the owner rather than resolved unilaterally.
>
> **A byte-size convention was discovered and applied.** Auditing all 101 size figures that resolve to
> a file showed **78 "mismatches" that are not stale at all**: the table's convention is the
> **LF-normalised UTF-8 byte count**, while this Windows worktree stores CRLF, so those rows differ
> from raw disk size by exactly the file's line count (proven on `product/AMSDP_Business_Rules_V1.0.md`:
> index 42,812 = LF size exactly, raw CRLF 43,924 = 42,812 + 1,112 lines). Those 78 figures were
> therefore **left alone**; "correcting" them to CRLF would have made the index wrong on the platform
> the `.clinerules` paths target. Eight figures were genuinely stale and were corrected, numbers only,
> prose untouched: `AMSDP_M2_Security_Implementation_Report.md` 6,374 → 6,390,
> `AMSDP_M4_Appointment_Implementation_Report.md` 4,374 → 6,169,
> `AMSDP_BanglaNameSense_Implementation_Report_V1.0.md` 25,336 → 26,974,
> `AMSDP_Final_PrePush_Decisions_and_Closeout_Report_V1.0.md` 58,648 → 95,368,
> `AMSDP_Tree_Commit_and_Push_Execution_Record_V1.0.md` 17,583 → 19,186,
> `AMSDP_Demo_Credentials_V1.0.md` 2,422 → 3,106, `AMSDP_Hackathon_Demo_Runbook.md` 11,331 → 11,794
> and `AMSDP_Limitations_Report_V1.0.md` 4,379 → 5,119. **Fourteen** figures were expressed as **raw CRLF bytes** instead of the LF basis, every one of them a
> QUE-006 document registered while working on Windows (Revisions 43-45), and each was converted,
> numbers only, prose untouched: `QUE-006_AUDIO_GENERATION_CATALOGUE.md` 17,144 → 16,877,
> `QUE-006_Doctor_Name_Removal_and_Audio_Catalogue_Implementation_Report.md` 11,809 → 11,595,
> `QUE-006_Gemini_Audio_Generation_Implementation_Report.md` 43,034 → 42,439,
> `QUE-006_COMPOSED_ANNOUNCEMENT_HUMAN_VERIFICATION_PREPARATION_REPORT.md` 27,650 → 27,204,
> `QUE-006_VOICE_ANNOUNCEMENT_FUTURE_REFACTORING_AND_IMPLEMENTATION_ROADMAP.md` 93,147 → 92,002,
> `QUE-006_AUDIO_FORMAT_STANDARDISATION_REPORT.md` 59,816 → 58,904,
> `QUE-006_MASTER_IMPLEMENTATION_PLAN.md` 19,772 → 19,523,
> `QUE-006_W1_PRERECORDED_PLAYBACK_ENGINE_REPORT.md` 9,364 → 9,247,
> `QUE-006_W2_QUEUE_INTEGRATION_REPORT.md` 9,159 → 9,049,
> `QUE-006_W3_VOICE_CONFIGURATION_REPORT.md` 7,519 → 7,415,
> `QUE-006_W4_ROOM_SUPPORT_REPORT.md` 4,949 → 4,875,
> `QUE-006_W5_REMOTE_INSTALLATION_REPORT.md` 7,268 → 7,162,
> `QUE-006_W6_ASSET_DEPENDENCY_REPORT.md` 5,500 → 5,406 and
> `QUE-006_FINAL_IMPLEMENTATION_AND_VERIFICATION_REPORT.md` 19,529 → 19,257. After those changes the
> same audit reports **0 stale figures out of 103 checked**. One
> filing defect is **recorded, not fixed**: the row for
> `AMSDP_Phase_0_MVP_Scope_and_Phase_1_Operational_RBAC_Implementation_Report_V1.0.md` sits in the
> `audit/` table although the document lives in `implementation/`; moving rows is a structural change
> beyond this task, so it is raised as an open item.
>
> **The task recovered and re-verified rather than implemented.** Every claim in the two new reports
> was re-derived from code and a fresh test run: W1 **22/22** own tests, the four pre-existing
> announcement suites **53 tests, 52 pass, 1 skipped**, all eight announcement suites **98 tests, 97
> pass, 1 skipped**, the agent suite **10/10**, and the whole `frontend/tests` population **270 tests,
> 266 pass, 2 fail, 2 skipped** — the two failures pre-existing and unrelated
> (`banglanamesense-dataset` pinned checksum, `calendar-render` Windows `E:` ESM URL). W1 is recorded
> as IMPLEMENTED AND TESTED at unit level and **not browser-verified**; W2 as **PARTIALLY
> IMPLEMENTED** because no UI control issues a queue `call` (POD-12), there is no polling on the queue
> page, event identity is per-client (`entry:<id>:call:0`), and no announcement audit record exists
> (POD-4). No production code, asset, manifest, schema or permission was changed; nothing was
> **Revision 47 — 2026-11-21**, task `AMSDP-QUE-006-POD-12-QOP-001` —
> **one document registered**, in `implementation/`:
> `QUE-006_POD-12_QUEUE_CALL_CONTROL_IMPLEMENTATION_REPORT.md` (30,225 B, the LF-normalised basis
> established in Revision 46; raw CRLF on this worktree = 30,672 B = 30,225 + 447 line terminators).
> Registered rows go **105 → 106** and the on-disk snapshot **108 → 109**; composition **11** at the
> `docs/` root, **94** across the subject folders (`implementation/` gained this document: 38 → 39) and
> the **4** `docs/chatgpt/` documents (11 + 94 + 4 = 109, re-counted mechanically in this session).
> No document was moved, renamed, overwritten or deleted, so no manifest entry is owed; the remaining
> **109 − 106 = 3** difference is the same pre-existing registration gap recorded as Revision 32's
> **O-3** and Revision 43's **O-4** — `audit/AMSDP_Phase_3_Queue_DQDS_QUE-006_Gap_Analysis_V1.0.md`,
> `governance/AMSDP_RBAC_Discovery_and_Current_State_Audit_V1.0.md` and
> `implementation/AMSDP_QUE-006_Queue_Voice_Announcements_Catalogue_Addition_V1.0.md` — unchanged in
> cause by this revision, and the three are again the only unregistered basenames on disk. Before this
> revision the table held 105 rows resolving to 105 distinct basenames (no duplicates); after it, 106
> rows resolving to 106 distinct basenames. The pre-existing filing defect of Revision 46 (the
> `AMSDP_Phase_0_…_Report_V1.0.md` row sitting in the `audit/` table while the file lives in
> `implementation/`) is **still recorded, not fixed**, for the same reason: moving rows is a structural
> change beyond this task.
>
> **The document records an implementation, and is explicit about what the implementation does not
> prove.** POD-12 (approved) added the queue **Call** control that finally issues the server
> `PATCH /api/v1/queue/{id} {action:"call"}` (gap **QOP-001**), so the W2 announcement seam at last has
> a trigger: `frontend/lib/queue/queue-call.js` (new), the page handler plus button, three bilingual
> captions, one new frontend test file (**18 tests**) and two new backend tests. Production backend
> code, the permission matrix, the manifest and every audio asset are byte-unchanged; **no permission
> was granted and no schema changed**, which is why `branch_admin` gains nothing — it already held
> `queue.manage` through its pre-existing `queue.*` wildcard.
>
> **Evidence re-derived, not repeated.** `node --test tests/queue-call-control.test.mjs` **18/18**;
> `tests/queue-*.test.mjs` **116 tests, 115 pass, 0 fail, 1 skipped**; the whole `frontend/tests`
> population **288 tests, 284 pass, 2 fail, 2 skipped** — 270 + 18 = 288, the two failures being the
> pre-existing unrelated `banglanamesense-dataset` checksum and `calendar-render` Windows `E:` ESM URL.
> `frontend/node_modules` was absent, so dependencies were installed with the lockfile-preserving
> `npm ci --no-audit --no-fund` (**125 packages**, `package-lock.json` unchanged), and
> **`npm run build` now exits 0** — `✓ Compiled successfully`, `/queue` 13.4 kB — which also
> **supersedes the W2 row's "not compiler-verified" note** for `pages/queue.js`. The two JSX compile
> checks still report "swc unavailable" although the binary is installed: both import a bare `E:/…`
> specifier instead of `pathToFileURL()`, the same defect that makes `calendar-render` fail. That is
> recorded as **DEV-3** in the new report and deliberately not fixed here; a direct SWC transform of
> `pages/queue.js` (42,963 chars, containing `callEntry`) supplies the compiler evidence instead.
>
> **One required test could not be satisfied, and was not faked.** POD-12 permits calls by doctors
> "where their existing permissions grant `queue.manage`"; no doctor role holds it and it is absent
> from `DELEGABLE_CAPABILITIES`, so no grant can create it. The suite therefore asserts the truthful
> boundary in both matrices and the backend test asserts **403**; required test #2 is reported as
> **not satisfiable without a separate owner decision** (**DEV-1**), alongside **DEV-4** (the frontend
> `can()` mirror cannot see delegated grants). Backend execution, browser verification, cross-terminal
> dedupe (POD-8), announcement audit (POD-4), the room clause (POD-2/W4) and pronunciation (O-3) all
> remain **NOT VERIFIED**, and **W2 stays PARTIALLY IMPLEMENTED** — implementing POD-12 does not
> complete W2. Nothing was staged, committed, pushed or deployed; HEAD remains `37cf3d1`.


> **Revision 48 — 2026-11-21**, task `AMSDP-QUE-006-W2-RELIABILITY` —
> **one document registered**, in `implementation/`:
> `QUE-006_W2_RELIABILITY_COMPLETION_REPORT.md` (25,558 B on the LF-normalised
> basis established in Revision 46; raw CRLF on this worktree = 25,934 B = 25,558
> + 376 line terminators). Registered rows go **106 → 107** and the on-disk
> snapshot **109 → 110**; composition **11** at the `docs/` root, **95** across
> the subject folders (`implementation/` gained this document: 39 → 40) and the
> **4** `docs/chatgpt/` documents (11 + 95 + 4 = 110, re-counted mechanically in
> this session). No document was moved, renamed, overwritten or deleted, so no
> manifest entry is owed; the remaining **110 − 107 = 3** difference is the same
> pre-existing registration gap recorded as Revision 32's **O-3**, Revision 43's
> **O-4** and Revision 47 — `audit/AMSDP_Phase_3_Queue_DQDS_QUE-006_Gap_Analysis_V1.0.md`,
> `governance/AMSDP_RBAC_Discovery_and_Current_State_Audit_V1.0.md` and
> `implementation/AMSDP_QUE-006_Queue_Voice_Announcements_Catalogue_Addition_V1.0.md`
> — unchanged in cause by this revision. Revision 47's recorded filing defect (the
> `AMSDP_Phase_0_…_Report_V1.0.md` row sitting in the `audit/` table while the file
> lives in `implementation/`) is **still recorded, not fixed**, for the same reason.
>
> **The document closes five named defects and refuses to claim the sixth thing.**
> It supersedes the "dedupe is per browser tab", "identity is invented by the
> client", "no announcement audit record", "no polling" and "an entry already
> `called` is never announced" findings of
> `QUE-006_W2_QUEUE_ANNOUNCEMENT_INTEGRATION_IMPLEMENTATION_REPORT.md`: identity is
> now `qce:<entry_id>:<history index>` derived on the server from the append-only
> `status_history`, dedupe is a `UNIQUE(call_event_id)` row claimed with
> `ON CONFLICT DO NOTHING`, the announcement is audited as three separate facts
> (`queue.call` ≠ `requested` ≠ `completed`), and the queue page refreshes on a
> 20 s visible-tab timer with focus/visibility/online triggers. **No queue state
> machine, permission matrix, template or audio asset changed**; the only i18n
> addition is one bilingual key (`announceElsewhere`).
>
> **Evidence re-derived in this session, and the gap stated as loudly as the
> passes.** `tests/queue-announcement-delivery.test.mjs` **18/18**,
> `tests/queue-refresh-safety.test.mjs` **8/8**,
> `tests/queue-announcement-w2-integration.test.mjs` **19/19** (15 pre-existing +
> 4 new), `tests/queue-call-control.test.mjs` **18/18**; `tests/queue-*.test.mjs`
> **146 tests, 145 pass, 0 fail, 1 skipped** (was **116**: +18 +8 +4 = 30); the
> whole `frontend/tests` population **318 tests, 314 pass, 2 fail, 2 skipped**
> (was **288**), the two failures being the pre-existing unrelated
> `banglanamesense-dataset` checksum and `calendar-render` Windows `E:` ESM URL;
> **`npm run build` exit 0** — `✓ Compiled successfully`, `/queue` 15.3 kB (was
> 13.4 kB), which is the compiler evidence the skipped JSX check cannot give.
> `python scripts/que-006-w2-reliability/check_call_event_identity.py` executes the
> **13** pure identity tests **13/13** on this host; `py_compile` on the three
> touched backend modules exits 0. **The 18 new backend tests in
> `backend/queuing/tests/test_queue.py` were NOT run**: this host has no
> `fastapi`, no `pytest`, no `sqlalchemy`, no `psycopg2` and no PostgreSQL — the
> imports were attempted and all four failed. No browser, no audio device and no
> second terminal existed either, so **cross-terminal dedupe (POD-8), the persisted
> announcement audit (POD-4) and the migration are NOT VERIFIED** and **W2 remains
> PARTIALLY IMPLEMENTED**. Nothing was staged, committed, pushed or deployed.




## How to use this index


1. **Read this page first.** It is deliberately short so it costs almost nothing
   even on a small-context profile.
2. Find the row(s) whose *Read when* column matches the task.
3. Read **only** those documents — plus `grep` for a specific fact when a
   document is very large (the ASCII blueprint is 320 KB; never dump it whole).
4. Treat **R** rows as read-and-cite only: they are Product Owner-controlled and
   must not be edited, moved or renamed without explicit owner approval.

**Precedence reminder.** If a document disagrees with verified runtime state
(actual code, actual API response, actual test result), verified runtime state
wins (`.clinerules` §1). Report the contradiction — do not silently follow either
side.

**Folder map — what each folder answers**

| Folder | Answers the question | Read when the task involves |
|---|---|---|
| `docs/` (root) | What is approved? What is in scope? | Business behaviour, scope, feature set, UI/UX design intent, hackathon framing |
| `architecture/` | How is the system and the AI tooling structured? | Service boundaries, data model, agent roles, AI Factory internals, dev workflow — and, in `architecture/saas/`, the Hybrid SaaS set: tenancy, IAM, entitlements, tenant lifecycle, delivery roadmap |
| `product/` | What was decided, and what is being built next? | Business rules, MVP scope, product decisions, positioning, next-milestone readiness |
| `security/` | What security guarantees exist and how? | Auth, RBAC, tenancy enforcement, secrets handling, penetration findings |
| `implementation/` | What was built, and how was it tested? | Any change to an existing milestone/sequence feature; regression risk |
| `audit/` | What has been accepted, and what remains? | Claims of completeness, readiness, release gates |
| `deployment/` | How is it deployed and hardened? | Docker, compose, ports, environments, cloud architecture |
| `demo/` | How is it demonstrated? | Demo scripts, credentials, known limitations, API integration status |
| `governance/` | What rules bind the agent? | Rule changes, routing, document policy, evidence standards |
| `decisions/` | What was decided and why? | Any ADR-style decision record (Q-1…Q-6 recorded, see below) |
| `operations/` | How is it run day to day? | Runbooks, incident/response procedures (created when first needed) |
| `testing/` | What is the test strategy/evidence? | Test plans, coverage reports, verification logs (created when first needed) |

---

## Root — approved scope and design authority

| File | Size | Read when | Owner |
|---|---:|---|---|
| `AMSDP_Business_Rules_V1.1.md` | 47,338 | **Any** task touching business behaviour — the newest business-rules text | R |
| `AMSDP_MVP_SCOPE_V1.1.md` | 37,492 | Deciding whether something is in or out of MVP | R |
| `AMSDP_Master_Feature_List_V2.5_Modular_Platform_Intelligent_Clinical_Documentation.md` | 129,129 | **The active feature list** — any question about what the product contains, module scope or product direction (declares itself approved and supersedes V2.0–V2.4) | R |
| `AMSDP_Master_Feature_List_V2.4_Modular_Healthcare_Platform_Edition.md` | 128,060 | Historical comparison only — superseded by V2.5; V2.3 baseline is reproduced inside it | R |
| `AMSDP_Master_Feature_List_V2.3_Consolidated_Draft.md` | 68,316 | Historical comparison only — superseded by V2.4 and V2.5 | R |
| `AMSDP_Master_Feature_List_V2.2_Consolidated_Draft.md` | 62,621 | Historical comparison only | R |
| `AMSDP_Master_Feature_List_V2.1_Consolidated_Draft.md` | 60,740 | Historical comparison only | R |
| `AMSDP_Master_Feature_List_V2.0_Draft.md` | 37,975 | Historical comparison only | R |
| `AMSDP_Complete_ASCII_UI_UX_Blueprint.md` | 320,262 | Any UI/UX work: screens, layout, wording, states. **Grep it — never load whole** | R |
| `AMSDP_UI_UX_Blueprint_Structured_Assessment_V1.0.md` | 52,805 | Reviewing or revising the blueprint; UI gap analysis | R |
| `AMSDP — E-Health Hackathon Concept Note & Application Summary.md` | 11,879 | Framing a demo, pitch, or scope argument | R |

> **Version pairs.** `AMSDP_Business_Rules_V1.1.md` (root) is newer than
> `product/AMSDP_Business_Rules_V1.0.md`, and `AMSDP_MVP_SCOPE_V1.1.md` (root) is
> newer than `product/AMSDP_MVP_SCOPE_V1.0.md`. Where they differ, the newer
> version governs and the older one remains the approved baseline of record. Both
> are owner-controlled: read and cite, never modify either.
>
> **Master Feature List lineage.** V2.5 is the active, owner-approved master feature
> list and supersedes V2.0–V2.4; V2.3's own text is preserved inside both V2.4 and
> V2.5 for traceability. `.clinerules` §11 names V2.0–V2.3 explicitly and adds that
> the same read-only rule "extends to any other document the Product Owner
> subsequently declares authoritative" — V2.4 and V2.5 are covered by that clause and
> are registered here as **R**.

---

## `architecture/` — system and tooling structure

| File | Size | Read when | Owner |
|---|---:|---|---|
| `AMSDP_System_Architecture_V1.0.md` | 53,050 | Before changing any service boundary, data model or cross-cutting concern | R |
| `AMSDP_AI_Agent_Specification_V1.0.md` | 55,489 | Defining or auditing agent roles, outputs and evidence expectations | R |
| `AMSDP_AI_Development_Workflow_V1.0.md` | 46,237 | Changing how work is sequenced, reviewed or evidenced | R |
| `AMSDP_AI_Factory_Architecture_V1.0.md` | 56,079 | Touching `ai_factory/` internals (engine, harness, routing) | R |
| `AMSDP_AI_Factory_Implementation_Prompt_V1.0.md` | 44,288 | Prompt/behaviour changes inside the AI Factory | R |
| `AMSDP_Appointment_Types_Capacity_and_Capability_Spec_V1.0.md` | 28,085 | **Before changing appointment types, walk-ins, the outside-session override, slot capacity/seat allocation, the check-in capability, staff capability grants, or the cross-branch booking rule** — the behavioural specification of owner decisions Q1–Q5: the three persisted types and their refusal vocabulary, the `slot_allocations` guarantee and its stated limits, the capability catalogue with the closed delegable list, the check-in matrix, the grant endpoints, the audited schedule/session/policy events, the API surface and the statement→test map | — |
| `AMSDP_Appointment_to_Consultation_Workflow_V1.0.md` | 14,388 | **Before changing an appointment status transition, the check-in path or a queue action — and before describing how a patient gets from a booked slot to a finished consultation** — O-P3A6-23 workstream D: the Mermaid diagrams (end-to-end flow, appointment state machine, queue-entry state machine), the structural fact that the two services keep **separate** status machines joined only by `queue_entries.appointment_id`, the capability table per queue action, and the two things the diagrams deliberately do not claim — `IN_CONSULTATION` has exactly one exit, and no queue `completed` is mapped onto the appointment's `COMPLETED` | R |
| `AMSDP_Multi_Tenancy_and_Access_Control_Audit_V1.0.md` | 62,864 | **Before changing how any clinical resource is created, who may name a tenant, or why a `super_admin`-created record is invisible to the intended clinic** — the read-only audit that traces the tenant of every write to the JWT `org` claim, the three shapes of tenant handling per endpoint (inbound-and-checked / derived / inbound-and-discarded), findings **MT-01…MT-12**, what is correct and must be preserved, the test-coverage gap, the record-recovery options, and decisions **D-1/D-2/D-3** with work packages WP-1…WP-9 (**none started**) | — |
| `AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.0.md` | 115,527 | **Historical — `SUPERSEDED` by V1.1 below (Revision 169).** Revision 1 of WPA-0 (Gate 0): the verified `MT-01`…`MT-12` table with two factual corrections, the 168-route/90-write inventory and its declared gap, the 32-table tenant map, the three tenant-decision shapes, the target three-plane RBAC matrix, the `organization_memberships` model and migration plan `M-1`…`M-7`, the atomic self-service provisioning transaction, the registration/verification design and its honest channel constraint, the threat table, the test strategy and its missing test-database prerequisite, and decisions **`D-1`…`D-8`** with work packages **`WPA-0`…`WPA-11`** (**none started**). Read it to see what the first pass concluded; read V1.1 for the rulings and the current design | — |
| `AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.1.md` | 178,727 | **Before writing any RBAC, membership, registration, provisioning or test-harness code, and before touching the `super_admin` role** — Revision 2 of WPA-0: the eight decisions **`D-1`…`D-8` recorded as `APPROVED` rulings** with §B.4 stating exactly what each changed; the **one-managed-organisation** rule as the partial unique index `M-9` with invariants `G-M1`…`G-M5`; concurrency control (`SELECT … FOR UPDATE`, `409 POLICY_ONE_MANAGED_ORG`, and the four mechanisms it deliberately does not use); the `ver`+`jti` session lifecycle with `staff_sessions` (`M-8`); the verification-provider behaviour matrix for the missing channel (`B-2`); verified-identifier login with its deterministic resolution and ambiguity report; the `super_admin` → **AMSDP Admin** inventory (~175 occurrences, five classes) and the three-stage rename with `M-9a`; the test-database provisioning design and its **three-way guard** (`B-1`); **ADR-SAAS-014 / O-SaaS-7 reconciled without being rewritten**, with one proposed amendment awaiting the owner; the blocker register **`B-1`…`B-8`**; and thirteen packages **`WPA-0`…`WPA-13`** — **nothing started, nothing implemented, nothing `ACCEPTED`** | — |


### `architecture/saas/` — the Hybrid SaaS architecture set (six coordinated documents)

One mutually cross-referenced set specifying the multi-tenant SaaS layer **before** any code is
written. `AMSDP_System_Architecture_V1.0.md` (above, **R**) remains the frozen design of record;
this set extends it and never overrides it (§1). **One canonical decision registry:**
`O-SaaS-1…O-SaaS-16` is defined once, in the architecture specification §14.3 — every other
document in the set cites those ids and mints none. **All sixteen were decided by the Product
Owner on 2026-11-17**; the eight engineering questions the rulings left open (`EQ-1…8`) are listed in
§14.3.1 of the same document. Status is two-axis throughout (decision vs evidence, architecture §1.3):
**no decision advanced an evidence grade, and none of the six documents describes working software.**

| File | Size (Rev 2) | Read when | Owner |
|---|---:|---|---|
| `saas/AMSDP_Hybrid_SaaS_Architecture_Specification_V1.0.md` | 102,190 | Starting **any** SaaS, tenancy, entitlement or platform-plane task — the request pipeline (§5), the fixed module keys (§6), the ADR register (§12), traceability (§13), the decision registry and rulings (§14.3), the engineering questions (§14.3.1), **the O-SaaS-15 MFA production precondition (§9.3 rule 7)**, revision history (§15) | — |
| `saas/AMSDP_Hybrid_SaaS_Current_State_Audit_V1.0.md` | 46,232 | Establishing what the tree actually does **today** before claiming a gap — findings R-01…R-18, corrections C-1…C-9, the §4.6 table of claims that were wrong, and the 2026-11-17 correction notes (evidence unchanged; the questions it raised are now decided) | — |
| `saas/AMSDP_Identity_and_Access_Management_Specification_V1.0.md` | 51,470 | Authentication, login, sessions, principals, RBAC, plane separation, **multi-membership** (§8, ADR-SAAS-014) and **the three MFA contexts — hackathon exception, production launch, post-launch (§13.2)** — §9 is the single authorisation chain (9 factors) | — |
| `saas/AMSDP_Tenant_and_Organization_Management_Specification_V1.0.md` | 39,178 | Organization/branch lifecycle, suspension and closure (both **two-person**, O-SaaS-14/16), the platform metadata surface, tenant-switch rules, operator disclosure | — |
| `saas/AMSDP_Subscription_and_Entitlement_Management_Specification_V1.0.md` | 37,293 | Plans, entitlements, the module gate, numeric limits, the `entitlements_version` cache contract, entitlement failure modes, the settled platform-audit split (§9.3) | — |
| `saas/AMSDP_Hybrid_SaaS_Implementation_Roadmap_V1.0.md` | 48,538 | Sequencing delivery — Phases 0–5+, flag-on/flag-off gates, multi-membership in Phase 2 (§5.2.1), the two-person primitive (§6.2 3.11), **the production-launch MFA gate (§9.6)**, risk register K-1…K-11, abort criteria, requirement traceability R-01…R-18 / C-1…C-9 | — |

> These six are **specification and planning documents only**. They change no code, schema,
> migration, endpoint or test; every claim in them is graded per `.clinerules` §7 (IMPLEMENTED /
> TESTED / VERIFIED / ACCEPTED), and the audit's findings are `static` or `reported`, never
> `VERIFIED` unless a second artefact confirms them.
>
> **Revision 2 of all six (2026-11-17)** reconciled them against the owner's decision packet. Sizes
> above are the current `wc -c` values after **Revision 3** of three of them (architecture, IAM,
> roadmap) and are: 102,190 / 46,232 / 51,470 / 39,178 / 37,293 / 48,538. They were
> 57,124 / 41,705 / 41,112 / 34,421 / 33,204 / 35,588 at Revision 27 and
> 98,511 / 46,232 / 46,345 / 39,178 / 37,293 / 43,005 at Revision 29. No new file was created inside
> `architecture/saas/`, so this sub-table keeps six rows; the reconciliation report itself is
> registered under `governance/` (Revision 29, re-sized in Revision 30). Nothing was moved, renamed,
> overwritten or deleted, so no migration-manifest entry is required (§11).

---

## `product/` — business rules, scope and decisions

| File | Size | Read when | Owner |
|---|---:|---|---|
| `AMSDP_Business_Rules_V1.0.md` | 42,812 | Business behaviour where V1.1 is silent or where the approved baseline matters | R |
| `AMSDP_MVP_SCOPE_V1.0.md` | 34,976 | MVP boundary questions (the baseline of record) | R |
| `AMSDP_Product_Positioning_V1.0.md` | 14,963 | Wording, audience or value-proposition decisions | R |
| `AMSDP_PQV_Patient_Queue_Visibility_Decision_V1.0.md` | 21,583 | Any work on patient queue visibility, DQDS or patient communication | — |
| `AMSDP_Business_Rules_Revision_Proposal_V1.0_DRAFT.md` | 5,698 | Understanding *proposed* (not yet approved) rule changes — never cite as approved | — |
| `AMSDP_M9_Implementation_Readiness_Assessment.md` | 33,874 | Planning the next milestone; knowing what is missing before M9 | — |
| `AMSDP_MVP_Feature_Catalogue_and_Acceptance_Checklist_V1.0.md` | — | Product Owner feature-level review and acceptance decisions for the hackathon MVP | — |

---

## `security/` — enforcement evidence

| File | Size | Read when | Owner |
|---|---:|---|---|
| `AMSDP_M2_Security_Implementation_Report.md` | 6,390 | Any auth/RBAC/tenancy change; any security claim in a report | — |
| `AMSDP_Doctor_Role_Scope_Review_and_Correction_V1.0.md` | 29,802 | Any change to the `doctor`/`assistant` role, doctor-assignment scope, patient/appointment/dashboard/report reads, doctor-directory visibility, or the queue page's doctor defaults and audio control; the record of the DR-SCOPE-01 work package (**§10** applies the 2026-12-02 decisions P-DRS-1…3) | — |

---

## `decisions/` — what was decided and why

| File | Size | Read when | Owner |
|---|---:|---|---|
| `AMSDP_Owner_Decisions_Q1_Q6_V1.0.md` | 9,599 | You need the authority behind the platform-administration boundary, denial auditing, the notification-worker acceptance, the limitations-report correction, the CI pipeline, or the handling of owner-controlled documents | — |
| `AMSDP_MP-23_Operational_Reports_Decision_Brief_V1.0.md` | 6,437 | Before answering MP-23, or when asking why BR §43 was not implemented without a decision. Options A/B/C with scope, dependencies, effect on **M-7** and risks. **Answered 2026-11-26 — Option A** | — |
| `AMSDP_Owner_Decisions_26_November_2026_V1.0.md` | 11,482 | Before touching operational reporting (MP-23), the voice-pack admin UI (MP-04) or browser-based voice-pack upload (MP-47): it records **MP-23 Option A**, **MP-04 Option B**, the PO-05 supersession **for MP-04 only**, the two definitions adopted for "queue activity" and "utilisation", what each decision does **not** authorise, plus **§5** status cross-reference and **§7 = PO-D1 Option C** (browser upload is its own package, MP-47) | — |
| `AMSDP_Owner_Decisions_2_December_2026_V1.0.md` | 9,322 | **Before changing anything about what a doctor may see** — the authority for **P-DRS-1** (appointment-linked patient scope only; no `patient.create`), **P-DRS-2** (Management Reports kept, own figures only, export included) and **P-DRS-3** (doctor directory is administrator-configurable: `own_profile_only` default, `branch_directory_read_only` opt-in, enforced server-side, read-only, no sensitive fields). States what each decision settles and does **not** authorise, where the setting is stored (existing `organizations.config`, no migration), and the evidence levels reached | — |
| `AMSDP_O-MP33-7_Announcement_Delivery_Reference_Decision_Brief_V1.0.md` | 30,523 | **Before writing any migration or cleanup change touching `queue_announcement_deliveries`, or when asking why announcement delivery rows are never deleted** — O-MP33-7's design brief under the Product Owner's direction of 2026-12-01 (preserve the rows as historical operational record; no `CASCADE`; no deletion in org/queue cleanup). Recommends **`queue_entry_id` nullable + `ON DELETE SET NULL`**, with the five criteria answered from the code: one FK, no index change needed, entry identity already duplicated inside `call_event_id` (`qce:<entry id>:<index>`), `organization_id` untouched so scoping survives, no patient data in the table, and no reader that needs the field non-null. Describes the guarded migration, the model change, the `NULL`-refusing downgrade and the post-deploy check. **§14 records the Product Owner's approval in principle (2026-12-01), the ten conditions and their status**, and **§15** the CI run that verified the behavioural half; **§16** records the 2026-12-02 acceptance and the application to `amsdp`. The code is implemented, 17 contract and 6 behavioural tests pass, the migration is **VERIFIED · ACCEPTED · APPLIED** (`c9a2f4b8d1e7`, live), and **O-MP33-7 is closed** — MP-33 stays open only for the owner's acceptance | — |
| `AMSDP_O_DRW03_1_Branch_Switch_Reason_Decision_Brief_V1.0.md` | 11,914 B / 167 lines | **Before answering O-DRW03-1** — whether a branch switch must state a reason. Options A (mandatory) / **B (optional, recommended)** / C (status quo) / D (categorical), each costed against the real switch endpoint, and the Business Rules finding that a scope switch changes no business record. Proposal only: nothing ACCEPTED. | Product Owner |

| `AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md` | 20,424 B / 291 lines (amended 2026-12-04: §10 records the O-DRW03-2 approval) | **Before answering DR-WORK-03, before changing how a branch is put into a token, or when asking why a multi-branch doctor sees one branch** — the recommendation raised by DR-WORK-01: **branch-specific tokens** (one active branch per session, chosen explicitly), **branch-specific queues** (already the data model), **a branch picker** backed by the principal's real assignments, and an **optional read-only combined doctor overview**. States the facts it rests on (`staff_users.branch_id` single column, the single `"branch"` claim, branch-aware capability grants, the existing `doctor_branches` table with `is_primary`, per-branch schedules/sessions/queue rows), what would and would not change (tenant key untouched, no client-supplied branch trusted, non-disclosing 404 kept), the honest **schema consequence** (core needs no migration; a non-doctor multi-branch table or a switch-audit table would), Options A–D with **C and D rejected**, risks and the five questions **Q-1…Q-5**. **§9 appended 2026-12-03: the Product Owner APPROVED the direction (six required outcomes); Q-1…Q-5 are reconciled there (§9.2) and the package is IMPLEMENTED and TESTED — not deployed, not VERIFIED live, nothing ACCEPTED.** §1–§8 are preserved exactly as issued, including the "RECORDED ONLY" status line, which is marked superseded in the document | — |


---

## `implementation/` — what was built and tested

| File | Size | Read when | Owner |
|---|---:|---|---|
| `AMSDP_Multi_Branch_Demo_Dataset_Implementation_Report_V1.0.md` | 17,989 B / 223 lines | **Before believing any claim about the demo dataset, or before the Ubuntu refresh** — the requirement-to-delivery table (instruction §1–§10), the real test runs (**78 passed in 2.35 s**; 1 895 collected) and **CI 46920346453 on `b40160f` green** (PostgreSQL 16 + frontend), the read-back counts (1 organisation, 5 branches, 29 accounts, 14 doctors, 60 patients, 1 770 appointments over 97 days, 45 queue rows), the clean integrity/duplicate blocks, the zero-row second run, the files changed, the eight design decisions, the governance and skill-compliance statement with **seven recorded deviations**, the open items and the verdict (**IMPLEMENTED, TESTED, VERIFIED on SQLite and on CI's PostgreSQL seed step; the PostgreSQL report and a browser walk-through are unverified; nothing ACCEPTED**) | — |
| `AMSDP_DR_SCOPE_02_Schedule_Queue_Slip_and_Count_Reconciliation_V1.0.md` | 23,677 B / 395 lines | **Before changing a schedule or session read, the queue payload, a slip action, or a dashboard queue figure — and before claiming the doctor role's reach is fully scoped** — DR-SCOPE-02, the follow-up to DR-SCOPE-01's deployment: the three live findings (a schedules page listing colleagues, a slip button on another doctor's queue entry, and "2 waiting" beside one waiting and one called entry with the root cause of each), the nine scheduling routes now scoped by `apply_doctor_scope`/`require_doctor_scope`, the `slip_available` field and `may_open_slip`, the shared `common/queue_view.status_counts` behind both the queue and dashboard figures, the before/after table by role, the reconciliation evidence with its six tests, the 25-test scratch-database suite (173 with the regression set; backend 2026 collected; frontend 770/768/0/2 skipped), the two deliberately **unexecuted** destructive modules, and the eight live steps that remain — **IMPLEMENTED and TESTED, not VERIFIED live, nothing ACCEPTED** | — |
| `AMSDP_DR_WORK_04_Doctor_Leave_and_Schedule_Change_Requests_V1.0.md` | 26,913 B / 369 lines | **Before changing a doctor's leave/availability request, an approval, or the impact preview — and before applying migration `d1a4c7e92b38`** — DR-WORK-04: the nine work-order rules restated as acceptance, what already existed and was reused (the `schedule_blocks` enforcement, `common/schedule_blocks.covers`, the scope helpers, the audit helper, the scratch-SQLite harness), the seven new routes, the **deliberate narrowing** that a request records *unavailability* and an approval writes **one block** rather than editing a schedule (open item **O-1**), the mechanical impact gate (`acknowledge_impact` + `SELECT … FOR UPDATE`, mismatch = 409), the eleven refusal codes and their HTTP answers, the migration prepared and **not applied**, the real runs (**38** contract + **22** API backend tests, **42** scheduling regression tests, frontend **866/864/0/2 skipped** including the new **26**, `npm run build` green), and open items **O-1…O-5** — **IMPLEMENTED and TESTED, not deployed, not VERIFIED live, nothing ACCEPTED** | — |

| `AMSDP_SEQ_02_COMPLETION_REPORT.md` | 21,344 | Touching patient queue visibility (DQDS) | — |
| `AMSDP_SEQ_03_COMPLETION_REPORT.md` | 30,485 | Touching missed-turn recovery, scheduling or the notification outbox | — |
| `AMSDP_SEQ_03_IMPLEMENTATION_ASSESSMENT.md` | 15,329 | Judging whether SEQ-03 claims hold up | — |
| `AMSDP_M4_Appointment_Implementation_Report.md` | 6,169 | Appointment features | — |
| `AMSDP_M5_Queue_Implementation_Report.md` | 5,570 | Queue management features | — |
| `AMSDP_M6_Implementation_Plan.md` | 6,785 | Planning work that builds on M6 | — |
| `AMSDP_M6_Implementation_Report.md` | 6,753 | M6 audit/observability behaviour | — |
| `AMSDP_UI_UX_and_Reusable_Components_Assessment.md` | 6,305 | Frontend work; what shared components exist and what is missing | — |
| `AMSDP_Master_Roadmap_V1.1_Full_Implementation_Audit_V1.0.md` | 61,755 | Before quoting any MP-01…MP-46 status as it stood on 26 November 2026; grades all 47 items at `fd4d365` and records findings F-1…F-11 | — |
| `AMSDP_Controlled_Implementation_Execution_Report_V1.0.md` | 38,505 | Before building on the 26 November implementation window: baseline, item classification, CI root cause, blockers B-1…B-9 | — |
| `AMSDP_MP-23_MP-04_Implementation_Report_V1.0.md` | 13,370 | **Historical — superseded by V1.1 below.** 12,888 at registration; the current size includes the supersession banner added by Revision 51. Read it for what the first pass believed, not for the current state | — |
| `AMSDP_MP-23_MP-04_Implementation_Report_V1.1.md` | 43,389 | **Current evidence for MP-04 and MP-23.** Before changing `backend/appointment/reports.py`, `frontend/pages/reports.js`, `frontend/lib/operational-report.js`, `frontend/pages/voice-packs.js`, `frontend/lib/voice-pack-admin.js`, `frontend/lib/auth.js` (the permission mirror) or the `/api/v1/reports` rewrite. Carries both coverage matrices (MP-04 19 rows, BR §43 14 rows), the five defects found on verification and how each is now guarded, the exact command outcomes including the failing pytest run, the browser-verification gap and its environmental cause, and — appended 26 November 2026 — **§12 Amendment A-1 closing PO-D1** (browser upload excluded from MP-04 by owner decision, moved to **MP-47**) | — |
| `AMSDP_Frontend_Visual_Quality_Investigation.md` | 3,442 | Frontend visual regressions or styling standards | — |
| `AMSDP_BanglaNameSense_Implementation_Report_V1.0.md` | 26,974 | Patient-name entry, the BanglaNameSense dataset/matcher/component, or any reuse in doctor/staff forms | — |
| `AMSDP_One_Command_Restart_Implementation_Report_V1.0.md` | 14,732 | Starting/restarting/stopping the local stack, `_tools/amsdp_stack.sh`, startup failures | — |
| `AMSDP_Owner_Decisions_Implementation_Report_V1.0.md` | 22,388 | The platform-administration capability boundary, denial auditing, the CI pipeline, or how Q-1…Q-6 were verified (and what was not) | — |
| `AMSDP_CI_First_Run_Failure_Investigation_V1.0.md` | 25,424 | Diagnosing why the CI pipeline fails, `alembic`/`python -m` invocation questions, or the frontend test failures in `banglanamesense-integration.test.mjs` | — |
| `AMSDP_Appointment_Calendar_View_Implementation_Report_V1.0.md` | 67,732 | Appointment booking UI, the week/day calendar grid and card anatomy, `lib/calendar/grid.js` + `lib/calendar/list.js`, `chipLayout()` overflow, slot capacity, the `date_from`/`date_to` window on `GET /api/v1/appointments`, the paged `GET /api/v1/appointments/list` (search/sort/paging/scope, §11.4) and how the component's markup is asserted without a browser (§7.4, §11.5); **§12** — the toolbar's search/status/branch now reach Week and Day through one shared filter builder, the counts-only `GET /api/v1/appointments/matches` date index, the "matched elsewhere" banner, hit highlighting, and the 167/108 + 24-step browser evidence | — |
| `AMSDP_Facility_Doctor_Frontend_Implementation_Report_V1.0.md` | 20,296 | Doctor Management (`/doctors`), chamber assignment (`/schedules`), the facility tree (`/facilities`), `lib/phone.js`, `lib/facility.js`, BMDC verification UI, why a conflicting session is warned about client-side but still decided by the server, and what the post-rebuild runtime probes do and do not prove (§5.4) | — |
| `AMSDP_Schedule_Multi_Day_Session_Creation_V1.0.md` | 21,126 | **Before changing how a clinic session is added on `/schedules`, or before proposing a batch `days_of_week` endpoint** — why the add dialog publishes one window on a *set* of weekdays as N calls to the existing single-day endpoint instead of a new write contract (so the 409 overlap check, the 422 branch-assignment check and one `schedule.session.create` audit event per session all stay exactly where they were), the partial-failure rule (accepted days are never rolled back; only refused days stay ticked and are named with the server's reason), the four pure helpers (`toggleDay`, `dayListText`, `dayConflicts`, `sessionBodies`), the five bilingual keys, the **fieldset/legend fix the first browser run forced**, and the evidence ladder as it actually stands: 871 frontend tests + negative control + `next build`, then the committed Playwright check **11/11 on the live stack at Uttara Branch**, with the publish itself still withheld (**O-MD-5**) | — |

| `AMSDP_Frontend_Usability_Shared_Design_System_and_Demo_Readiness_V1.0.md` | 45,536 | **Before touching a dialog, a form field, the shared UI primitives, `/doctors`, `/facilities`, the appointment calendar, or the demo dataset** — the focus-loss root cause (`useEffect(… el.focus() …, [onClose])`) and why the Radix rewrite removes it, the token/Tailwind layer and the 14 primitives, the legacy `.flex` alias that shadowed Tailwind and the two layout defects it caused (§6), what was redesigned where, the calendar polish that keeps its SSR contract green, the hydrated-session fix and the page-level hydration remainder (**O-1**), the reset+reseed of the developer database with its audit-preserving `--reset` (54 husk organisations, **O-4**), and the full evidence set: 96/96 frontend, 216 backend, build exit 0, 6/6 demo logins, and the headless-Chrome run that typed three chunks into a real dialog while asserting the caret stayed — **12/12 checks**. §9.7 explains what the shipped focus test does and does not prove | — |
| `AMSDP_Appointment_Symptoms_and_Onset_Implementation_Report_V1.0.md` | 67,128 | **Before touching the booking form's symptom control, the symptom catalogue, the onset question, or any appointment payload** — why the catalogue is one API response searched in memory (and why server-side search would fork the Bengali normaliser), the `symptom_catalog` / `appointment_symptoms` model with its booking-time name snapshot and two partial unique indexes, the closed onset vocabulary versus a forced date, the four optional booking fields and the three response keys, the copy-forward rule for reschedule/transfer, the ranking order (`rank → speciality tie-break → sort_order → code`) and why age/sex are never used, the 79-entry curated catalogue and its `curated` (not clinically validated) review status, the authorization matrix, the exact test/build results including the **9 pre-existing doctor-module failures**, the explicit statement that **no browser run was performed** in the morning (§12, superseded by §18), and open items O-1…O-10; **§18 is the Phase-1 runtime record** — rebuilt `appointment`/`frontend` images, only those two containers recreated, the six booking cases with their HTTP/DB/audit evidence, the Bangla/English search matrix executed against the live 79 entries, and the real-Chrome keyboard/focus run (34/35 checks, 7/7 on the detail read path), plus the O-1/O-3 closures and new items O-11…O-15 | — |
| `AMSDP_Appointment_and_Calendar_Reliability_Remediation_Report_V1.0.md` | 28,589 | **Before changing an appointment/scheduling write path, a slot or capacity rule, or the booking dialog's messages** — what each of F-01…F-19 was fixed by (with the function and test that prove it), the two partial closures (F-01's database constraint, F-18's *unscheduled* marking) — **§10** records how the owner decisions Q1–Q5 then closed both, with a pointer to the Q1–Q5 report — and the original evidence: 12 pre-existing failures accounted for, 269/269 on the affected backend subset, 179/179 frontend, `next build` compiled | — |
| `AMSDP_Owner_Decisions_Q1_Q5_Appointment_Reliability_Implementation_Report_V1.0.md` | 25,642 | **Before changing appointment types, walk-ins, `slot_allocations`, `appointment.check_in`, `appointment.create_unscheduled`, staff capability grants or cross-branch booking** — what Q1–Q5 actually produced (code, endpoint, migration `a9c4e1f7b2d8`, test), the evidence standard reached for each claim, the backfill caveat for pre-existing slot overruns, and the open owner items O-1…O-7 (Business Rules vocabulary, no formal decision record, grants being API-only, no historic repair) | — |
| `AMSDP_QUE-006_OD-1_Browser_Speech_Synthesis_Implementation_Report_V1.0.md` | 28,119 | **Before changing queue announcements, `lib/announcements/`, the `/queue` announcement panel, or the OD-3 wording** — the Web Speech API adapter and its "silence is not success" rule, the voice-selection rules that never substitute a language, the token-serial pronunciation rule and the PII boundary, the duplicate/overlap policy, the room clause no queue payload can supply (**O-1**), the absent facility configuration (**O-2**), the absent server-side event/audit (**O-3**), and the fact that **no browser or device playback run was performed** — nothing is VERIFIED | — |
| `implementation/QUE-006_AUDIO_GENERATION_CATALOGUE.md` | 16,877 | Complete audio generation catalogue for QUE-006: 28 recording assets (8 fixed phrases + 20 digit recordings across English and Bangla), number coverage and composition rules, recording instructions, proposed folder structure, manifest schema, demo workflow. Doctor names and honourifics excluded. | — |
| `implementation/QUE-006_Doctor_Name_Removal_and_Audio_Catalogue_Implementation_Report.md` | 11,595 | Doctor-name removal from QUE-006 announcements: the four approved sentences (English and Bangla, with and without room), code changes, test results (48/48 pass), catalogue creation, remaining limitations (local prerecorded audio not implemented, no browser verification). | — |
| `implementation/QUE-006_Gemini_Audio_Generation_Implementation_Report.md` | 42,439 | **Before running, trusting or extending `scripts/que-006-audio/`** — the standalone audio utility that generates, validates and manifests the 28 catalogue clips through **either Gemini or ElevenLabs** (`--provider`, default gemini): module map, both API contracts as implemented, the command runs actually executed with observed exit codes, honest asset state (**1/28 on disk**, 27 blocked because the stored `GEMINI_API_KEY` is an `sk-` key, not a Google AI Studio key — `API_KEY_INVALID`, 35 characters instead of 39; the ElevenLabs path has now been exercised against the live API with a real but unscoped key — see §13), container-plus-codec validation (ffprobe 9.1 + ffmpeg 9.1 installed and now used on every clip, with negative controls recorded), the ElevenLabs facts that shaped the code (`wav_24000` default because 44.1 kHz PCM/WAV is Pro-tier; `pcm_*` refused rather than assumed 16-bit; `language_code` unsupported on multilingual_v2; request logging on by default; **no claim that Bangla works**), the declared `en.phrase.no-room` comma override awaiting an owner decision, the absent playback engine, and the human listening review (Bangla in particular) that no script can replace. Nothing in it is VERIFIED or ACCEPTED. | — |
| `implementation/QUE-006_COMPOSED_ANNOUNCEMENT_HUMAN_VERIFICATION_PREPARATION_REPORT.md` | 27,204 | **Before listening to, extending or trusting `scripts/que-006-audio/preview/`** — the isolated human-review preparation tooling for QUE-006: 20 composed WAV samples built as byte-for-byte concatenations of the 28 delivered clips (no ffmpeg, no re-encode, no trimming; 120/120 copied PCM ranges identical, 20/20 decode-verified, 20/20 captions equal to the product's own `buildAnnouncement()`), the loopback-only static server and its 16 probed route/refusal responses including four traversal attempts and a NUL byte, the reviewer page (no wording hard-coded — it imports `frontend/lib/announcements/content.js`), the CSV/Markdown review record with its 23 columns and blank verdict fields, and the headless-Chrome harness (`check-page.mjs`, 12 checks over the DevTools protocol, no new dependency) that passed **12/12, exit 0**. Also records what the measurement found: **Bangla clips end with 0.874–1.388 s of near-silence each (mean 1.260 s, all 14)** versus 0.014–0.331 s for English, `en.phrase.room-suffix` is punctuation-only and correctly silent, and the room-number range is still an unapproved recommendation. Nothing approved, nothing accepted, all 28 assets still `humanReviewStatus: pending`. | — |
| `implementation/QUE-006_VOICE_ANNOUNCEMENT_FUTURE_REFACTORING_AND_IMPLEMENTATION_ROADMAP.md` | 92,002 | **Before planning, estimating or authorising any further QUE-006 work** — the planning layer over the five QUE-006 evidence documents: the Product Owner's **approved-DRAFT** decision and what it does and does not mean; the current architecture (speech-synthesis path, seams, and the four things it cannot do — no `call` trigger, no room, no facility configuration, no completion signal); the audio catalogue's real state (72 files on disk, 56 manifest references, **15 unreferenced**, 0 human-approved); a **35-row status table** where every feature carries exactly one of the seven permitted statuses and an evidence anchor; the future **voice-refactoring plan** (recording, timing, engine, catalogue/versioning, the sanctioned generation workflow with `GEMINI_API_KEY` never leaving the environment, risks and phases P0–P4); the **six remaining workstreams** with acceptance criteria (playback engine, facility configuration + permission enforcement, non-blocking queue integration, remote local-agent installation, asset cleanup, operational verification); the corrected **implementation sequence** and its four evidence-based amendments (split the engine from its wiring; insert the missing queue `call` UI; pull a browser smoke test forward; clean up only after remote installation exists); a **21-row verification matrix**; risks and rollback; and **twelve open Product Owner decisions (POD-1…POD-12)**. Records the findings that decide the plan — no facility announcement config exists, `branch_admin` cannot reach the `org.manage`-gated config precedent, `QueueEntry` carries no room, the speech adapter reports `start` not completion, and the approved remote-installation architecture has **zero artefacts** — plus the test evidence gathered (**53 announcement tests: 52 pass, 1 skipped, 0 fail**) and the recommended next task, which is not started. | — |
| `implementation/QUE-006_AUDIO_FORMAT_STANDARDISATION_REPORT.md` | 58,904 | **Before converting, re-encoding, trimming or serving any `frontend/public/audio/` file** — the format-standardisation pass that turns the catalogue clips into a 44.1 kHz/16-bit/mono PCM WAV master plus a 44.1 kHz/mono/128 kbps CBR MP3 playback file, with every original preserved byte-for-byte in `frontend/.audio-originals-backup/` (`ORIGINALS.json` holds sizes, SHA-256 and format facts). Records the as-found inventory (28 files: 13 English MP3, 13 Bangla M4A, 2 silence placeholders), the two contradictions found outright — `bn/phrase/room-suffix.wav` is **byte-identical to the English placeholder**, so `bn.phrase.room-locative` (`-এ আসুন।`) has **no recording anywhere**, and ffmpeg/ffprobe 9.1 are **not on `PATH`** — the conversion settings, the twelve-check validator (`validate-audio-assets.mjs`, modes `all`/`missing`/`checksums`), the v2 manifest schema and its 54 verified checksums, the eight defects found by running the tool (in-place ffmpeg refusal, dry-run false failure, backup record absorbing its own outputs, lost `playbackDerivation`, over-strict path check, `validate.mjs` 24 kHz assumptions, a PowerShell cp1252 round-trip that corrupted a source file), and the English room-suffix assessment (300 ms of −91 dB silence, retained as an intentional pause). **V1.1 (2026-11-21): the missing Bangla recording `bn/phrase/room-locative.mpeg` was supplied by the owner and converted — that asset now passes in both formats, so the set is 28/28 complete (strict validator exit 0, 56 checksums, 29 preserved originals); §17 records the source's real container (an MP3 stream, 48 kHz, despite the `.mpeg` name), the conversion settings, the blast-radius hash diff, and why the English silence placeholder was still not renamed into the slot.** Every `humanReviewStatus` is `pending`; nothing is pronunciation-approved, and prerecorded-audio playback in the frontend remains **unimplemented** (`speech-synthesis.js` untouched). | — |
| `implementation/QUE-006_MASTER_IMPLEMENTATION_PLAN.md` | 19,523 | **Before implementing any QUE-006 workstream** — the programme plan over the roadmap: the inspected baseline (HEAD `37cf3d1`, announcement modules and line counts, the 72-file audio tree, the 28-asset manifest, the queue `call` gap), the **decision register** (DR-1…DR-10 approved, POD-1…POD-12 open, TF-1…TF-7 technical findings), the configurable **voice-library architecture** (pack descriptor, `voice_packs` table contract, precedence, API surface, permission mapping onto the existing `org.manage`/`platform.admin` capabilities — POD-5 closed here in favour of organisation scope because `branch_admin` holds neither capability), the seven workstreams with files/dependencies/exit gates, the ordering consequence (W1 → W3 → W2) and the phase-gate protocol. | — |
| `implementation/QUE-006_W1_PRERECORDED_PLAYBACK_ENGINE_REPORT.md` | 9,247 | **Before changing the playback engine or its wording contract** — W1: `segments.js` (pack-driven asset resolution, refusals) and `prerecorded-audio.js` (sequential clips, completion only from the final `ended`, no fetch, no speech fallback), with roadmap §8.1 **AC-1…AC-8** preserved verbatim and each mapped to the test that proves it (AC-1 over an **80-combination** matrix comparing the resolved clips with `buildAnnouncement()`). Records the design decisions (pack boundary, the silent clip as a 300 ms gap, refusal before sound), the two normalisation notes (clip-boundary whitespace; English digit words vs Bangla glyphs) and what is **not** verified: no browser, no real decode, offline proven only as "no fetch issued". | — |
| `implementation/QUE-006_W2_QUEUE_INTEGRATION_REPORT.md` | 9,049 | **Before wiring announcements into the queue page** — W2: the controller gains a `player` and an explicit `strategy` (prerecorded by default; `strategy: 'prerecorded'` without a player throws rather than downgrading), `playPrerecorded()` maps `completed` → `spoken` and everything else to a failure with its reason, `activate()` unlocks by playing the catalogue's own silence, and `queue-transitions.js` announces a `waiting → called` change exactly once through a fire-and-forget seam (15 tests). States plainly that the automatic trigger is **unreachable in the UI** until a `call` control exists (QOP-001 / POD-12), and that automatic announcements need an operator gesture to unlock audio. | — |
| `implementation/QUE-006_W3_VOICE_CONFIGURATION_REPORT.md` | 7,415 | **Before implementing voice-pack storage, upload, approval or the configuration API** — W3's verified half (`voice-packs.js`: precedence organisation → platform → built-in → none, organisation isolation, only `published` selectable, five refusal codes) and its **unimplemented** half with the reason (no `pytest`/`fastapi`/`sqlalchemy` on the host, so no migration and no denied-API test could run). Carries the ready-to-implement contract: `voice_packs` columns, `organizations.config["announcement"]` (no migration needed), the nine routes, the `org.manage`/`platform.admin` mapping and the audit requirement. Do not read it as a delivered feature. | — |
| `implementation/QUE-006_W4_ROOM_SUPPORT_REPORT.md` | 4,875 | **Before adding any room column, payload field or migration** — W4 is **BLOCKED by POD-2**, and this report is why it stayed blocked: `queue_entries` has no room, but `appointments.room_name` is snapshotted at booking, `doctor_branches.room_id` is the doctor's chamber and `schedule_sessions.room_id` assigns one per session — the open question is *which source is authoritative*, not whether data exists. Names the three candidates and their consequences, the two decisions that gate the work (POD-1, POD-2) and the exact change set once decided. No schema change was made. | — |
| `implementation/QUE-006_W5_REMOTE_INSTALLATION_REPORT.md` | 7,162 | **Before running, deploying or trusting `scripts/que-006-agent/`** — W5: the facility agent (outbound-only, no listener) with SHA-256 verification of the received bytes, path-traversal refusal, staging plus rename-based atomic swap, previous-version retention, rollback, crash recovery and offline `activeRoot()`; 10 tests against a real HTTP stub server and a temporary install root. Records the security properties actually enforced, the token handling (environment only, never printed), and the gaps: **no server-side distribution API**, no server-side entitlement check (so organisation isolation is unimplemented), no facility PC, no service wrapper, no compatibility refusal. | — |
| `implementation/QUE-006_W6_ASSET_DEPENDENCY_REPORT.md` | 5,406 | **Before deleting, moving or renaming anything under `frontend/public/audio/`** — the dependency report the assignment asks for when rollback is not established: the recount (71 non-manifest files, 56 referenced, **15 unreferenced**, 493,073 bytes; 28 assets, all `humanReviewStatus: pending`), the classification of every class of file (playback, WAV master, retained original, mislabelled placeholder, backup), the minimum asset set per announcement variant, and why nothing was removed (POD-7 open; the unreferenced files are provenance and one is defect evidence). Ends with the safe-cleanup procedure for the owner's decision. | — |
| `implementation/QUE-006_FINAL_IMPLEMENTATION_AND_VERIFICATION_REPORT.md` | 19,257 | **Before claiming QUE-006 is complete, or planning what comes next** — the consolidated W7 assessment: what changed and what deliberately did not, DR-1…DR-8 mapped to where each is implemented, the final architecture, the seven-workstream status table, integrated evidence (**108 tests: 107 pass, 0 fail, 1 skipped**), the announcement-behaviour matrix, a table of claims **not** made (no browser, no device, no disconnected network, no pronunciation), ten known limitations, the open decisions (POD-1/2/3/4/7/8/9/12, O-2, O-3), files added/modified, rollback instructions, and the explicit finding that **QUE-006 is not implementation complete** — technical completion separated from Product Owner acceptance. | — |
| `implementation/QUE-006_W1_PRERECORDED_PLAYBACK_ENGINE_IMPLEMENTATION_REPORT.md` | 19,448 | **Before changing the playback engine, or before quoting W1 as done** — the recovery and re-verification record: the provenance after the power loss (the earlier `..._REPORT.md` was intact; only the requested filename was missing), the pack-driven resolver and sequential player cited by file:line, AC-1…AC-8 each classified, the exact commands and counts (**22/22** own tests, 53/52/1 pre-existing, 98/97/1 across all eight suites, 270/266/2 for the whole tree with two pre-existing unrelated failures), the asset check (28 assets, 0 missing on disk), and the honest boundary — no browser, no device, no real decode, offline proven only as "no fetch issued", AC-1 proves agreement with the wording contract rather than with the recorded clips, and the English no-room draft carries no comma. | — |
| `implementation/QUE-006_W2_QUEUE_ANNOUNCEMENT_INTEGRATION_IMPLEMENTATION_REPORT.md` | 19,623 | **Before wiring or claiming an automatic queue-call announcement** — the four-link trigger chain with the missing link named: the server `call` exists and is audited (`queue.manage`), **no UI control issues it** (POD-12), the client observes the `waiting → called` transition and announces fire-and-forget, and audio needs an operator gesture. Also records what the earlier report did not: the queue page has **no polling**, an entry that arrives already `called` is never announced, dedupe is per browser tab (two terminals both speak), event identity is `entry:<id>:call:0`, **no announcement audit record exists** (POD-4), and the JSX edits are not compiler-verified because `frontend/node_modules` is absent. | — |
| `implementation/QUE-006_POD-12_QUEUE_CALL_CONTROL_IMPLEMENTATION_REPORT.md` | 30,225 | **Before touching the queue Call control, or before quoting POD-12 as verified** — the control that finally issues the server `call` (gap QOP-001): `lib/queue/queue-call.js` (`isCallable`, ref-held synchronous `createCallGate`, `performCall` payload), the page wiring, the announcement still driven by the existing `waiting → called` tracker, and the role table for both matrices. States plainly what is **not** proven: doctor workflow blocked by the permission matrix (**DEV-1** — no doctor holds `queue.manage` and it is not delegable), backend tests written but unexecuted (no `pytest`/PostgreSQL/Docker), **no browser verification**, and the JSX compile checks skipping because of a Windows ESM-path defect rather than a missing SWC binary (**DEV-3**). Build: `npm run build` exit 0. W2 remains PARTIALLY IMPLEMENTED. | — |
| `implementation/QUE-006_W3_VOICE_CONFIGURATION_IMPLEMENTATION_AND_VERIFICATION_REPORT.md` | 60,991 | **Before changing `voice_pack_policy.py`, `voice_packs.py`, `announcement_config.py`, the voice-pack tables, or before quoting W3 as delivered** — the W3 build that follows `QUE-006_W3_VOICE_CONFIGURATION_REPORT.md`: the stdlib-only decision layer (role gate, scope resolution, selectability, precedence, lifecycle, versioning/rollback, metadata checks, upload validation, W1-compatible descriptors), the versioned pack registry and its authenticated API (upload, validate/submit/approve/reject/publish/retire/availability, manifest, preview, asset streaming), platform defaults in their own table plus organisation override on the existing `organizations.config["announcement"]` JSON, and the forward-only migration. Permission claims are enforced three times over server-side (capability matrix, role allow-list, token-derived scope with non-disclosing 404), self-approval is structurally impossible, and nothing is written until 14 ordered upload checks pass. Evidence: **49/49 policy tests executed**, 146/145/1 pre-existing frontend suite, `py_compile` on 9 files, migration-graph check; the **18 API tests, the migration and any browser run are NOT executed** (no `fastapi`/`pytest`/`sqlalchemy`/`alembic`/PostgreSQL on the host), W2's migration declares the wrong parent (double head, fix unapplied), the docs index registration is owed, and the configuration is **not yet wired to the terminals** — it is real but not audible. | — |
| `implementation/QUE-006_W2_RELIABILITY_COMPLETION_REPORT.md` | 25,558 | **Before quoting W2 as reliable, cross-terminal-safe or audited, and before running the W2 backend tests** — the reliability pass on `QUE-006_W2_QUEUE_ANNOUNCEMENT_INTEGRATION_IMPLEMENTATION_REPORT.md`'s five open defects: server-owned event identity `qce:<entry_id>:<index>` derived from append-only `status_history`, `queue_announcement_deliveries` with `UNIQUE(call_event_id)` + `ON CONFLICT DO NOTHING` claim, the two endpoints (`/queue/{id}/announcement`, `/queue/announcements/{id}/outcome`) with 404/409/422 semantics, three separated facts (`queue.call`, `requested`, `completed`), the claim→play→report announcer, the muted cross-terminal panel note, and the 20 s visible-tab refresher with its trade-offs. Evidence: **146 queue tests (145 pass, 1 pre-existing skip)**, **318 whole-tree (314 pass, 2 pre-existing unrelated failures)**, `npm run build` exit 0, identity suite **13/13** run without pytest. States plainly that the backend endpoints and migration were **not executed** (no `fastapi`/`pytest`/`sqlalchemy`/`psycopg2`/PostgreSQL), no browser and no two-terminal observation, so **W2 stays PARTIALLY IMPLEMENTED**. | — |
| `implementation/AMSDP_Doctor_Name_In_Queue_Announcement_Implementation_Report_V1.0.md` | 21,191 | **Before touching the doctor-name announcement path** (`common/config.py` resolver, `queuing/announcement_policy.py`, `organization/doctor_name_announcement.py`, `lib/announcements/content.js` / `segments.js`) **or before quoting this feature as verified** — the owner's 2026-11-30 reversal of **OD-3 / ANN-007**: three stored slots resolved most-specific-wins (branch → organization → platform → constant `false`), `inherit` / follow / `withdraw` kept distinct from `false`, provenance on every payload (`include_doctor_name`, `doctor_name_policy_source`), strict `=== true` gating on both audible paths, the three-slot admin screen and its ordered weakest-first save plan (`follow` → `DELETE .../organization`). Evidence: frontend suite **710 tests / 708 pass / 0 fail / 2 skipped**, the **29** targeted tests, `npm run build` exit 0, **25/25** policy tests; the **two DB-backed modules were not executed** (PostgreSQL refused on `127.0.0.1:5433` — environmental, an unrelated DB module fails identically), and there is **no browser run, no live API call and no listening test**, so **VERIFIED is not claimed**. | — |
| `implementation/AMSDP_A6b_CheckIn_and_Slip_QR_Execution_Report_V1.0.md` | 18,487 B / 297 lines | **Before re-attempting A-6b, or before trusting any claim that the printed-slip QR was verified against the deployment** — the owner-approved run on `demo-appt-2026-11-30-05`: the login correction (the 401 was my `.env` extraction, the credentials are sound), check-in refusing **503** with `column appointments.is_overbook does not exist`, an authenticated appointment read returning **500**, the slip preview answering **404** (route absent, not scope), the deployed `queuing` image with **no `/slip` route and no `slip.py`**, and the measured before/after proving **zero writes** (642 appointments / 11 queue entries / 12 tokens / 9 active / 20,497 audit rows / 0 `queue.slip_printed`; appointment still `CONFIRMED` at 10:30 Dhaka). Root cause §5.1 (database at `e1b7c4a9d236`, two revisions unapplied, appointment image newer than the schema) and §5.2 (queuing image built 2026-11-26 22:03 +06); what is **not** claimed (slip payload, printed QR, phone scan, `queue.slip_printed`); the unblocking set (backup + apply `f2c8d1a4b907` -> `b8e4c1a7d930`, rebuild `queuing`, re-run A-6b unchanged) and the deployment-parity gate (`alembic heads` = `alembic_version` **and** every changed service rebuilt). Also records that F-5a §16's "verified in the image" claim holds per image, not for the stack, and that its "section 13 of the Wave 7 record" cross-reference does not resolve. **Appendix A (30 November 2026) records the outcome of the re-run this report requested: every step up to the printed QR passed; the physical print and phone scan remain the owner's acts.** **Appendix A addendum (30 November 2026): the owner's phone screenshot of the public tracking page closes A-6b's scan step and V6's rendering half; the physical thermal print stays unconfirmed, so F-5 is still OPEN — narrowed to the print half — with ACCEPTED: nothing** | — |
| `implementation/AMSDP_F1_Migration_and_Queuing_Redeploy_Remediation_Report_V1.0.md` | 26,038 B / 397 lines | **Before re-attempting A-6b, touching the `queuing` image, or quoting F-1 as still open** — the owner-approved remediation of 2026-11-30: the backup (`backups/amsdp_amsdp_20261130-194254.sql.gz`, SHA-256 `9e897491…`, `gzip -t` OK) **restored into a throwaway database** (34 tables, counts equal to live, `alembic_version` `e1b7c4a9d236`), the two additive revisions applied (`e1b7c4a9d236` -> `f2c8d1a4b907` -> `b8e4c1a7d930`; a second `upgrade head` a **no-op**; `current` = `heads` = `b8e4c1a7d930`), the seven new columns, the `queuing` rebuild chain `8bbaf0c2d7d8` -> `744402976267` -> `6f19657f93ac` with rollback tag `amsdp-queuing:pre-a6b`, the **third defect the rebuild exposed** (`slip.py`'s unguarded `from .main import …` failing under `uvicorn main:app`; fixed in `2392b20`; `test_queue_slip` **36 passed** with a mutation proof; why the 35 earlier green tests could not see it), the container diff (only `queuing` recreated, `StartedAt 13:50:15Z` against nine at `06:25:43Z`), A-6b executed unchanged on `demo-appt-2026-11-30-05` (check-in **201**, preview **200**, print **200** with `queue.slip_printed`, QR **677 B**, tracking **200** through `AMSDP_PUBLIC_BASE_URL`; entries 11 -> 12, active tokens 9 -> 10, audit rows 20,499 -> 20,503, with the explanation of why the baseline was 20,499 and not §47's 20,497), and the **ownership boundary**: physical print and phone scan were not performed, **F-5 OPEN**, **ACCEPTED: nothing**. Raises **O-F1-1** (test-suite residue organisations in `amsdp`, not cleaned) and **O-F1-2** (no GitHub credentials on the Ubuntu host). **§10.2 (30 November 2026) records the owner's phone scan** — host `192.168.68.108`, token `T-DEMO-D-001`, Dr. Rezaul Karim, Main Branch, 2026-11-30 10:30, `Waiting (কিউতে)`, 0 ahead, `≈ 0 minutes`: the **scan and V6's rendering half are VERIFIED**, the **physical thermal print is NOT VERIFIED**, so **F-5 is OPEN, narrowed to the print half**, and the screenshot binary is absent from this workspace (**O-F5-1**) | — |
| `implementation/AMSDP_MP33_CI_First_Green_Run_and_Failure_Remediation_Report_V1.0.md` | 66,371 B / 895 lines | **Before quoting CI as green, red, unobservable or "believed fixed", and before touching `.github/workflows/ci.yml`** — MP-33 measured instead of asserted: the Actions API and check-run **annotations** are readable anonymously while the **job log answers 403**, so the workflow now republishes pytest's `FAILED`/`ERROR` ids as public annotations on failure only; the frontend job's three `cancelledByParent` failures were **missing `});`** in three test files (Node 22 fails, Node 24 silently finished the children), fixed without touching an assertion (**712 / 710 / 0 fail / 0 cancelled / 2 skipped** on both runtimes, first green frontend job in the programme); two product defects the first readable runs named — a doctor-name policy flag Pydantic was coercing (`"true"`, `"yes"`, `"on"`, `1`) and two routes demanding a `status` field their handlers ignore — plus a Windows-only path in a source guard that read the wrong file on Linux; and **four still-red families** (attendance/cancellation, overbooking, queue priority, report-export teardown) grouped with one hypothesis and one measurement each; **§19** records the 2026-12-02 window — O-MP33-7 accepted and its migration applied to `amsdp` under ten safeguards, with the host-sync open item. **MP-33 stays OPEN for the owner's acceptance only**; ACCEPTED: O-MP33-7 | — |
| `implementation/AMSDP_O-MP33-6_Test_Harness_Authority_Row_Purge_Report_V1.0.md` | 13,695 B / 179 lines | **Before editing `tests/amsdp_test_support.purge_org`, adding a table to it, or trusting the suite's cross-test isolation** — O-MP33-6: the shared purge deleted capability grants, `doctor_branches`, queue, appointment, schedule and patient rows and **never** `staff_doctor_assignments`, which since PO-RBAC-01 *is* a staff member's effective doctor scope; the enumeration that separated the twelve unpurged org-scoped models into reference rows (correct), cascade children (correct), one missed authority row (the defect) and two fixture-owned tables; the one-delete fix with its `organization_id` filter; the ten-guard AST contract (`test_purge_org_contract.py`) and its three-mutation negative control (2 failed / 8 passed each time, helper restored byte-identically, SHA-256 `40b82e50…`); the three PostgreSQL tests (`test_purge_org_assignments.py`) that are **unexecuted on this workstation** and run on CI — **and did run there, green, in run 82** (§56/register, ninth addendum); and **O-MP33-7**, the latent `queue_announcement_deliveries` foreign key. **MP-33 is not closed by it; ACCEPTED: nothing** | — |
| `implementation/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Implementation_Report_V1.0.md` | 24,118 B / 304 lines | **Before applying migration `c9a2f4b8d1e7`, changing `queue_announcement_deliveries`, or answering "why may a delivery have a NULL `queue_entry_id`"** — O-MP33-7 implemented under the Product Owner's approval in principle (2026-12-01): the guarded revision (catalogue-discovered FK name, `attnotnull`/`confdeltype` idempotency reads, `NULL`-refusing downgrade), the ORM change, the `None`-safe doctor/assistant 404, the corrected BR §39.8 citation, the **17 passing** contract tests and the **6 PostgreSQL behavioural tests, verified by CI run 82** (§10); **§11** records the 2026-12-02 acceptance and the application of the revision to `amsdp` (with runtime verification), superseding the "NOT APPLIED · NOT ACCEPTED" line the report's own header still preserves. **O-MP33-7 is closed** | — |
| `implementation/AMSDP_Demo_Seed_Bangladeshi_Data_Realism_Implementation_Report_V1.0.md` | 11 sections, ~15,500 B | **Before changing `backend/seed/seed_demo.py`, re-seeding a demo database, or answering "is the demo data really Bangladeshi?"** — the mandatory demo-data requirement measured rather than asserted: 40 patients (20 male / 20 female, **6 children**, 7 aged 60+, Hindu/Buddhist/Christian households) in one recognisable synthetic mobile block (`018112200xx`, canonical `01[3-9]\\d{8}`, **not** claimed unallocated); six **named** staff instead of role labels; a `Dhanmondi Branch` that matches its own address; a 19:00–23:00 evening chamber; a facility priority queue entry with its reason and `priority_history` and **no fabricated audit row**; the four requirements the schema cannot express (no nurse role, no Bangla facility name column, no designation, no currency) named instead of dropped; and the **opt-in `--refresh-identity`** path that updates an already-seeded database without inserting, deleting, or touching a status, appointment, credential or audit row. Evidence: **29** database-free data tests, **37** with the real seed on `amsdp_test` (revision `c9a2f4b8d1e7`), **149** across the seed-importing modules, **57** guard/purge tests unchanged, plus a direct database read-back. **ACCEPTED: nothing** | — |
| `implementation/AMSDP_Test_Harness_Safety_Implementation_Report_V1.0.md` | 11 sections, ~28,900 B | **Before running any path that can delete or write AMSDP rows — `purge_org`, `seed_demo.py --reset`, `synthetic_scenario --apply` — or before removing `AMSDP_TEST_MODE` / `AMSDP_TEST_TARGET` / `AMSDP_TEST_CONFIRM` from a shell, `.env` or CI job** (approval **A-3**, plan F-1…F-7): the three-key contract and the exact fail-closed order (production, unknown dialect, unparseable DSN, missing/mismatched keys, protected database, protected organisation), why classification is derived from the **operation** rather than a marker (15 of the 52 Python files under `backend/tests/` reference `purge_org`, so 15 need no edit, and a new module cannot forget), the per-target run lock and the two failures it exposed — a killed run's lock blocking every session for the TTL, fixed by pid liveness with `OpenProcess`/`GetExitCodeProcess` rather than `os.kill(pid, 0)` (which on Windows would terminate the run it asks about), and an abandoned lock blocking read-only sessions; the observed refusals (**exit 4** in pytest, **1** from `--reset`, **2** from `--apply`), the 52 new tests plus 136/265/43 passes, what was deliberately **not** done (no full-suite *local* run, no reset, no migration), the one residual gap it names rather than hides: `seed_demo.seed()` carries no `require()` call (**closed in §12, Revision 103**), and the CI evidence for it — run **46872860928** on `00f2702`, both jobs green with the three keys in the backend job | — |
| `implementation/AMSDP_P3_2_A6_Published_Voice_Pack_and_Track_Language_Implementation_Report_V1.0.md` | 21,946 B / 258 lines | **Before changing `frontend/lib/announcements/published-pack.js`, the `/queue` announcement panel, the announcement-config consumer, or the account-free `/track/[token]` language control — and before claiming a published voice pack is actually heard** — P3-2 / A-6: the terminal-side consumer that did not exist (the pack could be uploaded, approved, published and configured and was still never spoken), the contract it was built on (config read needs `org.read`; `/manifest` and `/assets` need `queue.view`; `resolved` is the server's own answer), the seven-step ladder with a reason for every refusal and the built-in catalogue as the fallback of last resort, the `blob:` object-URL audio path with no token in any URL, the panel's `can('org.read')` gate and its release-on-unmount rule, the track page's switch to the shared `getLocale()`/`setLocale()` with `data-testid="pqt-lang"` on all three states, and the executed evidence (**22/22** new tests, **95 / 94 / 1 skipped** across the seven announcement/i18n modules, `npm test` **963 / 961 / 2 skipped**, `npx next build` **exit 0**) — plus **O-P3A6-1**, the finding that the desk roles (`branch_admin`, `receptionist`) hold `queue.view` but not `org.read`, so they hear the built-in catalogue until the Product Owner decides. **IMPLEMENTED · TESTED · NOT VERIFIED live · NOT ACCEPTED** | — |
| `implementation/AMSDP_P3A6_1_Queue_Pack_Read_and_Fallback_Diagnostics_Implementation_Report_V1.0.md` | 21,109 B / 295 lines | **Before changing the pack-selection route in `backend/organization/announcement_config.py`, the `/queue` panel's pack loader, or any fallback reason — and before telling anyone the terminal "needs `org.read`"** — O-P3A6-1 answered with the Product Owner's **Option B**: the narrow, read-only, **`queue.view`**-gated `GET /api/v1/orgs/{org_id}/announcement-pack` (`PACK_SELECTION_CAPABILITY`, `PACK_SELECTION_FIELDS`, `resolved_pack_selection`) reusing `_scoped_org` (foreign tenant ⇒ non-disclosing **404**), `_org_or_404`, `_visible_pack_rows` and `voice_pack_policy.resolve_config`; the response that returns **only** `language`, `voice_packs`, `sources`, `warnings` and excludes `available_packs`, `updated_by`, `updated_at`, `organization_id`, `platform` and the whole `resolved` view; the frontend's switch to `announcementPackPath`, the deleted client-side precedence re-derivation and the **removed** `can('org.read')` pre-gate; the corrected reason contract (`no_organization` only with no tenant, new `no_request`, 401/403 ⇒ `no_config_permission`, network/5xx/404/malformed ⇒ `config_unreadable`); and the executed evidence (**18** module tests, **68** with the pack-policy suite, **50** voice-configuration checks, **50 / 49 pass / 0 fail / 1 skipped** frontend announcement tests, `npm test` **977 / 975 / 2 skipped**, `npm run build` green), with the PostgreSQL-backed coverage and the browser/audio verification left **explicitly open**. **IMPLEMENTED · TESTED · PUBLISHED · DEPLOYED · VERIFIED in part** (deployment and browser/audio evidence: §13 of the report, register §106, Docs Index Revision 153) · **NOT ACCEPTED** | — |
| `implementation/AMSDP_P3A6_10_Queue_Announcement_Evidence_Addendum_V1.0.md` | 14,363 B / 224 lines | **Before quoting O-P3A6-10 as still open, before saying a queue announcement has never been executed end-to-end, or before describing human audibility as unattested** — the executable resolution of the ambiguity §106 raised: exactly one authorised `waiting → called` transition on `qe-T-DR003-005-2026-12-03`, its single claim (`event qce:…:1`, `language en`, `platform.en.draft.v1` v1, `prerecorded`, **201**), its single delivery `e98084a6-a76b-4ff9-9980-509613e248c2` (`completed`, 3.95 s) and its one outcome; the **read-only re-verification a day later** (delivery row, entry `called` with history 2, three audit rows `queue.call` / `.requested` / `.completed` at `04:04:49–04:04:53` and nothing after, `+1` delivery, unchanged `alembic_version d1a4c7e92b38`, `voice_packs 0`); the Product Owner's statement **"I heard it - in english."** and its exact scope (English only, built-in pack); what `completed` does and does not mean; **eight disclosed deviations** (the inert pre-hydration login clicks, the `fetch` login workaround with the password kept in memory, the forced `en` locale, the earlier 03:26–03:49 activity on another entry, `.clinerules` having **no §4.5**, `E:\Temp` residue, deployed `203d368` ≠ the workstation tree, and the report having existed only in-session); and the grading plus **proposed closures** (O-P3A6-10 as demonstrated, O-P3A6-11 for English only, O-P3A6-1 untouched). **VERIFIED in part · human audibility VERIFIED by PO statement, English only · NOT ACCEPTED** | — |
| `implementation/AMSDP_P3A6_12_Published_Organisation_Voice_Pack_Readiness_Assessment_V1.0.md` | 49,788 B / 552 lines | **Before touching the voice-pack store or its compose wiring, the terminal's language selection, the `/voice-packs` screen, or the delivery record's pack identity — and before claiming a published *organisation* pack has ever been resolved, streamed or heard** — O-P3A6-12's readiness assessment: the complete implemented workflow (registry, per-version rows, lifecycle and who may drive each step, the single server-side precedence rule, the three reads and their different capabilities, the `ON CONFLICT` claim, the two audit trails) mapped against the eight steps an organisation pack needs; a **twelve-item defect register** with file-and-line evidence and the finding that **three block the feature** — pack audio written into the container's writable layer with **no volume** (critical, `PACK_ROOT` → `/var/voice-packs`, `/var/voice-packs` absent in the live container), the terminal announcing in the operator's **UI locale** rather than the resolved facility language, and **no upload UI** for `POST /api/v1/voice-packs` anywhere in `frontend/`; the missing-coverage list (no E2E from publish to heard; `MAX_PACK_ASSETS` 250 vs `MAX_PACK_CLIPS` 60 unreconciled; client-attested pack identity); the **English/Bengali readiness** finding that one pack can never serve both languages and that Bengali audibility has never been tested; the **login root cause** (a Next.js 14 production server, not a static export; a pre-hydration native `GET` submit that also puts the password in the URL) with a two-line minimal fix left unapplied because the file is the owner's; the **host Git diagnosis** (stale `refs/remotes/origin/hackathon-mvp` at `ed7239f` from 2026-11-30, `[ahead 174]` is arithmetic, `HEAD` = `ls-remote` = `203d368`); a prioritised plan with dependencies; and a **six-act demo-data proposal** whose rollback is retirement, an audited `null` override and an irreversible queue call — with the explicit warning that the demonstration must not precede the storage fix. Executed evidence: backend **69 passed**, frontend **98/98**, policy runner **50/50**. **INVESTIGATED · ASSESSED · TESTED · VERIFIED in part · NOT ACCEPTED** | **assessment · nothing ACCEPTED** |
| `implementation/AMSDP_P3A6_14_Facility_Language_Announcement_Implementation_Report_V1.0.md` | 17,318 B / 220 lines | **Before changing the queue terminal's announcement language, the pack loader's `language` handling, or the built-in catalogue's fallback — and before claiming a facility's language now governs what a patient hears** — O-P3A6-14: the defect that made the operator's *UI locale* the announcement language while the server was already returning the authoritative one (a Bangla facility with a published Bangla pack fell to `NO_PUBLISHED_PACK` and spoke the built-in **English** catalogue, so the pack could be uploaded, approved, published, selected and never heard); the authoritative chain read in the code (`queue.view`-gated `GET …/announcement-pack`, `resolved_pack_selection` → `{language, voice_packs, sources, warnings}`, `voice_pack_policy.resolve_config` with `LANGUAGES = ("bn","en")` and `DEFAULT_LANGUAGE = "bn"`); the fix in two files and no API change (`announcementLanguage()` + `DEFAULT_ANNOUNCEMENT_LANGUAGE`, the caller's language demoted to a pre-read default, `language` reported on **every** answer, the language-neutral catalogue fetched once and re-described via `builtinFor(language)`, `controller.setLanguage()` before `refresh()`, so announced/played/claimed agree with no request carrying a language at all); what was deliberately not done (backend untouched, `queue.view` not widened, fallback policy unchanged, **no configuration change** — Bangla for a live facility is an approved business-data act); and the executed evidence (**13/13** new tests over all nine required cases, **300 pass / 0 fail / 1 skipped** across 25 announcement, voice-pack and doctor-scope modules, **988 pass / 0 fail / 2 skipped** across the whole frontend suite, Babel parse of both edited files OK) with the live Bangla demonstration, `npx next build` and the 25 PostgreSQL-backed API cases left **explicitly open**. **IMPLEMENTED · TESTED · NOT VERIFIED live · NOT ACCEPTED** | — |
| `implementation/AMSDP_P3A6_15_Voice_Pack_Upload_Draft_Creation_Implementation_Report_V1.0.md` | 26,922 B / 279 lines | **Before changing how a voice pack is created from a screen, how `/voice-packs` gates its upload tab, or how an upload refusal is worded** — O-P3A6-15 answered **D-3** *("there is no operator path to create or upload a voice pack")* and scheduled it as **P1-3**: `frontend/lib/voice-pack-upload.js` (**new**) holds every decision as pure, DOM-free functions — `UPLOAD_PATH = /api/v1/voice-packs`, `UPLOAD_CAPABILITY = org.manage`, the policy's own ceilings (`8 MiB` per asset, `64 MiB` per pack, `250` assets, `SUPPORTED_CONTAINERS`, `VOICE_CONFIG_ROLES`) with per-language `ROLE_STEMS` minting **exactly** the asset ids `segments.js` `ROLES[language]` resolves, `packProblems` (**17** predicted codes), `uploadPayload`, `nextVersionOf`/`suggestPackId` keyed on `(language, voice_name)`, `mayUpload`, a hand-rolled `sha256Hex` and the `PROBLEM_LABELS` table; `frontend/components/voice-packs/PackUploadForm.js` (**new**, 321 lines) hashes each clip **once** over the buffer it base64-encodes, names the missing roles and digits **before** the POST, posts once, and renders the server's 422 `problems` **verbatim**; `pages/voice-packs.js` (**+33 / −14**) adds `mayCreate = mayUpload(user) && can(UPLOAD_CAPABILITY, user)`, the `vp-tab-upload` tab and panel, and `onCreated={loadPacks}` — turning the old two-way `tab === 'library' ? … : <ConfigPanel>` ternary into two independent conditions so the upload tab cannot fall through to the configuration panel; the **one vocabulary, two shapes** contract (`ui:<reason>:<subject>` client-side, `<subject>:<reason>` server-side, unknown codes falling back to `vpuProblemOther` **with the raw code still shown**); the mis-reporting defect the new test found and the source now fixes (`problemSubject` slicing on the *middle* field of `ui:` codes — `voice-pack-upload.js:513-530`); the route contract **read rather than assumed** (`voice_packs.py:55, 512-514, 529, 536-537, 544-552, 562, 566-567` — an upload is a **draft**, so **no lifecycle control sits behind the tab** and **D-5** is not pre-empted); and the executed evidence (**17/17** new tests reading the policy, the router and the shipped catalogue, `npm test` **1007 / 1005 / 0 fail / 2 pre-existing skips**, `npm run build` **exit 0** with `/voice-packs` at 12.6 kB / 158 kB, one negative control **16/17 → 17/17** after a byte-identical restore), with the live 201 POST, the browser run and the deployment left **explicitly open**. **IMPLEMENTED · TESTED · NOT VERIFIED · NOT ACCEPTED** (register §112, Docs Index Revision 158) | — |
| `implementation/AMSDP_O_P3A6_24_Queue_Settings_UX_Appointment_Exclusivity_Calendar_and_Voice_Pack_Implementation_Report_V1.0.md` | see file | **Before changing the queue-settings screen's radio/checkbox styling, its save-feedback placement, its group semantics, the announcement card's Cancel handler, or the branch rows' display identity — and before assuming the two "Uttara Branch" rows are a duplicate-record bug** — O-P3A6-24 (commissioned as `O-P3A6-19`, already assigned): the eight screenshot defects reproduced against HEAD and fixed, with the two that were *real* bugs named as such (`doctorNameDraft` called but defined nowhere, so Cancel threw a `ReferenceError`; one shared `error` state putting a failed *save* above the cards and off-screen) separated from the one that was **not** a bug (the two Uttara rows are `demo-br-003`/`BR-UPH-003` active and `907face5…`/`BR_UPH-003` inactive — distinct primary keys, codes differing by one character, so the fix is display identity, not data); the stylesheet root cause (`global.css:6` `width:100%` plus `min-height:44px` applied to native controls) and the attribute-selector correction that outranks it; `fieldset`/`legend` semantics in place of labels that named nothing; a persistent `role="status"` success region beside the buttons with failures kept in a separate `role="alert"` region; the wording/design preserved and context moved into `aria-label`; and the honest limit stated in the test file's own header — **no DOM, no jsdom, no browser automation exists here**, so UI corrections are asserted against source and the visual result is **for the Product Owner's browser check**. Also the calendar **timezone gap** (`grid.js:585` uses the browser's zone; the organization's `timezone` exists at `models.py:38` but never reaches the session) reported rather than half-fixed, and the discovery that `appointment/main.py:1893`'s "Check-in → IN_QUEUE" heading contradicts line 1930, which sets `CHECKED_IN`. Suite **1052 / 1050 / 0 / 2** (exit 0), `npm run build` exit 0, **19/19** new tests. **IMPLEMENTED · TESTED · PUBLISHED · DEPLOYED · PARTIALLY VERIFIED · NOT ACCEPTED** | — |
| `implementation/AMSDP_O_P3A6_23_Appointment_Duplicates_Calendar_and_Workflow_Implementation_Report_V1.0.md` | 21,313 B / 256 lines at publication; 21,776 B / 260 lines measured at §120 | **Before changing the booking dialog's fullness badge, the calendar's week start or its default scroll position, or the voice-pack resolver's default — and before treating "duplicate appointment" as a defect that needs a uniqueness rule** — O-P3A6-23: the finding that the capacity rule is **already** enforced in two layers (`_guard_slot` charges the window, `_lock_doctor` serialises, `slot_allocations` holds the seat uniqueness) and that Option A ("one appointment per slot") was **rejected** under owner decision Q2, so no capacity rule was invented; the real client defect (`grid.js::slotOf` keyed a booking by the minute typed, so the dialog counted a 09:07 booking against a button that does not exist while the server charged the 09:00 window) and its fix (`slotWindowOf`, `slotKeyOf`, window-aware `bucketAppointments`/`gridTimes`); the two Week-view defects (no default scroll position at all — the grid opened on the demo's 02:45 row — and `WEEK_START` Saturday contradicting `WEEKEND_DAYS = [5,6]`, which split the weekend across two weeks) and `focusTime`'s four-step priority; **workstream C reported BLOCKED, not done** (the resolver's third step is a deliberate `no_voice_pack`; the platform default is one configuration row; the act is a §15.3 business-data change and the approved pack could not be named without reading the Ubuntu database) with the rejected "newest published pack" fallback stated so it is not re-proposed; the executed evidence (**22/22** calendar-grid, **39/39** across four calendar/booking modules, **1033 / 1031 / 0 / 2** whole frontend, `npm run build` exit 0, **no** backend run and **no** browser run) and six disclosed deviations. **IMPLEMENTED · TESTED (frontend) · NOT VERIFIED live · NOT ACCEPTED** | — |

| `implementation/AMSDP_P3A6_14_Facility_Language_Announcement_Verification_and_Delivery_Record_Addendum_V1.0.md` | 31,819 B / 420 lines | **Before claiming O-P3A6-14 is fixed, before touching the announcement delivery claim's `language`, or before reading a `queue_announcement_deliveries` row as proof of what language was spoken** — O-P3A6-14 was **already** fixed and published (`439eaf5`, register §111, Revision 157); this addendum re-verifies it with output observed in the same session (13/13 facility-language tests, **1007 / 1005 / 2** whole frontend — the §112 figure reproduced independently for the first time) and closes its **residual R-1**: the delivery claim stored `_clip(data.language, 8)` verbatim into the append-only `language` column and the `queue.announcement.requested` audit payload, so `fr`, `EN`, `en-US`, `english` and any other short string could reach the trail although `voice_pack_policy.LANGUAGES` can never produce them. The vocabulary is now declared **once** in `backend/common/announcement_language.py` (re-exported by the policy layer; precedence untouched) and the claim records only a declared language, disclosing a discarded claim as `language_claim` instead of erasing it; **why `common`**: the queuing image ships `queuing/` + `common/` only, so a cross-service import would pass here and fail in the container; **why not resolved in the claim**: reading `announcement_platform_config` from the queue transaction is a cross-service boundary decision, raised as **R-2** for the Product Owner rather than taken. Evidence: **10/10** new pure tests, a negative control that went **8/10 → 10/10** after a byte-identical restore (`SHA-256 7317D246…7F8C31`), 50/50 and 16/16 pure backends, 2319 backend tests collected, 281/280/0/1 on the announcement sweep, `transport` still clipped free-text (same shape, out of scope, recorded), and the **disclosed deviation** that two published drift guards (`voice-pack-admin.test.mjs`, `voice-pack-upload.test.mjs`) were re-pointed — not weakened — when the declaration moved, after the first sweep caught them red. **IMPLEMENTED · TESTED · NOT VERIFIED live · NOT ACCEPTED** (register §113, Docs Index Revision 159) | — |

















---

## `testing/` — executed-test evidence records

| File | Size | Read when | Owner |
|---|---:|---|---|
| `AMSDP_Backend_Execution_Evidence_27Nov2026_V1.0.md` | 21,344 | **Before quoting any figure from the 27 November 2026 backend execution** — the 23 preserved artefacts with sizes, timestamps and SHA-256 digests, the two run summary lines bound to their databases by retained command history, the independent collection count, the migration chain, a claim-by-claim grading (CONFIRMED / REPORT-ONLY / NOT SUPPORTED), the evidence limitations (including that the engine under test is **PostgreSQL 16.4, not 17**) and the custody rules | — |
| `AMSDP_Wave7_Live_Readonly_Verification_Record_V1.0.md` | 27,073 B / 377 lines — **§14** records the 2026-11-30 **A-6 attempt** (no eligible slip-QR candidate; **zero writes**; F-5 still OPEN) | **Before claiming anything about what the running deployment serves, or re-measuring it** — `_tools/amsdp_live_readonly_check.py` and its four assertions, 8/8 service health, 60/60 published `GET` routes refusing anonymous callers, the 18-served/5-absent page inventory, the deployed-vs-tree schema drift, findings F-1…F-4 (including the `/track/<token>` route, now corrected in the tree under O-3 — see Revision 89 — and the correction to MP-38's deployed-bundle finding), and the reproduction commands | — |
| `AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md` | 23,314 B / 306 lines | **Before running the backend suite locally, or before quoting any status for a module the register calls "unexecuted"** — `_tools/amsdp_test_db_env.ps1` (name-contract guard, in-connection target proof, credential never exposed), the proven target (`amsdp_test` @ `c9a2f4b8d1e7`), the **240 previously-unexecuted PostgreSQL-backed tests now executed locally with 0 failures** with their run times, why the full local suite is latency-bound and CI stays the gate, and the two corrections it makes to the register's open questions (Q-3 provenance is a CRLF artefact, not corruption; W6.6 dataset licence is unestablished upstream but the demo's patient data does not consume the dataset) | — |
| `AMSDP_O_MP33_6_Acceptance_Evidence_Package_V1.0.md` | 48,430 B / 619 lines | **Before signing O-MP33-6, before quoting any figure for its tests, or before assuming the published tree is green** — every artefact that grades the item in one place (`ad76da4`, CI run 82 on `a569ce2` with `1744 + 36 = 1780` and 0 failed / 0 skipped, the `amsdp_test` windows, run 46872860928), the three-mutation negative control, what was executed on 6 December 2026 and in what conditions (10 passed against an unreachable target; 3 collected), **eight enumerated evidence gaps**, and **§6: CI did run on the 6 December pushes and the tree is red** — 73 pre-existing backend failures plus the frontend test step, with the proof that no `purge_org` module is among them. **§11 Addendum A-1: the three PostgreSQL tests executed against `amsdp_test` on `1c33c4f` — 3 passed, exit 0, with all eight safety conditions proved and the application's rows untouched; G-1 closed** | **evidence package · nothing ACCEPTED** · proposes `O-CI-1` |
| `AMSDP_P0_1_CI_Failure_Diagnosis_V1.0.md` | 33,068 B / 452 lines | **Before re-diagnosing the red pipeline, quoting a failure count, or claiming CI is broken by one thing** — P0-1's read-only diagnosis: the full **194-run** census (29 success / 80 failure / 85 cancelled; runs 111–194 = 84 consecutive runs, none green, of which **39 failed and 45 were cancelled**), the **first failing step per job** (`Run backend tests (destructive class)`; `Run frontend tests` exiting in 2–3 s), and **four independent causes** — the unclosed `test()` callbacks in `frontend/tests/doctor-scope-ui.test.mjs` (lines 94, 162) introduced by `2b2b894`; booking refused with `422 patient not found` at `backend/appointment/main.py:1101` plus its `KeyError` cascade (**72 of the 73**: 44 direct, 17 `422`/201, 1 `422`/404, 9 `KeyError`, 1 zero count); the unsatisfiable migration-head pin in `test_announcement_delivery_reference_contract.py:140`; and `cancel-in-progress: true` erasing runs 131–166 — with one **superseded** cause (the dashboard test from `28af6ad`), a CONFIRMED / INFERRED / UNKNOWN grade per attribution, and an explicit list of the evidence that could not be obtained unauthenticated (the frontend log text). **CI is NOT fixed; F-1 stays open; nothing ACCEPTED** | — |
| `AMSDP_P0_2_Migration_Head_Test_Correction_V1.0.md` | 24,242 B / 355 lines | **Before touching the migration chain, quoting its head revision, or repeating the audit's F-4 description** — P0-2, **retargeted under Product Owner instruction**: the three premises that failed (no `backend/alembic/tests/`, no `len(revs)` in any tracked Python, and **one** head `d1a4c7e92b38`, not two), the real stale pin at `backend/tests/test_announcement_delivery_reference_contract.py:140` (file identity, not a count) and why it could never pass again after `67b6aeb`, the 26-insertion / 3-deletion change (`EXPECTED_HEADS` plus a dangling-parent assertion), and the executed evidence — `17 passed` / exit 0 against an unreachable unreserved DSN, `py_compile` exit 0, **two declared negative controls** (the pin widened to three heads → `1 failed, 16 passed`; an in-memory `ghost0000000` parent → the dangling-parent assertion fires), byte-identical restore proved by SHA-256, and `backend/alembic` untouched. **CI has not seen this commit; F-1 stays OPEN; nothing ACCEPTED** | — |



---

## `audit/` — acceptance and readiness evidence

| File | Size | Read when | Owner |
|---|---:|---|---|
| `AMSDP_ALL_SEQUENCES_FINAL_SUMMARY.md` | 77,897 | Needing the consolidated implementation-evidence picture across all sequences | — |
| `AMSDP_M7_Hackathon_Readiness_Report.md` | 21,912 | Any demo-readiness or release-gate claim | — |
| `AMSDP_MVP_Hackathon_Readiness_Assessment.md` | 8,695 | Judging overall MVP completeness | — |
| `AMSDP_SEQ_04_ACCEPTANCE_VERIFICATION_REPORT.md` | 23,408 | Verifying acceptance criteria and what "accepted" means here | — |
| `AMSDP_Release_Readiness_Stage_0_Project_Inventory_V1.0.md` | 12,768 | Scoping a release-readiness review; what the system contained at Stage 0 | — |
| `AMSDP_Release_Readiness_Stage_1_Detailed_Review_V1.0.md` | 8,706 | The detailed Stage 1 readiness findings that follow the Stage 0 inventory | — |
| `AMSDP_PreCommit_Push_Readiness_Report_V1.0.md` | 47,940 | Before staging, committing or pushing anything: change classification by owner, exclusion lists, commit grouping, GO/NO-GO | — |
| `AMSDP_PreCommit_Remediation_Report_V1.0.md` | 27,298 | Remediating blockers B-1…B-7: how each credential is supplied now, the ignore rules, the image rename, the new findings B-8…B-10 and the owner decisions still open | — |
| `AMSDP_Final_PrePush_Readiness_Report_V1.0.md` | 40,986 | Immediately before the first push: rotation evidence (D-1, closed), the two mixed-ownership files (D-2), the tracked AI-Factory artefacts (D-3), the twelve image assets, the six-commit plan and gates G-1…G-5 | — |
| `AMSDP_Final_PrePush_Decisions_and_Closeout_Report_V1.0.md` | 95,368 | The last check before executing any commit: fresh verification of every earlier claim, the credential-scan result, the corrected owner-document set (five, not one), the published demo password finding (B-12), and the re-issued path-level plan C-1…C-7 with gates G-1…G-8 | — |
| `AMSDP_Tree_Commit_and_Push_Execution_Record_V1.0.md` | 19,186 | After the first push: the seven executed commits with hashes and per-commit counts, how each gate was checked, the defects found in the verification tooling, the §18.8.10 assertions, post-push verification and the R-1…R-7 register | — |
| `AMSDP_Project_Context_Report_V1.0.md` | 60,177 | **Briefing an external collaborator, or needing an evidence-graded picture of what the tree actually contains** — per-capability status with `path:line` citations, the architecture reality check AR-1…AR-6, the defect register F-1/F-2, the risk register P1-1…P3-4, the document-vs-tree conflicts C-1…C-6, a ranked reading list, and the re-verification protocol. Read this before quoting any readiness claim | — |
| `AMSDP_V25_Reconciliation_and_Decision_Register_Proposal_V1.0_DRAFT.md` | 82,914 | **History only — superseded by the V1.1 proposal below.** V1.0's §3 misdescribes D-01/D-02/D-03 and is not to be used for the decision records; read it only to see what changed between versions | — |
| `AMSDP_V25_Reconciliation_and_Decision_Register_Proposal_V1.1_DRAFT.md` | 115,496 | **Before applying any Business Rules V1.1 / MVP Scope V1.1 / Master Feature List V2.5 / PQV / `.clinerules` / decision-register correction** — the corrected D-01…D-03 records (two permitted payment answers; `.clinerules` §1/§10 authority references; authorisation to prepare this material), the restated decisions R-1…R-4, the evidence-checked capability status table, the C-01…C-09 matrix with exact replacement wording, the six verified patches and the combined patch in Appendix A, the near-misses checked and left alone, and the open items U-1…U-7 (U-1/U-2 closed). Proposal only: nothing in it is applied and no capability in it is implemented | — |
| `AMSDP_Current_State_Demo_Diagnosis_and_Feature_Audit_V1.0.md` | 60,907 | **Before any attempt to "fix the demo" or to claim the demo is ready** — why the demo fails and staff cannot sign in (D1 frontend container absent since the stack-wide stop of 2026-11-12 and skipped in the 2026-11-14 nine-of-ten restart; D2 host-level container↔container forwarding dropped after the 2026-11-14 Docker daemon restarts with `ufw` active; D3 the isolated `amsdp_demo` stack never created, queue empty and appointments stale-dated; D4 the `/orgs` SSR `sessionStorage` crash), the evidence that the demo credentials are **correct** and **demonstrably worked** (6/6 bcrypt verifications; authenticated `super_admin` audit events at 2026-11-12T20:46:41Z), the 64-route / 14-page / 311-test matrix graded IMPLEMENTED / TESTED / VERIFIED, the prioritised repair plan R-1…R-10 with exact verification gates, the evidence appendix (26 rows), the actions deliberately not performed, the open items O-A…O-I, and **Part G** — reconciliation with the owner's account, the four corrections to Parts A–C, and the container-level timeline. Read-only: nothing was fixed | — |
| `AMSDP_Appointment_Calendar_Filter_Diagnosis_V1.0.md` | 50,236 | **Before wiring or "fixing" the appointment calendar's search box or its Status/Branch filters** — why they do nothing in Week and Day view: the toolbar writes only the paged list's query state while the grid is rendered from a separate `GET /api/v1/appointments` request built from the window and doctor alone (measured: 0 requests after typing a name, chips unchanged at 40, while switching to List issues the correct `?q=…&status=…&branch_id=…`); the grid endpoint has no `q`/`branch_id` and the page never sends the `status` it does support; grid 47 rows (org) vs list 42 (branch) for one receptionist; the list silently clamps to the visible week; no highlighting; unknown status → `200`/0 rows; no names in the grid payload (30 lookups per week); the source-contract test that **asserts** the defective request shape and the therefore-green 146/146 suite; Bangla-name search unverified (no such data). Includes the per-filter and per-view evidence matrices, four root-cause classes, minimal correction options with blast radius, and the two decisions left to the owner — **O-AA** (calendar branch scope) and **O-AB** (may a search leave the visible week). **Part I (2026-11-16)** records the resolution: both decisions taken, every finding F-1…F-9 mapped to the correction that shipped and to its evidence, and the one sentence defect the browser run of the fix caught | — |
| `AMSDP_Phase_0_MVP_Scope_and_Phase_1_Operational_RBAC_Implementation_Report_V1.0.md` | 41,767 | MVP scope lock (25 KEEP / 1 DEFER) and Operational RBAC authorization hardening; six P0 defects fixed and regression-tested | — |
| `AMSDP_Appointment_and_Calendar_Reliability_Gap_Analysis_V1.0.md` | 113,662 | **Before planning appointment/calendar capacity, slot, booking or scheduling-configuration work** — the 19 `CODE-READ` findings (WP-2.1…WP-2.7) with `file:line` evidence, the four-stage roadmap and decisions Q1–Q5; its remediation is `implementation/AMSDP_Appointment_and_Calendar_Reliability_Remediation_Report_V1.0.md`, and **Appendix D** records the closure status of all 19 findings after the Q1–Q5 work order | — |
| `AMSDP_Backend_Execution_Audit_27Nov2026_V1.0.md` | 46,968 → **49,655** | **Before quoting, relying, or accepting anything from the 27 November 2026 backend execution** — the independent audit of register §15 and Docs Index Revision 54: verdict **INDEPENDENT AUDIT PASSED WITH CONDITIONS**, the five test corrections assessed (four JUSTIFIED, one JUSTIFIED WITH CONCERNS), the execution evidence and its binding, the migration and work-package audit, the **MP-46 / MD-19 capability discrepancy**, findings **F-01…F-12** with a resolution-status column, **F-13** (the engine is PostgreSQL 16.4, not 17) reported separately, recommended actions A-1…A-7 and the safety declaration | — |
| `AMSDP_DR_WORK_01_Doctor_Day_View_and_Patient_History_V1.0.md` | 18,509 B / 296 lines | **Before extending the doctor dashboard, the Patients page or any work-list read, and before assuming the doctor's day view is missing** — the reconciliation of what already existed (date selector, doctor/branch scope, queue breakdown, paged list, scoped patient read, queue priority/reorder/reinsert, appointment transfer) against what did not (a list behind a daily total, clickable tiles, upcoming/pending totals by window and branch, a patient's previous/upcoming visits, one shared status→bucket rule); the three new read routes (`/api/v1/worklist/{day,upcoming,patients/{id}/appointments}`) with their contracts (bucket not status, counts for the whole day, queue status separate from appointment status, no clinical text, 422 for an unknown bucket), the shared `common/appointment_view.py` counting rule the dashboard now also uses, the scope chain preserved from DR-SCOPE-01/02, the three defects found while building (D-W1 the missing Next rewrite, D-W2 the reversed history order, D-W3 the wrong `permission_check` import), the real test results (27 backend + 63 regression + 27 frontend + 795/797 suite + build exit 0), the three report modules the fail-safe harness **refused**, the multi-branch token limitation raised for DR-WORK-03, and the remaining packages DR-WORK-02…06 with their blockers and required owner decisions. IMPLEMENTED and TESTED; not VERIFIED, not deployed, nothing ACCEPTED | — |
| `AMSDP_DR_WORK_03_Org_Wide_Dashboard_and_Test_Contract_Corrections_V1.0.md` | 22,597 B / 345 lines | **Before changing the dashboard's branch scope, before trusting that an organization-wide role sees its whole organization, and before quoting D-W3-F1 or D-W3-F2 as open** — the work package approved as **O-DRW03-2** (decision brief §10): the measured defect (`org_admin` **0** tiles against an organization holding **30**), the two causes (the page seeded its branch from the header context for every role; `require_branch_access` returned for an `org_admin` before it looked at the branch, so another tenant's branch was `200` with zeros), the **contract investigation of D-W3-F1** against five sources before the assertion changed (`queue.completed` is *consultations finished today*; the corrected `== 1` is stricter, not weaker), the **D-W3-F2** marker correction with its discriminating power measured on both trees (`f8211e0` 0 → `99d13ab` 1), the new server helpers `branch_in_organization` / `require_organization_branch` (non-disclosing **404**, never 403) wired through the optional `session` argument of `scoped_branch_id` / `apply_branch_scope`, the published `scope: "organization" \| "branch"`, the frontend rules `defaultBranchScope` / `scopeOptions` / `scopeSummary` and the `dashboard-scope` line, what is deliberately unchanged (header branch context, doctor picker, branch-admin confinement, one-branch queue board), the real results (**20/20** new frontend tests, **840** frontend tests 838 pass, **17/17** new SQLite backend tests, **146** existing SQLite tests, the five-module PostgreSQL batch **116 passed** — the batch that was `1 failed, 115 passed`), and DEPLOYED/VERIFIED kept at no/nothing. IMPLEMENTED and TESTED; not deployed, nothing VERIFIED, nothing ACCEPTED | — |




---

## `deployment/` — delivery and hardening

| File | Size | Read when | Owner |
|---|---:|---|---|
| `AMSDP_Demo_Data_Refresh_and_Deployment_Plan_V1.0.md` | 8,608 B / 193 lines | **Before touching the Ubuntu host or `amsdp` for the new demo dataset** — the plan only (nothing executed), what changes and what does not, the precondition list, the measured “before” state of `amsdp`, the six steps (read-only baseline, backup, deploy, seed with the three keys, `--report` + `verify_demo_login.sh` acceptance, record), rollback (a restore, never a reset), the risk table, and the three approvals **D-1…D-3** still required | — |
| `AMSDP_Multi_Branch_Demo_Deployment_Proposal_V1.0.md` | 28,330 B / 366 lines | **Before executing any part of the refresh plan, and before trusting its rebuild/rollback claims** — the proposal only (nothing executed): the measured host preflight (§2, all six blocks), the plan's **seven defects D-P1…D-P7** (the host cannot fetch — `Permission denied (publickey)`, exit 128, so a git bundle is required; `git pull` unusable; `--refresh-identity` **required**; eight backend images must be rebuilt, not `queuing` alone; rollback names a tool that restores into `amsdp_restore_test`; the 420 test tenants every query must filter out), the eight questions answered (§4), the eleven gated steps P0…P11 (§5), what the seed adds versus what it leaves alone (§6), rollback stated honestly (§7), the A1–A10 acceptance checks (§8) and approvals **D-4…D-8** (§9) | — |
| `AMSDP_Multi_Branch_Demo_Deployment_Execution_Record_V1.0.md` | 27,019 B / 421 lines | **Before trusting that the Ubuntu demo environment is deployed, and before demonstrating on it** — the execution record for D-4…D-7: the three bundles and their verified fast-forwards (`ed7239f`→`d47f1a4`→`6a7772d`→`f50e48d`), the preserved owner files with SHA-256 (and the corrected `slip.py` premise), the verified 1.7 MB backup, the **no-migration** proof, the eight-image rebuild, the shared-password configuration, the two seed defects found live and fixed (`6a7772d`, `f50e48d`) with the rollback measured after each, the org-scoped counts before/after, **29/29 logins**, the five deviations, rollback that was documented but not run, the practical login guide, and what it refuses to claim (no browser walk-through, no QR camera test, no CI awaited) | — |

| `AMSDP_DR_SCOPE_01_Deployment_and_Live_Verification_Record_V1.0.md` | 24,742 B / 333 lines | **Before demonstrating the doctor role on the Ubuntu host, before claiming DR-SCOPE-01 is live, and before re-running either verifier** — the evidence record for deploying `8d7f99b`: the gates (backup `sha256 c188a050…f857`, no migration needed, no seed, no `.env` edit), the nine-image rebuild with the `db` service explicitly excluded and every image/container id, the **no-change proof** (identical whole-database counts and `alembic_version c9a2f4b8d1e7` before and after), the **152 live API assertions** (groups P1–P12) and **27 live browser assertions** (U1–U7) both `OVERALL: PASS` with zero failures, the 12 disclosed `doctor_directory_config.updated` audit rows the verification itself wrote, 0 error lines across nine service logs with no migration/seed activity, the honest footnote on four of my own `psql` probe errors, the DB-derived-count fix to the verifier, and DEPLOYED/VERIFIED stated separately from ACCEPTED (**nothing accepted**) | — |
| `AMSDP_DR_SCOPE_02_Deployment_and_Live_Verification_Record_V1.0.md` | 33,721 B / 364 lines | **Before claiming DR-SCOPE-02 is live, before re-running either verifier, and before any rollback** — the evidence record for deploying `f97c1d3`: the separate non-destructive readiness phase (six checks, plus the in-image proof that the old images carried **none** of the new code), the owner's decision to rebuild **all nine** images rather than the four that strictly needed it, the verified bundle transport (`2607970`→`f97c1d3`, 25 files, +1,916/−58, the host still unable to fetch), the nine-image rebuild with `db` excluded and every image id before/after, the **no-change proof** across three snapshots (`alembic_version c9a2f4b8d1e7`, 11 whole-database counts, the live queue population per doctor, the `db` container never recreated), the **nine in-image code markers** flipping 0 → present, **104 live API assertions** and **26 live browser assertions** both `OVERALL: PASS`, the plan's eight §11.3 steps answered one by one, the live figures (Dr Kamal waiting 1 / called 1 / in consultation 1 / skipped 1 / active 4), the 38 `request.denied` audit rows itemised as the run's own refusals, the observed `200`-with-empty-board foreign-branch queue read raised for the owner, the ten expectation errors I corrected in the **tests** rather than the product, the nine screenshots, rollback by image tag that was armed and not needed, and DEPLOYED/VERIFIED stated separately from ACCEPTED (**nothing accepted**) | — |
| `AMSDP_DR_WORK_01_Deployment_Readiness_Assessment_V1.0.md` | 28,914 B / 460 lines | **Before authorising or running the DR-WORK-01 deployment, and before claiming it is live** — the non-destructive readiness phase for `85c4667`: the three checkouts (workstation `85c4667` = origin, host `f97c1d3`, fast-forward provable), the **18-path** change set, the host's inability to fetch (bundle + `scp`, and why `[ahead 82]` is a stale ref rather than a divergence), the **five untracked owner artefacts** and the no-collision proof, the service/component map (**minimum two services — `appointment` + `frontend`**; consistency nine), the **content proof that the deployed images carry none of the code** (`/app/worklist.py` absent, `bucket_of` 0, `worklist` 0 in the image's `next.config.js`, `dayList` absent from `.next`; live `worklist/day` **404** vs `dashboard/today` **401**), the rewrite and the three GET-only routes, DR-SCOPE-01/02 compatibility with **R-1** (live dashboard equivalence) and **R-4** (one branch per token), the **no-migration determination** (`c9a2f4b8d1e7` on both sides) with the read-only baseline counts, health checks, backup and paired rollback by image tag, risks **B-1…B-3 / R-1…R-6**, the **SAFE TO DEPLOY** verdict with the ten-step scope and the four decisions **D-R-1…D-R-4**, the ten-point post-deployment verification plan, and the open items **O-R-1…O-R-3**. Nothing deployed, nothing VERIFIED, nothing ACCEPTED | — |

| `AMSDP_DR_WORK_03_Deployment_Readiness_Assessment_V1.0.md` | 42,532 B / 537 lines (amended 2026-12-04: §6.1 corrects marker 5 — D-W3-F2) | **Before authorising or running the DR-WORK-03 deployment, and before claiming it is live** — the non-destructive readiness phase for `919d96d`: the three checkouts (workstation `919d96d` = origin, host `f8211e0`, 4 commits behind, fast-forward provable), the **18-path** change set (one code commit, three documentation commits), the host's inability to fetch (`git ls-remote` exit 128; bundle + `scp`; `[ahead N]` is a stale ref), the **five untracked owner artefacts** re-hashed identical to their DR-WORK-01 values with the no-collision proof, the service map (**nine images — all eight backends, because `common/auth.py` imports the new `common/branch_scope.py`, plus the frontend**; `db` untouched; no compose or `.env` change), the **seven in-container markers** proving the running images carry none of the code (`branch_scope.py` absent, four greps 0, `branch-overview` 0 files in `.next`), the **no-migration determination** (`c9a2f4b8d1e7` on all three sides) with the whole-database baseline, health and container identity, the **rollback levels armed** (`pre-drwork01`/`pre-drscope02`/`pre-f5a`/`post-seq4`) plus the exact `:latest` ids and the paired-rollback rule, the **correction to D-W3-4** (a dedicated `amsdp_test` + `_tools/amsdp_test_db_env.ps1` now make the PostgreSQL-backed suites runnable safely — never against `amsdp`), the **measured live-verification data** (`dr_mizanur` the only multi-branch doctor, pending **10 vs 3**; today's rows 24/19 vs 0/0), §11.3 grading each Phase-2 requirement **yes / weak / not without a write** in advance, the refusal matrix with body comparison, the **eleven gated steps** and the out-of-scope list, the six decisions **D-W3-1…D-W3-6**, risks **B-1…B-3 / R-1…R-6**, the **SAFE TO DEPLOY** verdict, and what it does not claim (nothing deployed, nothing VERIFIED, nothing ACCEPTED) | — |
| `AMSDP_O_DRW03_2_Deployment_Readiness_Assessment_V1.0.md` | 43,590 B / 535 lines | **Before authorising or running the O-DRW03-2 deployment, and before claiming the organization-wide dashboard is live** — the non-destructive readiness phase for `70a931c`: the three checkouts (workstation `70a931c` = origin, host `99d13ab`, 6 commits behind, fast-forward provable), the **18-path** change set (two of the six commits carry code), the bundle-not-`git pull` transport and the stale `[ahead 95]` ref, the **five untracked owner artefacts** re-hashed identical with the no-collision proof, the **import-closure finding that the set is two images — `appointment` + `frontend` — and not nine**, with its proof (`branch_scope.py` is `+42/−0`; `common/auth.py` unchanged; only the two `appointment` modules import the new helpers) and the stated residual for the seven backends that keep an older copy, the **eight in-container markers** all reading 0 and each **validated against both repository trees** (0→2, 0→1, 0→3, 0→4) beside two equality **controls**, the no-migration determination (no Alembic runtime exists — substitute evidence) with the read-only baseline (`audit_events` **20,828**), health (10/10 healthy, restart counts 0, `db` `StartedAt` unchanged), rollback by image tag (`pre-odrw032` for both) with the paired-rollback rule, the **measured verification data** (today **6 + 5 + 2 = 13** organization-wide, **140** from today forward, **0** queue entries today, six branch rows including the R-2 duplicate), §10.4 grading every Phase-2 requirement **yes / weak / not without a write** in advance, the **twelve gated steps** with their out-of-scope list, and the five decisions **D-O32-1…D-O32-5**. Nothing deployed, nothing VERIFIED, nothing ACCEPTED | — |
| `AMSDP_Scheduling_P2_Deployment_Readiness_Assessment_V1.0.md` | 20,596 B / 375 lines | **Before authorising or running the P2 scheduling deployment on the Ubuntu development/demo stack, and before claiming any of P2 is live** — the non-destructive readiness phase for `dc22ffd` + this package: the three revisions (workstation and origin `dc22ffd`, host `656db8e`), the six-path change set, the host's cannot-fetch **bundle → `scp` → `fetch` → `merge --ff-only`** transport and the three untracked owner paths to preserve, the service map (**two images — `scheduling` + `frontend` — not nine**, because nothing under `backend/common/` moved) with every image id and container id, the **live proof the running stack carries none of the code** (`sessions/preview` = **0** on port 8114, images built before the commit, `/health` 200 so the zero is a real absence), both databases' identity and revision (`amsdp` `d1a4c7e92b38` with the demo baseline 421/268/605/1,748/2,994/2,384/17/7/**1**/20,917; `amsdp_test` at the same head after A-TD-5), the **no-migration determination for `amsdp`** proved by a single head, the verified blob identity (`50a4b3d0…` both repos; the SHA-256 difference is CRLF) and the full A-TD-5 pre-condition table, the backup procedure **already exercised** (262,040 B, 281 archive entries, `5e8aba36…` equal on both sides, stored outside the repo, 448 GB free) with its residual risk stated, the demo-preservation figures, the rebuild/rollback steps by image tag, the **read-only** post-deployment API checks (the `0 → 1` marker flip, one preview call, one negative D-6 422) and four browser checks, the five decisions **D-P2-1…D-P2-5**, seven risks (**R-2** the scheduling concurrency gap, **R-3** `PATCH /schedules` = **O-P2-5**), and what it does not claim. Nothing deployed, nothing migrated on `amsdp`, nothing restarted, nothing ACCEPTED | — |
| `AMSDP_O_DRW03_2_Deployment_and_Live_Verification_Record_V1.0.md` | 44,069 B / 505 lines | **Before claiming O-DRW03-2 is live, before re-running either verifier, and before any rollback** — the evidence record for deploying `061d07f` under **D-O32-1…D-O32-5**: the five decisions as approved and the twelve gated steps in order; the bundle → `scp` → `fetch` → **`FETCH_HEAD` asserted** → `merge --ff-only` transport (`99d13ab → 061d07f`, 0 tracked changes, the **five owner artefacts** re-hashed identical, `.env` byte-identical at 312 B); **two** images rebuilt — `appointment` `sha256:68bd683d4f31…` and `frontend` `sha256:7d99d16d3d30…`, each with `pre-odrw032` rollback tags equal to the ids that were running and `latest = running`, and the paired-rollback rule **R-1** — against seven backends and `db` untouched; the **no-migration** proof (`alembic_version c9a2f4b8d1e7`, no Alembic path in the range) with all-tenant row counts unchanged (organizations 421, branches 268, staff_users 1,748, doctor_branches 15, appointments 2,384, queue_entries 51) and `audit_events` 20,828 → **20,890**; the in-container **markers** m1–m10 plus two equality controls (m6 **3**, m7 **2**, the negative marker m8 **0**); **176/176 live API checks** (153 `PASS` + 23 `INFO`, every expectation read from the deployed database at run time) including the eight harness defects that had to be corrected first and the two product behaviours asserted as they are (a foreign `branch_id` on `/queue` discloses **nothing** but returns **200**, and `/dashboard/period` + `/dashboard/audit` enforce scope **without** a label); **67/67 real-Chromium checks** and **9 screenshots** whose hashes are recorded, with `01` and `04` sharing one hash — the pixel form of "a planted foreign branch changes nothing"; the **+62 `request.denied`** rows reconciled from the harness's own 14-per-pass count (4 API passes = 56, browser passes = 6) against 68 for the day and **0** non-denial rows; health (10/10 healthy, restart counts **0**, `db` `StartedAt` unchanged, 456 G free) and the armed rollback; the evidence standard separating IMPLEMENTED / TESTED / DEPLOYED / VERIFIED from **NOT VERIFIED** (queue panels prove equality-with-zero only; the assistant's own login is `SKIP`) and from **ACCEPTED** (nothing). **Deployed and VERIFIED, not accepted** | — |


| `AMSDP_DR_WORK_01_Deployment_and_Live_Verification_Record_V1.0.md` | 34,914 B / 515 lines | **Before claiming DR-WORK-01 is live, before re-running either verifier, and before any rollback** — the evidence record for deploying `f8211e0`: the owner's four answers **D-R-1…D-R-4** (all nine application services, authorised, backup anyway, browser walk-through included) and every pre-condition met, the three snapshots (host `f97c1d3`→`f8211e0`, tracked 0, the **five owner artefacts** re-hashed identical in all three), the verified **1,784,367 B** backup (`gzip -t`, `sha256 8fdf65d3…9d89`), the bundle transport (`89,853 B`, 20 files, +3,824/−34) instead of `git pull`, nine `pre-drwork01` rollback tags armed and unused, the nine-image rebuild with the `db` container's `Created`/`StartedAt` byte-identical, the **no-change proof** (`alembic_version c9a2f4b8d1e7`, eleven counts, today's distributions), the in-image content proof (**five markers flip**, one readiness marker corrected as **D-1**), **178/178 live API assertions** and **50/50 live browser assertions** both `OVERALL: PASS`, the ten readiness plan points answered one by one, the **42 `request.denied` audit rows** itemised by route and role, 0 error lines and 0 restarts in the nine services, five deviations **D-1…D-5** (including the two runs whose *expectations* were wrong and corrected), and DEPLOYED/VERIFIED stated separately from ACCEPTED (**nothing accepted**) | — |
| `AMSDP_DR_WORK_03_Deployment_and_Live_Verification_Record_V1.0.md` | 39,174 B / 581 lines (amended 2026-12-04: §17 records O-DRW03-2, D-W3-F1 and D-W3-F2) | **Before claiming DR-WORK-03 is live, before re-running either verifier, and before any rollback** — the evidence record for deploying `99d13ab` under the owner's six approvals **D-W3-1…D-W3-6**: the pre-flight (host `f8211e0`, 0 tracked changes, the **five owner artefacts** re-hashed identical, 10/10 healthy, `db` identity, `alembic_version c9a2f4b8d1e7`), the verified **bundle** (`94,691 B`) and `merge --ff-only` (`f8211e0..99d13ab`, 19 files, +3,850/−41) instead of `git pull`, the **1,785,942 B** backup (`gzip -t`, sha256 `9b1b0c22…`), nine `pre-drwork03` rollback tags armed and unused, the nine-image rebuild with `db` never recreated (restarts 0) and every image id before/after, the **marker proof** (six of seven flipped; marker 5 shown to be defective — **D-W3-F2** — and replaced by a corrected marker plus a live 200), the no-migration determination and why `alembic upgrade head` could not be executed (no Alembic runtime anywhere), **61/61 live API assertions** and **48/48 live browser assertions**, the **32 audit rows** itemised (4 `session.branch.switched`, 28 `request.denied`) against ten unchanged tables, the `amsdp_test` batch (**115 passed, 1 failed**) with the stale-assertion diagnosis **D-W3-F1**, **O-DRW03-2** (org_admin's pre-existing branch context), and DEPLOYED/VERIFIED stated separately from ACCEPTED (**nothing accepted**) | — |

| `AMSDP_Hackathon_MVP_Push_and_Ubuntu_Verification_Handover_V1.0.md` | 43,147 | **Before pulling the code tip `62b2fac` onto Ubuntu, before any `alembic upgrade`, and before judging any "new" screen** — the commit/push record (`31fcb45` code + `62b2fac` docs, `fd4d365..62b2fac`, verified 0 ahead / 0 behind after a fetch), the secret / artefact / debug review, the test and build evidence **with what was not run**, the migration assessment from `c4d8e2a91f60` to head `e1b7c4a9d236` (three additive revisions, schema, demo-data compatibility, backup requirement, risks R-M1…R-M6), the exact pull / backup / migrate / rebuild / health commands, and the browser checklist V-04 / V-23 / V-AUTH / V-39 / V-47 with the account each check needs | — |
| `AMSDP_M8_Cloud_Deployment_Architecture.md` | 29,056 | Any Docker/compose/port/environment change | — |
| `AMSDP_POST_SEQ4_DEPLOYMENT_HARDENING_REPORT.md` | 43,270 | Infra hardening, restart policy, health checks, container limits | — |
| `AMSDP_Auto_Start_and_Demo_Data_Recovery_V1.0.md` | 16,196 | **Before restarting, reseeding, rebooting or re-diagnosing the local stack** — why two containers could not reach each other across the Docker bridge and the network-recreate fix (no `sudo`, no `ufw` change); the two auto-restart layers (`restart: unless-stopped` ×10 and the systemd user unit `amsdp-autostart.service`) and how they supersede the earlier deferral; the `/orgs` SSR fix; the new `_tools/` scripts (`amsdp_autostart.sh`, `install_autostart.sh`, `verify_demo_login.sh`); the live evidence (10/10 healthy, **6/6 demo logins**, 10/10 pages 200, `restarts=7`, data counts identical); and the open items **O-J**/**O-K**/**O-L**, plus carried **O-H**/**O-I** and new **O-M** | — |
| `AMSDP_Platform_Restart_and_Redeploy_Runbook_V1.0.md` | 14,427 | **After any code change, before claiming a change is live** — why code is baked into the images and `docker compose restart` therefore redeploys nothing; the minimum action per changed path (`backend/common/` ⇒ all eight backends); `_tools/amsdp_rebuild.sh` (`--check` / `--verify` / `--all`, rebuilds only what changed, waits for `/health/ready`); the full-platform commands via `_tools/amsdp_stack.sh` and in raw compose; what a restart never does (no migrations, no re-seed, no `.env` change); the L0–L5 verification ladder; a symptom→fix table; open items **O-W** (untracked `_tools/`) and **O-X** (readiness ≠ behaviour) | — |
| `AMSDP_O-MP33-7_Announcement_Delivery_Set_Null_Application_Record_V1.0.md` | 24,316 B / 406 lines | **Before stating that `c9a2f4b8d1e7` "is applied", before re-running it, or before syncing/rebuilding the Ubuntu host** — the 2026-12-02 application of O-MP33-7's migration to `amsdp` under ten owner-named safeguards, each answered with its reading: clean tree + synced remote, a **verified** backup (`sha256 50a3102e…f16b`, gzip-tested, proven to carry the *pre-migration* FK and `b8e4c1a7d930`), `alembic current` `b8e4c1a7d930 → c9a2f4b8d1e7`, a repeat `upgrade` that was a no-op, the catalogue re-read (`attnotnull = f`, `confdeltype = 'n'`, 4 indexes unchanged, siblings still `'a'`), a **rolled-back** behavioural probe proving the delete now succeeds and leaves `queue_entry_id IS NULL` with `call_event_id = qce:qe_om33_probe:0`, smoke tests (8/8 `200`, three protected GETs `401`, no error in logs, **no container restarted**), identical row counts, and the host divergence (checkout 41 commits behind, one uncommitted `slip.py` equal to published `2392b20`, two untracked documents) **reported rather than repaired** | — |
| `AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md` | 99,672 B / 1,345 lines — **§20** records the 2026-11-30 **owner's phone scan**: V5 and V6's rendering half **VERIFIED** from an owner-supplied screenshot (host `192.168.68.108`, token `T-DEMO-D-001`, Dr. Rezaul Karim, Main Branch, 2026-11-30 10:30, `Waiting (কিউতে)`, 0 ahead, `≈ 0 minutes`), `now serving` and the no-identity rule **not reported**, the **physical thermal print NOT VERIFIED**, **F-5 OPEN — narrowed to the print half**, the redaction rule (only a redacted copy may be committed; the raw tracking token is never transcribed) and new open item **O-F5-1** (the binary is not in this workspace); **§19** records the 2026-11-30 **remediation and A-6b re-run**: the two revisions applied (`b8e4c1a7d930` = head), `queuing` rebuilt on the fixed slip import, check-in **201**, preview **200**, print **200** with `queue.slip_printed`, QR and tracking **200** through the deployed base URL, physical print and phone scan still the owner's act; **§18** records the 2026-11-30 **A-6b attempt**: the approved check-in was refused by the deployment (unapplied migrations, no `/slip` route in the stale queuing image) with **zero writes**; **§17** records the 2026-11-30 **A-6 attempt**: the slip-QR journey has no eligible candidate, **zero writes**, and the three minimum approvals (A-6b/A-6c/A-6d) that would unblock it | **Before setting, changing or doubting what a printed slip's QR encodes** — every reference to `AMSDP_PUBLIC_BASE_URL` (the module is `backend/common/tracking_tokens.py`, **not** `backend/appointment/tracking_tokens.py`, which does not exist), why a `.env` line alone reaches no container (`x-backend-env` forwards two keys), the exact 3-file change with the Compose block quoted, proof the merge lands on `appointment` only (host Compose 2.40.3 `config --no-interpolate` + PyYAML: 10 services, one match, inherited keys intact, demo overlay clean), recreate-not-rebuild (`up -d --no-deps appointment`; `restart` keeps the old environment), the V1–V8 verification ladder including the `already_issued` reprint trap, the 5 new database-free regression tests with their mutation proof, and approvals **A-1…A-8**. **§14 records the application** (PO approval A-1…A-5, 2026-11-30): the exact 1-hunk diff (`+6/−1`, `b1675b23…` → `d0b13741…`), the `.env` append proved to be the only change (`head -n -1` hashes to the pre-change file), `up -d --no-deps appointment` with the **image ID unchanged** (`sha256:9638b121…`), V1/V2/V3 with real results (`http://192.168.68.108:3100`; `…/track/XXX…`; `/`=200, `/track/`=308, `/track/<synth>`=json 404 `server: uvicorn`), the **§9-V2 correction** (the deployed code path is `backend/appointment/tracking.py::_tracking_url`; `public_base_url()`/`tracking_url()` are uncommitted), rollback artefacts, and **O-F5a-5…O-F5a-9**. Config **VERIFIED**; phone journey and F-5 **still open**. **§15 resolves O-F5a-9's code half** (2026-11-30): root cause (the W3.2 extraction was uncommitted, so the image ran `HEAD`'s inline rule while the tests covered the shared builder), the authority decision with five verified reasons (`common/tracking_tokens`, **not** chosen for its name — `common` has 0 service imports, and reversing the edge would make one service import another), the state-by-state equivalence table (only whitespace-only disagreed), the **one-expression** source change (`.strip().rstrip("/")`), four new parity tests (`§1c`: single-reader scan, no-second-rule, 8-state seam equality, base+path+token — 37 passed, and 35 in `test_queue_slip`), the discrimination + mutation proofs, the **11-file coherent commit set** (3 of them absent at `HEAD`, so a two-file commit cannot import), the read-only post-deploy probes, and **O-F5a-5…8 recorded, not implemented**. Deployment convergence stayed **OPEN** here and was **CLOSED by Revision 95** (§16) | — |
| `AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_PostgreSQL_Review_V1.0.md` | 38,756 B / 631 lines | **Before applying migration `d1a4c7e92b38` to `amsdp`, before describing that migration as unexercised, or when asked whether the duplicate rule and the reviewer lock are enforced by the database rather than only by the service** — the PostgreSQL review of DR-WORK-04's migration, run against **`amsdp_test`** and reverted to `c9a2f4b8d1e7`: the **idempotent** upgrade (a second `upgrade head` produced no migration line and no seventh index), the table as PostgreSQL actually built it (21 columns, 6 indexes including the **partial, coalescing** duplicate index, 2 check constraints, 5 foreign keys), **sixteen** constraint probes quoted with their SQLSTATEs (`23505` ×2, `23514` ×3, `23502`, `23503` ×2) and rolled back to `0` rows, the **two-session duplicate race** leaving exactly one `pending` row, `SELECT … FOR UPDATE` contention refused with `55P03` under `NOWAIT` and under `lock_timeout` while a neighbouring request stayed lockable, the **downgrade refusal** with a committed row (`RuntimeError`, `alembic current` unchanged) and a clean drop on the emptied table; the two new database-level gaps **O-M1** (no `CHECK` on `status` — `banana` accepted, and a stray status also escapes the partial duplicate index) and **O-M2** (no composite tenant key — another organization's branch accepted), both carried to the Product Owner; the ordered **restore proof** (`c9a2f4b8d1e7`, `to_regclass` `NULL`, 0 indexes, 209/11/0/103) and the read-only proof that `amsdp` was untouched; the nine gated steps that would apply it to `amsdp`; and the limitation it does **not** close — no API call, no browser run, nothing VERIFIED live, **nothing ACCEPTED** | — |
| `AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_Deployment_and_Live_Verification_Record_V1.0.md` | 38,167 B / 544 lines | **Before assuming `d1a4c7e92b38` is applied, before re-deploying DR-WORK-04, or when asked whether the leave/schedule-request workflow really works on the live stack** — the 2026-12-04 owner-authorised deployment of migration `d1a4c7e92b38` to **`amsdp`**: a host found at `061d07f` **7 commits behind** with the migration file absent (delivered by **git bundle**, `sha256 f11a5f3c…`, fast-forward only, blob identity `50a4b3d0…` proved on both sides); the verified backup (`backups/amsdp_amsdp_20261204-222712.sql.gz`, 1,789,552 B, `sha256 961d82b0…`, `gzip -t` OK, 34 tables, completion marker present, **no** `schedule_change_requests` inside, second copy off-host); one `Running upgrade c9a2f4b8d1e7 -> d1a4c7e92b38` (exit 0) and a second `upgrade head` that logged nothing; the live catalogue (21 columns / 6 indexes / 2 checks / 5 FKs, every index, check and FK named); the **two-image** rebuild (`scheduling`, `frontend`) with the deviation from the script's nine-image rule stated and evidenced; **eleven** live API checks through the `:3100` proxy (201 create, 409 duplicate, 403 self-approve, 409 `impact_mismatch`, 200 reject, 409 `already_decided`); the count-by-count proof that nothing but the new table changed (appointments 2384, blocks 0, audit 20890 → 20893 from the workflow's own events and one recorded denial); 10/10 containers healthy, 0 error lines, `/schedule-requests` `200`; the independent live probe (**PASSED**, 75 routes, 26/26 pages, head match, 0 failures); the rollback position (**no `downgrade`** — forward-fix or dump restore, with the image rollback tags); and the carried **O-M1 / O-M2** | — |
| `AMSDP_O_P3A6_13_Voice_Pack_Storage_Assessment_and_Infrastructure_Approval_Request_V1.0.md` | 82,637 B / 1,021 lines | **Before deploying, rolling back, restoring or re-diagnosing voice-pack asset storage, before recreating the `organization` container with a pack present, and before re-running the voice-pack storage suite** — the assessment of **O-P3A6-13** and the infrastructure approval it needs: the live proof (`Mounts: []` on `amsdp-organization-1`; `PACK_ROOT` resolving to `/var/voice-packs` by `dirname(dirname(__file__))` under `WORKDIR /app`), the ten-question lifecycle trace with file/line citations, the security review (tenant 404 fail-closed, two path-traversal gates, audio never static-served), the **zero-asset inventory** that makes the change destructive to nothing, defects **F-1…F-10**, the **bind mount versus named volume** decision (`down -v` and `volume prune` survive a bind mount; a named volume does not), the **one-line** compose diff on `organization` only — no code, no `.env`, no migration — `mkdir -m 0750 ~/amsdp-voice-packs`, a new `_tools/voice_pack_backup.sh`, restore order, application-only rollback, the A–G verification plan whose **E** step proves persistence across a container recreate **without writing a business record**, approvals **P1–P5** with a signature block, §10/A–G numbered tests, risks **R1–R9**, a 14-case dependency-free storage test module, §14 governance compliance and §15 the exact on-approval order. **Status `DEPLOYED AND VERIFIED` — P1–P5 approved by the Product Owner and executed 2026-12-08; §16 is the evidence record**: `../amsdp-voice-packs:/var/voice-packs` is live on the `organization` service only, the store is owner-created at mode `0750`, a probe written *by the previous container* survived recreation into `edfc53cb…`, `/health` and `/health/ready` answer `200`, the logs carry no error line, `alembic_version` is still `d1a4c7e92b38`, every business count is identical to the pre-change baseline (`voice_packs` **0**, deliveries **7**) and the only audit movement is the **26** `request.denied` rows the §10 G RBAC check necessarily produced; a verified database dump **and** a verified asset archive now exist, `test_voice_packs_api.py` stays unexecuted, and F-5 · F-6 · U-D3 · F-7…F-10 stay open — **nothing ACCEPTED** | — |




---

## `demo/` — demonstration assets

| File | Size | Read when | Owner |
|---|---:|---|---|
| `AMSDP_Demo_Credentials_V1.0.md` | 3,106 | Running or describing a demo login. Contains credentials — cite the file, never paste secrets into reports or logs. **Historical**: reconciled to the multi-branch dataset by `AMSDP_Demo_Credentials_V1.1.md` (approval D-3); preserved byte-identical, never edited | R |
| `AMSDP_Demo_Credentials_V1.1.md` | 12,402 B / 201 lines | **Running or describing a multi-branch demo login** — all **29** accounts (username, role, organisation `demo-org-001`, branch `demo-br-hq` / `demo-br-001`…`demo-br-004`, doctor scope, persona), one row per account, and **zero password values** (the demonstration password comes from the host `.env` via `AMSDP_DEMO_PASSWORD`, with a one-line command to read it there); also the per-role reach table, the counts that must agree, the pre-demo verification commands, and — as of revision 2 (2026-12-03) — the post-D-4 host state (shared key present once, six legacy overrides retired, 29/29 sign-ins proven) and the current open items (P10, DV-6) | — |
| `AMSDP_Bangladesh_Multi_Branch_Demo_Guide_V1.0.md` | 32,385 B / 466 lines | **Before demonstrating, seeding or reviewing the demo environment** — the organisation (one tenant, a head office and four operating branches), 29 usernames with their role/branch/doctor scope, the method for obtaining the single demonstration password (no value in the file), the 14 doctors and their schedules, the 60-patient population, the 97-day appointment window and the per-doctor queue, the role-by-role demo script, the seed/`--report`/self-check commands, and the limitations (no HQ or nurse role, no Bangla name columns, no seeded `slot_allocations`, the PostgreSQL report still pending) | — |
| `AMSDP_Hackathon_Demo_Runbook.md` | 11,794 | Walking through the demo flow end to end | — |
| `AMSDP_Limitations_Report_V1.0.md` | 5,119 | Stating honestly what does not work — the canonical source for limitation claims | R |
| `AMSDP_API_Integration_Report_V1.0.md` | 4,807 | Frontend↔backend integration status | — |

---

## `governance/` — the rules that bind the agent

| File | Size | Read when | Owner |
|---|---:|---|---|
| `AMSDP_Docs_Index_V1.0.md` (this file) | — | **Start of every task** | — |
| `AMSDP_Engineering_Governance_Assessment.md` | 25,642 | Understanding how CarbonTally agent-rules were adapted; any rule change | — |
| `AMSDP_Skill_Routing_Architecture.md` | 5,868 | Skill selection, onboarding a new skill | — |
| `AMSDP_Docs_Inventory_and_Migration_Manifest_V1.0.md` | 24,959 | Establishing where a document came from, or the authority for its location | — |
| `AMSDP_Docs_Output_Policy_Verification_Report_V1.0.md` | 22,021 | Confirming that the output-location policy was actually installed and verified | — |
| `AMSDP_Owner_Decisions_O1_O6_Implementation_Report_V1.0.md` | 35,361 | Confirming how owner decisions O-1…O-6 were implemented; the 36-reference register; relocation evidence | — |
| `AMSDP_Hybrid_SaaS_Decision_Reconciliation_Report_V1.0.md` | 33,007 | Confirming how the six `architecture/saas/` documents were reconciled against owner decisions `O-SaaS-1…16` and A1–A4 — what changed per document, the six conflicts and their dispositions, the residue scan, the evidence status (nothing `TESTED`/`VERIFIED`), **and §M: the post-commit record (`597d9b1`, pushed) plus the 2026-11-17 O-SaaS-15 / A3 / commit-status amendments**. **Registered 2026-11-17** (Revision 29; amended in Revision 30) | — |

---

## Repository-root legacy documents — relocated on 2026-11-10 (owner decision O-6)

The two tracked release-readiness documents that used to sit at the repository
root now live inside this tree, at `docs/audit/` (listed in the `audit/` table
above). They were moved byte-for-byte — SHA-256 identical before and after — and
the move is recorded in
`docs/governance/AMSDP_Docs_Inventory_and_Migration_Manifest_V1.0.md` §11.
No AMSDP document now lives outside `docs/`.

---

## AI Factory / AILI documentation — deliberately kept outside this tree (O-1)

`ai_factory/docs/` is **not** part of the AMSDP document set above and is not
indexed file-by-file here. Two things live there, both intentionally:

| Contents | Why it stays | Rule |
|---|---|---|
| `agent-rules/` (12 files incl. `MANIFEST.json`) | Path-bound by `ai_factory/src/amsdp_ai_factory/workflows/engine.py` and `ai_factory/tests/unit/test_agent_rules.py`; relocating it breaks both | Never move (§1.4, §11) |
| 11 `AILI_*.md` reports + AI-Factory reference docs (`architecture.md`, `operations.md`, `permissions.md`, `workflows.md`) | They document the AI Factory / AILI subsystem, not AMSDP product deliverables | Owner decision **O-1** (2026-11-10): keep in place — do not move, rename or rewrite |

For an AILI or AI Factory task, read those files directly under
`ai_factory/docs/`; do not expect them here. New AMSDP reports are still never
written there (§11).

---

## `chatgpt/` — four ChatGPT-produced planning documents, all registered and adopted on 2026-11-17

`find docs -type f -name '*.md'` reports **four** documents in a folder that is **not** among the
§11 subject folders. On **2026-11-17** the Product Owner instructed that the two planning documents
below that were still unregistered — the multi-sector plan and the AMSDP Connect proposal — be
**added to the repository** as ChatGPT-produced reference material; they were committed and are
registered here in the same task (§12). All four files now have a row. None is moved: the
instruction was to adopt the documents, not to relocate them, so `docs/chatgpt/` stays exactly
where it is and no migration entry applies (§11). None of them is an authority — business rules,
MVP scope and the frozen design still govern (§1) — and none authorises work: the Connect document
states of its own capabilities that they are *not approved for implementation*, and the
multi-sector plan is a post-hackathon roadmap.

| File | Size | Read when | Owner |
|---|---:|---|---|
| `AMSDP_Hackathon_Implementation_Backlog.md` | 24,229 | Needing the backlog framing that accompanied the 2026-11-14 reconciliation commit — a planning document, **not** an authority: business rules, MVP scope and the frozen design still govern (§1) | unconfirmed — folder outside the §11 set |
| `AMSDP_Project_Handover_2026-11-12.md` | 28,984 | Needing the 2026-11-12 handover narrative. **Unregistered** by earlier revisions on purpose; listed here only so the tree count is honest | unconfirmed — folder outside the §11 set |
| `AMSDP_Configurable_Multi-Sector_Architecture_Implementation_Plan.md` | 40,267 | Reading the post-hackathon multi-sector plan (private / government / NGO / community / outreach delivery models, microservices direction, phased roadmap). **Registered 2026-11-17** when the owner adopted it into the repository — found by the Revision 21 maintenance check (2026-11-16). Planning only: it authorises no hackathon-scope change | Product Owner — adopted 2026-11-17 (ChatGPT-produced reference); not authoritative |
| `AMSDP_Connect_Proposed_Communication_and_AI_Capabilities.md` | 20,944 | Reading the proposed communication / voice / AI capability set — hypotheses for customer discovery, explicitly **not** committed Core features (its own header: *"Not approved for implementation"*), and outside the hackathon MVP scope | Product Owner — adopted 2026-11-17 (ChatGPT-produced reference); not authoritative |

**O-D status.** The ownership half is **closed**: the Product Owner supplied and adopted these
documents on 2026-11-17, so their provenance is no longer unknown. Whether the folder should
eventually be folded into an existing subject folder (`audit/` or `governance/`) remains the Product
Owner's decision; until it is taken the folder stays exactly where it is, and no agent may treat
`docs/chatgpt/` as an approved output location (§11).

---

## Maintenance obligations

- **Same-task update.** Creating, moving, renaming or retiring a document
  obligates the agent to update this index **in the same task** (and to add a
  manifest entry in `AMSDP_Docs_Inventory_and_Migration_Manifest_V1.0.md` when a
  file moves). Never overwrite an existing row — append or correct it and say so.
- **Refresh command** (read-only; prints path, bytes and first heading for every
  document, to check that this index still matches the tree):

```bash
find docs -type f -name '*.md' | sort | while read -r f; do
  printf '%s\t%s\t%s\n' "$f" "$(wc -c < "$f")" \
    "$(grep -m1 -E '^#{1,3} [^#]' "$f" | cut -c1-90)"
done
```

- Compare the command's output against the tables above. Any file present in one
  and not the other is an index-drift defect to be fixed before the task ends.



---

## Trial-merge annex — unmerged Ubuntu index revisions (QUE-006 integration trial, 2026-11-22)

> **Status: PROPOSED, NOT APPLIED. No revision number has been assigned.**
> This annex exists because the two lineages numbered revisions independently and they
> **collide**: the Windows lineage (`2fc007a`, whose index is the base of this file)
> already occupies **Revisions 36–48**, which is exactly the range the Ubuntu lineage's
> two unmerged index edits used (**Revisions 36 and 37** of the pre-merge Ubuntu index).
> Assigning a revision number is the index owner's act (`.clinerules` §11/§12), so the
> entries are preserved below with their original numbers labelled *unmerged-local*, and
> the documents are recorded as **unregistered** in the numbering above until that
> decision is taken (open item **D-5**).

### Unmerged local Revision 36 (Ubuntu, 2026-11-20) — two registrations

| File | Bytes | What the unmerged revision recorded |
|---|---:|---|
| `architecture/AMSDP_QUE-006_Local_Audio_Announcement_Architecture_and_Implementation_Plan_V1.0.md` | 146,910 | READ-ONLY design / plan of record; the HEAD it cites is `37cf3d1` with a clean tree. Its §3.1–§3.4 are the F1–F4 findings; §18 separates owner-approved statements from engineering recommendations |
| `implementation/AMSDP_QUE-006_F1_F4_Announcement_Corrections_Implementation_Report_V1.0.md` | 29,118 | The F1–F4 corrections report: IMPLEMENTED and TESTED, **NOT VERIFIED**, **NOT ACCEPTED** |

The unmerged revision moved its own registered-snapshot count from 89 to **91
registered against 95 on disk**.

### Unmerged local Revision 37 (Ubuntu, 2026-11-22) — one registration

| File | Bytes | What the unmerged revision recorded |
|---|---:|---|
| `implementation/AMSDP_Windows_Commit_Seven_File_Compatibility_Assessment_V1.0.md` | 53,312 | Compatibility assessment of the Windows commit's seven changed announcement files against the Ubuntu F1–F4 work |

It recorded `find docs -name '*.md'` = **98** on the Ubuntu tree, **92**
registered, with **6** unregistered files enumerated. The unregistered Ubuntu-side
documents this trial can name are:

| File | Bytes | Note |
|---|---:|---|
| `implementation/AMSDP_UBUNTU_REPLACEMENT_PREFLIGHT_REPORT.md` | 77,284 | Ubuntu-side agent report, 2026-11-22 |
| `implementation/QUE-006_UBUNTU_REPOSITORY_RECONCILIATION_EVIDENCE_REPORT.md` | 49,745 | Ubuntu-side agent report, 2026-11-22 |
| `chatgpt/AMSDP_Project_Handover_2026-11-20.md` | 26,412 | ChatGPT handover, 2026-11-20 — authorship not provable from Git |
| `implementation/AMSDP_QUE006_Trial_Merge_Integration_Report_V1.0.md` | — | This trial's report, written after this annex |
| `implementation/AMSDP_QUE006_Trial_Merge_Fixes_B1_INT3_Verification_Report_V1.0.md` | — | Follow-up to the trial report: B-1 (W3 upload `TypeError`), B-9 (cross-tenant selection disclosure) and INT-3/INT-3b (automatic room announcement) fixed and regression-tested; re-verification of both suites, the build and the migration graph. Also written after this annex, so it is unregistered for the same D-5 reason |
| `implementation/AMSDP_QUE006_D4_D6_Decision_Closure_Report_V1.0.md` | — | **D-4** (a configured room is announced, otherwise the approved room-less sentence) and **D-6** (`completed`/`interrupted` as the only playback vocabulary, pre-merge spellings removed rather than aliased) implemented and pinned by tests: six announcement suites `98/98`, room suite `14/14`, full frontend suite `355/355`, build `✓ Compiled successfully`. Records the repository-wide vocabulary sweep, the re-exported preservation artefacts (`13_`/`14_`/`15_`), and keeps **B-5**, **B-8**, **D-3**, **D-5**, **D-7** open. Written after this annex, so unregistered for the same D-5 reason — it does **not** claim a revision number |

**Open item — D-5 (index numbering).** The base index ends at Revision 48, but the
Windows lineage's own reports state that its index registration was still owed, so
the index owner must confirm 48 is the true head before any further revision number
is assigned. No number is claimed here; the documents above stay **unregistered**
until that confirmation.


### Trial merge acceptance-readiness verification (Ubuntu, 2026-11-23) — one registration

| File | Bytes | What the report records |
|---|---:|---|
| `implementation/AMSDP_QUE006_Acceptance_Readiness_Verification_Report_V1.0.md` | 20,896 | The acceptance-readiness verification of the trial merge (`41ac51a`, merge uncommitted) and the verdict **NOT READY**. Headline: the built `organization` container **could not start** on the unmodified head — `uvicorn main:app` makes `main.py` a top-level module, so the unguarded `from . import voice_pack_policy` in `voice_packs.py`/`announcement_config.py` raised *attempted relative import with no known parent package* and the whole organisation service (branches, facilities, the W3 voice-pack registry) never came up, while every unit test still passed because the harness imports it as a package; repaired with dual-layout import guards plus `test_container_layout_import.py`, proven by a **negative control** that fails on the pre-repair bytes. Also records: three PG 16.15 scenarios (fresh migrate; restored **live** dump with `DATA_PRESERVED=YES` and idempotent re-run; isolated `q6arv` stack, 8/8 services 200), suite results (**768 pass / 3 fail** — one of them the new test's own route-collection bug, hence a derived **769/2** — frontend 355/355, build exit 0), the live-verified permission matrix (queue `call` 401/403/403/200), non-disclosing cross-branch **404**, claim idempotency (`claimed:true` → `claimed:false duplicate_event`), two-terminal duplicate suppression corroborated by **exactly one delivery row per call event**, audio-unavailable degradation (`failed`, queue stays `called`), and the honest gaps: **no run produced a `completed` delivery** (the claiming terminal reported `interrupted`; a late-mounting terminal announced nothing), audibility unproven, and **INT-4** — `next.config.js` has no rewrite for `/api/v1/voice-packs` or `/api/v1/platform/**`, so both return Next's own 404 through the application origin. Decision items D-1/D-2 (doctor branch contract) are left red on purpose as pre-existing, tenant-safe questions. Teardown confirmed; live stack and live database untouched |

**Open item — D-5 still applies.** No revision number is claimed for this registration: the
index head remains unconfirmed (see the note above), so the report is registered here without
advancing the numbering.

### Final merge-readiness verification (Ubuntu, 2026-11-23) — one registration

| File | Bytes | What the report records |
|---|---:|---|
| `implementation/AMSDP_QUE006_Final_Merge_Readiness_Verification_Report_V1.0.md` | 36,307 | The close-out of the W2 merge-readiness review on an **isolated** stack (`q6fmr`, own volumes/network, all traffic through the application origin `:59030`). Headline: the merge blocker is **the announcement playback defect** — Chromium fires `pause` *before* `ended`, `playSegment()` read that pause as `FAILED/INTERRUPTED`, so the activation prime never reported `primed`, the queue page never left *audio off*, and no announcement could ever play; fixed by `playedToEnd()` in `prerecorded-audio.js` (+3 AC-2 regression tests, one encoding the browser's exact event order). Before/after in a real browser: badge `অডিও বন্ধ` → `অডিও চালু`, 1 clip → 4 clips each played to its full duration, claim `201 claimed:true`, outcome `completed`. Re-verifies live over the deployed origin: **INT-4** (superseding the earlier no-rewrite finding — `voice-packs` 200 JSON, `platform/**` 403 admin-only, negative control `text/html`), **B** (foreign branch `422`, 0 rows), **C** (retired assignment not serialised; row retained inactive), **D** (policy default off, doctor 403 off / 200 on, foreign entry 404, receptionist keeps the action, foreign-org PUT 404, audited `queue.call by doctor`). Suites: frontend **368/368**, targeted backend **187/187**, whole tree 790 pass/1 fail explained as a **harness** gap (`qrcode` missing; endpoint verified live — 200 `image/png`, no-cache headers, 328×328). Schema: one head `c4d8e2a91f60`, DB at head. Writes up **D-3**, **D-5**, **D-7**, **O-2** with status and closing condition, records **RBAC-R3** (demo `doctor` holds no assignment) and keeps **audibility NOT VERIFIED** (no audio device) — a bare claim is deliberately not made. The facility policy was restored to its default `off` after measurement; the isolated stack itself is still running and is disposable (`docker compose -p q6fmr -f /tmp/que006_fmr/compose.fmr.yml down -v`) |



### Final merge publication (Ubuntu, 2026-11-23) — two registrations

| File | Bytes | What it records |
|---|---:|---|
| `implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` | 45,366 | The operating runbook for the post-handover split: Windows workstation for development, Ubuntu host for deployment. Roles; host inventory with a service→port map; Ubuntu operations (start/stop/status, rebuild, database maintenance including the **backup → `alembic current/heads/upgrade head` → rebuild** order, logs, recovery); Windows preparation (prerequisites, clone/branch, throwaway test database on port 55460, running both suites, looking at the deployed origin rather than a backend port, and the things a Windows machine must not do); the two exposures to decide about (no SSH listener, PostgreSQL published on `0.0.0.0:5433`); branch/merge/publication discipline; the gates that must be green; data and secrets; the handover checklist; the open items with their closing conditions; and an evidence appendix of what was actually executed. It deliberately does **not** duplicate the restart/redeploy runbook, the one-command restart report or the boot/demo-data document, and says so in §12.1. **Amendment A-1 (§13, 2026-11-30)** records the owner-confirmed Windows→Ubuntu environment and the SSH-based database access route, and supersedes §6.1 and the "no SSH server" open item **without deleting them**; the normative rules are `.clinerules` **§13** |
| `implementation/AMSDP_Final_Merge_Publication_Report_V1.0.md` | 19,005 | The merge and its publication. Published commit `ea9c2a0` on `hackathon-mvp`, fast-forward from `2fc007a`, verified by `git ls-remote` **and** by a local ref after a fresh fetch; the four commits the push delivered; what each lineage contributed (193 files vs the Ubuntu parent, 55 vs the Windows parent, 36 files touched by both) and how each collision was resolved; the pre-commit evidence (frontend 368/368, `next build` **compiled successfully**, targeted backend 262 passed, whole tree 682 passed / 109 errors / 0 failed with the 109 explained as fixture setup against a live database two revisions behind — the same two files pass 109/109 on a migrated one); schema single head `c4d8e2a91f60` with the live database still at `a9c4e1f7b2d8`; preservation (snapshot commit `5fc6a75` whose tree is byte-identical to the published tree, plus two `--binary` patches and their SHA-256 sums outside the repository); disclosure that the pre-merge Ubuntu snapshot `41ac51a` is now published; what was deliberately excluded (audio originals backup, `/tmp` logs, throwaway database); and the open items — live-database migration, **B-8**, **D-5**, **D-7**, **O-2**, **RBAC-R3**, the `0.0.0.0:5433` exposure, the missing SSH listener, and the unexecuted Windows steps |

**Open item — D-5 still applies.** Neither registration claims a revision number: the
index head is still unconfirmed (see the two notes above), so both documents are
registered here without advancing the numbering. The tree currently holds **125** `.md`
files under `docs/`; a full recount against the registered rows, and the numbering
reconciliation that depends on it, remain the owner's D-5 task. This annex registers
exactly the two files named above and makes no claim about the others.


### Implementation-state investigation (Windows checkout, 2026-11-23) — one registration

| File | Bytes | What it records |
|---|---:|---|
| `implementation/AMSDP_Implementation_State_and_Next_Task_Report_V1.0.md` | 23,831 | A **read-only** investigation of the stopping point, requested before any further work was authorised. Section A pins the repository state by command: branch `hackathon-mvp`, HEAD `a4ddc2c` (2026-11-23 20:21:43 +0600), upstream `origin/hackathon-mvp` **0/0**, remote tip identical per `git ls-remote`, working tree **clean (0 entries)**, **no** `MERGE_HEAD`, one local branch, no tags, no stashes, 64 commits; merge parentage `ea9c2a0` = `41ac51a` + `2fc007a`. Section B separates the last **implementation** task (D-4/D-6 closure) from the last task overall (merge publication + runbook correction). Section C ranks the five newest reports and flags that their state headers (`trial/…` branch, `41ac51a`, open `MERGE_HEAD`) are now stale. Section D gives the W1–W7 matrix: W1/W2/W7 complete, W3 API-only with **no admin UI**, W4 resolved by D-4 with the plan row still showing the blocker, W5 **partially** implemented (no server-side distribution API), W6 analysis only, and the **live database two revisions behind** as a reported, unverified runtime fact. Section E orders the remaining work (migration first). Section F names the next planned task — publication report §10 step 1, backup → `alembic upgrade head` → rebuild, then the whole-tree suite — and states it was **not started**. Section G lists the open owner decisions (D-3, D-5, D-7, O-2, POD-2 formally, POD-3/POD-5/POD-6, POD-7, POD-1/POD-8/POD-9/POD-10/POD-11, infrastructure). Section H recommends accepting the state and authorising only the migration. Eight conflicts are surfaced rather than resolved, including the stale report headers, inconsistent lineage labels, the `queue_calling_config.py` citation for announcement configuration, the stale POD-12/POD-2 plan rows, the W3 plan-versus-delivered scope gap, the differing test counts across reports, the `queue_announcement_deliveries` naming, and the absence of any facility announcement enable flag (the substance of O-2/POD-6). It records what was **not** executed and why (`pytest`, `alembic`, containers and live calls are unavailable from a Windows checkout that has no `backend/.venv`), and warns that every `docs/*.md` mtime is `2026-11-23 15:16:53`, so chronology must come from commit history |

**Open item — D-5 still applies.** This registration claims no revision number: the index
head is still unconfirmed, so the document is registered here without advancing the numbering.
With it the tree holds **126** `.md` files under `docs/` (measured with
`Get-ChildItem -Recurse -Filter '*.md'`), one more than the 125 recorded in the registration
above; the recount against the registered rows and the numbering reconciliation that depends
on it remain the owner's D-5 task. This annex registers exactly the one file named above and
makes no claim about the others.

### Requirements reconciliation and master plan (Windows checkout, 2026-11-24) — two registrations

| File | Bytes | What it records |
|---|---:|---|
| `audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md` | 71,649 | A **read-only** reconciliation of the nine requirement documents against the `hackathon-mvp` tree. Pins the repository state by command (branch `hackathon-mvp`, HEAD `a4ddc2c`, upstream 0/0, migration head `c4d8e2a91f60`, live database reported two revisions behind). Registers the nine sources with declared status and authority tiers T1–T4, and explains that V2.5's approval covers only the §C module catalogue. Records **seven unresolved conflicts C-1…C-7** — DQDS and SMS phase labels against MVP §16, the unratified symptoms feature, Phases 4–6 never written down, "approved" meaning two things, the unapproved analytics specification, and the unphased subscription rules. Gives a **66-key feature matrix F-01…F-66** (21 implemented-and-tested, 13 implemented, 11 partial, 1 API-only, 1 unverified, 17 not implemented, 1 unratified, 1 CI-never-green), a **business-rule compliance matrix for §3–§56 plus §27A** (25 compliant, 13 partial, 14 not compliant, 1 conflicted, 53 rule sections assessed), a **Blueprint-to-frontend screen matrix** (9 of 23 screens implemented, 9 partial, 5 absent), a **27-item gap register GAP-01…GAP-27** with severity S1–S4, hackathon readiness against MVP §12 (7 of 11 steps ready in code, 3 not, 1 partial), full product readiness (about 60 per cent), and an assessment of the seven plan-shaped artefacts that exist — concluding that **no comprehensive plan exists** and that the unpersisted T-1…T-12 roadmap was never executed. Retracts one earlier negative finding (denial auditing **does** exist). Ends with twelve owner decision requests PO-01…PO-12 and eight explicit evidence limitations |
| `plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.0.md` | 35,864 | The master implementation plan the audit found missing, marked **PROPOSED — awaiting Product Owner authorisation**. Nine work packages **WP-A…WP-I** and 34 dependency-ordered tasks **MP-01…MP-34**, each with current state, priority P0–P3, dependencies, deliverables, a failable acceptance criterion and an engineer-day estimate; the critical path (MP-01 runtime restoration and live-database migration first, then the whole-tree baseline, then the demo-blocking bundle MP-05/06/07, then end-to-end acceptance and two rehearsals) with a minimum demo path of about 5.75 engineer-days; eight milestones M-1…M-8; the **PO-01…PO-12 decision gates** with what each blocks; definition of ready, a nine-gate definition of done and the evidence vocabulary; seven sequencing rules; ten risks; deferred and rejected work with reasons; a GAP-to-task traceability table with a coverage check; and command recipes for MP-01, MP-02 and MP-03. It supersedes the unpersisted T-1…T-12 roadmap and records where each item went |

**Open item — D-5 still applies, and `plan/` is new.** Neither registration claims a revision
number: the index head is still unconfirmed, so both documents are registered here without
advancing the numbering. With them the tree holds **128** `.md` files under `docs/` (measured
with `Get-ChildItem -Recurse -Filter '*.md'`), two more than the 126 recorded in the registration
above; the recount against the registered rows and the numbering reconciliation that depends on
it remain the owner's D-5 task. Both documents record a **placement deviation**: `docs/plan/` was
created because the Product Owner's authorising instruction named a plan folder, and §11's
sanctioned subfolder list does not include it — the deviation is stated in plan §12 and flagged
for either ratification of the folder or migration of the file to `docs/implementation/` with a
manifest entry. No existing document was moved, renamed or overwritten by either registration.

### Multi-display DQDS scope change (Windows checkout, 2026-11-24) — three new documents, two amendments

| File | Bytes | What it records |
|---|---:|---|
| `architecture/AMSDP_Multi_Display_DQDS_Functional_Specification_V1.0.md` | 50,246 | The missing multi-display DQDS requirement document, **PROPOSED and unauthorised**. Records the current state by evidence (one branch-wide board route in `backend/queuing/display.py`, 24 board tests, 10 s polling, device-local language, **no** display table, **no** display capability, **no** device pairing, **no** SSE/WebSocket) and separates implemented, partially implemented, documented-but-absent and unverified. States the three source conflicts it works inside (BR §33's later-phase sentence vs MVP §16/PQV §B.6; V2.x's deferred "advanced" multi-display; BR §34's administrator ownership of display configuration) and resolves none of them as business fact. Defines the hackathon minimum **MD-01…MD-12**, the twelve deferrals **D-01…D-12**, Phase 3 placement with Phase 6 demonstration, acceptance **AC-01…AC-14**, and the measured limiter arithmetic that forces per-display accounting (30 req/min per client IP against 6 req/min per screen: five screens sit exactly on the ceiling, six are refused). |
| `plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` | 49,357 | The plan **amended, not replaced**: V1.0 is preserved as issued. Adds work package **WP-C.2** (Phase 3) with tasks **MP-35** registry and migration, **MP-36** display resolution and server-side doctor scope, **MP-37** department scope and room label, **MP-38** configured language and TV-scale presentation, **MP-39** capability/admin API/page/audit; and **MP-40** (Phase 6) multi-display demonstration including the six-screen load and stale/reconnect evidence. Adds gate **PO-13**, milestones **M-9/M-10**, assumptions **A-6/A-7**, risks **R-11/R-12**, sequencing rules 8–9, GAP-28 traceability and a verification recipe. 40 tasks; ≈ 65.5 engineer-days (≈ 10.5 added). The six-phase sequence, every other task, gate and estimate are unchanged; the V1.1 deferral table replaces the V1.0 row that had marked multi-display as deferred. |
| `implementation/AMSDP_Multi_Display_DQDS_Documentation_Update_Report_V1.0.md` | 14,098 | The task report: current multi-display capability by evidence (one branch-wide route, 24 board tests, polling only, no display table, no capability, no device pairing), the classification of all six capability areas, the gap list, the hackathon scope now included, every document changed or created and why the owner-controlled ones were not, the Phase 3/Phase 6 confirmation, the nine outstanding implementation items with their blocking gate, the validation actually performed, and the Governance and Skill Compliance section. States plainly that no application code, schema, deployment or infrastructure was changed. |

**Two existing documents were amended in place, append-only, with the original text preserved:**

- `audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md` → **§14 Amendment A-1** (71,649 → 80,953 bytes): reclassifies **F-53** from *later phase* to *Hackathon Phase 3* by owner instruction 2026-11-24 and PQV §B.6 while leaving its **NOT IMPLEMENTED** status untouched; adds **GAP-28** (S2), making the register 28 gaps (S1 5 · S2 14 · S3 6 · S4 3); adds decision request **PO-13**; corrects four transcription errors in §4.6 (route and line counts for `display.py`, the `test_dqds.py` length, the location of the tracking routes, and a test file name that does not exist); and lists the documents reconciled. No finding was withdrawn and no severity lowered.
- `audit/AMSDP_Phase_3_Queue_DQDS_QUE-006_Gap_Analysis_V1.0.md` → **Appendix D Amendment A-1** (149,752 → 155,457 bytes): records that **OD-4** is answered for the hackathon, maps the effect onto each of **DQD-001…DQD-014**, and keeps DQD-002 (room on the queue entry), DQD-005 (estimate/countdown), DQD-008 (next tokens) and durable rate limiting deferred.

**Read, never modified (owner-controlled):** `product/AMSDP_Business_Rules_V1.0.md`, `AMSDP_Business_Rules_V1.1.md`, `product/AMSDP_MVP_SCOPE_V1.0.md`, `AMSDP_MVP_SCOPE_V1.1.md`, `product/AMSDP_PQV_Patient_Queue_Visibility_Decision_V1.0.md`, `product/AMSDP_MVP_Feature_Catalogue_and_Acceptance_Checklist_V1.0.md`, and the master feature lists V2.0–V2.5. Their DQDS wording still says what it says; the conflict is recorded in the specification §2 and the audit §14, and referred to the Product Owner as **PO-02**/**PO-13**.

**Open item — D-5 still applies, and the count moves again.** None of the three new files claims a revision number. With them the tree holds **131** `.md` files under `docs/` (`Get-ChildItem -Recurse -Filter '*.md'`), three more than the 128 recorded above; the recount against the registered rows and the numbering reconciliation remain the owner's **D-5** task. The `docs/plan/` placement deviation recorded above now covers two files, not one. No existing document was moved, renamed or deleted.

### Product Owner decisions PO-13 / PO-02 / MP-06 applied (2026-11-24) — amendments, no new requirement document

Four owner decisions arrived after the annex above was written. They are recorded here because they changed **governance**, **an owner-controlled requirement baseline** and **three working documents**.

| Decision | Disposition |
|---|---|
| **PO-13** — Full-featured multi-display DQDS **APPROVED** for Hackathon delivery; management/configuration not deferrable | Requirement set extended **MD-13…MD-19** (estimated waiting time, room scope, refresh-on-change, facility-local operational day, facility-controlled public fields, read-only enforcement, denial accounting) with **AC-15…AC-22** and tasks **MP-41…MP-46**; multi-display is no longer described as optional anywhere |
| **PO-02** — DQDS requirements alignment **RESOLVED**; no MVP/Hackathon/Later-Releases tier; BR §33 later-phase wording must go | **`product/AMSDP_Business_Rules_V1.0.md` §33 and `AMSDP_Business_Rules_V1.1.md` §33 edited — the only owner-controlled edit in this task, and explicitly instructed by PO-02.** A new §33.1 scope-status block replaces the later-phase paragraph in both copies; the items 1–13 list is untouched |
| **MP-06** — Facility-local operational day, `Asia/Dhaka` default, applied to queue, dashboards and DQDS | Recorded as **implementation compliance** with BR §0 item 8, which already required it. `organizations.timezone` exists (`models.py:38`), so no migration is needed; **MP-44** is its DQDS proof. GAP-03/GAP-25 remain open and now include the display path (GAP-32) |
| **`docs/plan/` ratified** as an approved repository location for plans and roadmaps | **Governance changed:** `.clinerules` §11 now lists `plan/` in the sanctioned subfolder list and records the ratification. The earlier "placement deviation" is **closed**; nothing was moved, renamed or migrated, so **no migration-manifest entry is required** |

| File | Bytes before → after | What changed |
|---|---:|---|
| `audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md` | 80,953 → **92,574** | **§15 Amendment A-2**: decisions recorded; all thirteen BR §33 items reconciled item-by-item against code; **GAP-29…GAP-34** added (estimated wait, room scope, change signal, server-local day, public-field policy, read-only/denial audit); **GAP-28** restated as a delivery gap over MD-01…MD-19; unresolved items listed |
| `architecture/AMSDP_Multi_Display_DQDS_Functional_Specification_V1.0.md` | 50,246 → **69,052** | **Appendix E (Amendment A-1)**: approved-scope status, **D-04 withdrawn**, **D-08 split**, MD-13…MD-19, AC-15…AC-22, data-model delta, contract deltas, §6 banner and D-04/D-08 annotations, §9.4 gates marked decided, §11.3 status updated |
| `plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` | 49,357 → **62,905** | **Appendix D (Amendment A-1)**: **WP-C.3 MP-41…MP-46** (+7.5 eng-days, 40 → 46 tasks, ≈ 65.5 → ≈ 73.0), gates PO-02/PO-13 closed, sequencing 10–14, risks R-13…R-15, milestone conditions, placement-deviation closure |
| `product/AMSDP_Business_Rules_V1.0.md` | 42,812 → **47,353** | §33.1 scope-status block; header amendment line |
| `AMSDP_Business_Rules_V1.1.md` | 47,338 → **51,954** | Identical §33.1 block (byte-identical, 3,433 chars), so no stale DQDS wording survives in either copy |
| `.clinerules` §11 | — | `plan/` ratified; deviation closed |
| `implementation/AMSDP_PO13_Multi_Display_DQDS_Reconciliation_Report_V1.0.md` | new | The reconciliation report for this task |

**Read, still unmodified:** `product/AMSDP_MVP_SCOPE_V1.0.md` §16, `AMSDP_MVP_SCOPE_V1.1.md`, `product/AMSDP_PQV_Patient_Queue_Visibility_Decision_V1.0.md`, the master feature lists V2.0–V2.5, `architecture/AMSDP_System_Architecture_V1.0.md`, the ASCII UI/UX Blueprint and the demo documents. **PO-02 settled the DQDS conflict in favour of DQDS itself, so MVP §16 requires no edit**: its §16.1 already places DQDS in Phase 1 and its §16.5 "documented requirements only — not yet implemented" is a status statement, still true.


---

## Live deployment baseline correction (Windows checkout, 2026-11-24) — one new registration, five amendments

**Why this annex exists.** Six documents carried the sentence "the live database is two migration
stages behind". It was a **true measurement taken on 2026-11-23** that the same-day migration
superseded; no document in this tree recorded the application, so the sentence outlived the fact and
was inherited as current by the audit and the plan. A read-only reconciliation established the real
baseline and corrected every operative statement. Superseded sentences are **retained and dated**, not
deleted — the record shows what was believed and when.

**Verified baseline.** Branch `hackathon-mvp`, HEAD `a4ddc2cf58e019b57dccf59f3a859743e3c48430`; live
database **`c4d8e2a91f60`** (single head), migrated **2026-11-23** from `a9c4e1f7b2d8`, creating
`voice_packs`, `queue_announcement_deliveries` and `announcement_platform_config`; rehearsed on a
disposable restored database with a pre-migration backup; seeded counts preserved (organizations 421,
patients 2963, doctors 601, appointments 642, queue_entries 11, audit_events 20490).

**Freshly verified on 2026-11-24 (not inherited):** the eight services on `192.168.68.108:8110–8117`
and the frontend on `:3100` all return HTTP 200; the deployed organization service advertises all
eleven `/api/v1/voice-packs…` routes plus the platform/org announcement-config routes, and the queuing
service advertises the W2 delivery routes — code that exists only in the merged tree whose head is
`c4d8e2a91f60`. **Not verified:** the live schema revision and the three tables (no `alembic`,
`psql` or `docker` binary and no DB credential on the checking host; an authenticated probe would need
a writing `POST /api/v1/staff/login`). That gap is carried to **MP-01**.

| File | Bytes before → after | What changed |
|---|---:|---|
| `audit/AMSDP_Requirements_Reconciliation_and_Implementation_Gap_Audit_V1.0.md` | 92,572 → **102,386** | **§16 Amendment A-3**: corrected baseline, fresh-vs-historical evidence table, root-cause chain, scope of change, what it does not do. §1.1 verdict, §1.4 recommendation, §2.1 live-DB row, §2.3 two rows, **GAP-01**, §8 step 1, §12 item 3 corrected in place. Severity totals unchanged |
| `plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` | 62,905 → **72,842** | **Appendix E (Amendment A-2)**: §3.1 runtime row, §5.2 critical-path label, §5.3 **M-1** → "Runtime proven", **MP-01** redefined as verification (never re-apply), **MP-02** reason clarified, §9 **R-1**, §11 **GAP-01**, Appendix B recipe made conditional, Appendix C next action + change history. **No task, gate or estimate changed** |
| `implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` | 36,213 → **38,698** | §1.4 marked **RESOLVED 2026-11-23** with a status banner; closing advice inverted to "verify first"; §4.3 made conditional and its command block now checks before upgrading; §8 sentence qualified; §11 blocker row **CLOSED**; §12 evidence rows annotated as pre-migration |
| `implementation/AMSDP_Final_Merge_Publication_Report_V1.0.md` | 20,301 → **22,092** | Dated correction note under the header; §4.2 and §4.3 rows marked as written-before-the-migration; §7 blocker row **CLOSED 2026-11-23**; §10 action 1 **DONE**, action 2 restated as a prediction |
| `implementation/AMSDP_Implementation_State_and_Next_Task_Report_V1.0.md` | ≈23,831 → **25,449** | Correction banner; header verdict, §D runtime row and §E **E-1** corrected ("record the post-migration suite baseline") |

### Registration

| Field | Value |
|---|---|
| Document | `implementation/AMSDP_Live_Deployment_Baseline_Reconciliation_Report_V1.0.md` |
| Size | 27,746 bytes · 13 sections |
| Read when | Any question about the live database revision, about **MP-01**, or about why two reports disagreed on migration state. It carries the evidence classes (VERIFIED / REPORTED / HISTORICAL / PREDICTED / NOT VERIFIED) for every claim |

**Byte figures in earlier registrations are registration-time, not current.** Where this pass amended a
document that an earlier annex registered, the figure above is the current one: runbook **36,125 →
38,698**, merge publication report **19,005 → 22,092**, implementation-state report **23,831 → 25,449**,
gap audit **80,953 → 92,574 → 102,386** (the 92,574 in the previous annex and the 92,572 measured at the
start of this pass differ by two bytes, a trailing-newline artefact; neither figure is load-bearing).
Each amended document now carries a dated correction banner or crossed-out text, so a reader arriving at
an old registration is told, in the document itself, that the migration statement there is historical.

**Counts and D-5.** The previous annex recorded **132** `.md` files under `docs/`; this pass adds one
file, so the tree now holds **133**. **D-5 is unchanged:** no revision number is advanced and no
number is invented. Nothing was moved, renamed or deleted, so no migration-manifest entry is required.
The `0.0.0.0:5433` PostgreSQL exposure is **not** addressed by this pass and remains an open security
risk requiring an owner decision.


---

## Annex — MP-05 / MP-06 / MP-07 implementation reports (2026-11-24)

Three implementation reports were written in one execution window, together with a work-package register. All
four are new files; nothing was moved, renamed or deleted.

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_MP-05_Demo_Seed_Doctor_Scope_and_Facility_Day_Implementation_Report_V1.0.md` | 15,029 | Any question about the demo **doctor → queue** linkage, about why the seeded `staff_doctor_assignments` rows were missing, or about **RBAC-R3** "demo assignment". Records the seed fix, the three new tests, the `200`/`404` scope evidence and the **§5.1 BLOCKED live re-seed** (forbidden by plan Amendment A-2 §E.5) |
| `implementation/AMSDP_MP-06_DQDS_Operational_Day_Implementation_Report_V1.0.md` | 12,322 | Any question about the DQDS board showing the **wrong day** after a Dhaka midnight, or about `operational_today` / `organizations.timezone`. Carries the mutation evidence (`2 failed, 24 passed` with the defect restored) and the two `test_dqds.py` tests |
| `implementation/AMSDP_MP-07_Dashboard_Waiting_Tile_Implementation_Report_V1.0.md` | 11,394 | Any question about the dashboard **Waiting tile** double-counting, about `frontend/pages/dashboard.js` tile bindings, or about the open `in_queue` vs `queue_length` payload decision. Carries the source-contract test and the `duplicate tile binding` mutation failure |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | see its own registration | The **execution state** of the work packages touched in this window: what is TESTED / VERIFIED, what is BLOCKED and why, and the decisions still owed by the Product Owner. Read it before selecting the next task |

**Evidence artefacts (outside `docs/`, therefore not registered here):** `runs/backend-baseline-2026-11-24.log`
(`791 passed`), `runs/backend-final-2026-11-24.log` (`796 passed, 0 failed, 816.87s`),
`runs/evidence-mp06-mutation.log`, `runs/evidence-mp06-fixpass.log`, `runs/evidence-mp05-verification.log`,
`runs/evidence-mp07-mutation.log`, `runs/frontend-baseline-2026-11-24.log`,
`runs/frontend-suite-2026-11-24-post-fix.log`, and the two restore copies `runs/display.py.orig`,
`runs/dashboard.js.orig`. These are run logs, not AMSDP documents, and are kept beside the code deliberately.

**Counts and D-5.** The previous annex recorded **133** `.md` files under `docs/`; this pass adds three
implementation reports and one register, so the tree now holds **137** (133 + 4, measured at write time).
**D-5 is unchanged:** no revision number is advanced and none is invented. No migration-manifest entry is
required, because nothing was moved, renamed or deleted — all four files are new.


---

## Annex — MP-08 implementation report (2026-11-24)

One implementation report was written in the MP-08 window. It is a new file; nothing was moved, renamed or deleted,
so no migration-manifest entry is required.

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_MP-08_Announcement_Safe_Recall_Implementation_Report_V1.0.md` | 15,016 | Any question about **queue recall**, about why `call` from `called` still returns **422**, about the `recall` action's transition/permission/audit contract, about `call_events()` counting `call` **and** `recall`, or about the announcement tracker's new `call_event_id` rule. Records the plan/code conflict, the Product Owner's **option (a)** decision, the 22 new tests, the `808 passed` backend run, the `6 failed` mutation and the queue-trio frontend run |

The **execution state** for this work (row MP-08, Q-5 closed, the §9 resolution note) lives in
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` and is not restated here.

**Counts and D-5.** The previous annex recorded **137** `.md` files under `docs/`; this pass adds one implementation
report, so the tree now holds **138** (measured at write time: `Get-ChildItem docs -Recurse -Filter *.md`).
**D-5 is unchanged:** no revision number is advanced and none is invented.

**One cross-document effect worth knowing.** The evidence status of all three reports is capped at TESTED, and
MP-05 at VERIFIED **on a scratch database only** — no live environment was touched. `plan/` therefore now
contains both an authorised plan (V1.1) and an execution register that must be read with it; the register, not
this index, is where task state is maintained.

---

## Annex — MP-10 implementation report (2026-11-24)

One implementation report was written in the MP-10 window. It is a new file; nothing was moved, renamed or deleted,
so no migration-manifest entry is required.

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_MP-10_Walk_In_Policy_Configuration_Implementation_Report_V1.0.md` | 23,050 | Any question about **walk-in placement** (BR §25): which of the four policies a facility uses, where that setting lives (`organizations.config["queue_config"]`), how the four behaviours differ at insertion time, why the per-request `walk_in_policy` field was retired, how the reserved pool is computed and filled, why `arrived_at` exists, what `queue.reposition` rows a placement writes, or who may change the policy (`PUT /api/v1/orgs/{id}/walk-in-config`). Also records the **§8 rule 3 deviation** (no Alembic revision, with the reason) and the token-gap limitation |

The **execution state** for this work (row MP-10, frontend run, working-tree additions) lives in
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` and is not restated here.

**Counts and D-5.** The previous annex recorded **138** `.md` files under `docs/`; this pass adds one implementation
report, so the tree now holds **139** (measured at write time: `Get-ChildItem docs -Recurse -Filter *.md`).
**D-5 is unchanged:** no revision number is advanced and none is invented.

---

## Annex — MP-33 CI truth report (2026-11-24)

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_MP-33_CI_First_Green_Run_Report_V1.0.md` | 7,793 | Any question about the **pipeline's real state**: whether a green run exists (yes — run #5, 2026-11-14), which job is red on the latest run and at which step (frontend, `Run frontend tests`, exit 1), what the two frontend reds actually are (a BanglaNameSense dataset **provenance mismatch** and a test file that does not load), and which local equivalents were executed in this window (`alembic current` = head, 847 backend tests, `npm run build` success, `npm test` 383/379/2/2) |

The **execution state** for this work (row MP-33, Q-3 diagnosis) lives in
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` and is not restated here.

**Counts and D-5.** The previous annex recorded **139** `.md` files under `docs/`; this pass adds one report, so the
tree now holds **140** (measured: `Get-ChildItem docs -Recurse -Filter *.md` → 140). **D-5 unchanged.**

---

## Annex — MP-16 blocked-periods report (2026-11-24)

One implementation report was written in the MP-16 window. It is a new file; nothing was moved, renamed or deleted,
so no migration-manifest entry is required.

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_MP-16_Blocked_Periods_Report_V1.0.md` | 27,859 | Any question about **blocked periods** (BR §15): why the capability was recorded as *absent* rather than broken (GAP-12/F-20), where a block lives (`schedule_blocks`, its columns/indexes/`CHECK`), why it is a table and not `organizations.config`, why enforcement is **doctor-wide** rather than per schedule or per branch, what the three routes are (`POST`/`GET`/`DELETE /api/v1/schedules/{id}/blocks`) and who may call them (`schedule.manage` to write, branch-scoped staff to read), what `available-slots` now publishes (`blocked`, `blocked_periods`, `blocked_slot_count`), how a booking is refused (`blocked_period: …`, 422, in create **reschedule and transfer**), how the authorised exception works (`override_block` + mandatory reason + `appointment.block_override`, gated on `schedule.manage` and **not** delegable), why an unreadable stored window degrades to whole-day instead of 500, and what is deliberately still missing (no UI, walk-in arrivals not covered, blocks are not branch-scoped, no recurring rules). Also the D1–D9 evidence table, the mutation result (`7 failed, 44 passed`) and the whole-suite run (`898 passed`) |

The **execution state** for this work (row MP-16, Q-6 resolution, next eligible task) lives in
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` and is not restated here.

**Counts and D-5.** The previous annex recorded **140** `.md` files under `docs/`; this pass adds one report, so the
tree now holds **141** (measured: `Get-ChildItem docs -Recurse -Filter *.md` → 141). **D-5 unchanged:** no revision
number is advanced and none is invented.

**One cross-document effect worth knowing.** MP-16 adds a schema object (`schedule_blocks`) and a new migration head
(`b2e5c7d91a04`, replacing `c4d8e2a91f60`). Any document that quotes the head revision — including the MP-33 annex
above, which correctly recorded `c4d8e2a91f60` at the time it was written — is a **historical** statement, not a
current one. The current head is the one named in the MP-16 report §4.1.

## Annex — MP-19 staff and permission management report (2026-11-24)

One implementation report was written in the MP-19 window (it covers MP-20 as well, because the doctor-assignment
editor is a section of the same dialog). It is a new file; nothing was moved, renamed or deleted, so no
migration-manifest entry is required.

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_MP-19_Staff_and_Permission_Management_Implementation_Report_V1.0.md` | 28,644 (373 lines) | Any question about the **staff administration screen** (MP-19/MP-20, GAP-17/F-09/F-06): what the screen offers (roster, create, edit, role, branch scope, deactivation, capability grants, doctor assignment), why the rules live in `frontend/lib/staff-policy.js` rather than in the page, why the delegable **set** is read from `GET /api/v1/staff/capabilities` while only its **labels** are client-side, why saving is a diff (no audit row for a no-op), why deactivation is a two-step status change and never a delete, why revoking a branch-scoped grant must name the branch, what the 12 policy tests and the 14 wiring/mirror/i18n tests assert, the mutation result (revoke scope removed → `1 failed, 13 passed`, file restored byte-identically `600BB633…9888`), the frontend suite arithmetic (`383/379/2/2` → `409/405/2/2`, +26 all-pass, the two reds being the pre-existing Q-3 pair — the dataset-hash assertion plus `calendar-render.test.mjs` failing to load on Windows), the build result (`/staff` prerendered, 5.71 kB / 125 kB), and — stated plainly — that the 31 identity tests collect cleanly but were **not run** on this host (`test_identity.py` aborts at import: no PostgreSQL on port 5433), so nothing here is VERIFIED. Also the governance/skill compliance table and open items O-1…O-6 |

The **execution state** for this work (rows MP-19 and MP-20, next eligible task) lives in
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` and is not restated here.

**Counts and D-5.** The previous annex recorded **141** `.md` files under `docs/`; this pass adds one report, so
the tree now holds **142** (measured: `Get-ChildItem docs -Recurse -Filter *.md` → 142). **D-5 unchanged:** no
revision number is advanced and none is invented.

**One thing this annex deliberately does not claim.** MP-19 changes no schema and adds no migration, so the
migration head is unchanged (`b2e5c7d91a04`, as recorded in the MP-16 annex and report §4.1). The screens changed
are `frontend/pages/staff.js`, `frontend/lib/staff-policy.js` and `frontend/lib/i18n.js`; the frontend test tree
gained `tests/staff-page.test.mjs`.

---

## Annex — MP-17 doctor mobile duplicate allowance report (2026-11-24)

One implementation report was written in the MP-17 window. It is a new file; nothing was moved, renamed or deleted,
so no migration-manifest entry is required.

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_MP-17_Doctor_Mobile_Duplicate_Allowance_Implementation_Report_V1.0.md` | 23,224 (304 lines) | Any question about **doctor mobile-number uniqueness** (MP-17, GAP-13 / F-17, BR §9.6–§9.8): what the rule was before (implemented twice, inline, with no switch), why the allowance is stored in `organizations.config["doctor_mobile_policy"]` rather than in a column, why a missing/non-dict/non-boolean block reads as **unique** instead of permissive, why only a platform administrator may change it and why that is a `403` rather than a hidden route, why withdrawing the allowance is **prospective** and leaves existing duplicates in place, why the duplicate lookup stays organization-scoped so §9.8 holds under either setting, what the 23 policy tests and the 6 enforcement-decision tests assert, the negative control (`doctor_mobile_must_be_unique` → `return False` → `23 failed, 6 passed`, file restored byte-identically `C4A667B7…FDF9`), and — stated plainly — that the 12 API tests **collect** but were **not run** on this host (no PostgreSQL on port 5433), so the `403` gate, the audit `before`/`after` and both cross-tenant cases are unproven and nothing here is VERIFIED. Also the governance/skill compliance table and open items O-1…O-4 |

The **execution state** for this work (row MP-17, next eligible task) lives in
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` and is not restated here.

**Counts and D-5.** The previous annex recorded **142** `.md` files under `docs/`; this pass adds one report, so
the tree now holds **143** (measured: `Get-ChildItem docs -Recurse -Filter *.md` → 143). **D-5 unchanged:** no
revision number is advanced and none is invented.

**One thing this annex deliberately does not claim.** MP-17 changes no schema and adds no migration, so the migration
head is unchanged (`b2e5c7d91a04`, as recorded in the MP-16 annex and report §4.1). No frontend file was touched, so
the frontend suite figure stands at the MP-19 record (`409 / 405 / 2 / 2`) and no frontend run was made in that
window. The backend test tree gained `tests/test_doctor_mobile_policy.py`,
`tests/test_doctor_mobile_enforcement.py` and `doctor/tests/test_doctor_mobile_duplicates.py`.

---

## Annex — MP-18 schedule-edit audit report (2026-11-24)

One implementation report was written in the MP-18 window. It is a new file; nothing was moved, renamed or deleted,
so no migration-manifest entry is required.

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_MP-18_Schedule_Edit_Audit_Implementation_Report_V1.0.md` | 20,774 (269 lines) | Any question about **who changed a doctor's published hours or capacity, and what the values were** (MP-18, BR Part X): the write-path inventory that was actually inspected (schedule POST/PATCH, session POST/PATCH/DELETE, block POST/DELETE) and what each already recorded; the **gap the verification found** — `sync_slot_templates` rewrites `schedules.slot_templates` (the projection `available-slots` and the calendar read) on every session write, so the schedule row changed with no `schedule.*` event; how `audit_template_projection` closes it (same `schedule.templates_changed` action, targeted at the schedule, only when the published windows moved); why `windows_map` is local to `sessions.py` (circular-import reason) and how it stays consistent with `main._capacity_map`; the 13 DB-free tests including the **AST guard** over every write route; the negative control (`1 failed, 12 passed`, `sessions.py` restored byte-identically `1541A5C8…1E33`) and why the route-level guard alone stayed green; and — stated plainly — that the 12 PostgreSQL tests in `scheduling/tests/test_schedule_audit.py` (8 pre-existing + 4 new) **collect but were not run** on this host (no database on port 5433), so nothing here is VERIFIED. Also the governance/skill compliance table and open items O-1…O-4 |

The **execution state** for this work (row MP-18, next eligible task) lives in
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` and is not restated here.

**Counts and D-5.** The previous annex recorded **143** `.md` files under `docs/`; this pass adds one report, so the
tree now holds **144** (measured: `Get-ChildItem docs -Recurse -Filter *.md` → 144). **D-5 unchanged:** no revision
number is advanced and none is invented.

**One thing this annex deliberately does not claim.** MP-18 changes no schema and adds no migration, so the migration
head is unchanged (`b2e5c7d91a04`). No frontend file was touched, so the frontend suite figure stands at the MP-19
record (`409 / 405 / 2 / 2`). The files that changed are `backend/scheduling/sessions.py`,
`backend/scheduling/tests/test_schedule_audit.py` and the new
`backend/tests/test_schedule_audit_coverage.py`.

---

## Annex — MP-22 dashboard completion report (2026-11-24)

One implementation report was written in the MP-22 window. It is a new file; nothing was moved, renamed or deleted,
so no migration-manifest entry is required.

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_MP-22_Dashboard_Completion_Implementation_Report_V1.0.md` | 20,268 (262 lines) | Any question about the **dashboard** (MP-22, Blueprint §2): what the screen carried before (six figures, no selectors) and why the date selector had to become a server question (`date=YYYY-MM-DD` on `/api/v1/dashboard/today`, 422 on anything else, facility-day default per BR §8, `facility_today` in the response); why the branch selector is filtered in `lib/dashboard.js::selectableBranches` and why a branch-scoped user with no matching branch gets an **empty** list rather than "all"; the quick-action and activity rules (an unknown audit action renders as its own slug); why the six MP-07 tiles were left verbatim; the evidence (28 dashboard tests green, frontend suite `409/405/2/2 → 434/430/2/2`, negative control on the selector-widening defect with the file restored byte-identically `9C20CF10…F335`, `npm run build` exit 0 with `/dashboard` prerendered 6.6 kB / 99.8 kB); the **failed** first build and its cause, disclosed rather than omitted (§4.4); and, plainly, that the six new PostgreSQL cases were **not run** and that **Blueprint §2 was not read line by line** (O-2). Also the governance/skill compliance table and open items O-1…O-5 |

The **execution state** for this work (row MP-22, suite table, next eligible task) lives in
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` and is not restated here.

**Counts and D-5.** The previous annex recorded **144** `.md` files under `docs/`; this pass adds one report, so the
tree now holds **145** (measured: `Get-ChildItem docs -Recurse -Filter *.md` → 145). **D-5 unchanged:** no revision
number is advanced and none is invented.

**One thing this annex deliberately does not claim.** MP-22 changes no schema and adds no migration (the date
selector is a query parameter, not a column), so the migration head is unchanged (`b2e5c7d91a04`). The frontend suite
**did** move in this window — `409/405/2/2 → 434/430/2/2` — unlike the MP-17 and MP-18 windows, because the change is
a screen.


---

## Annex — MP-28 and the PostgreSQL evidence window (2026-11-24, later)

Two implementation reports were written in this window. Both are new files; nothing was moved, renamed or deleted, so
no migration-manifest entry is required.

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_MP-28_Unified_Internationalization_Implementation_Report_V1.0.md` | 17,362 (275 lines) | Any question about **translation** (MP-28, GAP-23 / F-59): which five screens carried their own `{bn,en}` dictionary and how the 173 keys were moved **verbatim** into `frontend/lib/i18n.js` under `home*`/`org*`/`brn*`/`pat*`/`apt*`; why `appointments.js` needs an `aptKey` namespace helper for the nine runtime-built keys (`REFUSAL_KEYS`, `typeLabelKey`, `typeBadgeKey`, the list view, the match banner) and what would silently break without it; what the new `tests/i18n-coverage.test.mjs` proves (parity, no silent fallback, no duplicate declaration, no page-local dictionary, every literal **and** runtime key in both languages) and the mutation that turned it red; why eight older source-contract tests were re-pointed rather than deleted (§6); the suite `434/430/2/2 → 441/437/2/2` and the build; and what is **not** proven — no browser run, the component label defaults left as Bangla-only fallbacks, one English developer note on the login page (§7) |
| `implementation/AMSDP_PostgreSQL_Verification_and_MP-01_Reconciliation_Report_V1.0.md` | 12,740 (209 lines) | Any question about **the database, the migration head, or why earlier windows said tests could not run**: the read-only MP-01 probes (live `:8110`/`:3100`/`:5433` reachable, `:22` refused, **no DB credential** → live revision unread, **B-4**); the discovery that the local database is on **`127.0.0.1:55432`** rather than 5433 and sits at `b2e5c7d91a04`; the isolated `amsdp_verify_2829` created and migrated from empty to head; and the first execution of the previously unrun suites — dashboard **12 passed** after the D-0 date-padding fix, MP-17 **11/12** (D-2), MP-18 **8/12** (D-1, grade reduced), identity **71 passed / 4 setup errors** (D-3) |

The **execution state** for both (rows MP-28 and MP-01, the superseding-evidence note under §2, suite table, next
eligible task) lives in `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` and is not restated here.

**Counts and D-5.** The previous annex recorded **145** `.md` files under `docs/`; this pass adds two, so the tree now
holds **147** (`Get-ChildItem docs -Recurse -Filter *.md` → 147). **D-5 unchanged:** no revision number is advanced
and none is invented.

**One thing this annex deliberately does not claim.** Neither task changes the schema — MP-28 is frontend strings and
the D-0 fix is a query-parameter validation — so the migration head is unchanged at `b2e5c7d91a04`. The isolated
database created for the evidence window is **not** the live deployment and says nothing about it; the live revision
stays unread under **B-4**, and the discrepancy between the plan's recorded `c4d8e2a91f60` and the tree's
`b2e5c7d91a04` is recorded as an open question, not resolved by inference.




---

## Annex — MP-29 responsive/touch/accessibility report (2026-11-25)

One implementation report was written in the MP-29 window. It is a new file; nothing was moved, renamed or deleted, so
no migration-manifest entry is required.

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_MP-29_Responsive_Touch_and_Accessibility_Implementation_Report_V1.0.md` | 29,962 (379 lines) | Any question about **keyboard, touch or small-screen use of the queue and appointment screens** (MP-29, WP-G): why the reorder arrows never worked for anyone (`DataTable` called `c.render(row)` with no index, so `move(undefined, ±1)` wrote `undefined` into `entry_ids` and the server refused every reorder); the rules in `frontend/lib/a11y.js` (`MIN_TARGET_PX = 44`, `Alt` as the reorder chord, `toPosition` refusing `null`/`''`/`NaN`, `moveWithin` as a no-op rather than a clamp) and why bare arrows deliberately keep scrolling the page; the 17 new tests (8 decision tests + 9 source-contract tests that parse `global.css`); the inherited **MP-02** reds — **D-1** (`"session_id" in template`, key presence not truthiness, in `scheduling/sessions.py`), **D-2** (the two-gate 403 contract asserted with a new `ORGADMIN` fixture) — and the further **D-4** the first full run exposed (`.order_by(AuditEvent.id.desc())` over a **UUID** string returns an arbitrary event, not the newest; two instances fixed to `timestamp.desc()`); the suite figures (backend `979 passed, 0 failed`, frontend `441/437/2/2 → 458/454/2/2`, the two reds still the Q-3 pair); **D-3 does not reproduce** and is not claimed as fixed; and the four acceptance clauses that remain unproven because no browser, viewport, screen reader or auditing tool was used (§7). Also the governance/skill compliance table — including the verification that no skill package is installed — and open items O-1…O-5 |

The **execution state** for this work (row MP-29, suite table, next eligible task) lives in
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` and is not restated here.

**Counts and D-5.** The previous annex recorded **147** `.md` files under `docs/`; this pass adds one report, so the
tree now holds **148** (measured: `Get-ChildItem docs -Recurse -Filter *.md` → 148). **D-5 unchanged:** no revision
number is advanced and none is invented.

**One thing this annex deliberately does not claim.** MP-29 changes no schema and adds no migration — the queue row's
accessibility is markup, CSS and a tested pure module — so the migration head is unchanged at `b2e5c7d91a04`. The
frontend suite **did** move (`441/437/2/2 → 458/454/2/2`) and the backend suite is now green against the isolated
`amsdp_verify_2829`, which is **not** the live deployment; the live revision stays unread under **B-4**. No file was
staged, committed, reverted or stashed in this window (report O-3).

---

## Annex — Product Owner Decision Pack (2026-11-25)

One document was written in this window. It is a **new file**; nothing was moved, renamed or deleted, so no
migration-manifest entry is required.

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_Product_Owner_Decision_Pack_V1.0.md` | 99,460 (1,127 lines) | **Before taking any owner decision on the roadmap, or before asking the owner for one.** It is the single consolidated request covering the eleven open plan gates (**PO-01, PO-03 … PO-12**, PO-02/PO-13 explicitly not reopened), the owner-controlled blockers found by execution evidence (**MP-01 / B-4**, **Q-1 … Q-4**, **B-1 … B-3**, **O-3**), and the two technical investigations the owner arbitrates (**Q-3**, **D-3**). One card per item: why it is needed, what the requirements say, what the code actually does, one recommendation with its rationale, two or three alternatives with their task consequences, a copy-paste response line, and the implementation consequences. Also contains the consolidated response sheet (§5) and the decision → task dependency map (§6.2–§6.3). **New evidence recorded there and nowhere else yet:** the Q-3 dataset "hash mismatch" is a **CRLF artefact** (the committed blob is 80,517 bytes and hashes to the recorded `ac037c24…e51e`; `git ls-files --eol` shows `i/lf w/crlf`, `core.autocrlf=true`, no `.gitattributes`), and `calendar-render` is a **Windows ESM path bug in the harness** (all 9 tests pass once the paths go through `pathToFileURL`), so neither is a product defect and no expected value should be reconciled; the *committed* tree's migration head is `c4d8e2a91f60` — the recorded live revision — while the working tree is one revision ahead only because MP-16's `b2e5c7d91a04` is **untracked**; the Feature Catalogue §H.1 "P0 scope defects" are stale in the product's favour (branch scope is enforced at `queuing/main.py:191–203`, `:297–300`, `:422–426`); and the Limitations Report §12 still claims in-memory storage with no PostgreSQL |

The **execution state** it reasons from lives in `plan/AMSDP_Work_Package_Execution_Register_V1.0.md`, and the gates
themselves in `plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` §4. Neither is restated here.

**Counts and D-5.** The previous annex recorded **148** `.md` files under `docs/`; this pass adds one, so the tree now
holds **149** (measured: `Get-ChildItem docs -Recurse -Filter *.md` → 149). **D-5 unchanged:** no revision number is
advanced and none is invented — the pack itself recommends the forward-only numbering rule that would end this
ambiguity (its PO-08 card).

**What this annex deliberately does not claim.** The pack is a **decision request**: it records no decision, closes no
gate, amends no plan task and changes no code. Every recommendation in it is labelled as a recommendation. Its own
evidence grades are stated in its §8.4, and the only commands it executed are listed in its §8.5 — two individual
frontend test files, read-only git and search commands, and two scratch scripts written outside the repository (one
temporary probe file was created inside `frontend/tests/` and removed in the same window; the dirty-entry count was
re-measured afterwards). Nothing was staged, committed, reverted or stashed.

---

## Annex — Product Owner decisions applied (2026-11-25) — **Revision 49**

**This annex is numbered, and that is the point of it.** Product Owner decision **PO-08** (25 November
2026) adopted a forward-only numbering rule — *the next revision is the highest previously recorded
revision + 1, and each annex names the revision it was issued under* — because the annexes written
between 21 and 25 November each said "no revision number is advanced", which left them unidentifiable.
The base index ends at **Revision 48**, so this annex is **Revision 49**. The earlier unnumbered annexes
are **not** retro-labelled: D-5 is forward-only and retro-labelling would rewrite history rather than
fix the rule.

Everything below is a **new file** except where stated. One binary asset was deleted outside `docs/`
(`frontend/public/audio/bn/phrase/room-suffix.wav`, POD-7, listed in its own report); **no document was
moved, renamed or deleted**, so no migration-manifest entry is required. `docs/plan/` was an untracked
folder until this window and is now under version control, which changes no path.

| File | Bytes | Read when |
|---|---:|---|
| `decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md` | 19,068 | **Before acting on any decision in the pack.** It is the authoritative record of what the Product Owner approved (PO-01, PO-03…PO-12 as the recommended options, POD-11 = Faria Bushra, Q-4 scope, O-3 scope, Q-3, D-3) **and what was not approved** (B-1…B-3, Q-1, Q-2, B-4 — the owner selected "other"), so nothing can be inferred by adjacency. Also records the two measured corrections to the request: the index's next revision is **49**, not 48, and the unreferenced audio list is **one** file, not fifteen |
| `product/AMSDP_Phase_Model_V1.1.md` | 5,894 | Any question about **Phases 4, 5, 6** or about what **MP-30** now is (PO-01): the names come from the multi-display specification, each phase has a scope, an exit criterion and the Product Owner as accepting authority, and MP-30 is verification of four named handoff surfaces with **no new clinical feature** |
| `plan/AMSDP_Feature_Key_Register_V1.0.md` | 6,077 | Any traceability question (PO-12): 26 `F-nn` keys, each mapped to its catalogue ID, Business Rules section, milestone, delivering task and evidence basis. Catalogue IDs are not renamed. One declared gap: **R-1**, the V2.5 family column |
| `deployment/AMSDP_PostgreSQL_Exposure_and_Host_Access_Plan_V1.0.md` | 5,700 | Before the **PO-10 maintenance window**, and before anyone claims the `:5433` exposure is closed — it is not. Order (SSH, then loopback binding, then verification, then the B-4 read), rollback for each change, and the rule that the read is read-only and stops if the revision already matches the committed head |
| `implementation/AMSDP_W6_Audio_Asset_Reference_Verification_Report_V1.0.md` | 4,163 | Before deleting or re-encoding any announcement audio (POD-7). Method: every asset path declared in `frontend/public/audio/manifest.json` compared with every file on disk — 71 files, 70 declared, 1 undeclared, 0 missing. The "15 unreferenced" figure is withdrawn |
| `implementation/AMSDP_PO_Decisions_25_November_2026_Implementation_Report_V1.0.md` | 18,581 | Before building on this window's work: initial and final repository state, the 19 path-grouped commits, the Q-3 repair (25 insertions / 15 deletions, no expected value changed), the annotation set, the D-3 investigation (reproduces only as a module-import collection error with no database), the tests actually run and their exact figures, and the disclosures — including a git race that was corrected and why the backend suite has no figure |
| `plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` (**modified**) | 72,842 → +82 lines | The plan now carries **Amendment A-3** (Appendix F), append-only in the shape of A-1 and A-2: the gates closed, MP-30 defined, MP-34 re-graded, and the tasks that stay blocked, deferred or authorised-but-not-started |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (**modified**) | 67,264 → +§7.1 | The register's new **§7.1** records one row per gate and the task-status delta. §7 itself is left exactly as it stood, as the evidence of what was blocked and why |
| `demo/AMSDP_Limitations_Report_V1.0.md`, `product/AMSDP_MVP_SCOPE_V1.0.md`, `product/AMSDP_MVP_Feature_Catalogue_and_Acceptance_Checklist_V1.0.md` (**modified, annotation only**) | — | §1, §7, §H and §H.1 respectively. Every change is a dated, additive block; **no original sentence was rewritten or deleted** (PO-03, PO-09) |

**Counts.** The previous annex recorded **149** `.md` files under `docs/`; this window adds six new
documents (the six rows above marked with a size, excluding the three modified files), so the tree now
holds **155** (measured: `Get-ChildItem docs -Recurse -Filter *.md` → **155**).

**What this annex deliberately does not claim.** No decision in it is `VERIFIED` or `ACCEPTED` except
the owner's own written answers. No test figure appears that was not run in this window — in particular
**the backend suite could not run at all** (no PostgreSQL on this host) and no figure is claimed for it.
No live change happened: no migration, no reseed, no restart, no host configuration, and the database
port is still reachable. Nothing was pushed; the remote tip is unchanged, and **`.clinerules` remains
uncommitted** because Q-4 authorises Business Rules §33 only.




---

## Annex — Q-1 and Q-2 closed, and the first push of `hackathon-mvp` (2026-11-25) — **Revision 50**

**Numbering.** Product Owner decision PO-08 (25 November 2026) made revision numbering forward-only:
*the next revision is the highest previously recorded revision + 1*. The last recorded revision is
**49** (the annex above), so this annex is **Revision 50**. Nothing is retro-labelled.

**Trigger.** The Product Owner's second written instruction of 25 November 2026
(`decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md` **§11, Addendum A-1**) answered **Q-1**
and **Q-2** and granted two authorities: pushing the local commits on `hackathon-mvp`, and adding demo
data to demo/testing environments within stated limits. The plan applies it as **Amendment A-4**
(Appendix G).

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_Q1_Q2_Facility_Day_And_Dashboard_Counts_Report_V1.0.md` | 16,263 | Before building on either change, or before quoting any test figure from this window. It carries the database identification (`127.0.0.1:55432`, PostgreSQL 16.4, `alembic_version` `b2e5c7d91a04`, fixture-heavy development data), the two defects, the three negative controls, and the exact figures: `46 passed` targeted, **`993 passed, 0 failed` whole backend suite in 967.75s**, `467 / 465 / 0 / 2` frontend, `Compiled successfully` build |
| `decisions/AMSDP_Owner_Decisions_25_November_2026_V1.0.md` (**modified**) | 19,068 → 24,622 | The authority itself. Addendum A-1 (§11.1–§11.6) records Q-1, Q-2, the push authorisation, the demo-data limits, **what A-1 does not decide**, and the evidence pointers — append-only; no earlier answer is rewritten |
| `plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` (**modified**) | 72,842 → 84,239 | The plan's new **Amendment A-4** (Appendix G): the gate table after the addendum, MP-07's corrected target field, the note that MP-33 is *mechanically unblocked but not accepted*, and the four things the amendment refuses to claim |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (**modified**) | 67,264 → 76,664 | The register's new **§10**. §4's Q-1/Q-2 rows are left exactly as written — superseded, not edited — because rewriting them would erase the evidence that the question existed |

**Counts.** The previous annex recorded **155** `.md` files under `docs/`; this window adds **one** new
document, so the tree now holds **156** (measured: `Get-ChildItem docs -Recurse -Filter *.md` → **156**).

**Commits and the push.** Three path-grouped commits, in this order: backend `e23a2ce` (4 files,
301 insertions, 16 deletions), frontend `516e46b` (3 files, 37 insertions, 3 deletions), and the commit
carrying this annex and the documents above. Nothing was staged that had not been read; **`.clinerules`
remains uncommitted** because its change is the owner's own `docs/plan/` ratification note, not an
agent's edit. The push target is `origin/hackathon-mvp` only — no force-push, no history rewrite, no
branch deletion, no other branch. The remote tip after the push is recorded in the report's post-push
verification section and in register §10.

**What this annex deliberately does not claim.**

1. **No task is `ACCEPTED`.** The Product Owner has not signed this work; `ACCEPTED` is assigned by the
   owner, never inferred from a green suite.
2. **Nothing is `VERIFIED`.** No browser session and no live API call against the deployment happened
   in this window; the changes are `IMPLEMENTED` and `TESTED` on the local development database only
   (**B-2** outstanding, **B-3** outstanding).
3. **No live change happened.** No DDL, no migration, no reseed, no service restart, no host
   configuration change, **no database port opened**. The `:5433` exposure recorded in the PostgreSQL
   exposure plan is unchanged. **B-4 remains undecided**: the owner clarified which database exists but
   did not select an access method.
4. **The demo-data authority was not exercised.** No rows were seeded and no seeding script was added;
   the reason is recorded in report §6 rather than left as a silent omission.
5. **The push does not make CI green.** MP-33's acceptance still needs an observed first green run.


---

## Annex — multi-display public surface executed (2026-11-25) — **Revision 51**

**Numbering.** The rule is unchanged (PO-08, forward-only): *the next revision is the highest previously
recorded revision + 1*. The last recorded revision is **50** (the annex above), so this annex is
**Revision 51**. Nothing is retro-labelled.

**Trigger.** The Product Owner's autonomous completion instruction of 25 November 2026 authorised
continued execution of the plan, including "the multi-display DQDS work under MP-35 through MP-46,
respecting the dependency chain and B-4 restriction", with the standing rule that work not requiring
B-4 must continue. The plan applies it as **Amendment A-5** (Appendix H).

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_Multi_Display_DQDS_Public_Surface_Implementation_Report_V1.0.md` | 28,479 | Before building on the display registry or quoting any figure from this window. It carries the environment (local `127.0.0.1:55432`, revision `b2e5c7d91a04` → `d3f5a7b91c24`), the schema proof (31 → 33 tables, **zero** existing tables changed), the public contract before/after, the nine disclosures, and the exact results: 34 new tests, **`1027 passed, 0 failed` in 630.62s**, frontend `467 / 465 / 0 / 2`, three negative controls |
| `deployment/AMSDP_B4_Database_Access_Decision_Brief_V1.0.md` | 7,204 | Before answering **B-4**. States exactly what a read consists of (three `select`s and `docker compose ps`), the three safe access options with their exposure, which tasks each unblocks, that a read alone needs no production change, and that applying the new revision to the deployment needs a **separate** go-ahead |
| `deployment/AMSDP_O4_Deployment_Readiness_Decision_Brief_V1.0.md` | 43,480 | Before answering **O-4**. Reconciles the Alembic graph (one head, one merge revision; the "two-headed" claim withdrawn), names the exact 2-file commit, the build-time nature of the frontend fix, the migration target `b8e4c1a7d930` and why the migrations are **not** required by O-3, the `node_modules` build-context hazard, the probe's before/after semantics, and finding **F-5** (the QR encodes `localhost`). Assessment only — nothing executed |
| `plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` (**modified**) | 84,239 → 92,009 | The plan's new **Amendment A-5** (Appendix H): the executed status changes, the correction that the migration head is **`b2e5c7d91a04`** rather than the `c4d8e2a91f60` four places still state, the clarification of what the B-4 row blocks, one schema interpretation and one sequencing deviation |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (**modified**) | 76,664 → 82,410 | The register's new **§11** and its §8 change-log row. §10 and every earlier section are left exactly as written |

**Counts.** The previous annex recorded **156** `.md` files under `docs/`; this window adds **two** new
documents, so the tree now holds **158** (measured: `Get-ChildItem docs -Recurse -Filter *.md` → **158**).

**Commit.** The code change is one path-grouped commit, `082e2a0` — `backend/common/models.py`,
`backend/queuing/display.py`, the new revision and the new test file; 4 files, 1,289 insertions,
23 deletions. The commit carrying this annex contains only `docs/`. **`.clinerules` remains
uncommitted**: its change is the owner's own `docs/plan/` ratification note, not an agent edit.

**Push, verified.** `0bd8059..1f303d1  hackathon-mvp -> hackathon-mvp`; after a `git fetch`, local
`HEAD` and `origin/hackathon-mvp` were both **`1f303d1502819f45a0e27793c1e75f1a7c9c3c29`** with
`git rev-list --left-right --count` reporting **`0  0`**. The commits were scanned for key/token
patterns before they left the machine — **0 matches**.

**What this annex deliberately does not claim.**

1. **No task is `ACCEPTED`.** The Product Owner has not signed this work.
2. **Nothing is `VERIFIED` for the deployment.** Every artefact is from the local development database
   and `TestClient`; no browser session, no live API call, no deployment query (**B-2** outstanding,
   **B-3** outstanding, **B-4** undecided).
3. **No live or production change happened.** No migration on the deployment, no reseed, no service
   restart, no host configuration change, no port opened. **The new revision is applied to the local
   development database only.**
4. **M-9 and M-10 are not met.** MP-38 (configured language and TV typography), MP-39 (display
   administration) and MP-35's demo seed are outstanding, and MP-40's evidence cannot be produced
   without B-4.


---

### Revision 49 — 2026-11-26 — the roadmap audit and the controlled implementation window registered

**Three documents registered**, none of them moved, renamed or deleted, so no migration-manifest entry is
required (`.clinerules` §11):

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_Master_Roadmap_V1.1_Full_Implementation_Audit_V1.0.md` | ~46 KB | Before quoting any status for MP-01…MP-46 or Amendments A-1…A-5 as they stood on 26 November 2026. It grades all 47 roadmap items against `hackathon-mvp` @ `fd4d365`, names the 15 checks it ran and the ones it could not, and records findings F-1…F-11. **It is evidence of an observed state, not permission to override the roadmap.** This registration closes the open item its §L.6 declared |
| `implementation/AMSDP_Controlled_Implementation_Execution_Report_V1.0.md` | ~30 KB | Before building on anything this window produced. It carries the baseline, the classification of the 21 audit items, the **CI root cause with its reproduction on Node 22**, the MP-24/25/28/35/37/38/39/42/43/45/46 work, every command and result, the blockers (B-1…B-4, B-8, and the new B-9), the two Product Owner decisions required, and the eight things it explicitly does **not** claim |
| `decisions/AMSDP_MP-23_Operational_Reports_Decision_Brief_V1.0.md` | ~10 KB | Before answering MP-23. Options A (complete BR §43), B (defer) and C (defined MVP subset, recommended) with their scope, dependencies, effort, effect on **M-7** and risks, and the list of work that proceeds regardless |

**Register updated.** `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` gains **§12** (additive; §1–§11
untouched) recording the window's execution state, including the environment limit that makes several rows
BLOCKED rather than passed.

**Counts.** The tree now holds **161** `.md` files under `docs/` (158 at Revision 48 plus these three).

**What this revision deliberately does not claim.**

1. **No task is ACCEPTED**, and **no backend change is TESTED**: this host has no PostgreSQL and no Docker, so
   the 18 new backend tests are authored and collectible but unexecuted.
2. **No migration is applied anywhere.** `e1b7c4a9d236` was executed only on a throwaway SQLite database.
3. **CI is not proven green.** Run #34 failed at `fd4d365`; the fix predicts a green frontend job but no run at
   a commit containing it exists yet.
4. **Nothing was committed or pushed** in this window; `.clinerules` still carries the owner's own uncommitted
   edit.

---

### Revision 50 — 2026-11-26 (later) — MP-23 Option A and MP-04 Option B recorded and registered

**Two documents registered**, neither moved, renamed nor deleted, so no migration-manifest entry is required
(`.clinerules` §11):

| File | Bytes | Read when |
|---|---:|---|
| `decisions/AMSDP_Owner_Decisions_26_November_2026_V1.0.md` | 6,305 | Before touching BR §43 reporting or the W3 voice-pack admin screen. It records **MP-23 Option A**, **MP-04 Option B**, the PO-05 supersession **for MP-04 only** (MP-26 stays deferred), the definitions adopted for "queue activity" and "utilisation", and what each decision does not authorise |
| `implementation/AMSDP_MP-23_MP-04_Implementation_Report_V1.0.md` | 12,888 | Before changing `backend/appointment/reports.py`, `frontend/pages/voice-packs.js` or `frontend/lib/voice-pack-admin.js`. It carries the files changed, every command actually run with its observed result, the availability-payload defect it found and fixed, the governance/skill compliance section (`.clinerules` §6), and the limitations stated rather than worked around |

**Register updated.** `plan/AMSDP_Work_Package_Execution_Register_V1.0.md`: the **PO-05** row now reads
*SUPERSEDED for MP-04*; **MP-04** moves from DEFERRED to `IMPLEMENTED, TESTED (frontend), BUILT`; **MP-23**
moves from DECISION REQUIRED to `IMPLEMENTED; compiled; 15 tests collected, NOT executed`; MP-21, MP-26 and
MP-27 keep their recorded status.

**Counts.** The tree now holds **163** `.md` files under `docs/` (161 at Revision 49 plus these two).

**What this revision deliberately does not claim.**

1. **No task is ACCEPTED**, and **no backend test was executed**: the 15 operational-report tests are collected
   (`pytest --collect-only` → 15 collected in 1.12 s) but this host has no PostgreSQL, so none of them passed.
2. **Nothing is VERIFIED** for either deliverable: no browser session, no live API call and no database read was
   taken. The frontend evidence is a green suite (507 tests, 0 fail) plus `next build` exit 0 with `/voice-packs`
   in the route table — TESTED and BUILT, not VERIFIED.
3. **No migration is owed or applied.** Neither MP-23 nor MP-04 changes the schema.
4. **Nothing was committed or pushed**; `.clinerules` still carries the owner's own uncommitted edit.

---

### Revision 51 — 2026-11-26 (verification pass) — MP-04 and MP-23 checked against their approved scope

**One document issued, none moved or deleted**, so no migration-manifest entry is required (`.clinerules` §11):

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_MP-23_MP-04_Implementation_Report_V1.1.md` | 38,044 | Before changing either work package's code. It is the current evidence: both coverage matrices, the defects found on re-reading the work, every command outcome, and the browser/database gap |

**Why a V1.1 and not an in-place rewrite.** §11 forbids overwriting and requires historical versions to be
preserved, and the status of both packages changed materially (defects found, a missing deliverable added, a suite
that fails at fixture setup rather than merely being unrun). V1.0 is retained byte-for-byte; only a
supersession banner was added at its top, and the index row above now says so.

**What the pass found.** Five defects and one missing deliverable, all closed (V1.1 §0):

1. **MP-23's report screen did not exist.** Option A's own deliverable text is *"a reporting surface … plus one
   report screen"*; only the endpoint had been built. Added: `frontend/pages/reports.js`,
   `frontend/lib/operational-report.js`, `frontend/tests/operational-report.test.mjs` (12 tests), the
   `/api/v1/reports` proxy rewrite — which the existing `next-config-rewrites` scan caught immediately, exactly as
   that test was written to — the sidebar entry and the bilingual strings.
2. **The client permission mirror withheld `org.read` from `org_admin`** while `backend/common/permissions.py`
   grants it, so `/voice-packs` showed "permission denied" to the one role that may configure a facility's voice
   and the sidebar entry was hidden from it. `frontend/lib/auth.js` now mirrors the server matrix entry for entry,
   and `frontend/tests/permissions-mirror.test.mjs` parses the Python matrix so the next divergence fails a test.
3. **`REFUSAL_KEYS` translated eight machine tags the policy never emits**, so the refusal translator silently
   degraded to raw English. The keys are now phrases that exist in the server source, and the test fails if one
   disappears there.
4. **`super_admin` was refused on a tenant's pack** by the page's mirror, so an organisation's `pending_review`
   version could not be approved from any screen — `super_admin` is the only role allowed to approve.
5. **Rollback had no caller.** `POST /orgs/{id}/announcement-config/rollback` existed and nothing used it, so
   restoring an earlier published version still required `curl`. Controls added per language.

**Register updated.** `plan/AMSDP_Work_Package_Execution_Register_V1.0.md`: MP-04's row now records 17 + 4 passing
frontend tests, the five defects closed, and "not browser-verified"; MP-23's row now names the report screen and
**16** collected backend tests (was 15) plus the verbatim `psycopg2.OperationalError`. `decisions/` gained a §5
status cross-reference (the file is now 8,669 bytes against the 6,305 recorded at Revision 50); the decisions
themselves were **not** re-taken or edited.

**What this revision deliberately does not claim.**

1. **No backend test executed.** The suite now collects **16** tests and an attempted run fails at fixture setup:
   `psycopg2.OperationalError: connection to server at "127.0.0.1", port 5433 failed: Connection refused`. No
   PostgreSQL service, no listener on 5432/5433, and no Docker on this host; the mandate forbids pointing tests at
   any other database. The 16 tests are **NOT EXECUTED**, not "passing".
2. **Nothing is VERIFIED and nothing is ACCEPTED.** No browser session, no live API call and no database read was
   taken, because there is no database to log in against and no stack listening. The frontend evidence is a green
   suite (526 tests, 524 pass, 0 fail, 2 skipped) and `next build` exit 0 with `/reports` (6.8 kB) and
   `/voice-packs` (7.91 kB) in the route table — TESTED and BUILT, not VERIFIED.
3. **No migration, seed, commit or push.** Neither work package changes the schema; the working tree is
   uncommitted, and `.clinerules` still carries the owner's own edit.
4. **One Product Owner question is left open**: PO-D1 in V1.1 §9.3 — whether a browser upload form belongs to
   MP-04. The approved text does not name it, so it was neither built nor silently dropped.

---

### Revision 52 — 2026-11-26 (PO-D1 decided) — MP-47 opened; MP-04 closed against its own scope

**One new document registered, none moved, renamed or deleted**, so no migration-manifest entry is required
(`.clinerules` §11):

| File | Bytes | Read when |
|---|---:|---|
| `plan/AMSDP_MP-47_Browser_Voice_Pack_Upload_Scope_Proposal_V1.0.md` | 33,673 | Before planning, specifying or building browser-based voice-pack upload — **and before judging MP-04**, so its approved exclusion is not mistaken for a defect. It holds the twelve-area scope (U-01…U-12), the reuse inventory with file:line citations, three transport options with a recommendation (reuse the existing JSON contract), dependencies D1–D6, risks R1–R8, **nine open Product Owner decisions U-D1…U-D9**, the twelve negative paths N1–N12, the proposed test set and acceptance criteria AC-47-01…AC-47-12 |

**The decision applied.** PO-D1 has been decided by the Product Owner: **Option C**. Browser-based voice-pack
upload is a separate work package (**MP-47**) and is **not** part of MP-04. Recorded additively as **§7** of
`decisions/AMSDP_Owner_Decisions_26_November_2026_V1.0.md`, which preserves §1–§6 verbatim (6,305 → **11,482**
bytes; the §5 cross-reference from Revision 51 is untouched).

**MP-04 is unchanged in scope.** The exclusion of a browser upload form is now the Product Owner's confirmed scope
rather than a declared deviation: the implementation report gained **§12 Amendment A-1** (plus pointers in §2.1,
§9.3, §10), so a reader arriving at any of them cannot mistake PO-D1 for open. The report's findings, evidence and
status labels are unchanged — **MP-04 remains IMPLEMENTED · frontend TESTED · BUILD VERIFIED · not
browser-verified · not accepted**, and **MP-23 remains IMPLEMENTED · frontend TESTED · BUILD VERIFIED · backend
NOT EXECUTED · not accepted**. Neither package was widened, reopened or re-labelled.

**Files updated by this revision.**

| File | Change |
|---|---|
| `decisions/AMSDP_Owner_Decisions_26_November_2026_V1.0.md` | **+§7** (PO-D1 Option C, table + what it settles/does not settle), **+** one document-control row. §1–§6 preserved |
| `implementation/AMSDP_MP-23_MP-04_Implementation_Report_V1.1.md` | **+§12 Amendment A-1** and pointers in the header, §2.1, §9.3, §10. 38,044 → **43,389** bytes; no finding rewritten |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **+§13** (decision applied, MP-47 row, identifier justification, MP-04 position, what MP-47 needs) **+** a 2026-11-26 change-log row. §1–§12 preserved |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision; the `decisions/` row and the `implementation/` V1.1 row re-sized and re-described |

**Identifier choice.** **MP-47** is the next free identifier: `MP-01…MP-46` are all in issue (highest MP-46 in the
register and the V1.1 roadmap) and no occurrence of `MP-47`/`MP-48`/`MP-49`/`MP-5x` exists in `docs/`, `backend/`
or `ai_factory/docs/`.

**Counts.** The tree now holds **165** `.md` files under `docs/` (164 before this revision). This index grew from
**242,541** to about **247,300** bytes; the exact byte count is a property of the file and changes with every edit,
including this sentence, so it is deliberately given as approximate here.

**What this revision deliberately does not claim.**

1. **MP-47 is not implemented, not specified in detail, not tested and not accepted.** It is **PROPOSED**: a scope
   proposal awaiting nine owner decisions (U-D1…U-D9), a specification and an implementation authorisation. PO-D1
   authorises the *package*, not a build.
2. **No format, size limit, retention rule or storage policy was invented.** Every number in the MP-47 proposal is
   an existing constant cited by file and line (`voice_pack_policy.py:612`–`:619`, `:623`–`:625`); the open ones are
   listed as decisions, not answered.
3. **No backend test executed** and **nothing VERIFIED or ACCEPTED** — unchanged from Revision 51: no PostgreSQL on
   this host (`psycopg2.OperationalError … port 5433 … Connection refused`), no Docker, no listening stack, so no
   login token and no browser session. The suites were re-run only to show this documentation turn changed no
   behaviour (frontend **526 / 524 pass / 0 fail / 2 skipped**; `pytest --collect-only` **16 collected**).
4. **No code, schema, migration, seed, container, credential or configuration changed**; nothing was staged,
   committed, pushed, reseeded or deployed, and the owner's uncommitted `.clinerules` edit is untouched.

### Revision 53 — 2026-11-26 (authorised commit, push and Ubuntu handover)

**One new document registered, none moved, renamed or deleted**, so no migration-manifest entry is required
(`.clinerules` §11):

| File | Bytes | Read when |
|---|---:|---|
| `deployment/AMSDP_Hackathon_MVP_Push_and_Ubuntu_Verification_Handover_V1.0.md` | 43,147 | Before pulling the code tip `62b2fac` onto Ubuntu, before any `alembic upgrade`, and before judging any "new" screen — the commit/push record, the pre-commit review, the migration assessment (`c4d8e2a91f60` → `e1b7c4a9d236`), the Ubuntu commands and the browser checklist with the account each check needs |

**What was authorised and what it produced.** The Product Owner authorised committing and pushing the reviewed
authorised work to `hackathon-mvp`, and asked for a migration assessment, pull instructions and a verification
checklist. Two commits carry it:

| Commit | Files | Subject |
|---|---:|---|
| `31fcb458ddd8d8c9022d6d72e7cb3ccdac70b60c` | 36 | `feat: operational reports, durable tracking budget, display admin, denial marker` |
| `62b2facd670583d84712151210dc7de3fb94f647` | 9 | `docs: MP-23/MP-04 evidence, owner decisions, roadmap audit, MP-47 proposal` |

Pushed `fd4d365..62b2fac`; after a fresh `git fetch`, `HEAD` = `origin/hackathon-mvp` =
`62b2facd670583d84712151210dc7de3fb94f647`, **0 ahead / 0 behind**. Two **docs-only** record commits follow it
(`62b2fac..f41a6ac`, then the correction that keeps §7.2 of the handover from comparing against a fixed tip), so the
tip advances without any code changing: `31fcb45` stays the last commit that changes behaviour, and a pull is verified
by **ancestry** of `62b2fac`, not by a hardcoded tip. The only working-tree entry left is the owner's
own ` M .clinerules`, which was deliberately **not staged** — §11 read-only means read-and-cite, and the instruction
said to preserve it. Nothing else was excluded except ignored build/backup output (`frontend/.next`,
`frontend/.audio-originals-backup`).

**Review before staging.** Secret scan over all 46 candidate files: **no credential, token, key or database URL** —
the two hits were documentation prose *describing* an earlier scan. No `.env`, dump, backup, `__pycache__`, `.pyc`,
log or archive among the 45 committed paths. No `console.log`, `debugger`, `pdb`, absolute path or invented host in
any added line. Staging was **by explicit path**, never `git add -A`, and every file was attributed to a work package
first (handover report §2).

**Evidence, in this tree.** Frontend `npm test` → **526 tests / 524 pass / 0 fail / 2 skipped**; `npm run build` →
**✓**, with `/reports` (6.8 kB), `/queue-displays` (5.56 kB), `/queue-history` (2.7 kB) and `/voice-packs`
(7.91 kB) in the route table; backend `py_compile` on the 10 changed modules → **exit 0**, imports OK,
`pytest --collect-only` → **34 collected**. The backend tests were **not executed**: no reachable PostgreSQL, no
`psycopg`, no Docker on this host. That is stated in the commit message and in the report, not glossed.

**Migration position.** Ubuntu is reported at `c4d8e2a91f60`; the committed tree's head is **`e1b7c4a9d236`**
(computed with `ScriptDirectory`, single head). Three additive revisions stand between them —
`b2e5c7d91a04` → `d3f5a7b91c24` → `e1b7c4a9d236` — creating `schedule_blocks`, `queue_displays` +
`queue_display_doctors`, and `tracking_rate_buckets`; **no existing table, column or row is touched**. Demo data is
compatible; the new tables start empty, and the demo boards are **not** created by a migration.

**Files updated by this revision.**

| File | Change |
|---|---|
| `deployment/AMSDP_Hackathon_MVP_Push_and_Ubuntu_Verification_Handover_V1.0.md` | **new** — §1 tree inventory, §2 per-file attribution, §3 commits and push, §4 secret/artefact/debug review, §5 test and build evidence, §6 migration assessment, §7 Ubuntu commands, §8 browser checklist, §9 status summary, §10 what it does not claim, §11 blockers and owner decisions, §12 governance compliance |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **+§14** (commit/push record, migration position, status after the window) **+** a 2026-11-26 change-log row in §8. 95,549 → **100,563** bytes; §1–§13 preserved |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision; a new row under `deployment/` |

**Counts.** The tree now holds **166** `.md` files under `docs/` (165 before this revision). The exact byte count of
this index is a property of the file and changes with every edit, including this sentence, so it is given
approximately (~250 KB).

**What this revision deliberately does not claim.**

1. **No migration was executed** — not `upgrade`, not `downgrade`, not `--sql` rendering (this host has no `psycopg`).
   The chain was computed and the revision sources were read; **Ubuntu is the first live run**.
2. **No container was built, started or stopped**; no volume touched; no seed run; no demo row created, changed or
   deleted.
3. **Nothing is VERIFIED in a browser and nothing is ACCEPTED.** MP-04 and MP-23 keep their existing labels; MP-38 /
   MP-39 / MP-41 / MP-45 remain browser-unverified; MP-47 remains **PROPOSED** with U-D1…U-D9 open.
4. **No backend test was executed**, here or anywhere else in this window.
5. **`.clinerules` was not touched** — its owner edit is still uncommitted in the working tree, exactly as found.



### Revision 54 — 2026-11-27 (backend executed on a scratch database)

**No new document, none moved, renamed or deleted** — so no migration-manifest entry is required (`.clinerules`
§11). This revision registers the *state change* recorded in the register's new §15: the backend suites were
executed for the first time in this checkout.

**What was run, and where.** PostgreSQL 17 on `127.0.0.1:55432`, against an **empty database created for the
purpose** (`amsdp_verify_1127`), migrated **zero → head** (`alembic current` → `e1b7c4a9d236 (head)`,
`alembic heads` → one head). The developer database on the same server and the Ubuntu deployment were **not**
used, opened or migrated. Result: **`1061 passed, 0 failed in 541.58s (0:09:01)`** — no skips, no deselections,
no xfails. Repeated end-to-end on a **second pristine database** (`amsdp_verify_1127b`, created empty and migrated
zero → head): **`1061 passed, 0 failed in 542.27s`**, so the result does not depend on leftover rows.

**What the execution changed.** Five **test** defects were found and fixed; **no product file was modified**.
MP-23's backend moved from *NOT EXECUTED* to **TESTED** (16 passed), MP-39 to **TESTED** (13), MP-45 to
**TESTED** with a field-visibility assertion that is no longer vacuous, MP-46 to **TESTED** (8 + the
display-denial assertions), MP-25's durable budget to **TESTED** (5 + 17), and MP-35's demo seed was finally
**executed** (3 passed). The details, including the MP-25/`_RATE.clear()` contradiction that only a whole-suite
run exposes, are in the register §15.

**Files updated by this revision.**

| File | Change |
|---|---|
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **+§15** (environment, result, the five defects, per-task status delta, what is not claimed) **+** a 2026-11-27 change-log row in §8. 100,563 → **113,835** bytes; §1–§14 preserved |
| `backend/tests/test_operational_reports.py` | fixture fixes only (patient re-created in `clean`; `token` / `patient_id` supplied) |
| `backend/tests/test_display_admin.py` | code-addressed route (`ORG_CODE` / `BR_CODE`); MP-45 test seeded with a `called` + `waiting` entry and a non-vacuous presence assertion; `_purge()` in FK order |
| `backend/tests/test_tracking_tokens.py` | `_reset_tracking_budget()` + autouse fixture clear `_RATE` **and** the `pqt:%` rows; the limit itself unchanged |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision |

**Counts.** The tree still holds **166** `.md` files under `docs/` — this revision creates none.

**What this revision deliberately does not claim.**

1. **Nothing is VERIFIED and nothing is ACCEPTED.** A green suite is TESTED (§7); no browser session, no live API
   call against the deployment and no demo-data read happened.
2. **No CI ran** — nothing was committed or pushed, and `.clinerules` remains untouched.
3. **No frontend was run** in this window; its last recorded state (§14: 526 / 524 / 0 / 2) stands.
4. **No migration outside the scratch databases**; `amsdp_verify_1127` and `amsdp_verify_1127b` are disposable and
   are not the developer, demo or deployment database.
5. The five defects are **the ones the suites showed**, not a claim of exhaustiveness.

---

### Revision 55 — 2026-11-27 (audit resolution) — three documents registered, four register corrections applied

**Three documents registered**, none moved, renamed or deleted, so no migration-manifest entry is required
(`.clinerules` §11). One of them **creates the `testing/` folder** (an authorised §11 subfolder), which is
registered above as its own section.

| File | Bytes | Read when |
|---|---:|---|
| `audit/AMSDP_Backend_Execution_Audit_27Nov2026_V1.0.md` | 46,968 | **Before quoting, relying on, or accepting anything from the 27 November backend execution.** The independent audit of register §15 and of Revision 54: verdict **INDEPENDENT AUDIT PASSED WITH CONDITIONS**; the five test corrections assessed (four JUSTIFIED, one **JUSTIFIED WITH CONCERNS**); the execution evidence and its database binding; the migration, work-package and documentation audits; the **MP-46 / MD-19 capability discrepancy**; **F-01…F-12** with severity and a **resolution-status column**; **F-13** reported separately; actions A-1…A-7; the safety declaration |
| `testing/AMSDP_Backend_Execution_Evidence_27Nov2026_V1.0.md` | 21,344 | **Before quoting any figure from that execution.** 23 artefacts preserved and SHA-256-stamped, the two run summary lines bound to their databases, the collection count, the migration chain, claim-by-claim grading, the limitations (the engine is **PostgreSQL 16.4**) and custody rules |
| `decisions/AMSDP_MP-46_Denial_Capability_Decision_Request_V1.0.md` | 13,817 → **18,173** | **ANSWERED 2026-11-27 — PO-DEC-01: Option A (§11 of the document).** Read §11 before implementing MP-46's denial audit, or accepting MP-46. The MD-19 “capability” question: exact approved wording vs AC-21's row counts, what the code records, why no schema change is needed for the recommended option, options **A / B / C**, and the response line. Decision request only — it implements nothing |

**Register corrections applied (four, authorised, additive).**
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` — historical text preserved throughout, no status changed:

| Finding | Where | What changed |
|---|---|---|
| **F-01** | §15.1 (database row), §8 (change-log row) | The categorical “neither contacted, opened nor migrated” is replaced by what the evidence supports: neither database was **migrated or reseeded** and neither carried a whole-suite run, while three earlier `amsdp`-targeted dashboard invocations do exist with unestablished timing |
| **F-03** | §11, §13.3 | Additive status notes pointing to **§15** as the authoritative 27 November backend status; the earlier UNRUN / NOT EXECUTED / BLOCKED text is left as written |
| **F-05** | §15.3 (defect 3), §8 | Four call sites → **five**, with the five request lines named |
| **F-06** | §15.2 | `tests/test_multidisplay.py` added to MP-46's coverage description (throttled disabled-display audit, 100-probe zero-row rule, `405` verb refusal), **and** an audit note retaining the open MD-19 capability gap |

**Additive audit annotations** were also placed under §15.1 (engine version, second-database provenance, the
rate-limit fixture's blast radius) and §15.2 (the MD-19 capability gap). They qualify the text; they do not
rewrite it.

**Counts.** The tree now holds **169** `.md` files under `docs/` (166 at Revision 54 plus these three).

**Annex — the two sentences Revision 54 got wrong.** Revision 54's text stands as written; this annex is where
the audit's findings supersede it, pending authorisation to correct the original wording:

1. **“PostgreSQL 17 on `127.0.0.1:55432`” (audit F-13).** The server is **PostgreSQL 16.4** —
   `pgdata\PG_VERSION` = `16`, `pgsql\bin\pg_config.exe --version` = `PostgreSQL 16.4`, and `pg.log` line 1
   records `starting PostgreSQL 16.4` with no restart since 2026-11-24 10:59:53. Every result above stands;
   only the version claim does not. Correction requested (audit §13, A-2).
2. **“`amsdp_verify_1127b`, created empty and migrated zero → head” (audit F-08).** No retained artefact
   records that database's creation or migration. Read it as **a second green run on a separate scratch
   database**, which is what the evidence shows.

**What this revision deliberately does not claim.**

1. **Nothing is VERIFIED and nothing is ACCEPTED.** MP-46 in particular stays TESTED while the MD-19
   capability question is open with the Product Owner.
2. **No CI ran** — nothing was committed or pushed, and `.clinerules` remains untouched.
3. **No test, migration, database session or deployment occurred** while producing these three documents;
   the audit read artefacts and local files only.
4. **The evidence record is not a second artefact for the tests.** It describes the artefacts; reading it
   upgrades no status (§7).
5. **The audit did not re-run anything**, so it verifies the *record* of the execution, not a fresh execution.

<!-- Revision 55 added 2026-11-27 by the audit-resolution phase; Revisions 1–54 untouched. -->


---

### Revision 56 — 2026-11-27 (F-02 closed; MP-38 defect; backlog re-derived) — one document registered

**One document registered**, none moved, renamed or deleted, so no migration-manifest entry is
required (`.clinerules` §11).

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_MP-46_MP-38_Compliance_Implementation_Report_V1.0.md` | 31,313 → **36,035** | **§13 and §14 added 2026-11-27 (PO-DEC-01; RO-01).** **Before quoting MP-46's or MP-38's status, or reusing any roadmap status table.** Closes audit **F-02** (the MD-19 `capability` field, now recorded on both denial call sites); reports **MP-38-D1**, a `ReferenceError` that blanked every non-branch public display including the seeded `cardio` board; adds the first backend tests for **MP-24**; and publishes the **re-derived 47-item backlog** (§8) showing the 26 November audit's multi-display matrix is stale in six rows |

**Register.** §16 appended to `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (dated window
record); §1–§15 left exactly as written.

**What this revision deliberately does not claim.**

1. **Nothing became VERIFIED and nothing is ACCEPTED.** MP-46, MP-38 and MP-24 move to TESTED only:
   no browser, no live stack, no second independent artefact.
2. **No CI ran** — nothing was committed or pushed.
3. **One scratch database was created for the work** (`amsdp_verify_1128`, migrated zero → head);
   no other database was read, written or migrated, and nothing on Ubuntu was touched.
4. **The report's "carried" rows are recorded, not re-proven** — they were confirmed present by
   targeted search and their tests ran green, but their requirements were not re-read line by line.
5. **Audit finding F-13 is not corrected here.** The server was observed reporting **PostgreSQL
   16.4**; the four documentation places that still say "17" remain behind their own authorisation.

**Counts.** The tree now holds **170** `.md` files under `docs/` (169 at Revision 55 plus this
report).

---

### Revision 57 — 2026-11-27 (PO-DEC-01 answered; the OA-2 documentation package)

**Authority.** Product Owner response to the consolidated decision pack, 2026-11-27: **PO-DEC-01** (Option A —
persist the MD-19 capability field), **OA-2** (documentation-only corrections, itemised), **T-1** (investigate the
frontend CI failure read-only) and **OPC-1…OPC-4** (interpretation confirmations). **Not granted:** OA-1 and
OA-3…OA-8; MP-47 deferred; O-1 not authorised. This revision registers one document and records the edits the
authorisation names. **No code, test, migration, database, deployment or configuration changed**, and nothing was
staged, committed, pushed or reseeded.

**One new document registered**, none moved, renamed or deleted — so **no migration-manifest entry is required**
(`.clinerules` §11):

| File | Bytes | Read when |
|---|---:|---|
| `audit/AMSDP_Reconciliation_Findings_RO-01_to_RO-10_V1.0.md` | 21,311 | **Before acting on any RO-01…RO-10 reference, and before treating the 27 November reports as accurate about MP-24's coverage, the MP-30/MP-33/MP-34 labels or the backlog tally.** It carries the ten findings with primary-source citations, the **three identifiers that could not be recovered** (RO-06, RO-09, RO-10 — recorded as such, not invented), and §4's complete list of every edit this package made |

**The decision.** **PO-DEC-01 — MD-19 / MP-46 / F-02: Option A, persist the capability field.** The field is
required; `after.capability = "queue.display.manage"` on both denial paths is **approved**; no specification
amendment and no code change follow. Recorded in `decisions/AMSDP_MP-46_Denial_Capability_Decision_Request_V1.0.md`
**§11**, register **§17.1** and report **§13**. **MP-46 stays TESTED** — still not VERIFIED, not ACCEPTED — and the
pre-answer sequence is preserved as **RO-02** rather than erased.

**Files updated by this revision.** (No file's purpose or status label was silently changed; historical revision
text above is preserved.)

| File | Change | Bytes |
|---|---|---:|
| `decisions/AMSDP_MP-46_Denial_Capability_Decision_Request_V1.0.md` | **+§11** (the answer, what it settles and does not) and one header status row | 13,817 → **18,173** |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **+§17** (§17.1 decision, §17.2 statuses and the corrected 48-row tally, §17.3 interpretations incl. QUE-005 and MD-19 caller/target, §17.4 corrections and the count convention, §17.5 open items, §17.6 the CI diagnosis); **+** a §13.3 *Reconciled* annotation; **F-13 ×3** and **F-08 ×1** corrected in place; the §16.2 MP-24 cell corrected | 122,822 → **140,754** |
| `implementation/AMSDP_MP-46_MP-38_Compliance_Implementation_Report_V1.0.md` | **+§13** (PO-DEC-01 supersedes the "no decision required" reading) and **+§14** (the RO-01 correction) | 31,313 → **36,035** |
| `audit/AMSDP_Backend_Execution_Audit_27Nov2026_V1.0.md` | **+** a post-audit annotation: A-1 answered, A-2 executed, F-08 resolved as a documentation act, every other finding untouched | 46,968 → **49,655** |
| `audit/AMSDP_Reconciliation_Findings_RO-01_to_RO-10_V1.0.md` | **created** | **21,311** |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision, plus the three rows re-sized above | grows |

**The count convention, restated (RO-07).** Every revision of this index closes with a **Counts** line giving the
**verified on-disk** total of `*.md` files under `docs/`, reconciled with the previous revision — so the whole
chain can be audited by reading it. The chain breaks at exactly one point: Revision 50 closes at **163**
(`:2177`), **Revision 51 (`:2191`) registers one document but publishes no Counts line**, and Revision 52
(`:2280`) then opens from an unpublished **164**. Revisions 51 and 52 are **not rewritten** — the break is
recorded here instead. From Revision 52 onward the chain is consistent and its closing figure matched the tree.

**Counts.** The tree now holds **171** `.md` files under `docs/` — **counted**
(`Get-ChildItem docs -Recurse -Filter *.md -File`), not carried forward: **170** at Revision 56 plus this one. The
register grew from 122,822 to **140,754** bytes and this index from 265,257 to about **271,028** bytes; the index's own size is a
property of the file and changes with every edit, so it is deliberately not asserted as exact.

**What this revision does not claim.**

1. **No CI run was observed.** The recorded frontend failure's cause is **absent from the committed page** — the
   three assertions it turned on now match `frontend/pages/patients.js` **at HEAD `71226e8`** — but that is
   source inspection, not a green run. `gh` is not installed here and OA-1 was not granted, so **no green run is
   claimed for the current tree** (register §17.6).
2. **Nothing was promoted.** MP-46 stays TESTED, MP-24 stays TESTED, MP-34 is **awaiting acceptance**, MP-30 is
   **BLOCKED on live evidence**, MP-33 is **BLOCKED on OA-1**. No item is VERIFIED or ACCEPTED.
3. **RO-06, RO-09 and RO-10 are unrecoverable**, and are recorded as unrecoverable rather than reconstructed.
4. **No test, migration, database session or deployment occurred** while producing this revision.
5. **The MD-19 caller/target interpretation is an interpretation**, not an amendment: the approved specification
   was not edited, and the 404 path stays non-disclosing.

<!-- Revision 57 added 2026-11-27; Revisions 1–56 untouched except the three rows re-sized above, each marked
     with its original figure. -->


### Revision 58 — 2026-11-27 (implementation resumed: D-3 closed, MP-04 backend executed, OPC-3 aligned)

**Authority.** The Product Owner's 2026-11-27 instruction to resume approved, unblocked implementation
autonomously. **OA-1 was not granted**; nothing was staged, committed or pushed. Unlike Revision 57 this
revision is **not** documentation-only: it registers **one new implementation report** and records that
**three source files changed** — one product file and two test files.

**One new document registered**, none moved, renamed or deleted — so **no migration-manifest entry is
required** (`.clinerules` §11):

| File | Bytes | Read when |
|---|---:|---|
| `implementation/AMSDP_D3_Fixture_and_MP-46_OPC3_Target_Id_Implementation_Report_V1.0.md` | 20,463 | **Before citing D-3 as open, before describing MP-04's backend as unexecuted, and before quoting the non-disclosing 404's audit fields.** It carries the reproduction of D-3 (`71 passed, 4 errors`, FK on `other-org-999`), the test-only fix and its twice-run green (`75 passed`), MP-04's first-ever backend execution (`25 passed`), the OPC-3 `target_id` finding and fix with its observed negative control, the whole-tree run (`1069 passed, 0 failed in 548.80s`) and §6's correction of register §17.5 item 1 |

**Files updated by this revision.**

| File | Change | Bytes |
|---|---|---:|
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **+§18** (§18.1 work executed, §18.2 the §17.5 item 1 correction, §18.3 statuses, §18.4 what it does not claim) | 140,754 → **145,610** |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision | grows |

**Correction carried by this revision (register §18.2).** §17.5 item 1's claim that *"no test asserts the
capability field"* is **true of HEAD `71226e8` and false of the working tree**: `tests/test_display_admin.py`
asserts it on both denial paths (`:192`, `:272`), added in the §16.2 window and uncommitted. The historical
text is preserved; the correction is additive, exactly as §17 corrected §16.

**Counts.** The tree now holds **172** `.md` files under `docs/` — **counted**
(`Get-ChildItem docs -Recurse -Filter *.md -File`), not carried forward: **171** at Revision 57 plus this
report. The register grew from 140,754 to **145,610** bytes; this index's own size is a property of the file
and changes with every edit, so it is deliberately not asserted as exact.
**What this revision does not claim.**

1. **No CI run was observed** and none is claimed. `gh` is not installed here, OA-1 was not granted, and no
   workflow ran — MP-33 stays **BLOCKED on OA-1** (register §17.6, §18.4).
2. **Nothing was promoted.** D-3 stops being a defect, MP-04 gains its backend half, MP-46 gains an
   assertion — but **no item is VERIFIED or ACCEPTED**: a green suite on a disposable database is TESTED.
3. **The developer database and the deployment were not touched.** Only `amsdp_verify_1129`, created empty
   in this window, was migrated.
4. **§17.5 item 1's text is not rewritten.** The correction is additive (register §18.2); the stale claim
   stays readable with its correction beside it.
5. **The capability-removal gap closes only on commit.** Until OA-1 is granted, HEAD `71226e8` still lacks
   the assertion that would catch it.



<!-- Revision 58 added 2026-11-27; Revisions 1–57 untouched. This is the first revision since 52 that
     registers an implementation report describing real source changes under it. -->


### Revision 59 — 2026-11-27 (controlled reconciliation: T-10 found and fixed; the database deviation recorded)

**Authority.** The Product Owner's controlled next phase of 2026-11-27 (parts A–E): reconcile the third
window's delivery, record the database deviation accurately, implement genuinely unblocked local work, and
plan the remaining verification. **No database was opened** in this window; **OA-1 was not granted**, so
nothing was staged, committed or pushed and `HEAD` is still `71226e8`.

**Two new documents registered**, none moved, renamed or deleted — so **no migration-manifest entry is
required** (`.clinerules` §11):

| File | Bytes | Read when |
|---|---:|---|
| `audit/AMSDP_Database_Authorisation_Deviation_27Nov2026_V1.0.md` | 12,135 | **Before describing the third window's test evidence, and before treating a disposable database as authorised.** It records the creation and migration of `amsdp_verify_1129` as a **scope deviation**, with the command transcript (history 11232–11319), the retained log's SHA-256, the claim-by-claim classification (CONFIRMED / REPORT-ONLY / NOT SUPPORTED / CONTRADICTED) and the disposition of the database |
| `plan/AMSDP_Remaining_Verification_Plan_V1.0.md` | 10,384 | **Before promising any remaining package.** Per package: acceptance criteria, evidence held, evidence missing, environment, the owner permission required, and the next concrete action — MP-33 first, then MP-04, MP-46, the multi-display band and T-10 |

**Files updated by this revision.**

| File | Change | Bytes |
|---|---|---:|
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **+§19** (§19.1 reconciliation of the third window's diff and denial paths, §19.2 the deviation, §19.3 finding **T-10**, §19.4 the 1,069 reconciliation, §19.5 MP-04 backend ≠ feature verification, §19.6 two corrections, §19.7 statuses, §19.8 limits) | 145,610 → **160,153** |
| `implementation/AMSDP_D3_Fixture_and_MP-46_OPC3_Target_Id_Implementation_Report_V1.0.md` | **+§11** (§11.1 correction of §5's unsupported claim, §11.2 T-10, §11.3 the deviation, §11.4 housekeeping) | 20,463 → **23,580** |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision | grows |

**Source files changed this window — test-only, no product code, no schema change.** Seven test modules,
all removing **import-time database writes** (**T-10**): `tests/test_security.py`, `tests/test_dashboard.py`,
`tests/test_dqds.py`, `tests/test_patient_age.py`, `tests/test_tracking_tokens.py`,
`queuing/tests/test_queue.py`, `identity/tests/test_identity.py`. Each import-time seed or token mint is now a
module-scoped `autouse` fixture; no test body changed. **Verified without a database:** `pytest
--collect-only -q` went from **836 collected / 7 refused-connection errors** to **1,069 collected in 1.81 s
with 0 errors and zero connection attempts**, and the collected set differs from the retained 1,061-id
collection by **exactly the eight `tests/test_queue_history.py` ids, with nothing removed**.

**Two corrections carried by this revision, both additive.**

1. **Revision 58's item 3** — *"The developer database and the deployment were not touched. Only
   `amsdp_verify_1129`, created empty in this window, was migrated."* Every clause is factually accurate and
   stays, but it treated the migration as routine. It was a database operation performed without the
   authorisation the standing instruction required. The deviation record and register §19.2 supply the
   missing half.
2. **The third window's report §5** — the claim that the whole-tree run was *"the first … in which the
   identity module contributes 75 passing tests instead of 71 passing plus 4 setup errors"* is
   **unsupported**: all three retained whole-tree logs (14:34, 14:55, 17:09) report **zero errors**,
   including the pre-fix 14:34 run, because `tests/test_security.py` seeded `other-org-999` **at import**.
   The `71 passed, 4 errors` was a **focused** `identity/tests` run. Register §19.4/§19.6 and report §11.1.

**Counts.** The tree now holds **174** `.md` files under `docs/` — **counted**
(`Get-ChildItem docs -Recurse -Filter *.md -File`), not carried forward: **172** at Revision 58 plus the two
documents above. The register grew 145,610 → **160,153** bytes; the report 20,463 → **23,580**. This index's
own size is a property of the file and changes with every edit, so it is not asserted as exact.

**What this revision does not claim.**

1. **No new test evidence from a database.** The T-10 fixtures have never executed; that run needs an
   authorised database and is the first item of the verification plan §5.
2. **No VERIFIED, no ACCEPTED.** No browser, no live request, no CI run, no deployment contact. MP-33 stays
   **BLOCKED on OA-1**.
3. **No capability-removal negative control.** It needs a database; the plan §3 carries the exact command.
4. **No promotion.** D-3 stays **CLOSED as a defect**; T-10 is **IMPLEMENTED**; MP-04 stays **PARTIAL**;
   MP-46 stays **TESTED**.
5. **No normalisation of the deviation.** Recording it is not authorising it, and the database is left in
   place rather than dropped without permission.

<!-- Revision 59 added 2026-11-27; Revisions 1–58 untouched. First revision to register an audit record that
     reports a breach of the boundary rather than an outcome. -->





### Revision 60 — 2026-11-27 (verification prepared for authorisation; collection purity guarded)

**Documents registered (3 new; none moved, renamed or rewritten).**

| Path | Bytes | What it is |
|---|---:|---|
| `docs/plan/AMSDP_OA1_Commit_Manifest_Proposal_V1.0.md` | 22,426 | The OA-1 request: 28 paths in four proposed commits, exact `git add` lines, messages, dependency order, exclusions, per-commit verification, approval scope. **Nothing staged** |
| `docs/testing/AMSDP_T10_Disposable_Database_Execution_Plan_V1.0.md` | 22,933 | The OA-3 request for that subject: two new empty databases (`amsdp_t10_a_1127`, `amsdp_t10_b_1127`) on `127.0.0.1:55432`, guard script that fails closed, exact create/migrate/test commands, Run A (whole suite) and Run B (capability-removal mutation with byte-identical restore), duration, data written, cleanup, five isolation mechanisms, log/hash retention |
| `docs/testing/AMSDP_OA8_B2_Local_Stack_Verification_Plan_V1.0.md` | 18,745 | The OA-8 / B-2 request: demo-overlay stack and its ports, accounts referenced from the owner-controlled credentials document (never quoted), per-package browser walkthroughs for MP-04, MP-46/OPC-3 and the display band, three-part evidence rule, display matrix, cleanup, live-system risks |

**Source change registered (1 new module; no product code touched).**

`backend/tests/test_collection_purity.py` (5,167 B) — two tests that point the suite at an unreachable sentinel
DSN and require collection to succeed anyway, plus a control that the sentinel is unreachable. It encodes
T-10's invariant **without a database**, which is why it could be executed in this window: **2 passed** (E-1),
and it **failed as designed** when an import-time write was reintroduced and then removed (E-2, E-3). Suite
count **1,069 → 1,071**; the +2 is named, not silent.

**Register §20 appended** (`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`, 160,153 → **164,946**
bytes) recording this window's three plans, the guard, the evidence ids, the reconciliation of the instruction
against the tree, and the unchanged statuses. §1–§19 are untouched.

**Two corrections of fact, recorded rather than smoothed over.**

1. **The manifest covers 28 paths, not 24.** Twenty-four existed at the start of the window; this window added
   the guard and the three documents. `git status --porcelain` prints **26 lines** because the wholly-untracked
   `docs/testing/` directory collapses its three files into one line — a display artefact, now stated so the
   next reader does not read a lost file into it.
2. **"The five earlier test corrections" does not correspond to a boundary in the tree.** The diffs decompose
   into **six** pure T-10 modules, **one** unrelated earlier correction (`tests/test_operational_reports.py`),
   **one** file carrying two deliverables (`identity/tests/test_identity.py`), and **two** new test modules.
   Manifest §4.1 tabulates it; the mismatch is an **open item** for the owner, not a shape to be invented.

**Counts.** The tree now holds **177** `.md` files under `docs/` — counted
(`Get-ChildItem docs -Recurse -Filter *.md -File`), **174** at Revision 59 plus these three. This index's own
size is a property of the file and changes with every edit, so it is still not asserted as exact.

**What this revision does not claim.**

1. **No new test evidence from a database.** No connection was attempted in this window, refused or otherwise;
   the T-10 fixtures still have never executed. Run A of the T-10 plan is the first item that would change that.
2. **No VERIFIED, no ACCEPTED.** MP-04 stays **PARTIAL**; MP-46 and the display band stay **TESTED**; T-10 stays
   **IMPLEMENTED** with collection-level coverage only; D-3 stays **CLOSED as a defect**; MP-33 stays
   **BLOCKED on OA-1**.
3. **No capability-removal control.** It is planned in detail (Run B) and has not run.
4. **No staging, commit, push, migration, container, browser, CI or O-1 contact.** `HEAD` is still `71226e8`;
   `git diff --cached` is empty; `displays.py` was not touched.
5. **No approval implied.** All three documents are requests; granting one does not grant the others.

<!-- Revision 60 added 2026-11-27; Revisions 1–59 untouched. First revision whose new document set is entirely
     requests for permission, with the only executed artefact being a test that needs no database. -->

---

### Revision 61 — 2026-11-27 (OA-1 sequence made executable: five corrections mapped, two mixed files split by hunk, no staging)

The owner answered Revision 60's three requests: **commit preparation only**; the **five corrections named**;
`.clinerules` excluded entirely; **no push**; the T‑10 database work and the OA‑8/B‑2 browser work to be presented
for review before execution, with **no drop** of the two proposed T‑10 databases.

**One document registered**

| Path | Size | Purpose |
|---|---|---|
| `docs/plan/AMSDP_OA1_Commit_Manifest_Final_V1.0.md` | 21,712 B / 414 lines | §3 maps the five corrections to file + hunk + diff lines; §4 shows why file-level `git add` cannot separate them and documents the splitter; §5/§6 the two candidate sequences with exact commands; §12 the only copy of the five commit messages; §11 the approval block. Size measured after the document's own final edit |

**Amendments (three; §1–§n of each preserved byte-for-byte, addenda appended)**

| Document | Addendum | Effect |
|---|---|---|
| `docs/plan/AMSDP_OA1_Commit_Manifest_Proposal_V1.0.md` | §11 | Records the owner's five named corrections — **closing Revision 59's "five corrections do not match a diff boundary" open item** — and that the final manifest supersedes its §7 sequence. Proposal now 23,786 B / 331 lines |
| `docs/testing/AMSDP_T10_Disposable_Database_Execution_Plan_V1.0.md` | §15 | **`DROP DATABASE` withdrawn**: both databases are retained by owner decision; `amsdp_verify_1129` still excluded by name. Plan now 24,457 B / 414 lines |
| `docs/testing/AMSDP_OA8_B2_Local_Stack_Verification_Plan_V1.0.md` | §14 | Demo overlay accepted as the preferred proposed approach; execution not authorised; no `amsdp`, no Ubuntu, no O‑1. Plan now 19,489 B / 259 lines |

`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` gains **§21** (160,153 → **167,272 B**, §1–§20 intact).

**Why hunk-level staging was needed.** The owner's five corrections are not a file boundary: #3/#4 share
`test_display_admin.py` with the MP‑46 assertions, and #5 shares `test_tracking_tokens.py` with the T‑10 refactor.
The splitter (`E:\Temp\amsdp_hunkstage.py`) reads `git diff` and emits a subset patch; four sub-patches were
validated **against a throwaway `GIT_INDEX_FILE`**, never the repository index:

| Id | Check | Result |
|---|---|---|
| V‑1 | display_admin H5,H7 (product) | applicable; 19/0, 2 hunks |
| V‑2 | display_admin H1–H4,H6,H8–H10 (corrections) | applicable; 50/6, 8 hunks |
| V‑3 | p2 then p1, in the proposed order | still applicable; **union 69/6, 10 hunks = the file's full diff** |
| V‑4 | tracking_tokens H1,H2,H5–H7 then H3,H4 | still applicable; **union 60/10, 7 hunks = the file's full diff** |
| V‑5 | repository index afterwards | empty; temp index deleted |

**Counts.** 178 `.md` files under `docs/` (177 + 1). Working tree: **29 paths** (15 tracked-modified + 14
untracked); `git status --porcelain` prints **27 lines** because `docs/testing/` is wholly untracked de novo.

**Non-claims**

1. **Nothing staged, committed or pushed.** `HEAD` is still `71226e8`; `git diff --cached` is empty; `.clinerules`
   untouched; `displays.py` uncommitted.
2. **No per-commit test run.** No retained log isolates the five corrections or the MP‑46 assertions as their own
   run; Run A of the T‑10 plan is what would change that. The final manifest says so in its §7.
3. **No database, container, browser, migration or O‑1 contact.** Zero.
4. **No promotion.** MP‑04 **PARTIAL**, MP‑46 **TESTED**, display band **TESTED**, T‑10 **IMPLEMENTED**
   (collection-level only), D‑3 **CLOSED as a defect**, MP‑33 **BLOCKED on OA‑1** — all as Revision 60 left them.
5. **No approval implied.** The final manifest is a request; sequence A vs B is still the owner's choice.

<!-- Revision 61 added 2026-11-27; Revisions 1–60 untouched. First revision whose central claim is that a staging
     mechanism works, proved without staging anything. -->

---

### Revision 62 — 2026-11-28 (OA-1 executed as five commits; T-10 Run A run and **not green**; OA-8/B-2 blocked by a host with no container runtime)

The owner granted, in one message: **Sequence A** (five commits), local staging and commit authorisation with `.clinerules`
excluded and an explicit docs allowlist, approval of the hunk-splitting method, **OA‑3** T‑10 execution on two named
disposable databases only, and **OA‑8/B‑2** for the isolated `amsdp_demo` overlay. Push was explicitly **not** authorised.

**One document registered**

| Path | Size | Purpose |
|---|---|---|
| `docs/implementation/AMSDP_OA1_Commit_and_T10_Execution_Report_V1.0.md` | 18,645 B / 326 lines | The five commit hashes with per-commit gate results; T‑10 target establishment; Run A outcome and diagnosis (F‑03); Run B mutation/restore cycle with SHA‑256 evidence; OA‑8/B‑2 blockage; deviations; unchanged status ledger |

**What changed in the repository — measured, not asserted**

| Fact | Value |
|---|---|
| `HEAD` | `32ae59a4f42ddbf9dc70d5515d20965e9f3ef16f` (was `71226e8`) |
| Commits added | 5 (`d721178`, `ffc3346`, `1f16882`, `c6886cf`, `32ae59a`) |
| Aggregate `71226e8..HEAD` | 28 files, 6,156 insertions, 69 deletions |
| Branch position | `ahead 5`, **not pushed** |
| Working tree after A‑5 | 1 path: ` M .clinerules` — excluded and untouched |

**What the T‑10 execution produced**

- Collection purity held on a real database: 0 collection errors, and the new guard test passed inside the full run.
- Run A: **37 failed, 1034 passed in 1183.72 s (19:43)** — inside the plan's 20‑minute bound, so no truncation applies.
- The failures are not ordering artefacts: the most-affected module reproduces its 14 failures when run alone.
- **Finding F‑03:** the affected fixtures seed organisations, branches and doctors but not the `doctor_branches` link the
  branch-scoped display query needs (`0` links for `dqds-doc-1/2` and `m5-doc`, against 14 elsewhere in the database).
  The long-lived developer database supplied those rows by accident; a pristine, migrated database does not.

**Counts.** The tree now holds **179** `.md` files under `docs/` — counted (`Get-ChildItem docs -Recurse -Filter *.md
-File`): **178** at Revision 61 plus this report. This index's own size still changes with every edit and is not asserted.

**What this revision does not claim.**

1. **Not a green suite.** Run A is recorded as failing, and T‑10 stays **IMPLEMENTED** with collection-level coverage only.
   Execution-level TESTED was not earned.
2. **No promotion of anything.** MP‑04 **PARTIAL**; MP‑46 and the display band **TESTED**; D‑3 **CLOSED** as a defect;
   MP‑33 still **BLOCKED on OA‑1** — the unblock is the owner's decision, not the agent's inference from the commits.
3. **No push, deploy or remote operation**, and no database dropped — both T‑10 databases are retained.
4. **No browser verification.** OA‑8/B‑2 did not execute: this host has no Docker CLI, no Docker Desktop and no Podman.
   No compose command, image pull, container action or browser was attempted.
5. **No contact with `amsdp_verify_1129`, the `amsdp` database on 55432, Ubuntu or O‑1.**
6. **This revision and the report are uncommitted.** Only the five authorised commits exist.

<!-- Revision 62 added 2026-11-28; Revisions 1–61 untouched. First revision where the central claim is a measured
     failure: the authorised execution ran, and its honest result is red. -->

---

### Revision 63 — 2026-11-28 (F-03 re-diagnosed as a fixture **day-basis** defect; the authorised `doctor_branches` remedy withdrawn on evidence before a single fixture was edited)

The owner answered Revision 62 with five decisions: **limited-scope F-03 remediation** (seed the required
`doctor_branches` relationships, follow existing patterns, preserve every security assertion, weaken nothing,
run the affected module first); **OA-8/B-2** on an alternate host, with **no Docker Desktop and no WSL**;
a **sixth, documentation-only commit** whose allowlist and staged-diff expectations are presented first;
**preserve the Run A log** and record the finding honestly; and **correct MP-33's blocker** while withholding
T-10's execution-level TESTED.

**Four documents registered**

| Path | Size | Purpose |
|---|---|---|
| `docs/implementation/AMSDP_F03_Fixture_Day_Basis_Investigation_V1.0.md` | 13,921 B / 244 lines | The one-variable experiment, the confirmed day-basis defect, the reclassification of `doctor_branches` as non-causal, attribution limits, and the D-6 scope-amendment request |
| `docs/deployment/AMSDP_OA8_B2_Alternate_Host_Request_V1.0.md` | 7,255 B / 158 lines | Services and ports, database isolation, credentials handling, network access, browser verification steps, cleanup, and decisions D-7…D-9 |
| `docs/testing/AMSDP_T10_Whole_Suite_Reexecution_Plan_V1.0.md` | 7,653 B / 154 lines | Run C: database-suitability determination, gates, command, 20-minute bound, stop conditions, status rules |
| `docs/plan/AMSDP_OA1_Report_Sixth_Commit_Manifest_V1.0.md` | this commit | The exact seven-path allowlist, exclusions, staged-diff expectations, proposed message and pre-commit assertions |

**What was measured, not asserted**

| Fact | Value |
|---|---|
| Run A log | unchanged: 25,833 B, `18F28BEA05F00A2C617B30A48A0DFF77E3C84EE13E062CE68F824A1051FE5A5E` |
| Independent re-runs on `amsdp_t10_a_1127` | **26 + 94 + 34 + 82 = 236 passed, 0 failed** — exactly the six modules that held Run A's 37 failures |
| Host clock vs facility clock during Run A | host `2026-11-27` (UTC+0) vs `operational_today` `2026-11-28` (`Asia/Dhaka`) |
| `doctor_branches` for `dqds-doc-1/2`, `m5-doc` after those green runs | still **`[]`** — the link is not what the failing paths required |
| Databases created / dropped / reset | **none**; `amsdp_t10_a_1127` and `amsdp_t10_b_1127` both retained at head `e1b7c4a9d236` |
| Fixtures edited | **none** — the authorised change was shown to be inert |
| Working tree | ` M .clinerules`, ` M ` this index, ` M ` the register, plus **five** uncommitted documents (the OA-1 report and these four) |

**Status corrections made** — MP-33 in four places (its blocker is now *push + an observable CI run*; the
commit half is discharged) and the §21 ledger's T-10 row (*execution attempted: NOT GREEN*). No other status
moved.

**Counts.** **183** `.md` files under `docs/` — counted (`Get-ChildItem docs -Recurse -Filter *.md -File`):
179 at Revision 62 plus these four. This index's own size is not asserted.

**What this revision does not claim.**

1. **F-03 is not closed.** Its confirmed half (F-03a) is diagnosed and **not** remediated; F-03b stays an open
   observation. Nothing was edited because the authorised remedy could not be verified to fix anything.
2. **Run A is still a failed run.** The re-runs explain it at a different clock; they do not convert it into a
   pass, and T-10 remains IMPLEMENTED with collection-level coverage only.
3. **No promotion.** MP-04 **PARTIAL**, MP-46 **TESTED**, display band **TESTED**, D-3 **CLOSED** as a defect,
   MP-33 **BLOCKED** on push and CI observation.
4. **No browser verification.** OA-8/B-2 remains blocked; API-only checks were not substituted for it.
5. **No database, container, push, deploy or O-1 contact.** `amsdp` and `amsdp_verify_1129` were never dialled.
6. **The sixth commit does not exist yet.** Its manifest is a request; only the five OA-1 commits are in
   history.

<!-- Revision 63 added 2026-11-28; Revisions 1–62 untouched. First revision that withdraws an owner-approved
     remedy before applying it, because the mechanism was measured to be inert. -->

### Revision 64 — 2026-11-28 (the Ubuntu demo host was reached and identified; the demo credentials verified; a **deployed-build** defect found on MP-38; MP-04 and MP-46 truthfully left PARTIAL/READY)

The owner asked for the running Ubuntu instance to be identified, working demo credentials produced, MP-38 / MP-04 /
MP-46 inspected for role-based browser verification, and the D-6 F-03 day-basis patch **presented but not applied**.
All four were done against `192.168.68.108` with read-only probes; **no container, database, migration, seed, account,
queue entry, commit or push** was created or changed.

**One document registered**

| Path | Size | Purpose |
|---|---|---|
| `docs/testing/AMSDP_Ubuntu_Demo_Browser_Verification_Report_V1.0.md` | 33,465 B / 421 lines | Host and service identification, the demo-database proof, credential verification, the MP-38 deployed-bundle defect, MP-04/MP-46 status, the D-6 patch proposal with two scope corrections, and decisions D-10 / D-6 / D-6a |

**What was measured, not asserted**

| Fact | Value |
|---|---|
| Running stack | this repository's compose stack: frontend `3100`, services `8110`–`8117`, Postgres `5433`; **`8000` is a PostgREST for an unrelated application**, not AMSDP |
| Database | the **demo** dataset: one organisation `demo-org-001` (`UPH-001`), seed display ids `demo-disp-br1-cardio` / `-main`, matching `backend/seed/seed_demo.py:154,168` |
| Demo accounts | **5 of 5** documented accounts return `200` with a token, both directly on `8110` and **through the `3100` proxy the browser uses**; `admin` **NOT TESTED** (password only in the host `.env`) |
| MP-38 on the running instance | **FAIL** — the served chunk calls `tr(...)` 4× with **0** definitions; the expression evaluated verbatim throws `ReferenceError: tr is not defined`. The deployed frontend predates commit `1f16882`; the fix is in source at HEAD and **not deployed** |
| Owner-supplied board URLs | malformed (org and branch inverted) → `404`; corrected form `/queue-display/UPH-001/BR-UPH-001?display=cardio` returns `200` |
| MP-04 | voice-pack library **empty** (`{"packs":[]}`), calling disabled, announcement config resolves to `builtin` with explicit `no_voice_pack` warnings — playback **NOT TESTED** |
| MP-46 | **0** `queue.display.denied` rows live; all 78 `request.denied` rows are the generic `http_request` marker with no capability → domain row **never produced** on this instance |
| Audit rows my probes wrote | **one**, disclosed by timestamp (`request.denied`, `422`, `GET /api/v1/queue`) |
| F-03 D-6 proposal corrections | `test_sequence4` only imports `TODAY` from `test_sequence3` (`:25`); `test_facility_doctor:934` uses `datetime.now().weekday()`, not `date.today()` |

**Counts.** **184** `.md` files under `docs/` — counted (`Get-ChildItem docs -Recurse -Filter *.md -File`): 183 at
Revision 63 plus this one.

**What this revision does not claim.**

1. **No browser verification.** No browser and no automation framework exist in this session; screenshots, DevTools
   captures and rendered-DOM assertions were **not** produced, and API calls were not substituted for them.
2. **No promotion.** MP-04 stays **PARTIAL**, MP-46 stays **TESTED**, the display band stays **TESTED**; the
   credentials are verified, the boards are not.
3. **MP-38 is not "fixed".** It is fixed **in source** and **failing on the running host**; the report states that
   split rather than resolving it in the product's favour.
4. **D-6 has not been applied.** Not one file under `backend/` was edited; the patch, its guard, its test plan and
   the run that would actually prove it are proposed only.
5. **No database, container, push or deploy.** `amsdp`, `amsdp_t10_a_1127` and `amsdp_verify_1129` were never
   dialled; Run A is untouched; no sixth commit exists.

<!-- Revision 64 added 2026-11-28; Revisions 1–63 untouched. First revision that finds a product fix already in
     source but absent from the running deployment, and reports it as a deployment finding rather than a code one. -->

### Revision 65 — 2026-11-28 (a read-only audit of every remaining register item, MP-01 → MP-47, with grades, gaps and a prioritised plan)

The owner asked for a consolidated audit of what remains, graded against the register and the tree rather than
against intent, with MP-11 (numbering modes) and MP-12 (printable staff tokens) treated in their own sections. The
audit was **static**: source reads plus a published search set. **No product file was edited, no service started, no
test executed, no database dialled, no browser used, nothing committed.**

**One document registered**

| Path | Size | Purpose |
|---|---|---|
| `docs/implementation/AMSDP_Remaining_Features_Audit_and_Implementation_Roadmap_V1.0.md` | 74,121 B / 826 lines | The 48-item matrix (MP-01…MP-46, MP-02b, MP-47), the count reconciliation against the register's own tally, MP-11/MP-12 deep dives, six unregistered gaps, missing surfaces by kind, a five-wave implementation order with five work packages, the owner-decision register, risks and method limits |

**What the audit concludes, stated as findings not promotions**

| Finding | Consequence |
|---|---|
| **28 TESTED, 3 PARTIAL, 6 BLOCKED, 1 IMPLEMENTED-awaiting, 4 SEQUENCED, 5 DEFERRED, 1 PROPOSED, 0 ACCEPTED** | the programme's constraint is acceptance and verification, not code volume |
| **10 items have no code at all** (and 1 only partially) | 8 of the 10 are *process* items — plans, approvals, scope documents — not features |
| **Three TESTED capabilities are API-only** (MP-10, MP-16, MP-17) | tested but unreachable by a human; a settings screen is cheaper than a new feature |
| **No export of any kind** | `\bcsv\b` 0, `StreamingResponse` 0, `application/vnd` 0 across the 178-file scope |
| **MP-39's display screen exists; MP-10/16/17's do not** | the gap is accidental, not architectural |
| **The Bangla name dataset's licence is unresolved** (`dataset.js:23`) | a product/legal decision that no register item carries |
| **The audit's own inputs are uncommitted** (3 modified + 7 untracked) | the register state it reasons about is not in `origin/hackathon-mvp` |

**Counts.** **185** `.md` files under `docs/` — counted (`Get-ChildItem docs -Recurse -Filter *.md -File`): 184 at
Revision 64 plus this one.

**What this revision does not claim.**

1. **Nothing was executed.** No test run, no service, no database, no browser. Every grade is inherited and quoted
   with its run and count; none was re-earned here.
2. **No promotion.** Not one item moved up a band. `ACCEPTED` remains **zero**.
3. **It is analysis, not verification.** By the project's own evidence standard a single document cannot verify
   anything; §14 states this limit explicitly.
4. **No product change.** No file under `backend/`, `frontend/`, `db/`, `tests/` or `docker-compose.yml` was touched.

<!-- Revision 65 added 2026-11-28; Revisions 1–64 untouched. First revision that grades the whole remaining register
     in one place and reports that the binding constraint is acceptance, not implementation. -->

### Revision 66 — 2026-11-28 (Wave 1 begins: the 90-day synthetic scenario, its generator and its runbook — code, not another audit)

The owner's instruction for this window was "execute the programme, do not produce
another audit". This revision therefore registers the **first implementation package**
of the Master Implementation Programme: WP-01, covering Wave 0 baseline evidence plus
**W1.1** (scenario specification) and **W1.2** (repeatable generator). **W1.3 is not
started.**

**Two documents registered, and one new docs subfolder**

| Path | Size | Purpose |
|---|---|---|
| `docs/implementation/AMSDP_Wave1_Synthetic_90_Day_Dataset_Implementation_Report_V1.0.md` | 27,158 B / 288 lines | Baseline (branch, HEAD, tree, toolchain, DB/docker reality), what was built, the item-by-item W1.1/W1.2 acceptance mapping with grades, the exact commands and their results, four findings, five limitations, two assumptions, and the governance/skill compliance section |
| `docs/operations/AMSDP_Synthetic_Scenario_Runbook_V1.0.md` | 12,459 B / 222 lines | Operator runbook for `backend/seed/synthetic_scenario.py`: the three modes with exact commands, the refusal rules, determinism, post-apply checks, troubleshooting and the recorded limitations |

**New subfolder.** `docs/operations/` did not exist in this checkout. It is one of the
subfolders `.clinerules` §11 names, so creating it is the sanctioned placement rather
than a new convention; the runbook is its first document.

**Code registered by this revision (no document, listed so the tree is traceable)**

| Path | Role |
|---|---|
| `backend/seed/scenario_spec.py` | The scenario specification: 3 organizations, 6 branches, 8 floors, 13 departments, 15 rooms, 14 doctors, 25 session patterns → 48 weekday sessions, the shift catalogue (morning 08:00–12:00, afternoon 14:00–18:00, evening **19:00–23:00**), status mixes, 25 % cancellation target, synthetic-identity rules |
| `backend/seed/scenario_plan.py` | The deterministic planner: `build_plan` / `summarise` / `validate_plan`. Pure — no database, no clock, no network |
| `backend/seed/synthetic_scenario.py` | The CLI and writer: `--plan` (dry run), `--apply --confirm-write` (additive, idempotent, scratch-only), `--validate` (read-only); preflight refuses production, remote hosts and non-disposable database names; every token from `allocate_daily_token` |
| `backend/tests/test_synthetic_scenario_plan.py` | **33 tests, no database** |
| `backend/tests/test_synthetic_scenario_writer.py` | **15 tests against an isolated SQLite scratch database** |

**What actually ran (and what did not)**

| Command | Result |
|---|---|
| `pytest tests/test_synthetic_scenario_plan.py -q` | **33 passed in 2.38 s** |
| `pytest tests/test_synthetic_scenario_writer.py -q` | **15 passed in 10.58 s** |
| the two above + `tests/test_collection_purity.py` | **50 passed in 19.61 s** |
| `python -m seed.synthetic_scenario --plan --anchor 2026-11-28` | 90 days; **5 800 appointments, 1 450 cancelled = 25.0 %**; 306 queue entries; 3 organizations / 6 branches / 14 doctors / 180 patients; shifts morning 906, afternoon 599, evening 4 295; anchor day 75 appointments and 42 queue entries across all six states |

**Not run:** anything against PostgreSQL, the Ubuntu demo host, a service or a browser.
This host has **no PostgreSQL (port 5433 unreachable) and no Docker CLI**, so the write
half was proven on an in-memory SQLite scratch database built from the product metadata —
and the report says so in four places rather than blurring it.

**Findings raised (F-W1-01 … F-W1-04)**

| ID | Finding |
|---|---|
| **F-W1-01** | `token_for()` derives the prefix from `doctor_id[:6]`, so doctors whose ids share six characters issue identical tokens on the same day (all synthetic ids start `scn-dr`). Per-(doctor, day) uniqueness — the product's real guarantee — holds; the risk is a shared display or a slip read out of context. This is what MP-11 / W3.4 exists to settle |
| **F-W1-02** | `seed_demo.py` formats tokens itself (`T-{doctor_id[-3:]}`) instead of calling the canonical allocator its own module documents. Not changed here — it would alter the deployed demo dataset |
| **F-W1-03** | `queue_entries.token` has no UNIQUE constraint; the guarantee is `queue_sequences` plus application discipline. The generator adds its own duplicate check as defence in depth |
| **F-W1-04** | SQLite emits `postgresql_where` unique indexes as plain UNIQUE, so the scratch harness had to degrade `uq_doctor_one_primary` during DDL only — precisely why PostgreSQL enforcement is listed as unproven |

**Counts.** **188** `.md` files under `docs/` — counted after this revision
(`Get-ChildItem docs -Recurse -Filter *.md -File`). Revision 65 recorded 185; the two
documents above account for two of the difference, and this revision does not claim to
explain the remainder.

**What this revision does not claim.**

1. **Nothing is VERIFIED and nothing is ACCEPTED.** W1.1 and W1.2 are IMPLEMENTED and
   TESTED; the grades are recorded per item, and the items that are only partly done
   (tenant-scoped *users*, display scopes) or not started (W1.3) stay unticked.
2. **No PostgreSQL apply.** The dataset has never been written to a real PostgreSQL
   database by this tool; that remains a separately authorised operator step.
3. **No schema change, no migration.** Models were read, not modified — so there was
   nothing for Alembic to carry.
4. **No commit, no push, no deploy, no service touched.** The Ubuntu demo database was
   not dialled, and the owner-modified `.clinerules` in the working tree was not edited
   or staged.

<!-- Revision 66 added 2026-11-28; Revisions 1–65 untouched. First revision that ships
     working code under the Master Implementation Programme instead of an assessment,
     and the first to record an implementation that could only be tested on SQLite. -->

### Revision 67 — 2026-11-28 (W1.1 closed and W1.3 delivered: 35 tenant-scoped accounts, 12 boards, 45 role/tenant tests; PostgreSQL recorded as BLOCKED)

**Task:** `AMSDP-W1.1-CLOSEOUT-W1.3-2026-11-28`. Revision 66 left two W1.1 items unticked
(tenant-scoped *users*, display scopes) and W1.3 unstarted. Both are now done, and the one
thing that could not be done is recorded as **BLOCKED** rather than blurred.

**Two documents registered (188 → 190 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `implementation/AMSDP_W1.1_Closeout_and_W1.3_Role_Coverage_Implementation_Report_V1.0.md` | **20 753 B / 283 lines** | What was built, why each design decision was made, the exact test evidence, the W1.1/W1.3 checklist mapping, governance compliance, and §7's **BLOCKED** record for PostgreSQL |
| `operations/AMSDP_Demo_Account_Operator_Guide_V1.0.md` | **9 268 B / 160 lines** | Credential-safe operator guide for the synthetic accounts — how to obtain a passphrase from the environment, the roster, the allow/deny matrix per role, rotation, and what must never be done. **Contains no secret**, by design |

**Updated in the same task (no new file, no rename, no migration):**
`docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` (the two W1.1 items and
all seven W1.3 items ticked with their evidence, plus a dated WP-02 status note that states the
Wave 1 exit is still open **only** for the PostgreSQL apply), and
`docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (new **WP-02** row; the WP-01 row is
left exactly as Revision 66 wrote it, because its numbers were true for its own window).

**What the code now does**

| Capability | Where |
|---|---|
| 35 accounts derived from the specification (not hand-listed) | `seed/scenario_plan.py::_staff_accounts` |
| 12 boards — `branch` / `department` / `doctors` / `room` × `bn`/`en`, with membership | `seed/scenario_plan.py::_queue_displays` |
| Plan-level validation of accounts, boards, membership, and a **credential scan** | `_validate_staff_and_displays`, `_scan_for_credentials`, `FORBIDDEN_PLAN_KEYS` |
| Passphrase resolved at write time, bcrypt only, `--skip-staff`, pre-write refusal | `seed/synthetic_scenario.py` (`password_resolver_from_env`, `_ensure_staff`, `--skip-staff`) |
| Plaintext-password detection on read-back | `validate_dataset` → `unsafe_password_hashes` |

**What actually ran**

| Command | Result |
|---|---|
| `pytest tests/test_synthetic_scenario_plan.py` | **49 passed** (Revision 66: 33) |
| `pytest tests/test_synthetic_scenario_writer.py` | **23 passed** (Revision 66: 15) |
| `pytest tests/test_role_coverage.py` | **45 passed** — new |
| the three above + `tests/test_collection_purity.py` | **`119 passed in 35.01 s`** |
| `python -m seed.synthetic_scenario --plan --anchor 2026-11-28` | 90 days; 5 800 appointments, 1 450 cancelled = **25.00 %**; 306 queue entries; **35 staff accounts** (org_admin 3 / branch_admin 6 / receptionist 6 / assistant 6 / doctor 14), **20** assignments, **12** boards (branch 3 / department 3 / doctors 3 / room 3; bn 6 / en 6), **6** memberships; plan violations **0** |

**BLOCKED — PostgreSQL scratch execution.** `/clinerules`-graded evidence for the write path
would be one `--apply --confirm-write` against a disposable scratch database. There is no usable
endpoint on this host: `5432`, `5433` and `5434` are **closed**, and `55432` **accepts TCP but
never completes the PostgreSQL handshake** (`psycopg2` timeout). No Docker CLI. The Ubuntu demo
database was **not** used as a substitute and was not contacted. The write path is therefore
TESTED on SQLite only, PostgreSQL-specific enforcement stays **UNVERIFIED**, and Wave 1's exit
condition remains open on exactly that point.

**Two defects the new tests caught, both fixed:** the validator called `_add_once` on a `set`
(`TypeError` on first run), and one role-coverage negative test removed only *one* receptionist
of an organisation, so it would have passed for the wrong reason — it now removes every one.

**Findings carried, not silently dropped.** F-W1-01 (`token_for()` prefix collision) and
F-W1-03 (no UNIQUE on `queue_entries.token`) stay **open by design**: they belong to W3.4/MP-11,
the next package, and the canonical atomic allocator is untouched, as instructed. F-W1-02
(`seed_demo.py`'s own token format) is unchanged, as instructed.

**Counts.** **190** `.md` files under `docs/` (`Get-ChildItem docs -Recurse -Filter *.md -File`),
against Revision 66's measured 188 — the two new documents above, exactly.

<!-- Revision 67 added 2026-11-28; Revisions 1–66 untouched. First revision that closes a Wave-1
     checklist item by writing data, and the first to record a scratch-execution gate as BLOCKED
     with the probe evidence rather than substituting a deployed database for it. -->

### Revision 68 — 2026-11-28 (Wave 2 verified where verifiable; MP-11 token numbering designed and implemented — F-W1-01 addressed, F-W1-03 pre-checked)

**Task:** `AMSDP-WAVE2-W3.4-MP11-2026-11-28`. Same day, immediately after Revision 67. Wave 2's
checklist is now backed by tests where the code can be exercised without a server, and MP-11
(programme **W3.4**) turns the two Wave 1 token findings into a designed, validated surface.

**Two documents registered (190 → 192 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `architecture/AMSDP_MP-11_Token_Numbering_Design_V1.0.md` | **10 550 B / 170 lines** | The MP-11 design and implementation record: rules, current facts, decisions **D1–D8**, what is implemented, what is deliberately not, and four open questions for the owner |
| `implementation/AMSDP_Wave2_and_W3.4_Token_Numbering_Implementation_Report_V1.0.md` | **15 877 B / 208 lines** | Wave 2's item-by-item verdict (verified / partial / blocked), MP-11's summary, exact test evidence, governance compliance, findings and the next unblocked package |

**Code changed (no schema, no migration, no frontend, no deployed-demo edit):**

| File | Effect |
|---|---|
| `backend/common/queue_tokens.py` | **+157 lines**: `resolve_numbering`, `numbering_prefix`, `prefix_collisions`, `prefix_for`, `token_for(..., prefix, serial_width)`, `allocate_daily_token(..., numbering=)`, `duplicate_tokens`, `NumberingError`. **The `INSERT … ON CONFLICT … RETURNING` statement is unchanged** and the default token format is byte-identical |
| `backend/tests/test_wave2_scheduling_window.py` | new, **24** tests — evening window, operational day, lifecycle |
| `backend/tests/test_wave2_seat_allocation.py` | new, **7** tests — capacity release on a scratch database |
| `backend/tests/test_token_numbering.py` | new, **20** tests — F-W1-01 detection and configuration, F-W1-03 pre-check |

**What actually ran**

| Command | Result |
|---|---|
| `pytest tests/test_wave2_scheduling_window.py` | **24 passed** |
| `pytest tests/test_wave2_seat_allocation.py` | **7 passed** |
| `pytest tests/test_token_numbering.py` | **20 passed** |
| all seven runnable modules (plan, writer, role-coverage, the three new, collection-purity) | **`170 passed in 32.73 s`**, and again **`170 passed in 36.12 s`** on a re-run of the unchanged tree |

**What this revision settles**

* **F-W1-01** — the prefix is now configuration (`prefix`, per-doctor `doctor_prefixes`), validated, with a
  collision detector usable against a *proposed* setting. The synthetic dataset's 14 doctors colliding on
  `SCN-DR` is a test, and a per-doctor map removing that collision is another. **No issued token changes**.
* **F-W1-03** — `duplicate_tokens(session)` is the pre-check MP-11 requires before a UNIQUE index. The index is
  **not** applied: MP-11 forbids adding it before a duplicate-free proof, and PostgreSQL is BLOCKED.
* **F-W2-01** — a published window ending at `00:00` publishes nothing. Pinned by a test with the reason; not
  changed, because no approved rule needs a midnight-ending window and BR §31's evening shift is 19:00–23:00.

**Not implemented, and refused by name rather than downgraded:** continuous numbering (needs a per-doctor counter
and a migration), room-scoped numbering (deferred by DQD-002 / D-08), the numbering settings endpoint/screen, and
the UNIQUE index.

**Still BLOCKED (B-5).** No usable PostgreSQL on this host (`5432`/`5433`/`5434` closed; `55432` accepts TCP and
never completes the handshake; no Docker CLI). The Ubuntu demo database was not contacted. Service-level
appointment/scheduling/queuing suites collect but cannot run, so their items stay recorded as unproven.

**Counts.** **192** `.md` files under `docs/`, against Revision 67's measured 190 — the two new documents, exactly.

<!-- Revision 68 added 2026-11-28; Revisions 1–67 untouched. First revision that answers a finding by
     making a derived value configurable instead of re-deriving it, and the first to deliver a
     migration *pre-check* while deliberately not shipping the migration. -->

### Revision 69 — 2026-11-28 (Wave 3 delivered: staff token slip, QR workflow, queue lifecycle — F-W3-01 fixed, F-W3-02 opened)

**Task:** `AMSDP-WAVE3-W3.1-W3.2-W3.3-2026-11-28`. Same day, immediately after Revision 68. The programme's
Wave 3 exit criterion ("staff can issue and print a token; QR scan opens a secure patient status page; queue
display and patient view stay consistent") now has code, tests and a production build behind it — with the
printer, the camera and PostgreSQL still unproven and stated as such.

**Two documents registered (192 → 194 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `implementation/AMSDP_Wave3_Token_Slip_and_QR_Implementation_Report_V1.0.md` | **27 738 B / 304 lines** | W3.1/W3.2/W3.3 item-by-item verdict, the slip's production chain, findings **F-W3-01** (fixed) and **F-W3-02** (open), exact test evidence including the failed first build, what is not verified and the governance section |
| `operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md` | **9,056 B / 133 lines** | The manual procedure automated tests cannot replace: preconditions, thermal/A4 printing, a real phone camera, three-surface consistency, negative token cases, and an execution record that must stay empty until someone performs it. **§7.1 (30 November 2026) is the first partial execution** — owner-supplied, step 3 only: 3.2 and 3.3 pass, 3.1 (which medium was scanned), 3.4 (no patient identity), 3.5–3.7 and §§4–5 were not exercised, verdict *pass with gaps* |

**Code changed (no schema, no migration, no new dependency, no deployed-demo edit):**

| File | Effect |
|---|---|
| `backend/queuing/slip.py` | **new, 18 447 B**: `slip_payload`, `qr_plan`, `may_print_slip`, `identity_leaks`, `GET /api/v1/queue/{id}/slip`, `POST …/slip/print`, `queue.slip_printed` audit. **No token formatter, no counter** |
| `backend/common/tracking_tokens.py` | **+95 lines**: `tracking_url`, `is_plausible_raw_token`, `existing_token_status`, `issue_tracking_token_row`, `token_prefix_of` — issuance and URL building extracted to one implementation |
| `backend/common/pii.py`, `common/qr.py`, `common/queue_view.py` | **new**: one identity scan, one QR encoder, one live-status/serving rule |
| `backend/appointment/tracking.py` | **refactored, contract unchanged**: `public_payload` + `token_is_servable` extracted, QR delegated, PII guard added |
| `backend/queuing/display.py`, `queuing/main.py` | **+4 / +11 lines**: shared status sets; slip router mounted |
| `frontend/pages/slip/[entryId].js`, `lib/queue/slip.js`, `styles/global.css` | **new**: the printable slip (thermal 80 mm / A4 page boxes), its decisions, and its print CSS reusing `.pqt-print-block` / `.pqt-qr` |
| `frontend/pages/queue.js`, `components/AppShell.js`, `lib/i18n.js` | **+44/−16, +3, +23 keys**: the slip reaches the check-in/walk-in flow, a per-row reprint, and `/queue-history` finally appears in the navigation |

**What actually ran**

| Command | Result |
|---|---|
| `pytest tests/test_queue_slip.py` | **35 passed** |
| `pytest tests/test_wave3_qr_workflow.py` | **28 passed** |
| `pytest tests/test_wave3_queue_lifecycle.py` | **19 passed** |
| all ten runnable backend modules | **`252 passed in 25.26 s`** (170 previous + 82 new) |
| `npm test` (frontend) | **`tests 546 · pass 544 · fail 0 · skipped 2`** (527 + 19; the two skips pre-date this window) |
| `npm run build` | **compiled successfully**; `/slip/[entryId]` **2.93 kB**, prerendered |

**What this revision settles**

* **W3.2 / MP-12** — a staff token slip exists: the token is copied byte-for-byte from `queue_entries.token`, the
  chamber comes from the booking snapshot, the identity is token-only by construction and re-checked before the
  response leaves, the print is audited with a reprint flag derived from the append-only trail, and the QR is the
  same tracking token the patient's card uses.
* **W3.3** — four decisions that had been retyped now have one implementation each (encoder, URL builder,
  servable predicate, public payload), so the slip, the board and the phone cannot disagree without a test
  noticing.
* **F-W3-01 (fixed)** — the board preferred the patient *in consultation* while the patient page took the first
  entry in either status: with one patient called and another in the room, the wall and the phone named different
  people. Both now use `common/queue_view.serving_entry`.
* **F-W3-02 (opened)** — a doctor cannot issue a tracking QR, because issuance is gated on `appointment.modify`.
  Recorded for a Product Owner decision; no capability was invented to paper over it.

**Refused by name, not downgraded:** a walk-in has no tracking page (the token table links to appointments) and a
reprint never re-issues a token (that would invalidate a card already in a patient's pocket). Both are printed as
sentences on the slip instead of appearing as a blank QR.

**Still BLOCKED (B-5).** No usable PostgreSQL on this host (`5432`/`5433`/`5434` closed; `55432` accepts TCP and
never completes the handshake; no Docker CLI). The Ubuntu demo database was not contacted. The two slip routes
over HTTP, duplicate check-in over HTTP, the two-connection allocation race and the durable rate-limit bucket
across workers therefore remain unrun; the printer and the phone camera were unavailable, so no VERIFIED claim
is made for them either.

**Counts.** **194** `.md` files under `docs/`, against Revision 68's stated 192 — the two new documents, exactly.
Revision 68's 192 was arithmetic (Revision 67's measured 190 + 2) and this revision **measured** it: 192 was

### Revision 70 — 2026-11-28 (W4.1: the MP-10 walk-in settings screen — two defects caught by its own tests)

**Task:** `AMSDP-W4.1-MP10-SCREEN-2026-11-28`. Same day, immediately after Revision 69. The endpoint existed and
was tested; what was missing was any screen, so BR §25's *"Facility Admin selects policy"* could only be done
through an API call.

**One document registered (194 → 195 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `implementation/AMSDP_MP-10_WalkIn_Config_Screen_Implementation_Report_V1.0.md` | **6 851 B / 110 lines** | What the API already decided, what the screen therefore may not, the two defects its tests caught, the run evidence, and the honest limit (the round trip is unverified) |

**Code changed (frontend only; no backend file, no schema, no migration):**

| File | Effect |
|---|---|
| `frontend/lib/queue/walk-in-config.js` | **new, 8 129 B**: normalisation, allowed-option choices, reserve bounds, changed-fields-only `PUT` body, local validation mirroring the server |
| `frontend/pages/queue-settings.js` | **new, 7 060 B**: the screen, with loading/empty/error/success states and a read-only mode |
| `frontend/lib/i18n.js` | **+20 keys in each language** |
| `frontend/components/AppShell.js` | **+4 lines**: `/queue-settings` navigation entry |

**What actually ran**

| Command | Result |
|---|---|
| `node --test tests/queue-settings.test.mjs` | **14 passed** |
| `npm test` | **`tests 560 · pass 558 · fail 0 · skipped 2`** |
| `npm run build` | **Compiled successfully**; `/queue-settings` **1.25 kB** |

**What this revision settles**

* The screen is a **mirror**: the option set, the limits and every refusal come from the server, and the
  `org.manage` capability is enforced by the route, not by a disabled control.
* A save carries **changed fields only**, so a no-op cannot create an audit row.
* Two real defects were found by the tests before the screen shipped: a double normalisation that made a no-op
  save look like a `walk_in_policy: end_of_queue` change, and a reserve value silently truncated from `2.5` to
  `2`. Both are fixed and pinned.

**Still unverified.** The `PUT` 200/403 pair, the audit read-back of `walk_in_config.updated`, and the final
W4.1 item ("a setting changed in the UI is reflected by the API and the walk-in workflow") all need a database.
PostgreSQL remains BLOCKED (B-5); the Ubuntu demo database was not contacted.

**Counts.** **195** `.md` files under `docs/`, against Revision 69's measured 194 — the one new report, exactly.

<!-- Revision 70 added 2026-11-28; Revisions 1–69 untouched. First revision whose deliverable was a *screen* over
     an API that already existed, and the first to record two of its own defects as caught, named and fixed
     rather than described after the fact. -->

correct before this window's two files (`Get-ChildItem docs -Recurse -Filter *.md` → 194 now, 192 reported before
the two were written).

<!-- Revision 69 added 2026-11-28; Revisions 1–68 untouched. First revision to deliver a printed artefact whose
     privacy rule is structural rather than reviewed, and the first to find an asymmetry between two shipped
     surfaces (the board and the patient page) and fix it instead of documenting it. -->

### Revision 71 — 2026-11-28 (W4.2: the MP-16 blocked-period screen — a mirror with three named refusals)

**Task:** `AMSDP-W4.2-MP16-SCREEN-2026-11-28`. Immediately after Revision 70. `MP-16` had a tested API and no
screen at all: a doctor's leave could only be recorded by calling `POST /api/v1/schedules/{id}/blocks` by hand.

**One document registered (195 → 196 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `implementation/AMSDP_W4.2_Blocked_Periods_Screen_Report_V1.0.md` | **16 061 B / 171 lines** | The API as read from the source, the screen as built on top of it, the three things it deliberately does not do, the run evidence, the two structural defects found on the way, and the honest limits |

**Code changed (frontend only; the backend was read, never modified — no schema change, no migration):**

| File | Effect |
|---|---|
| `frontend/lib/scheduling/blocks.js` | **new**: the rules as a React-free module — URL builders, date/window/reason validators mirroring the server's `366 / 3 / 200`, `readBlocks`, `schedulesFromSessions`, `pendingBlock`, `overlappingBlocks`, `pendingCancel` |
| `frontend/pages/schedule-blocks.js` | **new**: branch → schedule (from the branch's own `/sessions`) → blocks table, cancelled-history toggle, create and cancel modals, `schedule.manage` gating, an explicit "cannot be edited" notice |
| `frontend/lib/i18n.js` | **~35 `blk*` / `blockedPeriods` keys in each language** |
| `frontend/components/AppShell.js` | **+1 navigation entry**: `/schedule-blocks` |
| `frontend/tests/schedule-blocks.test.mjs` | **new, 24 tests**, including a **closure regression guard** for `schedule-blocks.js` *and* `queue-settings.js` |

**What actually ran**

| Command | Result |
|---|---|
| `node --test tests/schedule-blocks.test.mjs` | **24 passed** |
| `npm test` | **`tests 584 · pass 582 · fail 0 · skipped 2`** (from 560/558/0/2) |
| `npm run build` | **Compiled successfully**; `/schedule-blocks` **4.19 kB / 140 kB** |
| `pytest backend/scheduling/tests/test_schedule_blocks.py` | **cannot run** — `1 warning, 35 errors in 89.46s`, all at `pool.connect()` |

**What this revision settles**

* The screen is a **mirror**: the backend's own constants are read out of `blocks.py` *by the test*, so a change on
  either side turns the suite red; the body carries no `doctor_id`, `organization_id` or `branch_id`.
* Three **named refusals** instead of silent gaps: no *edit* (the API has no update route, and editing would rewrite
  the row the audit trail describes), *remove* means **cancel** (the row is kept with its actor and reason), and
  overlap **warns but saves** (refusing would be a stricter rule than the server's union).
* Two structural defects were found and repaired — `frontend/pages/queue-settings.js` was broken on disk
  (mis-nested `setValue`, unclosed component, stray `};`), and the new page failed twice with
  `'import', and 'export' cannot be used outside of module code`. The 560-test suite did not catch either, which is
  why the closure guard now exists: a page that builds but cannot render fails a test.

**Still unverified.** The `403` for a principal without `schedule.manage`, the cross-tenant `404`, the audit
`before`/`after` pair and "a blocked slot is refused at booking" are asserted only in backend test files that collect
and then cannot execute. PostgreSQL remains BLOCKED (B-5); no browser run and no live API call were made.

**Counts.** **196** `.md` files under `docs/`, against Revision 70's measured 195 — the one new report, exactly.

<!-- Revision 71 added 2026-11-28; Revisions 1–70 untouched. First revision whose deliverable refuses three of its
     own checklist words by name, and the first to add a test that exists because the suite was blind: a page that
     compiles but cannot render. -->







### Revision 72 — 2026-11-28 (W4.3: the MP-17 doctor mobile-policy screen — a mirror of a platform-only switch)

**Task:** `AMSDP-W4.3-MP17-SCREEN-2026-11-28`. Immediately after Revision 71. `MP-17` had a tested API and no
screen at all: the BR §9.7 allowance could only be changed by sending a `PATCH` by hand, so the one setting a
facility may *see* and may not *change* had no surface that said so.

**One document registered (196 → 197 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `implementation/AMSDP_W4.3_Doctor_Mobile_Policy_Screen_Report_V1.0.md` | **19 636 B / 231 lines** | The API as read from the source, the mirror built on top of it, the two refusals kept distinct, the server-mirror tests, the one defect found on the way, and the honest limits |

**Code changed (frontend only; the backend was read, never modified — no schema change, no migration):**

| File | Effect |
|---|---|
| `frontend/lib/doctors/mobile-policy.js` | **new**: the rules as a React-free module — `DEFAULT_ALLOW_DUPLICATE = false`, `POLICY_OPTIONS`, `policyPath`, `readView` (only `=== true` is allow), `draftFrom`, `pendingChanges`, `isDirty`, `buildUpdate` (`dmInvalid` / `dmNoChanges`), `optionHintKey`, `isPlatformAdmin`, `mayReadPolicy`, `mayChangePolicy`, `noticeKeyFor` |
| `frontend/pages/doctor-mobile-policy.js` | **new**: one GET on mount, two radios with an explanation each, prospective and gating notices, server-sent `updatedAt`, save/cancel enabled only when dirty, `mayChange` gating |
| `frontend/lib/i18n.js` | **19 `dm*` keys + `doctorMobilePolicy`, in both `bn` and `en`** |
| `frontend/components/AppShell.js` | **+1 navigation entry**: `/doctor-mobile-policy` (`doctor.manage` / `org.manage`) |
| `frontend/tests/doctor-mobile-policy.test.mjs` | **new, 22 tests**, including a **backend-mirror contract** read out of `backend/doctor/profile.py` and an i18n parity check |
| `frontend/tests/queue-settings.test.mjs` | **repaired**: two stray `});` that had closed tests early |
| `frontend/tests/schedule-blocks.test.mjs` | closure guard extended to `doctor-mobile-policy.js` |

**What actually ran**

| Command | Result |
|---|---|
| `node --test tests/doctor-mobile-policy.test.mjs` | **22 passed** |
| `npm test` | **`tests 606 · pass 604 · fail 0 · skipped 2`** (from 584/582/0/2) |
| `npm run build` | **Compiled successfully**; `/doctor-mobile-policy` **1.71 kB / 113 kB**, prerendered |
| `pytest backend/doctor/tests/test_doctor_mobile_duplicates.py` | **cannot run** — no PostgreSQL (B-5); collects `12 tests` and stops at `pool.connect()` |

**What this revision settles**

* The screen is a **mirror**: the rule displayed is the server's answer, and a missing, corrupt or non-boolean
  block reads as **unique** — the screen can never show a looser rule than the server enforces. The test reads
  the backend file and fails if the contract it mirrors changes on either side.
* **Two refusals instead of one disabled button**: a caller without `doctor.manage` is told it cannot read the
  rule and **no request is sent**; a facility administrator is told, in the server's own terms, that only a
  platform administrator may change it (BR §9.7). A disabled radio is a rendering, not a gate.
* **A no-op saves nothing.** `pendingChanges` returns `{}` when the draft equals the server's answer, so the
  screen cannot write an audit row for doing nothing; the body carries `allow_duplicate_mobile` and nothing
  else — no organization id, no actor, no stamp.
* **A broken test file was found, not a broken page this time.** `queue-settings.test.mjs` carried two stray
  `});` that closed tests early, leaving their remaining asserts to run as bare statements — the suite stayed
  green while those tests had stopped being tests. Repaired, and the closure guard now covers the new page too.

**Still unverified.** The route's `200`/`403` pair, the audit `before`/`after`, the persisted `updated_at` and
the cross-tenant `404` are asserted only in backend test files that collect and then cannot execute.
PostgreSQL remains BLOCKED (B-5); no browser run and no live API call were made.

**Counts.** **197** `.md` files under `docs/`, against Revision 71's measured 196 — the one new report,
exactly.

<!-- Revision 72 added 2026-11-28; Revisions 1–71 untouched. First revision whose screen exists to *state a
     refusal*: the setting it shows is one the facility may read and may never change, and the first to find
     a test file that had stopped testing while the suite stayed green. -->


---

### Revision 73 — 2026-11-28 (W4.4: the MP-23 operational report leaves the screen — one computation, two renderings)

**Task:** `AMSDP-W4.4-MP23-CSV-EXPORT-2026-11-28`. Immediately after Revision 72. BR §43's operational report
was readable and **undownloadable**: the figures existed only as JSON, so anyone who needed them in a
spreadsheet retyped them — and a retyped figure is a second computation nobody can reconcile.

**One document registered (197 → 198 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `implementation/AMSDP_W4.4_Operational_Report_CSV_Export_Report_V1.0.md` | **31 766 B / 358 lines** | The report as read from the source, the renderer and its guard, the route that adds headers and nothing else, the browser half that saves the server's own bytes, the tests and the mutation control, all eight checklist items graded individually, and the one requirement it did **not** verify |

**Code changed (three backend lines of substance, two new frontend modules; no schema change, no migration, no
new dependency, no new capability):**

| File | Effect |
|---|---|
| `backend/appointment/report_export.py` | **new**: the renderer — fixed `section,metric,key,value` header, UTF-8 **BOM**, RFC 4180 **CRLF**, `csv.writer` quoting, `safe_cell` (trigger set `= + - @ TAB CR`, leading spaces skipped, `None` → empty cell never `0`), `build_rows`, `render_csv`, `render_report_csv`, `download_filename`, whitelisted `content_disposition` |
| `backend/appointment/reports.py` | `_build_report` extracted **verbatim** so `GET /operational` and the new `GET /operational.csv` share one computation; the CSV route adds `Cache-Control: no-store`, `X-Content-Type-Options: nosniff` and nothing else — same `require_permission("appointment.read")`, same five filters, same 422s |
| `backend/tests/test_report_export.py` | **new, 44 DB-free tests**, including an AST guard that fails if the CSV route grows a query of its own |
| `backend/tests/test_report_export_api.py` | **new, 21 DB-backed tests** — collected, error at fixture setup, BLOCKED (B-5) |
| `frontend/lib/report-export.js` | **new**: `exportUrl` (rewrites `reportQuery()`'s own output), `filenameFromDisposition`, `fallbackFilename`, `exportErrorKey`, `fetchExport`, `saveFile` (returns `false` outside a browser instead of claiming a download) |
| `frontend/pages/reports.js` | `onExport` guarded on capability, loading, bad range **and** in-flight; outline button, `rep-export-hint`, the saved filename, the mapped refusal |
| `frontend/lib/i18n.js` | `repExport`, `repExporting`, `repExportHint`, `repExportDone`, `repExportFailed` — **both** `bn` and `en` |
| `frontend/tests/report-export.test.mjs` | **new, 21 tests**, including a filename contract read out of the backend renderer |

**What actually ran**

| Command | Result |
|---|---|
| `pytest backend/tests/test_report_export.py -q` | **`44 passed`** (0.08 s) |
| negative control (`"@"` dropped from `TRIGGER_CHARS`) | **`3 failed, 41 passed`**; restored **byte-identically** (SHA-256 `1D8AF8F2…76FB`), re-ran **44 passed** |
| `node --test tests/report-export.test.mjs` | **21 passed** |
| `npm test` | **`tests 627 · pass 625 · fail 0 · skipped 2`** (from 606/604/0/2) |
| `npm run build` | **Compiled successfully**; `/reports` **7.71 kB / 128 kB** |
| in-process `TestClient` on the real route | **200**, `text/csv; charset=utf-8`, `attachment; filename="amsdp-operational-report_2026-03-10.csv"`, `no-store`, `nosniff`, BOM, **51 CSV lines / 0 bare LF**, `=1+1` → `'=1+1`, Bangla intact, an undefined average empty rather than `0` |
| `pytest backend/tests/test_report_export_api.py` | **cannot run** — no PostgreSQL (B-5): collects `21 tests`, then `21 errors` at fixture setup, `psycopg2 … port 5433 failed: Connection refused` |

**What this revision settles**

* **The file cannot drift from the screen, because there is only one computation.** Not "the two calculations
  agreed when we tested them" — there is one calculation, and both routes render it. The guard that keeps it
  that way is a test, not a convention.
* **The browser never builds a file.** It rewrites the screen's own query into the export URL and saves the
  server's blob verbatim, so a client-side bug cannot produce a plausible-looking wrong number.
* **A refusal is never folded into "failed".** `401`/`403`/`404`/`422` each keep their own message, and the
  non-disclosing `404` that answers an out-of-scope branch is presented as a scope answer, not as a fault.
* **The formula guard is load-bearing, and that was measured**: weakening it by one character turned three
  tests red, and restoring it byte-identically turned them green again.

**Still unverified — and said so in the report's own §5 and §6.** Checklist item 8 (*open an exported file and
compare it with the screen*) was **not performed**: no spreadsheet was opened and no live authenticated
download was taken. Items 3, 4a and 6 are proven where proof needs no database (route contracts, one shared
computation) and remain BLOCKED where it does.

**Counts.** **198** `.md` files under `docs/`, against Revision 72's measured 197 — the one new report, exactly.




---

### Revision 74 — 2026-11-28 (W4.5: MP-46's denial contract pinned without a database, and the live run written down but not taken)

**Task:** `AMSDP-W4.5-MP46-DENIAL-EVIDENCE-2026-11-28`. Immediately after Revision 73. MP-46's evidence —
*how many rows a refusal leaves, which fields they carry, that no second generic row appears, and that no
credential or forged identity reaches them* — was asserted only in `backend/tests/test_denial_audit.py`, whose
every test needs PostgreSQL. On this host **B-5** keeps that file unrun, so the contract had no guard at all.

**Two documents registered (198 → 200 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `testing/AMSDP_MP46_Live_Denial_Evidence_Procedure_V1.0.md` | **16 609 B / 224 lines** | The controlled demo-host procedure for D-10: what MP-46 asks for and what the source already guarantees, six preconditions (including **P5 — written authorisation for exactly two `PATCH` attempts**), Action A (receptionist → `403 "insufficient permissions"`), Action B (`org_admin` → `404 "not found"`, because `_require_manage` would stop a receptionist first), optional B2 (cross-tenant body must be byte-identical), the audit read-back on `audit.read`, an expected-results table with finding codes **F1–F10**, abort/rollback (the rows are **append-only — never deleted**), and an evidence-record template. **Prepared, not executed.** |
| `implementation/AMSDP_W4.5_MP46_Denial_Evidence_Contract_Report_V1.0.md` | **21 067 B / 247 lines** | The W4.5 completion report: what the package asked for, why the contract is testable without a session, the 18 tests by name and what each half pins, the two negative controls with the test each one turned red, the restore proven by SHA-256 against the pre-mutation backup, the W4.4 figures re-read from their logs, the procedure's design decisions (capability-before-lookup, `org_admin` for the 404, the list route's real response shape, the organization read-back and branch scoping), an explicit "what this refuses to claim" section, and **Governance and Skill Compliance** per `.clinerules` §6 |

**Code: one new test module, no production change.**

| File | Effect |
|---|---|
| `backend/tests/test_denial_audit_contract.py` | **new, 18 database-free tests** (`10 353 B / 265 lines`) over `denial_record` and `DenialAuditMiddleware`: one row per refusal, two refusals two rows, `200`/`500` none, a domain-marked denial **zero** generic rows, the marker header stripped from the response, `401` logged rather than stored (no verified tenant), the payload key set asserted **exactly**, no token/cookie/query-string/PII, and **no row at all** for a missing token, a non-JWT, an expired token or a **forged signature** |

**What actually ran**

| Command | Result |
|---|---|
| `pytest backend/tests/test_denial_audit_contract.py -q` | **`18 passed`** (`var/w45_denial_contract.txt`) |
| negative control — marker suppression removed | **`1 failed, 17 passed`** (`var/w45_mutation1.txt`), the failure being `test_a_domain_denial_suppresses_the_generic_row` — precisely the invariant that was weakened |
| negative control — path redaction disabled in `safe_path` | **`1 failed, 17 passed`** (`var/w45_mutation2.txt`), the failure being `test_a_token_in_the_path_is_redacted_before_it_is_stored` |
| `common/denial_audit.py` restored | SHA-256 `8F7C68470662D6FC2E9776EC19986CC0AAAB7B71195FE713D3B5D360DE9DA770` — **identical to the pre-mutation backup `var/denial_audit.orig.py`**, `git status` clean, `18 passed` again |
| W4.4 figures re-measured in the same window | `pytest backend/tests/test_report_export.py -q` → **`44 passed`** (0.08 s, `var/w44_be_tests.txt`); the in-process route probe re-ran and reproduced **200**, the download headers, BOM, **51 CSV lines / 0 bare LF**, `'=1+1`, `'+SUM(A1)`, Bangla intact, an undefined average empty (`var/w44_route_probe.txt`); `tests/test_operational_reports.py` → **16 errors**, `psycopg2 … port 5433 failed: Connection refused` (`var/w44_reports_db_blocked.txt`) |
| `.gitignore` | line 50 is `/var/`, so the logs above are local and reproducible, not committed evidence |


**What this revision settles**

* **A safety contract no longer depends on a database being up.** Row count, row fields, the no-duplicate
  invariant and the no-credential discipline are now asserted on the two pure pieces that decide them, so the
  guard runs on this host instead of waiting for B-5.
* **A forged token cannot choose its own trail.** A payload signed with the wrong key, an expired token and a
  non-JWT each produce **no row** — the `org` that a row lands in always comes from a signature the platform
  verified, never from what the caller claimed.
* **One refusal, one row — proven by mutation, not by reading.** Removing the marker suppression turned exactly
  the duplicate-row test red; disabling path redaction turned exactly the redaction test red. Both mutations were
  reverted and the module is byte-identical (`8F7C6847…DA770`).
* **The live run is written as a procedure with an authorisation gate, not as a plan to try it later.** P5 is a
  precondition: without written D-10 approval for exactly two `PATCH` attempts, the procedure does not start.

**Two corrections to Revision 73's own figures, made in this window.** `var/w44_be_tests.txt` was regenerated
for the file that actually produces the figure — `backend/tests/test_report_export.py` alone (44 tests); the
W4.4 report's "0.17 s on an earlier one" was replaced with the logged `0.07–0.08 s`, and its "every figure was
re-measured in the closing window" sentence was narrowed to what was re-run (the 44-test suite and the route
probe) instead of implying all seven rows were.

**Still unverified — and said so in the procedure's §8 and in the task list.** MP-46 is **IMPLEMENTED + TESTED
(contract)**, **NOT VERIFIED**: no request was made to any deployed instance, no `queue.display.denied` row was
written or read, and the persistence half of `tests/test_denial_audit.py` cannot run while B-5 is open. Nothing
was deleted, moved or renamed; no migration-manifest entry is owed.

**Counts.** **200** `.md` files under `docs/`, against Revision 73's measured 198 — the new procedure and the
W4.5 report, exactly.

<!-- Revision 74 added 2026-11-28; Revisions 1–73 untouched. First revision that pins a safety contract to code
     that needs no database, and the first to correct a figure it had itself published one revision earlier. -->

---

### Revision 75 — 2026-11-28 (W5.1: priority management, ordered by the one field the queue already obeys)

**Task:** `AMSDP-W5.1-MP09-PRIORITY-2026-11-28`. Immediately after Revision 74. BR §28 had a rule and no
implementation: priority could not be assigned, removed, ordered, audited or seen. Wave 5 opens with it because the
next three packages (W5.2 overbooking, W5.3 no-show, W5.4 cancellation cutoff) each need a queue row that already
carries an authorised, audited exception — and this is that exception.

**One document registered (200 → 201 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `implementation/AMSDP_W5.1_MP09_Priority_Management_Report_V1.0.md` | **33 279 B / 449 lines** | The W5.1 completion report: the eight programme requirements answered one by one, the source read and the two facts that shaped the design (one ordering authority; `queue.reorder` already means "change the order of this queue"), the capability table per role and why **no permission was invented**, the five additive columns and the migration, both policies (`front_of_queue` / `flag_only`) and why removal moves nobody, the route's answer table, the four audit actions, the six-step isolation order, the staff interface, the patient-facing non-invention, the 46 contract tests and the 27 blocked behavioural tests with their exact results, §8 "what this report refuses to claim", and **Governance and Skill Compliance** per `.clinerules` §6 |


**Code: one new service module, five columns, one migration, one new config reader, two screens' worth of wiring.**

| File | Effect |
|---|---|
| `backend/queuing/priority.py` | **new, `23 565 B / 493 lines`** — `POST /api/v1/queue/{entry_id}/priority` (`assign`/`remove`), the pure rules (`parse_action`, `normalise_reason`, `priority_insert_index`, `needs_move`, `plan_move`, `priority_fields`), the denial accounting (`_denied`, one row, `DOMAIN_DENIAL_HEADER`), the scope helpers (`_locked_entry`, `_active_queue`, `_policy_for`). `PRIORITY_CAPABILITY = "queue.reorder"` — the matrix's existing ordering capability |
| `backend/common/models.py` | `QueueEntry` gains `priority_level` (`NOT NULL DEFAULT 0`), `priority_reason` (200), `priority_set_at`, `priority_set_by`, `priority_history` (append-only JSON) |
| `backend/alembic/versions/f2c8d1a4b907_add_queue_entry_priority.py` | **new, `4 222 B / 103 lines`** — `down_revision 'e1b7c4a9d236'` (the head `alembic heads` reports), forward-only, idempotent (`has_table` + `get_columns` before each `add_column`), additive only. **Not applied to any database** |
| `backend/common/config.py` | `PRIORITY_POLICIES`, `DEFAULT_PRIORITY_POLICY`, `get_priority_policy()` with fallbacks that never raise and never widen; `priority_policy` published by `get_queue_config()` |
| `backend/queuing/main.py` | mounts the router; `_entry_to_dict` carries `priority_fields(e)`, so the list, the row dict and the route agree by construction rather than by three copies of the same dict |
| `backend/organization/walk_in_config.py` | accepts and validates `priority_policy` on the existing facility queue-policy `PUT` (`org.manage`, audited with before/after) — the facility picks the behaviour BR §28.6 requires it to pick |
| `frontend/lib/queue/priority.js` | **new, `4 415 B / 102 lines`** — the React-free rules: actions, policy set, reason bounds mirrored from the server, `priorityBody`, `isPrioritised`, the caption keys, `readPriorityPolicy`, `policyChoices` |
| `frontend/pages/queue.js` | a Priority column (`badge badge-warn`, reason in the tooltip for staff who may manage it) and a `requireReason` toggle gated on `can('queue.reorder')` |
| `frontend/pages/queue-settings.js`, `frontend/lib/queue/walk-in-config.js` | the facility priority policy as two radios beside the walk-in policy, changed-fields-only saves, unknown values refused before sending |
| `frontend/lib/i18n.js` | **21** new keys in **both** `bn` and `en` |

**What actually ran**

| Command | Result |
|---|---|
| `pytest backend/tests/test_queue_priority_contract.py -q` | **`46 passed in 1.54 s`** (`var/w51_contract_tests.txt`) — action parsing, the bounded reason (including Bangla and CR/LF/TAB), the insertion point, `plan_move` on a gapped queue, the payload, the capability matrix (and that **no** capability contains "priority"), the policy fallbacks, the single route, "orders by position and nothing else", the five columns and the migration's chain/idempotence |
| `pytest backend/tests/test_queue_priority.py -q` | **`27 errors in 88.50 s`** — all at fixture setup, `postgresql+psycopg2://amsdp@127.0.0.1:5433 … Connection refused` (`var/w51_db_tests.txt`). **BLOCKED (B-5)**, recorded as errors rather than skipped |
| `pytest tests/test_queue_priority_contract.py tests/test_denial_audit_contract.py -q` | **`64 passed in 1.27 s`** — W4.5's contract unaffected |
| `pytest backend/tests/ --collect-only -q` | **`781 tests collected`**, no collection error |
| `node --test frontend/tests/queue-priority.test.mjs` | **`12 tests · 12 pass · 0 fail`** |
| `npm test` (frontend, whole suite) | **`639 tests · 637 pass · 0 fail · 2 skipped`** (`var/w51_frontend_suite.txt`) — the i18n-coverage and permissions-mirror suites green with the new keys |
| `npm run build` | **✓ Compiled successfully** — `/queue` **20.2 kB / 155 kB**, `/queue-settings` **3.04 kB / 115 kB** (`var/w51_build.txt`) |
| route probe (in-process, no database) | `POST /api/v1/queue/q-1/priority` → **`401 authentication required`**; `GET` → **`405`**; the denial middleware **logged** (did not store) the `401` — the route is mounted, method-restricted and gated by authentication before anything else |


**What this revision settles**

* **Priority cannot become a second ordering authority.** It moves a `position` (and leaves a `position_history` +
  `queue.reposition` trail per moved row) or it moves nothing under `flag_only`. No reader gained an `ORDER BY`, so the
  desk, the public board and the patient page cannot disagree about who is next.
* **No permission was invented.** The operation is governed by `queue.reorder`; a doctor and an assistant are refused
  because the matrix already says so, not because this package decided it. Whether a doctor *should* be able to
  prioritise their own patient is raised as **O-W5.1-1**, not answered by a silent matrix edit.
* **The reason is bounded where it is stored.** 3–200 characters, one line, required in both directions, refused by
  name on the way in.
* **A denial is recorded once.** The route decides the capability before the lookup and marks the refusal with
  `X-AMSDP-Denial-Audit`, so `request.denied` does not double-count it — the MP-46 contract, reused.

**Not VERIFIED, and not ACCEPTED.** MP-09 is **IMPLEMENTED + TESTED (contract)**. The 27 behavioural tests — audit
rows, the 403/404 paths, cross-tenant and cross-branch isolation, the appointment-untouched assertion, and two
concurrent assignments — **did not execute** (B-5), no browser session was run, and the migration is unapplied. Three
owner decisions are raised (doctor self-prioritisation, a public priority marker, a separable per-facility capability)
and none is assumed. Nothing was moved, renamed or deleted; no migration-manifest entry is owed.

**Counts.** **201** `.md` files under `docs/`, against Revision 74's measured 200 — the W5.1 report, exactly.

<!-- Revision 75 added 2026-11-28; Revisions 1–74 untouched. First revision of Wave 5, and the first to implement a
     queue feature with no new capability and no new ordering field. -->

### Revision 76 — 2026-11-28 (W5.2: overbooking, a raised ceiling the database still enforces)

**Task:** `AMSDP-W5.2-MP13-OVERBOOKING-2026-11-28`. Immediately after Revision 75. MP-13 had a rule (BR §22, eight
clauses) and no implementation — and the audit-and-roadmap document warned that implementing it means *weakening a
tested invariant*. It does not: the guard was **extended**, not relaxed.

**One document registered (201 → 202 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `implementation/AMSDP_W5.2_MP13_Overbooking_Report_V1.0.md` | **25 121 B / 441 lines** | The W5.2 completion report: §2 answers "does an approved bounded rule already exist?" clause by clause from BR §22 (and §17.4, §23.7–8, §51), §3 the decision module and the guard's three outcomes, §4 the capability table proving **no matrix edit** was needed, §6 why the allowance is a *number* rather than a skipped check, §8 the real results including the two defects the contract suite found, §10 five owner decisions, and **Governance and Skill Compliance** |

**Code: one new service module, two columns, one migration, one config reader, six policy fields.**

| File | Effect |
|---|---|
| `backend/appointment/overbooking.py` | **new, `10 976 B / 230 lines`** — `OVERBOOKING_CAPABILITY = "appointment.overbook"`, `effective_capacity`, `resolve_allowance`, `overbook_decision` (the one arithmetic the guard and the seat claim share), `scope_label`, and the three BR §22.8 refusals. No FastAPI, no SQLAlchemy, no database |
| `backend/appointment/main.py` | `_guard_slot(..., overbook=None)` computes `limit = capacity + allowance`, returns `claim_capacity`, and refuses with `slot_full` **unchanged** when no allowance is present; `_claim_seat` claims against `claim_capacity` when it is there; `_overbook_gate` / `_overbook_plan` / `_apply_overbooking`; booking, reschedule and transfer each pass an allowance; `override_overbook` on the three request models; `is_overbook` + `overbook_reason` in the payload |
| `backend/common/config.py` | `DEFAULT_OVERBOOKING_ENABLED`, `DEFAULT_OVERBOOKING_ALLOWANCE`, `MAX_OVERBOOKING_ALLOWANCE = 5`, `get_overbooking_config()` (never raises, clamps, marks an unreadable bound `invalid` and therefore disables rather than widens) |
| `backend/common/models.py` | `Appointment.is_overbook` (`NOT NULL DEFAULT false`), `Appointment.overbook_reason` (200) |
| `backend/alembic/versions/b8e4c1a7d930_add_appointment_overbooking.py` | **new, `3 757 B / 92 lines`** — `down_revision 'f2c8d1a4b907'` (the W5.1 head), forward-only, idempotent, additive only; `slot_allocations` and its unique seat constraint untouched. **Not applied to any database** |
| `backend/organization/appointment_config.py` | six `overbooking_*` fields on the existing `GET`/`PUT` (`org.read`/`org.manage`, already audited), bounds and date validation, tenant-scoped doctor/branch validation, and a **merge-safety fix**: every update now writes the full overbooking set so a later `unscheduled_daily_limit` change cannot erase the policy |
| `frontend/lib/calendar/booking.js` | three markers (`overbooking_disabled`, `overbooking_not_in_scope`, `overbook_limit`) ahead of `slot_full`, three codes, and a 403 for the missing capability mapped to `forbidden` |
| `frontend/lib/i18n.js` | **3** new sentences in **both** `bn` and `en`, each with a next step |




**What actually ran**

| Command | Result |
|---|---|
| `pytest backend/tests/test_overbooking_contract.py -q` | **`54 passed in 0.74 s`** — defaults and bounds, eleven malformed blocks, scope in four dimensions, `limit = capacity + allowance` over a matrix, a simulated 20-request race filling exactly `capacity + allowance` seats, the capability matrix, the three refusals, the wiring of all three routes, the unchanged `slot_full` text, the model and the migration chain |
| `pytest backend/tests/test_overbooking_api.py -q` | **`33 errors in 81.91 s`** — all at fixture setup, `postgresql+psycopg2://amsdp@127.0.0.1:5433 … Connection refused` (`var/w52_db_tests.txt`). **BLOCKED (B-5)**, recorded as errors rather than skipped |
| `pytest …overbooking_contract …queue_priority_contract …denial_audit_contract -q` | **`118 passed in 1.88 s`** — W5.1's and W4.5's contracts unaffected |
| `--collect-only` over `backend/tests` + `backend/appointment/tests` | **`1050 tests collected`**, no collection error |
| `node --test frontend/tests/overbooking-refusal.test.mjs` | **`6 tests · 6 pass · 0 fail`** |
| `npm test` (frontend, whole suite) | **`645 tests · 643 pass · 0 fail · 2 skipped`** (`var/w52_frontend_suite.txt`) — one existing count guard was raised 17 → 20 with the reason written into the test |
| `npm run build` | **✓ Compiled successfully** (`var/w52_build.txt`) |
| route probe (in-process, no database) | `POST /api/v1/appointments` and `GET`/`PUT /api/v1/orgs/{id}/appointment-config` → **`401 authentication required`**; `app.openapi()` renders with `override_overbook` on all three request models |

**What this revision settles**

* **An approved rule was implemented, not invented.** BR §22 is eight explicit clauses; each is mapped to its
  implementation in the report's §2 table. Where the rule is silent (delegable capability, the numeric ceiling, walk-in
  registration, the interface, model scoping) the report records **five** owner decisions instead of guessing.
* **The capacity guard is unchanged by default.** With no policy configured the guard answers the same `slot_full`
  sentence it always did, and the existing capacity tests were not touched.
* **Overbooking raises a number; it does not skip a check.** `limit = capacity + allowance` is handed to
  `claim_seat`, so `slot_allocations`' unique seat constraint still refuses two racing transactions the same seat.

**Not VERIFIED, and not ACCEPTED.** MP-13 is **IMPLEMENTED + TESTED (contract)**. The 33 behavioural tests — the
positive and negative capacity answers, the authorised and unauthorised overrides, the scope refusals, the audit
before/after, tenant isolation and the two-thread race — **did not execute** (B-5), no browser session was run, and the
migration is unapplied. Nothing was moved, renamed or deleted; no migration-manifest entry is owed.

**Counts.** **202** `.md` files under `docs/`, against Revision 75's measured 201 — the W5.2 report, exactly.

<!-- Revision 76 added 2026-11-28; Revisions 1–75 untouched. First revision whose feature is an exception to a
     capacity guard that a green suite already asserts — implemented by raising the ceiling, never by removing the
     check. -->
### Revision 77 — 2026-11-28 (W5.3 + W5.4: no-show grace and the cancellation deadline, both computed rather than asserted)

**Task:** `AMSDP-W5.3-W5.4-MP14-MP15-2026-11-28`. Immediately after Revision 76. Two rules that are about
*time* — BR §20/§21 (no-show grace, late arrival) and BR §19 (cancellation deadline) — implemented in one window
because they share one policy block, one module pattern and one hazard.

**One document registered (202 → 203 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `implementation/AMSDP_W5.3_W5.4_MP14_MP15_Attendance_And_Cancellation_Report_V1.0.md` | **20 342 B / 353 lines** | Both windows: BR §19/§20/§21 quoted clause by clause, the two pure modules that cannot change a status, why the indication is computed rather than stored (§20.3 made structural), the confirmation gate and the deadline gate, the **erasure hazard** in `appointment_config` and how it was closed, the 42 contract tests and the 17 blocked ones with their real results, the two defects the tests found, six owner decisions, and Governance and Skill Compliance |

**Code: two new pure modules, one refactor to keep a single status write, no migration.**

| File | Effect |
|---|---|
| `backend/appointment/attendance.py` | **new, `7 220 B / 149 lines`** — `evaluate` (late / potential no-show at any boundary minute), `inapplicable_reason` (`closed` / `present` / `no_slot`), `too_early_message`, `not_applicable_message` |
| `backend/appointment/cancellation.py` | **new, `4 876 B / 102 lines`** — `evaluate` (deadline arithmetic), `late_message`, and `LATE_CANCELLATION_CAPABILITY = "appointment.cancel_late"` |
| `backend/appointment/main.py` | `_apply_status_transition(..., detail=)` merges **server-computed** numbers into the audit event; `_write_status` / `_finish_status_change` hoisted so the cancel and no-show gates reach the one F-07 write without re-implementing it; `POST …/cancel` gained the §19.4 gate; `POST …/no-show` gained the §20.2 gate; new `GET …/attendance` |
| `backend/common/config.py` | `get_attendance_config` (grace 15, late grace **0** per §21.6), `get_cancellation_config` (cutoff **0** per §19.8), bounds 0–240 and 0–10080; malformed values fall back, zero is preserved |
| `backend/organization/appointment_config.py` | three policy fields on the existing audited `GET`/`PUT`, with all four policy groups written on every update so one feature cannot erase another |
| `frontend/lib/calendar/booking.js`, `frontend/lib/i18n.js` | three markers and three codes; three sentences in **both** `bn` and `en`, each with a next step |

**What actually ran**

| Command | Result |
|---|---|
| `pytest backend/tests/test_attendance_cancellation_contract.py -q` | **`42 passed`** — every grace and cutoff boundary asserted exactly (including *at* the boundary), present/closed/no-slot cases, the timezone-aware-`now` equivalence, malformed configuration, the capability matrix and the structural guarantees (one writer of `NO_SHOW`, no `detail` on the request model) |
| the four contract suites together | **`160 passed in 1.88 s`** (`var/w53_contract_tests.txt`) — W5.1, W5.2 and W4.5 unaffected |
| `pytest backend/tests/test_attendance_cancellation_api.py -q` | **`17 errors in 43.74 s`** — all at fixture setup, `127.0.0.1:5433 … Connection refused` (`var/w53_db_tests.txt`). **BLOCKED (B-5)**, recorded as errors rather than skipped |
| `node --test frontend/tests/attendance-refusal.test.mjs` | **`4 tests · 4 pass · 0 fail`** |
| `npm test` (frontend, whole suite) | **`649 tests · 647 pass · 0 fail · 2 skipped`** (`var/w53_frontend_suite.txt`) — the refusal-code count guard raised 20 → 23 with the reason written into the test |
| `npm run build` | **✓ Compiled successfully** (`var/w53_build.txt`) |
| route probe (in-process, no database) | `GET …/attendance`, `POST …/no-show`, `POST …/cancel`, `GET …/appointment-config` → **`401 authentication required`** on all four |

**What this revision settles**

* **The system still cannot assert a patient failed to attend.** The indication is computed, never stored; the only
  writer of `NO_SHOW` is an authorised staff request, and that is asserted structurally rather than promised.
* **Two defaults are zero because the rules say so.** BR §21.6 makes zero the late indicator's unconfigured rule and
  BR §19.8 makes "no deadline" mean cancel any time — so adding these features refuses nothing it used to allow.
* **A client cannot write to the audit trail.** The policy numbers reach the single status write as arguments, and the
  request model has no field that could carry them.

**Not VERIFIED, and not ACCEPTED.** MP-14 and MP-15 are **IMPLEMENTED + TESTED (contract)**. The 17 behavioural tests
did not execute (B-5), no browser session was run, and no screen offers the configuration or the confirmation. Six owner
decisions are raised — including **O-W5.4-3**: there is no patient cancellation path in this tree, so that half of the
consistency requirement is unmet for a path that does not exist rather than quietly satisfied. Nothing was moved,
renamed or deleted; no migration-manifest entry is owed.

**Counts.** **203** `.md` files under `docs/`, against Revision 76's measured 202 — the W5.3/W5.4 report, exactly.

<!-- Revision 77 added 2026-11-28; Revisions 1–76 untouched. First revision that implements two rules about time in
     one window, and refuses to store the only fact either of them could get wrong. -->

### Revision 78 — 2026-11-29 (Wave 6: audition made audible, a dead policy function surfaced, and a handoff verified without new code)

**Tasks:** `AMSDP-W6.1-MP04-2026-11-29`, `AMSDP-W6.2-MP47-2026-11-29`,
`AMSDP-W6.3-MP30-2026-11-29`. Immediately after Revision 77. Three windows that share one
shape: **most of what was requested already existed**, and the work was to find the small
part that did not.

**Three documents registered (203 → 206 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `implementation/AMSDP_W6.1_MP04_Voice_Pack_Audition_Report_V1.0.md` | **14 537 B / 229 lines** | Inspection of the whole voice-pack lifecycle (what already worked, with evidence), the finding that **audition was a label** — the preview returns a descriptor and no sound — the Bearer-vs-`<audio src>` constraint that shaped the design, the new audition module and panel, 25 tests, and the one gap deliberately left open: the terminal still speaks the bundled catalogue, not the published pack (O-W6.1-3) |
| `implementation/AMSDP_W6.2_MP47_Voice_Pack_Version_History_Report_V1.0.md` | **8 851 B / 156 lines** | `policy.versions_of` existed, was unit-tested and had **no consumer**, so versions rendered as unrelated packs, the rollback target was invisible and the next upload number was a guess that could `409`; the read-only `GET …/{id}/versions` route, `versionRows()` and `VersionList`, 12 tests, and what was deliberately not duplicated |
| `implementation/AMSDP_W6.3_MP30_Handoff_Verification_Report_V1.0.md` | **8 590 B / 120 lines** | MP-30 is *verification* by definition (PO-01), so the window wrote **no code**: four handoff surfaces inventoried, one rule shared by the board and the tracking page, the notification handoff defaulting to `mock`, 16 database-free tests passing and 22 blocked by B-5, and the human trial recorded **PENDING** rather than claimed |

**Code: two new front-end files, one new backend route, no migration, no schema change, no
permission-matrix change.**

| File | Effect |
|---|---|
| `frontend/lib/voice-pack-audition.js` | **new, `13 199 B / 382 lines`** — `auditionPath` (segment rule asserted byte-identical to `voice_pack_policy.SAFE_SEGMENT_RE`), `auditionClips` (manifest order, de-duplication, unsafe reported, bounded at 60), `createAuditionController` (single-flight, `BUSY`, object URL revoked on every exit, autoplay refusal reported) |
| `frontend/components/voice-packs/PackAudition.js` | **new, `6 663 B / 167 lines`** — controller created after mount, per-clip Play with status, refused clips listed with their reason, and the sentence that playback here is **not** proof of audibility |
| `backend/organization/voice_packs.py` | now `34 376 B / 772 lines` — new read-only `GET /{pack_id}/versions`: family = the unique-constraint tuple, `_visible_or_404`, `org.read`, `policy.versions_of` + `next_version` + `check_selectable`, **no `commit` and no audit write** |
| `frontend/lib/voice-pack-admin.js` | now `15 366 B / 398 lines` — `versionRows(history, selectedId)`: newest first, labels from server flags, one documented fallback |
| `frontend/pages/voice-packs.js` | now `25 878 B / 637 lines` — the audition panel, the `VersionList`, and a **second independent read** for the history whose failure cannot hide the pack |
| `frontend/lib/i18n.js` | now `114 480 B / 1 249 lines` — 18 keys in **both** `bn` and `en` (`vpAudition*` 14, `vpVersions*` 4) |


**What actually ran**

| Command | Result |
|---|---|
| `node --test frontend/tests/voice-pack-audition.test.mjs` | **`25 tests · 25 pass · 0 fail`** (`var/w61_audition_tests.txt`) |
| `node --test frontend/tests/voice-pack-versions.test.mjs` | **`12 tests · 12 pass · 0 fail`** (`var/w62_versions_tests.txt`) |
| `npm test` (frontend, whole suite) | **`674 / 672 / 0 / 2`** after W6.1, then **`686 / 684 / 0 / 2`** after W6.2 (`var/w61_frontend_suite.txt`, `var/w62_frontend_suite.txt`) — from `649 / 647 / 0 / 2` |
| `npm run build` | **✓ Compiled successfully**; `/voice-packs` **10.2 kB / 132 kB** → **10.6 kB / 133 kB** (`var/w61_build.txt`, `var/w62_build.txt`) |
| `pytest backend/organization/tests/test_voice_pack_policy.py -q` | **`50 passed in 0.13 s`** — the policy layer untouched by both windows |
| `pytest backend/queuing/tests/test_queue_events.py -q` | **`16 passed in 0.03 s`** — the call-event identity every handoff depends on |
| `pytest backend/tests/test_tracking_tokens.py` and `…/test_tracking_rate_limit.py` | **17 errors** and **5 failed** — every one `psycopg2.OperationalError … 127.0.0.1:5433 … Connection refused` (`var/w63_handoff_tests.txt`). **BLOCKED (B-5)**, recorded as errors rather than skipped |

**What this revision settles**

* **A label is not a capability.** "Audition" described a pack. It now plays one — and the
  report says in the same breath that playing here is not proof a facility's speakers work.
* **An unused policy function is a defect, not spare capacity.** `versions_of` was written,
  documented, tested and never called; the operator could not see the fact a rollback
  depends on. Exposing it needed one read-only route, not a new rule.
* **Verification can be the correct deliverable.** MP-30 produced no code because no missing
  behaviour was demonstrated — and the window says that plainly instead of shipping a
  workflow nobody asked for.

**Not VERIFIED, and not ACCEPTED.** W6.1 and W6.2 are **IMPLEMENTED + TESTED (frontend
rules + source contract + production build)**; their routes were never called with a
session, because B-5 keeps the API suites at fixture setup. W6.3 is **verified by
inspection and contract tests** only. **Audibility remains PENDING** (O-W6.1-1) — no
listening test was performed and none is claimed. The queue terminal still speaks the
bundled catalogue rather than the configured, published pack (**O-W6.1-3**); that was left
wired-open on purpose, with the two candidate designs recorded, because it changes the live
announcement path and can only be confirmed by listening. Nothing was moved, renamed or
deleted; no migration-manifest entry is owed.

**Counts.** **206** `.md` files under `docs/`, against Revision 77's measured 203 — the
three reports above, exactly. The W5.2 row's corrected size (**25 121 B / 441 lines**) was
verified present in Revision 76 in this session, replacing the earlier `25 169 B / 443`
figure.

<!-- Revision 78 added 2026-11-29; Revisions 1–77 untouched. First revision whose largest
     deliverable is a verification, and whose most important finding is a feature that
     looked finished because its button had the right word on it. -->



### Revision 79 — 2026-11-29 (Waves 7 and 8: the acceptance script proved everything that needs no database, and said plainly what it could not reach)

**Tasks:** `AMSDP-W7.1-MP31-2026-11-29` … `AMSDP-W7.5-SWEEP-2026-11-29`,
`AMSDP-W8-DOCS-2026-11-29`. Immediately after Revision 78; Revisions 1–78 untouched.

**Two documents registered (206 → 208 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `implementation/AMSDP_Wave7_Acceptance_and_Security_Report_V1.0.md` | **26 987 B / 343 lines** | The whole W7 evidence base: 105 paths / 145 operations across eight services, the 11-step MVP §12 script with per-step endpoint presence, the ten named milestone surfaces, the authorization boundary measured operation by operation (141 × `401`, one public `422`, three public reads failing on the connection, **zero** unauthenticated `2xx`), 50 persona capability assertions in both directions, the 24 MVP §11 gate checkboxes labelled one by one, and W7.2/W7.3/W7.4 recorded as **BLOCKED** rather than softened |
| `implementation/AMSDP_Wave8_Documentation_Handover_and_Readiness_Report_V1.0.md` | **20 974 B / 312 lines** | Handover: the tested build (`hackathon-mvp` @ `32ae59a`, plus 24 modified / 82 untracked files — stated, because HEAD alone does not reproduce it), the migration head read **offline** and what that does not prove, documentation reuse over duplication, mock integrations, the completion matrix whose **ACCEPTED column is empty throughout**, ranked hackathon risks, and the blockers with the owner action each needs |

**Code: one new tool, no product code change, no migration, no schema change, no permission-matrix
change.**

| File | Effect |
|---|---|
| `_tools/amsdp_acceptance_probe.py` | **new, ~330 lines** — `inventory` (each service's OpenAPI schema built in its own subprocess), `check` (MVP §11/§12 and milestone surfaces matched against the mounted operations, every operation probed once with no credential, persona matrix asserted both ways), `--json` for citation. It reads the **OpenAPI schema**, not `app.routes`: on this FastAPI version `app.routes` yields `_IncludedRouter` wrappers without `path`, and a naive walk under-reported the surface as 47 routes while missing every sub-router |


**What actually ran**

| Command | Result |
|---|---|
| `pytest` (whole backend tree) | **`13 failed, 598 passed, 1 012 errors in 1 876.05 s (31:16)`** — and **0** assertion-failure lines in the log; every failure block shows `Engine(postgresql+psycopg2://amsdp@127.0.0.1:5433/amsdp)` (`var/w7_backend_full.txt`) |
| that log, classified | **4 106** `Connection refused` / `OperationalError` mentions; the 13 failures are 7 in `test_queue_room_snapshot.py`, 5 in `test_tracking_rate_limit.py`, 1 in `test_seed_demo.py` — **all** connection attempts, no product defect |
| 7 database-free modules (`*_contract`, `role_coverage`, `collection_purity`, `schedule_audit_coverage`) | **`42 + 18 + 54 + 46 + 45 + 2 + 15` = 222 passed** |
| `test_token_numbering.py`, `test_queue_slip.py`, `test_wave3_qr_workflow.py` | **`20 + 35 + 28` = 83 passed** |
| `npm test` (frontend whole suite) | **`686 tests · 684 pass · 0 fail · 2 skipped · 4 479 ms`** (`var/w7_frontend_tests.txt`) |
| `npm run build` | **✓ Compiled successfully**, static pages **14/14** (`var/w7_frontend_build.txt`) |
| `alembic heads` | **`b8e4c1a7d930 (head)`** — one head (`var/w7_alembic_heads.txt`) |
| `_tools/amsdp_acceptance_probe.py check` | **`RESULT: PASS`** for endpoint presence and capability assertions; 145 unauthenticated probes → **141 × 401, 1 × 422 (login), 3 × 500 (public reads, no database), 0 × 2xx** (`var/w7_check.txt`, `var/w7_acceptance_report.json`) |
| `git ls-files` + `git grep` for credential shapes | no `.env` tracked (only `.env.example`); the only matches are synthetic fixtures `sk-abcdef…` in two `ai_factory` tests |

**What this revision settles**

* **An absence of evidence can be measured.** The window could not click, print, scan, listen or
  rehearse — so it measured what a machine can measure without a database and named the rest
  individually. 141 refusals and 50 capability assertions are evidence; they are not a demo.
* **A tool that under-reports is worse than no tool.** `app.routes` hid every mounted sub-router
  behind an `_IncludedRouter` wrapper. The first count (47 routes) was wrong; the schema count
  (105 paths / 145 operations) replaced it, and the correction is recorded rather than quietly fixed.
* **The test can be wrong and the matrix right.** A draft assertion forbade `queue.manage` to the
  receptionist. BR §27 grants it. The test was changed; the code was not.

**Not VERIFIED, and not ACCEPTED.** W7.1 is **IMPLEMENTED + TESTED** for every limb that runs
without PostgreSQL, and **BLOCKED (B-5)** for every journey, because all 11 §12 steps write.
W7.2 and W7.3 are **BLOCKED** — no browser, so MP-38 remains source-verified only even though
`1f16882` is present in the history. W7.4 is **PENDING** — no rehearsal, no timing, no audible
check was performed and none is claimed. W7.5 is **DONE** for suites, builds, secrets and audit
contracts, and **BLOCKED** for isolation, concurrency, rate limiting, log inspection and (absent
any tool) dependency scanning. The ACCEPTED column of the Wave 8 matrix is empty for every row.
No file was moved, renamed or deleted; no migration-manifest entry is owed.

**Counts.** **208** `.md` files under `docs/`, against Revision 78's measured 206 — the two reports
above, exactly (207 was measured after the Wave 7 report and before the Wave 8 report existed).

<!-- Revision 79 added 2026-11-29; Revisions 1–78 untouched. The revision whose most useful
     deliverable is a list of what could not be proved, and whose most dangerous temptation was
     to call a 401 a passing demo. -->

### Revision 80 — 2026-11-29 (Wave 7 readiness: the blocker was a port, not a missing database — and three of the four findings change what the next window must do)

**Task:** Wave 7 blocker resolution and verification readiness. Immediately after Revision 79;
Revisions 1–79 untouched.

**One document registered (208 → 209 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `implementation/AMSDP_Wave7_Blocker_Resolution_and_Verification_Readiness_Plan_V1.0.md` | **32 300 B / 387 lines** | A plan, not evidence: nine blockers with the exact missing prerequisite, the resolution, who must authorise it and the artefact that closes it; a ten-step dependency-ordered sequence; what can proceed now with no database, browser or people; and a four-part definition of what "Wave 7 exit criteria met" will require. **It closes nothing and marks nothing VERIFIED** |

**Code: none. Database access: none. Installs: none. Ubuntu contact: none.**

**The four findings**

1. **B-5 was recorded imprecisely.** Measured by TCP `connect()` only: `127.0.0.1:5433` (the port
   `common/database.py`, compose and CI default to) is **closed**; `127.0.0.1:55432` — the port
   earlier windows used for a whole-suite green pass and `alembic upgrade head` against PostgreSQL
   **16.4** — is **open**, 3 probes of 3. The blocker is therefore *authorisation to point the suite
   at a disposable database on 55432*, not an absent server. The listener's identity and version
   stay **unverified**: attributing them needs a connection this window did not have.
2. **No browser automation exists.** `frontend/package.json` devDependencies are `autoprefixer`,
   `postcss`, `tailwindcss`. The 55 `node:test` modules are pure-module and static-contract assertions,
   not rendered DOM. W7.2 needs an owner-authorised dependency or a human with a browser.
3. **No dependency scanner, and CI has no scan or lint gate.** The backend job is install →
   `alembic upgrade head` → `pytest`; the frontend job is `npm ci` → `build` → `test`. No
   `pip-audit`/`safety`/`bandit`/`trivy`/`npm audit`, no Dependabot. Unmeasured ≠ passing and ≠
   vulnerable.
4. **Backup/restore has its own prerequisite.** `_tools/pg_backup.sh` and `pg_restore_test.sh` run
   inside the `postgres:16` container by design, and Docker is absent, as is any host `pg_dump`.
   Pointing the suite at 55432 would not close MVP §11's "tested" clause.

**Re-derived arithmetic.** 72 test modules; **49** appear in the ERROR/FAILED summary, **23** never
did and thus ran with no database; 1 025 blocked = 1 012 errors + 13 failures; the 13 failures are
7 + 5 + 1 in three named modules; **0** assertion failures.

**One correction published, not silently fixed.** The Wave 7 report §6.1 recorded
`test_multidisplay.py` as "26 errors"; the captured log holds **34**. §6.1 now reads 34 with the
correction visible in place.

**Counts.** **209** `.md` files under `docs/`, against Revision 79's 208 — this document.

<!-- Revision 80 added 2026-11-29; Revisions 1–79 untouched. The revision that found the blocker was
     a closed port rather than an absent server, and said so without claiming the open one works. -->

### Revision 81 — 2026-11-29 (architecture correction: the runtime is the Ubuntu host, so one blocker row was measuring the wrong machine)

**Task:** revise the Wave 7 blocker-resolution plan for the real Windows/Ubuntu split. Immediately after
Revision 80; Revisions 1–80 untouched.

**No document added, removed, moved or renamed — the docs set stays at 209 `.md` files.** One document
revised: `implementation/AMSDP_Wave7_Blocker_Resolution_and_Verification_Readiness_Plan_V1.0.md` is now
**V1.1**, **59 129 B / 606 lines**. Revision 80 registered it at 32 300 B / 387 lines; that figure was
correct for the V1.0 file and is **left standing as history**, not overwritten.

| Change | Where |
|---|---|
| Amendment record naming what V1.0 got wrong, and why, with the superseded text marked in place | new §0 |
| The five entities that must not be confused: workstation · Ubuntu runtime host · demo database · proposed test database · historical 55432 | new §1.4 |
| What eight TCP probes of `192.168.68.108` did **and did not** establish | new §2.6 |
| B-1 gains a **transport** prerequisite (no SSH listener) · **B-10 added** · B-9 closed as a question · B-2 moved off the test database onto the deployment · B-4 reclassified as Ubuntu-native · B-5/B-6/B-7 re-pointed at `http://192.168.68.108:3100` | §3 |
| Proposed isolated `db`-only test container, three transport options, and the exact approvals each needs | new §3.3 |
| The browser arrangement: Windows browser, Ubuntu frontend, synthetic accounts, the correct board URLs | new §3.4 |
| Standing prohibition on the Ubuntu host, unchanged by the revision | new §3.5 |

**Measured, not assumed.** `192.168.68.108`: `22` closed (**no SSH listener**), `5432` closed, `5433`
**open**, `5434` and `55432` closed (**no second database instance**), `3100` and `8110` open. Local: no
`psql` / `pg_dump` / `pg_restore` / `docker`; `ssh` client present; `psycopg2` 2.9.13. Read-only — no
credential, no protocol handshake, no HTTP request, no login.

**One defect recorded against this window's own tooling.** An encoding-unsafe edit round-trip mangled the
plan's non-ASCII characters mid-revision; they were repaired by exact character-code replacement and
re-verified, and the defect is narrated in the plan's §9 rather than silently cleaned up. A document that
hides its own tooling faults has no standing to report anyone else's.

**Code: none. Database access: none. Installs: none. Ubuntu writes: none. Login or HTTP against the demo
instance: none.**

**Counts.** **209** `.md` files under `docs/`, unchanged from Revision 80 — this revision adds no file.

<!-- Revision 81 added 2026-11-29; Revisions 1–80 untouched. The revision that found the blocker
     register had been naming the wrong machine, and said so in the register's own words. -->

### Revision 82 — 2026-11-29 (test-database provenance: four names traced to the documents that created them, and the default that points at the runtime database)

**Task:** assess the four existing test-named databases on the Ubuntu instance for authorised reuse.
Immediately after Revision 81; Revisions 1–81 untouched.

**One document added:** `implementation/AMSDP_Ubuntu_Test_Database_Provenance_and_Reuse_Assessment_V1.0.md`,
**33 927 B / 502 lines**. The docs set goes from **209** to **210** `.md` files. No document was moved,
renamed, removed or retired, so no manifest entry is owed.

| What the assessment establishes | Where |
|---|---|
| All four names have a documented creator in this repository, with file and line — none is an orphan, and none was classified from its name | §1.2 |
| `amsdp_restore_test` is a **fifth** Ubuntu-side name, created and dropped by `_tools/pg_restore_test.sh`; its absence from the reported catalogue is consistent with a clean run — an inference from the script's control flow, not an observation | §1.1 |
| `amsdp` is simultaneously the runtime database, the dev-compose name, the CI service name and the code fallback — all on port `5433` | §1.3 |
| The only target guard in the project is `E:\Temp\amsdp_target_guard.py`: outside the repository, bound to port `55432` and the `amsdp_t10_` prefix, so **it cannot guard a `5433` target** | §1.3 |
| The Wave 7 local log was aimed at `5433/amsdp` — 1 026 occurrences, 1 012 setup errors, 2 052 `Connection refused`. A tunnel would have run the whole suite, `purge_org` included, against the runtime database | §1.4 |
| Migrations: 21 revisions, one head `b8e4c1a7d930`, one merge `a9c4e1f7b2d8`; the only untracked revisions are the two newest | §2.1 |
| Distance from head: runtime `amsdp` **2**, `amsdp_test` **9**, the `e6c1a9b3d5f8` pair **10**, `amsdp_seq4_test` **12** — all clean ancestors, none divergent | §2.2 |
| Classification: `amsdp_test` and `amsdp_ci_repro` are **reuse candidates subject to owner approval**; `amsdp_prepush_test` and `amsdp_seq4_test` are **historical evidence, preserve** | §4 |
| Recommendation: a **separate container with independent storage** (the T-2 shape, free port `5434`), because options A and B would place the test database on the same port as the protected one | §5 |

**A correction to Revision 81 and to register §33.** §33 left one question open — "whether `amsdp_demo` is
still the running database". The state supplied for this window answers it: **all eight running services
use `amsdp`**, and `amsdp_demo` does not appear in the reported catalogue at all. The plan's **B-2** row,
which requires the deployed head to be read "from `amsdp_demo`", therefore names a database whose existence
is now in question. That is recorded as owner question **Q-1**, not silently rewritten.

**Measured, not assumed.** `implementation/AMSDP_Wave7_Blocker_Resolution_and_Verification_Readiness_Plan_V1.0.md`
is **59 129 B / 606 lines** by direct measurement of the file, which closes the one figure Revision 81 had
asserted before observing it. The four `alembic_version` values are **owner-reported** and are attributed
as such throughout the assessment: no database was contacted, so nothing in this revision is VERIFIED.

**Code: none. Database access: none. Installs: none. Ubuntu writes: none. Login or HTTP: none.**

**Counts.** **210** `.md` files under `docs/` — **+1** on Revision 81.

<!-- Revision 82 added 2026-11-29; Revisions 1–81 untouched. The revision that stopped treating
     "test-named" as "disposable" and traced four database names back to the documents that made them. -->

### Revision 83 — 2026-11-29 (Product Owner decision: reuse `amsdp`; the separate container withdrawn; reseed completeness and the fail-safe harness designed)

**Task:** record the Product Owner decision of 2026-11-29 — reuse the existing Ubuntu PostgreSQL instance and
the existing `amsdp` database for development and integration testing — and produce the safe-reuse, reset and
test-safety plan it asks for. Immediately after Revision 82; Revisions 1–82 untouched.

**One document added:** `plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md`,
**68 595 B / 815 lines**. The docs set goes from **210** to **211** `.md` files. No document was moved,
renamed, removed or retired, so no manifest entry is owed.

| What the plan establishes | Where |
|---|---|
| `amsdp` is **conditionally suitable** as the single development/integration database — five gates, **four of them code that does not exist yet** (head revision, fail-safe harness, protected-org list, run lock) | §3.1 |
| Reset-and-reseed reproduces **5** of the eleven named items outright, **4** partially, and **1 not at all**: **voice configuration**, for which the schema and admin API exist but no generator writes a row | §4.2 |
| `seed/synthetic_scenario.py` **refuses `amsdp` by name** — correct behaviour, and the reason the 90-day half needs `--allow-db amsdp` explicitly; the runbook's advice to use a scratch database is now **stale** (A-5) | §4.3 |
| The tree's guards are all *inside* the tool: `seed_demo.reset()` has **no target check**, and `purge_org` — called by **31 of 72** test modules — has none either; the only real guard is a name-pattern in one tool, plus a script outside the repository bound to `55432` | §5.2 |
| Harness design: one in-repo module, three keys (`AMSDP_TEST_MODE`, `AMSDP_TEST_TARGET`, `AMSDP_TEST_CONFIRM`), fail-closed, **refusal is an error and never a skip**; four test classes; F-1…F-7 **designed, none written** | §5.3–§5.4 |
| Reset recommended as **B2** — operational tables reset, `audit_events` preserved — over **B1** `DROP DATABASE`, which conflicts with the append-only rule in `.clinerules` §3 | §6.1 |
| A 12-step sequence that **rehearses the restore before the reset** and treats a fall in `audit_events` as a failed reset | §6.3–§6.4 |
| Seven approvals named (A-1…A-7), of which **A-7 — the transport — is not closed by the decision**: reuse removes a database, not the missing shell on the host | §9 |

**Correction to Revision 82 and to register §34.** Both recorded the **separate container** (`5434`, the T-2
shape) as the recommendation. It is **withdrawn by the owner** and amended in place in both documents that
carried it — the assessment's **§9** (Amendment A-1) and the Wave 7 plan's **§11** — with the superseded text
preserved rather than deleted. **Q-1 is also partly answered:** `amsdp_demo` is a *designed* database
(`docker-compose.demo.yml:28`, `_tools/init_demo_env.sh:30`), so the name was never in doubt; only its present
existence is.

**Measured, not assumed.** The new plan is **68 595 B / 815 lines** by direct measurement of the file, and
`docs/` holds **211** `.md` files by direct count. **Code written: none** — the harness of §5 is a design.
**Database access: none** — no connection, query, DDL, migration, seed, reset or drop; **no service was
restarted or rebuilt; nothing was installed; nothing was committed.** Wave 7 remains **NOT ACCEPTED**.

**Counts.** **211** `.md` files under `docs/` — **+1** on Revision 82.

<!-- Revision 83 added 2026-11-29; Revisions 1–82 untouched. The revision that recorded the owner's
     decision to reuse `amsdp`, withdrew the separate-container proposal without deleting it, and put
     the safety boundary where it now has to live: inside the test harness. -->

### Revision 84 - 2026-11-30 (announcement voice samples: twelve Bengali audio files and their inventory registered; the absent Bangladesh English voice recorded as blocked, not filled)

**Task:** generate Edge TTS audio samples for the six AMSDP bilingual announcement templates,
Bangladesh-specific voices only, and place the finished samples inside the Windows repository for
Product Owner listening. Immediately after Revision 83; Revisions 1-83 untouched.

**One document added:** `assets/voice-samples/AMSDP_Voice_Samples_Inventory_V1.0.md`, **17,073 B /
281 lines** (`Get-Item ... .Length` on the final file, not an estimate). The docs set goes from **211**
to **212** `.md` files. No document was moved, renamed, removed or retired, so no manifest entry is
owed.

**One new folder registered:** `docs/assets/voice-samples/` - the location proposed by the Product
Owner in the task instruction. It holds binary sample audio plus the inventory. `docs/images/`
already establishes binary assets under `docs/`; no competing asset tree was created, and the
production tree `frontend/public/audio/` was deliberately not used, because it is served to browsers
and pinned by `scripts/que-006-audio/validate-audio-assets.mjs`, and because this window is sample
generation, not integration.

**Binary assets registered (12 audio files; not documents, not counted in the `.md` total):**

| Path (under `docs/assets/voice-samples/`) | Bytes | Duration |
|---|---:|---:|
| `bengali/bn-BD-NabanitaNeural/general-call.mp3` | 36,576 | 6.096 s |
| `bengali/bn-BD-NabanitaNeural/doctor-name.mp3` | 49,824 | 8.304 s |
| `bengali/bn-BD-NabanitaNeural/next-alert.mp3` | 37,872 | 6.312 s |
| `bengali/bn-BD-NabanitaNeural/counter-billing.mp3` | 33,120 | 5.520 s |
| `bengali/bn-BD-NabanitaNeural/laboratory.mp3` | 33,840 | 5.640 s |
| `bengali/bn-BD-NabanitaNeural/recall.mp3` | 41,616 | 6.936 s |
| `bengali/bn-BD-PradeepNeural/general-call.mp3` | 37,008 | 6.168 s |
| `bengali/bn-BD-PradeepNeural/doctor-name.mp3` | 50,544 | 8.424 s |
| `bengali/bn-BD-PradeepNeural/next-alert.mp3` | 38,592 | 6.432 s |
| `bengali/bn-BD-PradeepNeural/counter-billing.mp3` | 33,840 | 5.640 s |
| `bengali/bn-BD-PradeepNeural/laboratory.mp3` | 34,128 | 5.688 s |
| `bengali/bn-BD-PradeepNeural/recall.mp3` | 42,336 | 7.056 s |

Total **12 files, 469,296 B, 78.216 s**, MP3 24,000 Hz mono 48 kbps, all 12 SHA-256 distinct, all 12
re-hashed on Windows after transfer and identical to the Ubuntu originals. One further non-document
file, `english/README.txt`, states why no English sample exists.

**The gap this revision does not paper over: there is no Bangladesh English voice.**
`edge-tts --list-voices` (7.4.1) returns **318** voices, of which exactly **two** are `bn-BD`
(`bn-BD-NabanitaNeural` Female, `bn-BD-PradeepNeural` Male). `grep '^en-BD'` returns **nothing**, and
the ten `Multilingual` voices are Australia, United States, France, Italy, Korea and Brazil voices.
Because the instruction forbids silent substitution of Indian, US, UK or other locales, the English
half was **left ungenerated** and is recorded as **BLOCKED pending a Product Owner decision**, not as
done, not as forgotten. This is the item the next reader must not mistake for an omission.

**Evidence grade.** The audio files are **VERIFIED** (existence, format, full decode, distinct
digests, digest match across the two machines). Pronunciation and intelligibility are **NOT
VERIFIED** - that is the owner's listening step - and nothing in this window is **ACCEPTED**.

**Counts.** **212** `.md` files under `docs/` - counted with
`(Get-ChildItem docs -Recurse -Filter *.md -File).Count` - the +1 being the inventory named above.

<!-- Revision 84 added 2026-11-30; Revisions 1-83 untouched. The revision that generated the samples
     it was asked for and reported the one voice that does not exist instead of inventing it. -->

### Revision 85 - 2026-11-30 (revised doctor announcement and complete Bangla + English samples from a real demo record; twenty-four audio files and their inventory registered; the absent counter entity recorded, not faked)

**Task:** revise the doctor-name announcement to drop the redundant `ডা.`, take real values from the
running demo database, and generate all six announcement types in Bangla (both `bn-BD` voices) and
English (`en-IN-NeerjaNeural`, `en-IN-PrabhatNeural`), inside the Windows repository, for Product Owner
listening. Immediately after Revision 84; Revisions 1-84 untouched.

**One document added:** `assets/voice-samples/AMSDP_Voice_Samples_Revised_Inventory_V1.0.md`,
**29,672 B / 412 lines** (`Get-Item ... .Length` and `ReadAllLines().Count` on the final file, not an
estimate). The docs set goes from **212** to **213** `.md` files. Nothing was moved, renamed, removed or
retired, so no migration-manifest entry is owed.

**Twenty-four binary assets added** under the existing registered tree `docs/assets/voice-samples/`,
in a new `revised/` subfolder — the round-1 twelve are untouched and byte-identical:

| Voice | Locale / Gender | Files | Bytes | Duration |
|---|---|---:|---:|---:|
| `bn-BD-NabanitaNeural` | `bn-BD` / Female | 6 | 207,792 | 34.632 s |
| `bn-BD-PradeepNeural` | `bn-BD` / Male | 6 | 209,232 | 34.872 s |
| `en-IN-NeerjaNeural` | `en-IN` / Female | 6 | 204,768 | 34.128 s |
| `en-IN-PrabhatNeural` | `en-IN` / Male | 6 | 218,160 | 36.360 s |

Total **24 files, 839,952 B, 139.992 s**, MP3 24,000 Hz mono 48 kbps, **24 distinct SHA-256 digests**,
all 24 re-hashed on Windows after `scp` and compared row by row against the Ubuntu originals:
**0 differences**. All 24 pass a full `ffmpeg -f null` decode and carry signal (mean -16.8 to -22.9 dB,
peak -1.9 to -6.8 dB, nothing clipped).

**The values are a real demo record, not invented ones.** Read-only `SELECT`s against the `amsdp`
database (container `amsdp-db-1`) selected queue entry `qe-T-DR002-002`: token `T-DR002-002` (serial
**2**, spoken per `spokenTokenNumber()`), doctor `demo-dr-002` **Dr. Kamal Hossain**, primary chamber
**Chamber 101** (`BR1-101`), Main Branch of **Uposhak Hospital**. Template E uses the demo's own
**Pathology Lab** (`BR1-302`); no patient field was ever selected.

**The revision itself.** The stored name carries the honorific (`Dr. Kamal Hossain`), so prefixing
`ডাক্তার` onto it is exactly defect **F1.6**. The honorific is stripped once and re-added once — the
repository's own `doctorSegment()` rule — giving the spoken **`ডাক্তার কামাল হোসেনের চেম্বার`** (no
`ডা.`, no spoken hyphen, attached genitive) and **`Doctor Kamal Hossain's chamber`** in English. A
scripted scan of the twelve texts returned `forbidden-substring-scan: CLEAN`.

**Two things this revision records instead of papering over.** (1) **No counter exists in the schema** —
an `information_schema` scan for `%counter%` returns 0 rows and no room or department is a billing
point, so template D's counter number is a flagged **placeholder `1`**, not demo data; modelling a
service point is an open owner decision. (2) **`en-IN` is not a Bangladesh voice** — the catalogue still
holds no `en-BD` locale, so these two are Indian-English candidates named as such, an accepted policy
exception rather than a new capability. Also recorded: the DB stores **no Bangla-script doctor name**
(0 of 601), so `কামাল হোসেন` is a labelled transliteration; and these texts deliberately diverge from
the approved OD-3 wording in `frontend/lib/announcements/content.js`, which speaks no doctor name at all
(ANN-007) — a product decision, re-opened for the owner, with `content.js` unmodified.

**Evidence grade.** The audio is **VERIFIED** (existence, format, full decode, distinct digests, digest
match across both machines, level envelope, round-1 preservation). Pronunciation and intelligibility are
**NOT VERIFIED** — that is the listening step — and nothing here is **ACCEPTED**. **Database: read-only
SELECTs only**; no write, DDL, migration, seed or reset; **no service restarted or rebuilt; nothing
installed; nothing staged, committed or pushed** (`HEAD` still `32ae59a`).

**Counts.** **213** `.md` files under `docs/` - counted with
`(Get-ChildItem docs -Recurse -Filter *.md -File).Count` - the +1 being the inventory named above.

<!-- Revision 85 added 2026-11-30; Revisions 1-84 untouched. The revision that took the values from the
     database it was pointed at, fixed the doubled honorific at its source, and named the counter that
     does not exist in the schema rather than borrowing a room number for it. -->



---

### Revision 86 - 2026-11-30 (the doctor's name returns to the announcement as a configurable decision: one implementation report registered, OD-3 and ANN-007 recorded as superseded in part)

**Task:** `AMSDP-DNA-ANNOUNCE-2026-11-30`. The owner reversed the rule that a queue announcement never
speaks the doctor's name. The reversal is not a template edit: it is three stored slots resolved
most-specific-wins, two additive payload fields, a strict client gate, an admin screen and bilingual
copy. Immediately after Revision 85; Revisions 1-85 untouched.

**One document registered (213 → 214 `.md` files under `docs/`).**

| Document | Size | What it is |
|---|---|---|
| `implementation/AMSDP_Doctor_Name_In_Queue_Announcement_Implementation_Report_V1.0.md` | **21 191 B / 314 lines** | The three authorities and their slots, the seven routes as read from the source, the single resolver, the two payload fields, both audible paths, the screen and its ordered save plan, the real run evidence, the three defects found while verifying, and the limits (no browser, no live call, no listening test, two DB modules unexecuted) |

**Precedence, in one line, because it is the whole feature:** branch override → organization-wide →
platform → the constant `false`; `"inherit"`, follow and `"withdraw"` are never collapsed into
`false`, and `doctor_name_policy_source` says which authority spoke.

**Code changed (no schema change, no migration - the policy lives in the existing
`organizations.config` / `branches.config` JSON):**

| File | Effect |
|---|---|
| `backend/common/config.py` | **new in this window**: `get_doctor_name_announcement_config()` - the one resolver, plus `DOCTOR_NAME_ANNOUNCEMENT_DEFAULT = False` |
| `backend/organization/doctor_name_announcement.py` | **new**: three routers - organization `GET`/`PUT`, withdrawal `DELETE .../organization`, branch `GET`/`PUT`, platform `GET`/`PUT` (`platform.admin` only); every write audited before/after; scope from the token, foreign organization answered non-disclosingly |
| `backend/queuing/announcement_policy.py` | **new**: the queuing service's single read point; `policies_for_entries()` batches two queries per page (the `_rooms_for` pattern) |
| `backend/queuing/main.py`, `backend/queuing/recovery.py` | Publish `include_doctor_name` and `doctor_name_policy_source` on every entry and on the call response - additive only |
| `frontend/lib/queue/doctor-name-announcement.js` | **new, 16 267 B / 416 lines**: paths (including the withdrawal sub-path), strict readers, draft/diff/`savePlan` (platform → organization → branch, changed scopes only, `follow` → `DELETE`, platform scoped to `organization_ids: [orgId]`, refusal when `platform.admin` is absent) |
| `frontend/components/queue/DoctorNameAnnouncement.js` | **new, 11 225 B / 247 lines**: the three-slot card, resolved value and authority always visible, re-read after a mid-plan refusal |
| `frontend/pages/queue-settings.js` | Mounts the card beside the walk-in card; one import, one top-level `return` |
| `frontend/pages/queue.js`, `lib/announcements/{content,segments,call-announcer}.js` | The flag is honoured on both announcement paths - only a literal `true` speaks a name |
| `frontend/lib/i18n.js` | ~35 `dna*` keys, each present in Bangla and English |

**Evidence (real runs).** Frontend suite **710 tests / 708 pass / 0 fail / 2 skipped**; targeted
**29/29**; `npm run build` **exit 0** (`/queue-settings` 5.11 kB / 120 kB); policy tests **25 passed**.
The two DB-backed modules (`test_doctor_name_announcement_api.py`,
`test_queue_doctor_name_announcement.py`) **were not executed**: fixture setup fails because
PostgreSQL refused on `127.0.0.1:5433`, and an unrelated DB module fails identically, so this is
environmental rather than a regression. No browser run, no live API call, no listening test -
**VERIFIED is not claimed.** Nothing staged, committed, pushed or deployed; the Ubuntu `amsdp`
database was not touched.

**Recorded in three places, deliberately.** This revision registers the report and its evidence; the
work-package register **§36** carries the work-package view; the QUE-006 gap analysis
**Appendix D Amendment A-2** records OD-3 and ANN-007 as *superseded in part, 2026-11-30* -
**superseded, never erased** - and keeps the parts that still stand (the unspeakable token, DQD-011;
the privacy criterion; the absent per-doctor pronunciation field; the room question).

**Counts.** **214** `.md` files under `docs/` - counted with
`(Get-ChildItem docs -Recurse -Filter *.md -File).Count` - the +1 being the report named above.
Nothing was moved, renamed or deleted, so no migration-manifest entry is owed.

<!-- Revision 86 added 2026-11-30; Revisions 1-85 untouched. The revision that turned a product
     prohibition into a configurable decision without losing the safe default, and that reported the
     two unexecuted modules as unexecuted. -->

### Revision 87 - 2026-11-30 (environment record: SSH access is confirmed, so `127.0.0.1:5433` on Windows was never the Ubuntu database — recorded once, in `.clinerules` §13 and the runbook's Amendment A-1)

**Task:** make the owner-confirmed Windows→Ubuntu development environment and database access route
permanent, so the connectivity investigation cannot repeat. Instruction/documentation change only — no
schema, no database, no service, no test run.

**The correction this revision records.** The DB-backed backend modules
(`test_doctor_name_announcement_api.py`, `test_queue_doctor_name_announcement.py` and 37 others — **39 of
the 75** backend test modules touch the database)
failed at fixture setup with `Connection refused` on `127.0.0.1:5433` because **nothing configured a
target**: `backend/conftest.py` sets no environment variable, `backend/common/database.py` reads only
`os.environ`, no backend module loads a dotenv file (the root `.env.local` is read only by
`scripts/que-006-audio`), and there is no `.env` on this workstation — so the development default resolved to
`postgresql+psycopg2://amsdp@127.0.0.1:5433/amsdp`, which is *Windows loopback*. `192.168.68.108:5433`
was reachable throughout. The owner's established route is **SSH to the host and
`docker compose exec db psql -U amsdp -d amsdp`**, which needs neither the LAN port nor a Windows-side DSN.

| What changed | Where |
|---|---|
| New normative section: the two machines, 5432/5433, the Windows-loopback rule, correct access from Ubuntu, discover-before-you-operate, synthetic-data safeguards, "connectivity blocks only DB-backed verification", and the **do-not-re-ask** troubleshooting rule | `.clinerules` **§13** (new; §1–§12 untouched) |
| Routing and index pointers, so the section is found without being told | `.clinerules` §4 (Docker/deployment row), §10 (two bullets) |
| Operational procedure of record: **Amendment A-1**, with inline supersession markers on §1.2, §2 rule 3, §6.1 and the §11 SSH row — marked, never deleted | `implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` **§13** |
| Runbook row re-measured and annotated | this index, line 1578 |

**Conflict recorded, not silently resolved.** The 2026-11-29 decision reused `amsdp` for development
*and integration testing* **conditionally**, behind five gates of which four are unwritten
(`plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md`). The 2026-11-30 instruction is
stricter for **destructive** tests: none against `amsdp`/`amsdp_demo`, a dedicated test database for
them, and no database or role creation without an approved plan. Both stand; for destructive tests the
later instruction governs, and the reuse condition remains unmet.

**Boundary observed.** No SSH session, no connection, query, DDL, migration, seed, reset or drop; no
service, compose file, `.env` or credential change; no DB-backed test run; nothing staged, committed or
pushed. Environment facts are owner-stated; the only corroboration on this workstation is
`~/.ssh/known_hosts` containing `192.168.68.108` — a read, not a connection. **Nothing is VERIFIED**
under §7. The PO-10 loopback-binding decision remains open and unexecuted.

**Counts.** **214** `.md` files under `docs/` — unchanged (no document added, moved, renamed or
retired, so no manifest entry is owed). Runbook re-measured at **45,366 B / 773 lines**.

<!-- Revision 87 added 2026-11-30; Revisions 1-86 untouched. The revision that wrote down a working
     SSH route so that "the database refused on 127.0.0.1" can never again be mistaken for "the host's
     database is down". -->

### Revision 88 - 2026-11-30 (Wave 7 measured, not asserted: a repeatable read-only probe, 8/8 services and 60/60 anonymous refusals verified on the running deployment, the schema drift and the unreachable `/track/<token>` route found, and one earlier finding corrected)

**Task:** finish a repeatable **read-only** live-deployment probe, take the first measurement of the running Ubuntu
deployment with it, and resume authorised work. The probe and its measurement are what this revision registers;
**no product code was changed.**

**Documents and instruments registered (1 new document, 1 new tool).**

| Path | Size | What it is |
|---|---|---|
| `docs/testing/AMSDP_Wave7_Live_Readonly_Verification_Record_V1.0.md` | 21,941 B / 311 lines (measured at Revision 89; the 19,269 B / 289-line figure first written here was an inference and is superseded — the file grew by the O-3 disposition) | The measurement record: the four assertions, the four runs, findings F-1…F-4, what it refuses to claim, Governance and Skill Compliance (§6), reproduction |
| `_tools/amsdp_live_readonly_check.py` | 15,932 B / 370 lines, SHA-256 `99B3A815…2DC2F` | The instrument. Health-with-identity; every `GET` the deployment's **own** `/openapi.json` publishes must refuse an anonymous caller; frontend page inventory; deployed `alembic_version` compared with the head this tree expects (read through alembic's script directory, no connection opened). `GET` only; exit `0`/`1`/`2`; `--json` evidence |

**The distinction it fixes.** `_tools/amsdp_acceptance_probe.py` proves what **this tree** mounts. Nothing proved
what the **deployment** serves — so "the deployment is fine" and "the deployment is stale" were both assertions.
The two instruments are now complementary and both read-only.

**Measured on `192.168.68.108`** (deployment built from committed HEAD `32ae59a`):

| Fact | Value |
|---|---|
| Service health | **8/8** `200`, each naming itself (`identity` 8110 … `audit` 8117) |
| Anonymous refusal | **60/60** published `GET` routes refused (`401/403/404/405/422`); **99** paths enumerated from eight `/openapi.json` documents; **0** anomalies; no `PUBLIC_BY_DESIGN` exception needed; no write verb issued |
| Frontend | root `200`, build `Pk4biChrNDCE7MirGh61l`; **18 served / 5 absent** of 23 inventoried routes |
| Schema | deployed `e1b7c4a9d236` — **equal to the committed head** (19 tracked version files ⇒ `e1b7c4a9d236`); the **working tree** head is `b8e4c1a7d930`, two migrations ahead, both untracked. The probe **fails** on that gap (exit `1`), by design |

**Three findings, one of them a correction of an earlier revision.**

1. **F-1 — schema drift, recorded and expected.** The host lacks the columns the two untracked migrations add, so
   **MP-09** and **MP-13** cannot be verified against this instance until an authorised commit + rebuild + migration.
   None was attempted (§13.5).
2. **F-2 — the QR → tracking journey is unreachable at HEAD.** `frontend/next.config.js` rewrites `/track/:path*` to
   the appointment service, which matches the **page** path too: `/track/x` on `3100` answers `404` with
   `server: uvicorn` and `{"detail":"not found"}`, while `/queue-display/a/b` answers `200 text/html`. The page is in
   the image (`pages-manifest.json` maps `"/track/[token]"`; `ls .next/server/pages/track` lists `[token].html`), so
   this is routing, not a missing build — and the URL a patient is handed
   (`backend/common/tracking_tokens.py:63`, encoded into the printed QR) therefore never reaches it. Proposed, **not
   applied**: delete that one rule (the `/api/v1/track/:path*` rule already serves the page), rebuild, re-measure.
   Owner decision **O-3** — *approved and executed the same day; the change, its tests and its build evidence are
   **Revision 89***. The deployment is unchanged until it is rebuilt (O-4).
3. **F-3 — MP-38's deployed-bundle defect no longer exists.** Revision 64 concluded the deployed frontend predated
   `1f16882`; the served chunk `[branch]-39a28babfd48c4ee.js` now calls `tr(` **0×** and uses the page's own
   translator `S("dispScope")`. The correction is published; MP-38 stays **not ACCEPTED** (still no browser run).

**Statuses.** No package changed status. The probe is **IMPLEMENTED** and **TESTED** (four runs, exit `0` and `1`
both observed); its HTTP results are **VERIFIED** by second artefacts. Nothing is ACCEPTED.

**Boundary observed.** `GET` requests only. On the host: one `SELECT version_num`, plus `ls`/`cat` of the frontend
container's own build artefacts — reads. No database, role, schema, migration, seed, reset or drop; no container
restarted; no credential read or echoed; nothing staged, committed or pushed; no destructive git. The SSH account name
remains unrecorded (O-1). Two analysis scripts under `%TEMP%` are not repository artefacts.

**Open.** **O-3** — *decided 2026-11-30*: approved and executed, see Revision 89; only the host-side rebuild remains.
**O-4** whether the host is
rebuilt from a committed tree, closing F-1 for MP-09/MP-13 **and** deploying the F-2 fix, or those packages are recorded
unverifiable against this instance. **O-1**, **O-2** (§37) and the PO-10 loopback-binding decision stand.

**Counts.** **215** `.md` files under `docs/` — 214 at Revision 87 plus this record, counted with
`Get-ChildItem docs -Recurse -Filter *.md`. No file was moved or renamed, so no migration-manifest entry is owed.
Register **§38** appended; §1–§37 untouched.

<!-- Revision 88 added 2026-11-30; Revisions 1-87 untouched. The revision where the deployment stopped being
     an assumption: a probe that can be re-run, and a measurement that corrected one of our own findings. -->

### Revision 89 - 2026-11-30 (O-3 executed: one rewrite removed so `/track/<token>` is a page again — proved by the tests and by the compiled routing table, with the deployment still serving the old image)

**Task:** carry out the Product Owner's decision **O-3** — the narrowly scoped correction of finding **F-2** — and report
it with IMPLEMENTED, TESTED and VERIFIED kept apart. No other work package was touched, nothing was committed, and the
host was not rebuilt or restarted.

**The change.** In `frontend/next.config.js` exactly one rewrite was removed, and it is named in the diff rather than
described:

```
-      { source: '/track/:path*', destination: 'http://appointment:8005/api/v1/track/:path*' }
```

Nothing else in that file changed: `/api/v1/track/:path*` and every unrelated rule are as they were, and a comment now
records why no rewrite may cover `/track/` (it is the page, and the URL printed on every slip). Compiled rewrite count
**23 → 22**. No tracking page, tracking API, QR generation, slip layout, schema, migration, data or service was touched.

**The tests** (`frontend/tests/next-config-rewrites.test.mjs`, the existing owner of rewrite correctness — no new test
framework was introduced): the tracking test now requires `/api/v1/track/<token>` **and** `/api/v1/track/<token>/qr` to
be proxied exactly once to `appointment:8005`; a new `F-2` test requires `/track/<token>` to match **no** rewrite; a new
derived invariant walks `pages/`, samples dynamic segments (`[token]` → `/track/sample`), and asserts that **no page route
is captured by any rewrite** — the general form of F-2, so a screen added tomorrow is covered.

| Measurement (this tree, 2026-11-30) | Result |
|---|---|
| `tests/next-config-rewrites.test.mjs` | **12/12 pass**, exit `0` |
| Whole frontend suite (`node --test`, TAP) | **712 tests / 710 pass / 0 fail / 2 skipped**, exit `0`. Baseline immediately before the change: **710 / 708 / 0 / 2** — +2 tests, no regression |
| `npm run build` | exit `0`, "Compiled successfully", 14/14 static pages, `/track/[token]` in the route table (1.59 kB) |
| `.next/routes-manifest.json`, read back | 22 rewrites; `/track/:path*` **absent**; `/api/v1/track/:path*` present with regex `^/api/v1/track(?:/((?:[^/]+?)(?:/(?:[^/]+?))*))?(?:/)?$`; that regex matches `/track/<43 chars>` **not at all** and matches `/api/v1/track/<43 chars>` and `…/qr` |
| `.next/server/pages-manifest.json` | `"/track/[token]"` → `pages/track/[token].html` |

**The record's own figures, re-measured rather than re-asserted.** The probe was run again at the end of this window
(`python _tools/amsdp_live_readonly_check.py --host 192.168.68.108`, no `--ssh`, exit `0`): **8/8** services `200` and
self-identifying; **8 + 34 + 2 + 10 + 9 + 21 + 13 + 2 = 99** paths enumerated from the eight `/openapi.json` documents;
**5/5 + 21/21 + 2/2 + 7/7 + 7/7 + 12/12 + 4/4 + 2/2 = 60/60** `GET` routes refusing anonymously; frontend root `200` with
buildId `Pk4biChrNDCE7MirGh61l`; **18 served / 5 absent** of 23 inventoried pages, `/track/x` still among the absent.
Revision 88's headline numbers are therefore confirmed. Two *size* figures were not: the record is **21,941 B / 311
lines**, not the 19,269 B / 289 lines inferred there, and that cell has been corrected in both places it appears. The
probe's own 15,932 B / 370 lines and SHA-256 `99B3A815…2DC2F` **are** confirmed — full digest
`99B3A815D1F2CA22283633242228AE273610B848878FE51497D95752C7B2DC2F`, read with `Get-FileHash -Algorithm SHA256`.

**Statuses.** F-2 is **IMPLEMENTED** (the change exists in the tree and is reachable) and **TESTED** (named tests pass,
the build succeeds, the compiled routing table was read back). It is **not VERIFIED**: the running deployment is still
the pre-fix image built from `32ae59a`, so `/track/<token>` is still `404` on the host, and no browser or probe has yet
observed the fixed route. Nothing is ACCEPTED.

**Boundary observed.** Only `frontend/next.config.js` and `frontend/tests/next-config-rewrites.test.mjs` were edited.
Read-only `GET`s against the host for the probe re-run; no SSH this window, so no database read either. No database,
role, schema, migration, seed, reset or drop; no container restarted; no image rebuilt; nothing staged, committed or
pushed; no destructive git; no owner-authored document modified. Scratch scripts live in `%TEMP%` and are not repository
artefacts. The account name stays unrecorded (O-1).

**Open.** **O-4** — commit the two untracked migrations and this fix, rebuild the frontend image on the host, migrate to
a **named** revision, then re-run the probe expecting `/track/x` to move from `absent` to `served` and assertion 4 to
pass; a phone-side scan of a printed slip's QR is the last step. **O-1**, **O-2** (§37), **PO-10** stand.

**Counts.** **215** `.md` files under `docs/` — unchanged (`Get-ChildItem docs -Recurse -Filter *.md`); no document was
created, moved or renamed, so no migration-manifest entry is owed. Register **§39** appended; §1–§38 untouched apart from
status pointers to it.

<!-- Revision 89 added 2026-11-30; Revisions 1-88 untouched. The revision where a recorded finding became a change,
     and the change was measured instead of announced. -->

### Revision 90 - 2026-11-30 (O-4 prepared, not executed: the migration graph reconciled to a single head, a 2-file commit specified, and a fifth finding — the printed QR points at `localhost`)

**Task:** prepare the Product Owner's **O-4** deployment decision as an evidence-based brief, without executing any part
of it. No stage, commit, push or merge; no build; no migration; no restart; no host change; no database operation; no
product code edited; no working-tree change discarded. O-4 is **not approved** and nothing here promotes any package.

**Document created.** `docs/deployment/AMSDP_O4_Deployment_Readiness_Decision_Brief_V1.0.md` — **43,480 B, 592 lines**,
SHA-256 `9D22DC97654E66C6059039C46E2B7AFF0E849A660EB2283879155F3C6832C80B`. New file, so no overwrite and no movement;
no migration-manifest entry arises. Row added above.

**What the assessment established, with its evidence.**

1. **The migration graph has exactly one head — `b8e4c1a7d930`.** All **21** revision files parsed offline, twice: the
   repository's `scripts/que-006-w3-voice-config/check_migration_graph.py` and a scratch enumerator outside the
   repository. One base (`5f3fce6757cf`), one merge revision (`a9c4e1f7b2d8` ← `b3d7e91f6a24`, `f8a2b3c4d5e6`), no
   dangling parents, every revision an ancestor of the head. The two untracked migrations form a **linear chain** on top
   of the deployed `e1b7c4a9d236`; they are not competing heads.
2. **The earlier "single head" evidence was right; the O-3 narrative's "two-headed" phrase was wrong.** Withdrawn in the
   brief §3.2, with both mechanisms that produce the false reading: the *historical* two-head state recorded in
   `a7c3f19d2b64`'s docstring (fixed 2026-11-22 by reparenting) and a parser that captures only the first line of a
   two-line `down_revision` tuple — which is exactly what this session's first enumerator did before the parse was
   corrected. Naming the revision is still recommended, for a different reason: `head` is a moving target.
3. **The fix is a build-time artefact.** Rewrites are compiled into `.next/routes-manifest.json`; restarting the
   container cannot deploy it, and only the `frontend` service is affected. The page is already in the running image.
4. **The migrations are not required by O-3.** The tracking journey reads `tracking_tokens` and `tracking_rate_buckets` —
   the latter created *at* the deployed revision. The pending migrations add `queue_entries.priority_*` and
   `appointments.is_overbook` / `overbook_reason`, which nothing in the journey reads. Both are additive, idempotent,
   table-rewriting-free on PG 16, and reversible column-for-column.
5. **New finding F-5.** `backend/common/tracking_tokens.py:34` defaults the public base URL to
   `http://localhost:3100`; the host `.env` does not set `AMSDP_PUBLIC_BASE_URL`, and **neither Compose file nor
   `.env.example` mentions it**, so the container cannot receive a LAN URL as configured. Every printed slip therefore
   encodes `localhost`, and a phone scan cannot work even after F-2 is fixed. The phone step must be reported
   **blocked**, not failed — a separate, separately-approved change (brief §11).
6. **A latent rebuild hazard.** `frontend/Dockerfile` runs `npm install` then `COPY . .`, with **no `.dockerignore`**, and
   the host has `frontend/node_modules` (100 packages, `next` 14.2.35, mtime 2026-11-16). A rebuild overlays host state
   onto the image, so it is not reproducible from the commit alone. Today the versions agree (host, container and
   committed lockfile all 14.2.35), so the hazard is latent; the brief recommends building from an archive of the commit.
7. **Two O-3 figures re-measured and corrected:** the diffstat is `+8/−2` and `+67/−10` (not the carried-over
   `+10/−2` / `+77/−12`); the tree carries **33** modified / **148** untracked paths (147 before this brief existed),
   split 14/14/4/1 and 37/26/76/9. Corrected in the brief; register §39's own measurements are unaffected — those were
   test and build results, not line counts.

**Host state read (read-only, over SSH).** Branch `hackathon-mvp`, HEAD `32ae59a`; **dirty = 2**, both untracked
documents; `frontend/next.config.js` **unmodified**; **19** migration files; image `amsdp-frontend:latest`
`b00a1aaadf6a` (2 days old); buildId `Pk4biChrNDCE7MirGh61l`; 485 G free. So a `git pull --ff-only` is clean, and the
fix is genuinely absent from the host — the premise every O-4 step rests on.

**Boundary observed.** Workstation: file reads, `git status`/`diff`/`numstat`, two offline graph enumerators (one in
`%TEMP%`). Host: `git rev-parse`, `git status`, `ls`, `grep` of one non-secret `.env` key, `docker compose images`,
`docker compose exec … cat/grep` inside the running container. **No `SELECT` against any database.** No secret read or
echoed; the account name stays unrecorded (O-1). No write of any kind on either machine.

**Statuses.** Unchanged and kept apart: the O-3 fix is **IMPLEMENTED** and **TESTED**, **not VERIFIED** (the host still
serves the pre-fix image), **not ACCEPTED**. The brief is an assessment — it is not evidence of deployment. O-4 is
**unapproved**; F-1 and now F-5 remain open.

**Open.** **O-4a** (frontend-only rebuild — recommended, no database change), **O-4b** (commit the migrations *with* their
consumer code, back up, upgrade to `b8e4c1a7d930`, rebuild backends), **F-5a** (base-URL configuration and one reprinted
slip), plus **O-1**, **O-2** (§37) and **PO-10**.

**Counts.** **216** `.md` files under `docs/` (215 at Revision 89, plus this brief), counted with
`Get-ChildItem docs -Recurse -Filter *.md`. No file moved or renamed.

<!-- Revision 90 added 2026-11-30; Revisions 1-89 untouched. The revision that prepared a deployment decision by
     reconciling the graph first, and that found the phone journey blocked by a URL rather than by the routing. -->


### Revision 91 - 2026-11-30 (F-5a prepared: the public tracking base URL verified as configuration — the change, the merge proof and the tests, with nothing applied)

**Task:** `AMSDP-F5A-PUBLIC-TRACKING-BASE-URL-PREPARATION-2026-11-30`. Preparation and verification of one setting only:
no host `.env` modification, no Compose edit, no container rebuilt, recreated or restarted, no QR generated or printed,
no database read or written, nothing staged, committed or pushed, and no pre-existing working-tree change touched. The
only repository change besides this document set is a **test addition**. F-5 remains **open**; nothing in O-4 is
approved or promoted.

**Document created.** `docs/deployment/AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md` — **27,463 B, 388 lines**,
SHA-256 `0DD75559CBAE571A80FE19F9E7DE106DA46FDE6232E764E3C96BD2138D8BDBC9`. New file, so no overwrite and no movement; no
migration-manifest entry arises. Row added under `deployment/` above.

**What the preparation established.**

1. **The file the task named does not exist.** The module is `backend/common/tracking_tokens.py` (`:32-34` the
   `localhost` default, `:41-44` `public_base_url()`, `:57-63` `tracking_url()`); `backend/appointment/tracking.py`
   consumes it (`:186`, `:338`). Recorded as a correction to the task, not a change to the tree.
2. **One service decides every printed code.** `backend/queuing/slip.py:294-299` draws a **relative** `qr_url` and
   reads no base URL at all, and no frontend build parses one (`NEXT_PUBLIC*` appears nowhere in `frontend/`).
3. **`.env` alone is inert.** Compose reads `.env` for interpolation only; `x-backend-env` (`docker-compose.yml:27-33`)
   forwards exactly `AMSDP_DATABASE_URL` and `AMSDP_JWT_SECRET`, so the variable cannot reach the container as
   configured. Host `.env` read for **names only**: 7 keys, no match — F-5 confirmed from the deployment side without a
   value being read or copied.
4. **The change is two parts, plus a documented example.** A per-service `environment:` block on `appointment`
   (`<<: *backend-env` + `${AMSDP_PUBLIC_BASE_URL:-http://localhost:3100}`) and one `.env` line
   (`AMSDP_PUBLIC_BASE_URL=http://192.168.68.108:3100`, the Product Owner's confirmed reachable address); `.env.example`
   gains a commented entry. The shared-anchor alternative is recorded with its cost (8 recreations, not 1).
5. **Recreate, never rebuild, never `restart`.** The value is read at call time and no code changes, so no image is
   involved; but a changed `environment:` is container configuration, so `docker restart` silently keeps the old value.
   Exact command: `docker compose up -d --no-deps appointment`.
6. **URL formation is TESTED, not asserted.** Five new database-free tests in
   `backend/tests/test_wave3_qr_workflow.py` (new section §1b, lines 117–201): environment-on-every-call, the QR matrix
   for the configured host differing from the `localhost` matrix, the four trailing-slash variants plus a preserved
   path prefix, the blank/unset fallback, and the slip's relative `qr_url`. **28 → 33 passed**; a mutation plugin
   outside the repository (deleted) made three of them fail, so they are not tautological. The product file was
   deliberately **not** edited for that proof: it already carries uncommitted work.
7. **The Compose diff was validated without being applied.** Candidate built outside the repository, parsed by the
   host's Compose **2.40.3** with `config --no-interpolate` (a plain `config` prints the DSN and signing key, so it was
   deliberately avoided), then read back with PyYAML: 10 services, `services_with_var: ['appointment']`, both inherited
   keys intact, queuing unchanged, demo overlay also 1 occurrence. `/tmp` scratch deleted and verified empty.

**Open.** **F-5** (until V6 on a real phone), **F-5a** execution as approvals **A-1…A-8**, **O-F5a-1** (a production
guard for the silent `localhost` fallback), **O-F5a-4** (a cosmetic `localhost` hint at
`backend/seed/seed_demo.py:1082`, recorded and **not** changed), plus **O-4a**/**O-4b**, **O-1**, **O-2** (§37) and
**PO-10**. A **reprint cannot produce a QR** (`already_issued`), so V5/V6 need an entry whose appointment has no active
token — recorded so a verifier does not read a correct system as a failure.

**Counts.** **217** `.md` files under `docs/` (216 at Revision 90, plus this report), counted with
`Get-ChildItem docs -Recurse -Filter *.md`. No file moved or renamed.

<!-- Revision 91 added 2026-11-30; Revisions 1-90 untouched. The revision that prepared a one-line setting by proving
     where it has to be written, rather than by writing it. -->

### Revision 92 - 2026-11-30 (F-5a applied under PO approval A-1…A-5: configuration VERIFIED on the host, phone journey still open)

**Task:** `AMSDP-F5A-PUBLIC-TRACKING-BASE-URL-APPLICATION-2026-11-30`. The scope was exactly the five approved acts:
A-1 (Option A, per-service), A-2 (Compose change on the Ubuntu host), A-3 (one host `.env` line), A-4
(`docker compose up -d --no-deps appointment`), A-5 (read-only V1–V3). **Not** done, by instruction: any appointment,
queue entry or tracking-token creation, token issuance, slip printing, V4–V7, O-4a deployment, any commit/push/rebuild, any
migration/reset/seed, `docker-compose.demo.yml` or `.env.example` changes, and any decision on O-F5a-1.

**What was verified before applying.** The live `appointment` block was the reviewed "before" state (`environment:
*backend-env`, line 129). The host `docker-compose.yml` is the **same content** as the reviewed Windows copy: host SHA-256
`b1675b23c5868df6a43320c30f8d2eb4beb5d6de9f2697b506baa3d7f02dfa2e`, 6,244 B, LF; the Windows copy is 6,416 B **CRLF**, and
with `\r` stripped it hashes to the same `b1675b23…` and the same 6,244 B — the 172-byte gap is exactly one CR per line, so
the raw-hash difference is line endings, not a configuration discrepancy. Stack before: 10/10 `Up 4 hours (healthy)`,
Compose `2.40.3+ds1-0ubuntu1`. Host `.env`: 7 keys, **no** `AMSDP_PUBLIC_BASE_URL`. Host repo: `docker-compose.yml` and
`.env.example` clean; 3 pre-existing untracked entries (`..env.swp`, the O-1 netfilter proposal, the readiness/migration
run record), untouched.

**Applied (two changes, one container).**
1. `docker-compose.yml`, **one hunk at line 129**, `+6/−1`: `environment: *backend-env` replaced by an
   `environment:` mapping carrying the three F-5a comments, the inherited `<<: *backend-env`, and
   `AMSDP_PUBLIC_BASE_URL: ${AMSDP_PUBLIC_BASE_URL:-http://localhost:3100}`. `b1675b23…` 6,244 B → `d0b13741…`
   6,553 B (+309 B, 172 → 177 lines). Written by a self-checking script that aborts unless exactly one `  appointment:` and
   one anchor line are found, no CR byte exists and the key is absent — so a re-run cannot double-apply.
2. Host `.env`: one appended line, `AMSDP_PUBLIC_BASE_URL=http://192.168.68.108:3100`. Proved to be the **only** change
   without echoing a value: `head -n -1 .env` hashes to `72a5f08a…`, the pre-change file's hash; 469 → 518 B, 11 → 12 lines,
   whole file `b3c0e350…`.
3. `docker compose config --quiet` → parse OK; resolved model **10 services**, the literal key **once**, on `appointment`.
4. `docker compose up -d --no-deps appointment` → `Recreate / Recreated / Starting / Started`, **one** container. **No**
   `--build`, **no** `docker restart`. The image ID is identical before and after
   (`sha256:9638b1215dc50f27421b3f9ab6d367f8776d728bbf4598e69b5842a8b731ab07`), which is the evidence that this was runtime
   configuration. Container `325b9f0c…` → `ff0c6e86…`, restarts `0`.

**Rollback recorded before acting.** `/home/shomonrobie/f5a_rollback` (mode `700`, **outside** the repo so it cannot be
staged): `docker-compose.yml.f5a-bak` (`b1675b23…`, 6,244 B), `dotenv.f5a-bak` (`72a5f08a…`, 469 B, mode `600`), plus the
pre-recreation container identity. The `.env` copy should be deleted once this is accepted.

**V1–V3, actual results.** V1 **PASS** — `printenv AMSDP_PUBLIC_BASE_URL` → `http://192.168.68.108:3100`, exactly, nothing
else printed. V2 **PASS** — `_tracking_url('X'*43)` inside the container →
`http://192.168.68.108:3100/track/XXX…` (43 X), no `localhost`; the unset fallback (`http://localhost:3100/…`) and the
`rstrip("/")` path were demonstrated **in-process only** and nothing persisted. V3 **PASS (reachability only)** — from the
Windows LAN client: `/` = `200 text/html`, `/track/` = `308` → `/track`, `/track/<43 synthetic X>` = `404`
`application/json` with **`server: uvicorn`**, i.e. the frontend still proxies `/track/*` to the appointment service. That
last row is **O-4a's** gap, not an F-5a failure, and the record does not read it as one. Health: `health/ready` `200`,
0 `error|traceback` lines in 10 minutes, other nine services untouched.

**Correction found by executing (§14.5).** The §9 V2 command was wrong for the deployed image:
`from common.tracking_tokens import tracking_url` raises `ImportError` because the running image carries the **committed**
51-line module, while `DEFAULT_PUBLIC_BASE_URL`/`public_base_url()`/`tracking_url()` exist only in the **uncommitted Windows
working tree**. The deployed code path is `backend/appointment/tracking.py:96-100::_tracking_url()`, which also reads the
variable at call time — both are correct for F-5a, but the tested code and the deployed code are currently different files
(**O-F5a-9**). The §9 row is superseded by §14.5 and was deliberately left unrewritten.

**Open.** **F-5 stays OPEN** (phone journey unrun); F-5a configuration is IMPLEMENTED + applied + **VERIFIED** at V1–V3,
**not** ACCEPTED. V4/V5 are business writes (approval A-6 not given); V6/V7 need O-4a plus a physical scan (A-7).
New: **O-F5a-5** (demo project not updated — still falls back to `localhost`), **O-F5a-6** (the change lives only on the
host; the Windows copy is deliberately unapplied — must be committed from the tree that carries it before O-4a),
**O-F5a-7** (host repo now `M docker-compose.yml`, uncommitted by instruction; 3 pre-existing untracked entries untouched),
**O-F5a-8** (stale `..env.swp` could silently revert `.env` if recovered — flagged, not touched), **O-F5a-9** (two URL
implementations must converge). Carried: **O-F5a-1**, **O-F5a-4**, **O-4a**/**O-4b**, **O-1**, **O-2**, **PO-10**.

**Counts.** **217** `.md` files under `docs/` — unchanged, because this revision added **no new document**: the record is
§14 appended to the existing preparation report, which grew from 27,463 B / 388 lines to **46,296 B / 636 lines**,
SHA-256 `312E2A1C8FE3B126D11A7D3933F4EB31739A0551AE86260E2C62AEF5BE34104D`. The `deployment/` row above was updated to the
new size in the same act. No file moved or renamed; no migration-manifest entry arises.

<!-- Revision 92 added 2026-11-30; Revisions 1-91 untouched. The revision that wrote the one line, then proved it arrived —
     and found that the code the tests cover is not the code the container runs. -->

### Revision 93 - 2026-11-30 (O-F5a-9: the duplicate URL builders consolidated to one reader, with the deployment half left honestly open)

**Task:** `AMSDP-F5A-PUBLIC-TRACKING-BASE-URL-CONSOLIDATION-2026-11-30`. Inspect both URL-formation implementations,
choose one authority, prepare the smallest safe consolidation, pin it with database-free tests, and state what deployment
parity requires. **No host change**: no `.env` or Compose edit, no `docker compose` verb at all (no recreate, restart or
rebuild), no database access, no appointment/token/queue entry/slip created, nothing staged, committed or pushed. F-5
remains **open**.

**Root cause — a refactor in flight, not a defect.** `backend/appointment/tracking.py:96-100` at `HEAD` (`32ae59a`, the code
in the running image) read `AMSDP_PUBLIC_BASE_URL` itself and `tracking_qr` encoded `_tracking_url(token)` (`:278`) with an
inline `qrcode.QRCode`. The **uncommitted** Windows tree carries the W3.2/W3.3 extraction into
`backend/common/tracking_tokens.py` (`DEFAULT_PUBLIC_BASE_URL`, `public_base_url()`, `tracking_url()`). Two implementations
existed in **different places**, not two designs in one tree; the divergence surfaced only because §9's V2 command imported
a name the image does not carry (§14.5).

**Authority chosen:** `common/tracking_tokens` — `public_base_url()` / `tracking_url()`. Five verified reasons, none of them
the name: `common` has **0** service imports (measured), so reversing the edge would make one service import another;
`queuing/slip.py` already imports the same module for issuance; `_tracking_url`'s own docstring names the shared builder and
its body is `return tracking_url(raw_token)`; the tests target it; the HTTP surface is unchanged. Equivalence was checked
state by state — unset, `""`, `"/"`, configured, `//`, path prefix all agree; **only a whitespace-only value diverged**
(`"   /track/<token>"`, a URL no phone can open).

**What changed — one expression.** `public_base_url()` gained `.strip()` before `.rstrip("/")` so "blank" means blank, plus
the docstring that states the single-reader invariant. Everything else (`_tracking_url` delegating, `qr_png(tracking_url(token))`,
the removal of `hashlib`/`hmac`/`secrets`/`generate_raw_token`/`Patient`) was **already** in the working tree from W3 and was
ratified, not rewritten. `os` stays (used at `:302` for `AMSDP_AVG_SERVICE_MINUTES`); `_tracking_url` stays (the seam §14.4
V2 was verified through, and `test_queue_slip.py:307` asserts it). No stale imports or duplicate implementations remain.

**Tests — four added, two modules run, no database.** `tests/test_wave3_qr_workflow.py` §1c: (1) a scan of every `.py`
outside the test trees proves the set of files mentioning `AMSDP_PUBLIC_BASE_URL` is exactly `{"common/tracking_tokens.py"}`;
(2) the service module contains no variable read, no `localhost:3100`, no hand-built f-string, and does delegate; (3) the
deployed seam and the shared builder agree across **8** states; (4) the URL is base + `/track/` + token, nothing else.
**37 passed in 1.15s** (was 33); `tests/test_queue_slip.py` **35 passed in 1.31s** (in-process `sqlite://` only). Both new
guards were proved non-tautological: the `HEAD` text fails tests 1–2 (1 occurrence of the variable, 1 of its own f-string),
and replaying the superseded rule over the parity table yields **1 mismatch — the whitespace-only case**. DB-backed modules
remain **unexecuted** (§13.5).

**Deployment parity — this is not a two-file commit.** Every `common.*` import of `appointment/tracking.py` was resolved
against `HEAD` with `git cat-file -e`: `common/qr.py`, `common/pii.py` and `common/queue_view.py` are **untracked and absent
at `HEAD`**, so an image built from only the two tracking files cannot import. The coherent set is
`common/tracking_tokens.py` (M), `appointment/tracking.py` (M), `common/qr.py` (??), `common/pii.py` (??),
`common/queue_view.py` (??), `common/queue_tokens.py` (M), `common/models.py` (M), `appointment/main.py` (M),
`queuing/slip.py` (??), `tests/test_wave3_qr_workflow.py` (??), `tests/test_queue_slip.py` (??). Post-deployment proof is
specified read-only in report §15.6 (the §9 import command succeeding *is* the parity evidence), and the environment half
stays §14's Compose + `.env`.

**Status.** O-F5a-9 **code half: RESOLVED — IMPLEMENTED + TESTED**; **deployment half: OPEN** (needs the coherent commit and
a rebuild, neither authorised, so neither done — the container still runs `HEAD`'s inline rule, which is equivalent for every
non-whitespace state). F-5a stays IMPLEMENTED + applied + **VERIFIED (V1–V3)**; F-5 stays **OPEN**; the QR journey is **not**
verified; nothing is ACCEPTED. **O-F5a-5** (demo still `localhost`), **O-F5a-6** (host-only Compose change), **O-F5a-7**
(uncommitted host config) and **O-F5a-8** (stale `..env.swp`) were recorded and **deliberately not implemented**.

**Counts.** **217** `.md` files under `docs/` — unchanged, because this revision added **no new document**: the record is §15
appended to the existing preparation report, which grew from 46,296 B / 636 lines to **64,798 B / 877 lines**, SHA-256
`92313D84F6F0A58DC8F50B5CB461569CABEF2B697C8EE74D31BAF0D0C56D185E`. The `deployment/` row above was updated to the new size
and to name §15 in the same act. No file moved or renamed; no migration-manifest entry arises.

<!-- Revision 93 added 2026-11-30; Revisions 1-92 untouched. The revision that found two URL builders, kept the one that has
     no service imports, moved a single expression — and refused to call the deployment converged, because no image was built. -->





### Revision 94 - 2026-11-30 (Git publication: the wave 1-6 backlog committed and pushed under `.clinerules` §14)

**Authority:** the Product Owner clarification of 2026-11-30, recorded as `.clinerules` **§14** — Cline on the Windows
workstation is the sole contributor and may stage, commit and push completed, tested work without per-commit permission;
publication only, with no database, migration or deployment authority. Executed act recorded as register **§44**.

**Published (fast-forward, no force, no rewrite):** `4f1c18b` backend (51 files, +15,610/−151); `f0268e8` frontend (40
files, +6,923/−39); `f5a5471` documentation and governance (83 files, +17,632/−13). `git push origin hackathon-mvp` →
`32ae59a..f5a5471`; local `HEAD` = remote `f5a5471d9954ea97f9acf20541d13d4abd42d366`, `rev-list --count` = **0**.

**Verified before committing:** **190 passed** across the seven database-free backend modules; frontend `npm test` → **712
tests, 710 passed, 0 failed, 2 skipped**; import closure `IMPORT_OK` for `appointment.main`, `queuing.main`,
`organization.main`, `queuing.slip` and the tracking modules (no connection attempted). Every PostgreSQL-backed module
stays **unexecuted** (§13.5) and is reported as unexecuted.

**Deviation, recorded:** per-package commits were not achievable — the packages share files (`queuing/main.py` carries the
slip, priority and announcement routes; `common/models.py` carries the priority and overbooking columns), so a hunk-level
split would have produced a tree that cannot import. The smallest **import-closed layers** were published instead, each
commit message enumerating the packages it contains.

**Excluded:** the eight `.tmp_*.txt` scratch files (untracked, **not** gitignored; `.tmp_pat.txt` was never read, never
committed — flagged to the Owner as an open item), no `.env`, credential, key or swap file. **Unchanged by publishing:**
O-F5a-9's deployment half and F-5 stay **OPEN** (the host image still runs `32ae59a`, and converging it needs a rebuild
that §14.3 does not authorise); O-F5a-6 (host-only Compose change) is untouched. When this revision was written the register
measured 319,398 B / 2,961 lines, before the three-line provenance note added in `bcc3385`; no document was added, moved or
renamed — **217** documents, no migration manifest entry.

<!-- Revision 94 appended 2026-11-30; Revisions 1-93 untouched. -->

### Revision 95 - 2026-11-30 (F-5a / O-F5a-9 / O-3 deployed: the appointment and frontend images rebuilt from published source)

**Authority:** Product Owner execution order of 2026-11-30, "Deploy AMSDP Tracking Journey — F-5a + O-3" —
`appointment` and `frontend` only, no other service, no database act. Executed act recorded as register **§45**;
deployment evidence in **§16** of the F-5a preparation record; probe re-run in **§13** of the Wave 7 record.

**Published:** `7f1eaf0` (the host-only Compose edit reconciled into `docker-compose.yml`, +6/−1, plus
`backend/tests/test_deploy_config.py` — 5 DB-free tests pinning the single-consumer contract without PyYAML) and
`37b4dba` (`backend/appointment/cancellation.py` dual-mode import plus
`backend/tests/test_service_import_modes.py`). Both pushed fast-forward; remote = local = `37b4dba`.

**Host convergence, with one recorded transport deviation.** The host's GitHub SSH auth is unavailable in batch
(`Permission denied (publickey)`; keys present, no agent), so the published **objects** travelled as a verified
`git bundle` and were fetched into `refs/remotes/origin/hackathon-mvp`; SHAs unchanged, `git merge-base
--is-ancestor` proven at each step, `32ae59a → 7f1eaf0 → 37b4dba`. The host's `M docker-compose.yml` was dropped
only after blob equality `7ff039b5…` was shown on host, workstation and incoming commit — nothing was lost. The
host carried **two** untracked documents, not three; both preserved.

**Incident I-1, recorded.** The image from `7f1eaf0` crash-looped: `ImportError: attempted relative import with no
known parent package` at `/app/cancellation.py:35` — the container runs flat modules, the suite imports the package,
and this file lacked the try/except pair its siblings already carry (`main.py:40`, `reports.py:84`). Fixed,
published as `37b4dba`, pinned by an import-mode test **proven discriminating** against the pre-fix file. The
service was unhealthy `12:21:18Z → 12:24:49Z`; `frontend` unaffected; rollback images not needed.

**Deployed and verified:** appointment `sha256:6c367fc…` (from `37b4dba`), frontend `sha256:342bdbc…` (from
`7f1eaf0`; no frontend file differs at `37b4dba`), both built from a clean worktree because the working tree held
312 MB `node_modules`, 60 MB `.next` and ≥5 `__pycache__` directories and no `.dockerignore` exists. Container
generates `http://192.168.68.108:3100/track/<token>` (no `localhost`); `/track/x` returns the Next page
(`200 text/html`); `/api/v1/track/…` and `…/qr` answer `server: uvicorn`; one reader of the variable in the image
(`common/tracking_tokens.py:55`); image rewrite rules **22** = the tested config, with no `/track` source; the other
eight services' `StartedAt` unchanged; `alembic_version` `e1b7c4a9d236` before **and** after. Live probe exit `1`,
one finding (F-1, expected), `/track/x` **served** → **F-2 closed**.



**Status:** F-5a configuration **VERIFIED in the image**; **O-F5a-9 CLOSED**; **O-3 VERIFIED**; **O-F5a-6 and
O-F5a-7 CLOSED**; **F-1** still open and expected (the two pending migrations stay unapplied); **O-F5a-5** still
open (demo project); **O-F5a-8** (`..env.swp`) **not found** at this read and **not** removed by this task; **F-5**
remains **OPEN** — nine tokens are `active` but only `token_hash`/`token_prefix` are stored, so no raw token can be
recovered for a printed slip, and issuing one is an unapproved business write (**A-6**). **ACCEPTED:** nothing.

**Counts.** **217** `.md` files under `docs/` — unchanged: this revision adds no document, only appends. The F-5a
preparation record grew 64,798 B / 877 lines → **79,511 B / 1,083 lines**; the Wave 7 record 21,941 B / 311 lines →
**24,973 B / 350 lines**; the register now measures **326,702 B / 3,051 lines**. Both document rows above were
updated to the new sizes in this same act. No file moved or renamed — no migration-manifest entry arises.

<!-- Revision 95 appended 2026-11-30; Revisions 1-94 untouched. -->

### Revision 96 - 2026-11-30 (A-6 attempted: the printed-slip QR journey has no eligible candidate — zero writes)

**Authority:** Product Owner approval of **A-6** (2026-11-30) for one controlled synthetic appointment — issue one
tracking/queue token, print its slip with QR, scan with a phone on the LAN. Executed act recorded as register **§46**;
the eligibility record in **§17** of the F-5a preparation document; the probe-side statement in **§14** of the Wave 7
record.

**Outcome: stopped at candidate selection, nothing written.** A-6's own §2 stop rule applies — no patient,
appointment, doctor, schedule or other business record may be created to make the test possible, and no raw token may
be reused or reconstructed. The slip is queue-entry based only (`backend/queuing/slip.py:333` preview, `:352` print; no
appointment-level slip route exists), and it needs an entry **linked to an appointment** (`no_appointment`,
`slip.py:115-116`) whose appointment holds **no active token** (`already_issued`, `slip.py:119-120`;
`common/tracking_tokens.py:106-108` never replaces an active token).

**Survey (read-only `SELECT`s, container `psql`, no login, no writing request):** **11** queue entries, of which **1**
is appointment-linked; **12** token rows, **9 `active`**, all in `m9b-org`; **20,497** audit rows; **0**
`queue.slip_printed` — no slip has ever been printed on this deployment. The one linked entry `30711903-…`
(`T-M9B-DO-001`) points at appointment `023e05ea-…155c`, which holds an active token created `2026-11-23 13:58:51Z`, so
its slip would print `already_issued`; the other ten entries carry `appointment_id = NULL`, so their slips would print
`no_appointment`. `demo-org-001` does hold **48** token-free appointments (**21** future; four `CONFIRMED`/`BOOKED`,
each with **0** queue entries) — enough for the *token* half, but the slip, and therefore the printed QR a phone must
scan, cannot exist without a queue entry.

**Why no token was minted anyway:** a standalone issuance would leave that appointment `already_issued` permanently, and
a slip printed afterwards would carry **no QR at all** — minting before the owner chooses would destroy the test it was
meant to enable. **A-6 therefore remains unconsumed** and available for the approved option.

**No-write proof, measured:** post-check equals pre-check — 642 appointments, 11 queue entries, 12 tokens (9 active),
20,497 audit rows, 0 `queue.slip_printed`. No migration, seed, reset, drop, deployment, restart, `.env` or Compose
change.

**Tests actually run:** `backend/tests/test_queue_slip.py` — **35 passed** (SQLite in-memory, database-free), including
by name `test_an_already_issued_token_is_never_replaced`, `test_a_walk_in_slip_prints_the_token_alone` and
`test_a_qr_is_issued_when_everything_lines_up` (3 passed / 32 deselected). PostgreSQL-backed modules stay
**unexecuted** (§13.5) and are not claimed.

**Status:** **F-5 OPEN** (unchanged); **A-6 granted, not consumed**; **F-1 OPEN, expected**; **O-F5a-5 OPEN**;
**ACCEPTED: nothing.** Minimum additional approval, compared with exact record writes: **A-6b** (recommended — check in
`demo-appt-2026-11-30-05`, then print its slip with `issue_qr: true`), **A-6c** (token plus a QR card, no slip
payload), **A-6d** (revoke and re-issue, not recommended — invalidates a card already in a patient's hands). The
physical phone scan is an owner act under every option.

**Counts.** **217** `.md` files under `docs/` — unchanged: this revision adds no document, only appends. The F-5a
preparation record grew 79,511 B / 1,083 lines → **86,931 B / 1,178 lines**; the Wave 7 record 24,973 B / 350 lines →
**27,073 B / 377 lines**; the register 326,702 B / 3,051 lines → **331,175 B / 3,110 lines**. Both document rows above
were updated to the new sizes in this same act. No file moved or renamed — no migration-manifest entry arises.

<!-- Revision 96 appended 2026-11-30; Revisions 1-95 untouched. -->

### Revision 97 - 2026-11-30 (A-6b attempted: the deployment refused the approved check-in — zero writes, two parity defects named)

**Authority:** Product Owner approval of **A-6b** (2026-11-30) — check in `demo-appt-2026-11-30-05`
only, treat its 10:30 as Bangladesh local time, follow the normal workflow, make only the listed
synthetic writes, print the slip and scan it on a phone, and **stop if the workflow refuses it,
without trying an alternative write**.

**Outcome: refused by the deployment at the first writing call; nothing written; A-6b
unconsumed.** Login as `receptionist` returned **200** (the earlier **401** was my own `.env`
extraction — the stored hashes verify the configured values, proven by a bcrypt comparison inside
the `identity` container that printed only variable names). `POST
/api/v1/appointments/demo-appt-2026-11-30-05/check-in` returned **503**; the service log shows
`psycopg2.errors.UndefinedColumn: column appointments.is_overbook does not exist`, raised at
`/app/main.py:1807 check_in_appointment` -> `:910 _scoped_write_appointment`. A read-only
authenticated `GET /api/v1/appointments?date=2026-11-30` also returns **500**. A read-only slip
preview returned **404 `{"detail":"Not Found"}`** — FastAPI's route-not-found, not
`_scoped_entry_or_404`'s `"queue entry not found"` — and introspection of the deployed `queuing`
image confirms **13 routes, no `/slip`, no `priority`, no `slip.py`**.

**No-write proof, measured.** Post-check equals pre-check: **642** appointments, **11** queue
entries (**0** for the approved appointment), **12** tokens / **9** `active` (**0** for it),
**20,497** audit rows, **0** `queue.slip_printed`, **68** `queue_sequences`; the appointment is
still `CONFIRMED` at `10:30`, `demo-br-001`, `demo-dr-008`. No migration, seed, reset, drop,
deployment, restart, password reset, `.env` or Compose change; the only side effects were four
authentication requests and two read-only `GET`s.

**Two independent parity defects.** (1) The database is at `alembic_version = e1b7c4a9d236`,
so `f2c8d1a4b907` and `b8e4c1a7d930` (published in `4f1c18b`) are unapplied, while the
`appointment` image was rebuilt *after* that commit — and because SQLAlchemy selects every mapped
column, **every** authenticated appointment read and write fails, not just overbooking. **F-1 is
escalated from "expected" to BLOCKING.** (2) The `queuing` image was built **2026-11-26 22:03 +06**,
before the slip feature existed, so the printed slip and its QR **do not exist** on this
deployment — the order's last two steps would have failed even if check-in had succeeded.

**Correction to Revision 95 / F-5a §16.** The statement that O-3 was verified "in the image" holds
for the `AMSDP_PUBLIC_BASE_URL` propagation and for the `appointment` image; it does **not** hold
for the stack, because a second image in the same stack is four days stale with respect to the
routing the journey needs. Per-image verification was mistaken for whole-stack verification. Also
noted and **not** silently repaired: F-5a §16's "section 13 of the Wave 7 record" cross-reference
does not resolve (that document ends at §11).

**Tests actually run: none new.** This was an operational execution against the live deployment;
PostgreSQL-backed suites stay **unexecuted** (§13.5) and are not claimed. Previously recorded
`backend/tests/test_queue_slip.py` 35 passed is unchanged and does not cover this defect.

**Status:** **A-6b attempted, zero writes, unconsumed, directly re-runnable**; **F-5 OPEN**;
**F-1 OPEN and BLOCKING**; **O-F5a-5 OPEN**; deployment parity **FAILED**; **ACCEPTED: nothing.**
Unblocking set, needing separate approval (§13.5, §14.3): back up `amsdp` and apply
`f2c8d1a4b907` -> `b8e4c1a7d930`; rebuild and recreate `queuing`; re-run A-6b unchanged. Proposed
gate: a deployment is not complete until `alembic heads` equals the database's `alembic_version`
**and** every service whose code changed in the deployed commit has been rebuilt afterwards.

**Counts.** **218** `.md` files under `docs/` (217 at Revision 96, plus this report), counted with
`Get-ChildItem docs -Recurse -Filter *.md`. Sizes after this revision: the new report **16,259 B /
265 lines**; the F-5a preparation record 86,931 B / 1,178 lines → **89,701 B / 1,219 lines**; the
register 331,175 B / 3,110 lines → **337,132 B / 3,192 lines** (the figure includes the §47.9
publication line appended after this revision's first commit, `56cd311`). The F-5a row above was updated to
the new size in this same act and the new report's row inserted in the `implementation/` table. No
file moved or renamed — no migration-manifest entry arises.

<!-- Revision 97 appended 2026-11-30; Revisions 1-96 untouched. -->



### Revision 98 - 2026-11-30 (F-1 cleared technically, `queuing` redeployed, A-6b re-run: every step up to the printed QR passes — the print and the scan are still the owner's)

**What this revision registers.** The unblocking set Revision 97 asked for was approved and executed,
and its evidence is written in four places: the new report
`implementation/AMSDP_F1_Migration_and_Queuing_Redeploy_Remediation_Report_V1.0.md`, §19 of the F-5a
preparation record, §48 of the work-package execution register, and Appendix I / Amendment A-6 of the
master roadmap. This revision adds the new report's row to the `implementation/` table above, updates
the F-5a row, and records the outcome.

**Backup proved restorable before anything was migrated.** `backups/amsdp_amsdp_20261130-194254.sql.gz`,
SHA-256 `9e897491…`, `gzip -t` clean, restored into a **throwaway** database that returned **34 tables**
and counts equal to live at `e1b7c4a9d236`, then dropped. `amsdp` itself was never the test target.

**Migrations.** `e1b7c4a9d236` -> `f2c8d1a4b907` -> `b8e4c1a7d930`: two additive revisions applied once,
a second `upgrade head` a **no-op**, `alembic current` = `alembic heads` = `b8e4c1a7d930`, the seven new
columns present, row counts unchanged. **F-1's technical cause is closed** — authenticated appointment
reads and writes are no longer refused — but see the non-claims below.

**A third defect, found only because the rebuild was attempted.** Rebuilding `queuing`
(`8bbaf0c2d7d8` -> `744402976267` -> `6f19657f93ac`, rollback tag `amsdp-queuing:pre-a6b`) exposed
`slip.py`'s unguarded `from .main import …`, which fails under `uvicorn main:app`: a **500** on the slip
route that 35 green tests could not see, because the tests import `queuing.slip` while the container
imports `slip`. Fixed in commit `2392b20` with a regression test; `test_queue_slip` **36 passed**,
mutation-proved. Lesson recorded: a green suite proves only the import graph the suite uses.

**A-6b, executed unchanged on `demo-appt-2026-11-30-05`.** Check-in **201** (entry `6a2773a0-…`, token
`T-DEMO-D-001`, position 1), slip preview **200**, print **200** with `audit_action=queue.slip_printed`,
QR **200 / `image/png` / 677 B**, tracking **200** through `AMSDP_PUBLIC_BASE_URL`, and the saved QR's
SHA-256 equals the served copy. The database moved exactly as designed: queue entries 11 -> 12, active
tokens 9 -> 10, audit rows 20,499 -> 20,503. Only `queuing` was recreated (`StartedAt 13:50:15Z` against
nine services at `06:25:43Z`), 10/10 healthy. The 20,499 baseline is explained rather than waved away:
§47's 20,497 predates two pre-existing `request.denied` rows at 13:25:49Z and 13:26:18Z.

**What is still not claimed.** The physical thermal print and the phone scan on `192.168.68.0/24` are the
Product Owner's manual acts and were **not** performed here, so **F-5 stays OPEN** and **ACCEPTED:
nothing**. **O-F1-1** (test-suite residue organisations inside `amsdp` — observed, deliberately not
cleaned) and **O-F1-2** (no GitHub credentials on the Ubuntu host, so the host tree is one published blob
on top of `ed7239f`, not a clean checkout) remain open.

**Index correction made in this revision.** The A-6b report's row sat in the `audit/` table although the
document lives in `implementation/`; it was moved to the correct table and its size and description
updated. No file moved or renamed, so no migration-manifest entry arises.

**Counts.** **219** `.md` files under `docs/` (218 at Revision 97, plus this report), counted with
`Get-ChildItem docs -Recurse -Filter *.md`. Sizes after this revision: the new report **24,069 B / 374
lines** (§10.1, added after the first owner attempt); the A-6b execution record 16,259 B / 265 lines -> **17,584 B / 287 lines** (Appendix A); the F-5a
preparation record 89,701 B / 1,219 lines -> **93,530 B / 1,267 lines** (§19); the register 337,132 B /
3,192 lines -> **343,871 B / 3,278 lines** (§48, including the §48.9 publication line written back in
the follow-up commit); the master roadmap -> **96,272 B / 1,039 lines**
(Appendix I / Amendment A-6). The code fix `2392b20` is on `hackathon-mvp`; this revision and the four
document edits are published together in one docs commit, whose SHA is recorded in register §48.9.

<!-- Revision 98 appended 2026-11-30; Revisions 1-97 untouched. -->



### Revision 99 - 2026-11-30 (the owner's phone scan recorded: V6's rendering half VERIFIED, the physical print still open — F-5 narrowed, not closed)

**What this revision registers.** The Product Owner supplied a **phone screenshot** of the public tracking page
that a **scan of the generated QR** opened. It is recorded at the grade `.clinerules` §7 permits and no higher,
in five places: **§20** of the F-5a preparation record (the full record), the **Appendix A addendum** of the A-6b
execution report, **§10.2** of the F-1 remediation report, **§7.1** of
`operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md`, and **§49** of the work-package execution
register. This revision updates the four affected rows above and records the outcome.

**The three levels, kept apart as instructed.**

| Level | Status |
|---|---|
| **QR scan → the public tracking page renders** | **VERIFIED** — owner-supplied screenshot: host `192.168.68.108`, token `T-DEMO-D-001`, **Dr. Rezaul Karim**, **Main Branch**, **2026-11-30 10:30**, `Waiting (কিউতে)`, **0** ahead, **≈ 0 minutes** |
| **Physical thermal printing** | **NOT VERIFIED** — no printer output was reported. `slip/print` **200** is a job accepted, never paper; the scan medium (paper or the on-screen `qr-large.html`) was not stated. It becomes VERIFIED only on the owner's separate confirmation that the slip was physically printed |
| **F-5 overall** | **still OPEN — narrowed to the print half.** F-5's claim is a phone opening a slip **printed after** the F-5a change (§41.6, §45.7; F-5a §14.7). One of its two owner steps now stands on evidence; the other does not |

**Grade and its two stated limits.** The phone is a second, independent artefact, which is why V6's rendering
half can be called VERIFIED at all. But (a) **the binary is not in this workspace** — `E:\amsdp`, `E:\Temp` and
every user folder existing for this account were searched, and no such image was written during the session
window, so the fields are **owner-transcribed** and **no agent-side image inspection is claimed**; and (b) the
**scan medium is not asserted**. The artefact's grade therefore rests on the owner's description, and says so
in every place it is recorded.

**Corroboration the agent could make.** The slip HTML the deployment rendered for entry
`6a2773a0-a32c-4c23-b886-3c4ebfdd0bc0` (`E:\Temp\amsdp-a6b\a6b_slip_….html`) contains `T-DEMO-D-001` twice,
`Main Branch`, `Rezaul` and `10:30` — the token on the phone is **the same queue entry A-6b created**, not a
stale demo slip. That corroborates the *linkage*; it is not an inspection of the screenshot.

**Recorded open rather than assumed.** V6's `now serving` line and its "no patient identity anywhere" rule were
**not reported**; neither was the refresh (checklist 3.5), rotation/zoom (3.6), the refused-reprint case (3.7),
the negative cases (§5) or the three-surface consistency checks (§4). V8 (an older slip still encodes
`localhost`) stays expected-but-untested. **O-F5a-5, O-F1-1 and O-F1-2** are untouched.

**Evidence handling — and the new open item.** A phone screenshot of this page almost certainly shows the **raw
tracking token** in its address bar, which is a one-appointment bearer-style credential. Only a **redacted**
copy may be committed, at
`docs/images/f5-tracking-scan/f5-phone-tracking-scan-2026-11-30-redacted.png`, its SHA-256 to be recorded in F-5a
§20.5; **no placeholder or reconstructed image is committed**; the queue token is cited by name (`T-DEMO-D-001`,
printed on the slip, not the secret) and the raw tracking token is never transcribed — only `token_hash` /
`token_prefix` exist server-side. **O-F5-1 (new, open):** the redacted copy is awaited from the Product Owner.

**Index rows updated, no history rewritten.** The A-6b, F-1, F-5a and phone-checklist rows above were
re-measured and annotated with this evidence; Revisions 1–98 are untouched, and where a historical revision note
says "F-5 OPEN" it stays as written — this revision supersedes its *current-status* wording, not its record of
what was true then.

**Counts.** **219** `.md` files under `docs/` — unchanged, because no document was created, moved, renamed or
deleted (so no migration-manifest entry arises). Sizes after this revision: F-5a preparation record 93,530 B /
1,267 lines -> **99,672 B / 1,345 lines** (§20); A-6b execution report 17,584 B / 287 lines -> **18,487 B / 297
lines** (Appendix A addendum); F-1 remediation report 24,069 B / 374 lines -> **26,038 B / 397 lines** (§10.2);
phone checklist 7,276 B / 112 lines -> **9,056 B / 133 lines** (§7.1); the register 343,871 B / 3,278 lines ->
**349,370 B / 3,348 lines** (§49).

**Boundaries.** Documentation only: no application code, database record, configuration, deployment or image was
changed; no token was issued; no audit row was written; no test was run or claimed. **ACCEPTED: nothing** —
acceptance remains the Product Owner's separate act. Published as **`2d65415`** ("docs: record the owner phone
QR scan evidence for F-5"), pushed `fd59c4d..2d65415`, with `git ls-remote origin hackathon-mvp` equal to local
`HEAD` at the time of writing; the SHA is written back by a follow-up documentation commit, which cannot record
its own hash. The sizes quoted above were measured before that write-back.


<!-- Revision 99 appended 2026-11-30; Revisions 1-98 untouched. -->

### Revision 100 - 2026-11-30 (F-5's print half DEFERRED by owner decision; MP-33 measured — the frontend CI job green for the first time, the backend job's failures finally named)

**What this revision registers.** Two Product Owner instructions of 30 November 2026, carried out in one
window: (a) record the **physical thermal print** as **DEFERRED** rather than awaited, because the printer is
not available, and stop asking for it; (b) resume the approved, unblocked roadmap. The second became **MP-33**
— *"CI first green run, or an explicit statement that it cannot be executed"* — which had been stuck at "no
observable run" since Wave 7.

**Documents written or appended.**

| Document | Change |
|---|---|
| `implementation/AMSDP_MP33_CI_First_Green_Run_and_Failure_Remediation_Report_V1.0.md` | **new** (24,575 B / 364 lines) — the full MP-33 record: why the log was unreadable, the annotation channel, the five changes, the runs, the four still-red families, statuses, boundaries, compliance |
| `deployment/AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md` | **§21** — the deferral: scan/rendering stay VERIFIED, print **DEFERRED**, F-5 **OPEN — partially verified**, not ACCEPTED, and no further request while the printer is absent |
| `implementation/AMSDP_A6b_CheckIn_and_Slip_QR_Execution_Report_V1.0.md` | **second addendum** — the print half deferred; A-6b's scan step stands |
| `implementation/AMSDP_F1_Migration_and_Queuing_Redeploy_Remediation_Report_V1.0.md` | **§10.2** — row 2 of the status table becomes DEFERRED, row 1 stays VERIFIED |
| `operations/AMSDP_QR_Phone_Camera_Verification_Checklist_V1.0.md` | **§7.1** — §2 and step 3.1 deferred; the verdict stays *pass with gaps*; deferral does not close the checklist |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§50** — this window, twelve sub-sections |
| `plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` | **Appendix J / Amendment A-7** — F-5 deferred; MP-33 narrowed from unobservable to measured |
| this index | Revision 100 and the new report's row |

**The three F-5 levels, after the owner's decision.**

| Level | Status |
|---|---|
| QR scan → the public tracking page renders | **VERIFIED** (unchanged; owner screenshot, Revision 99) |
| Physical thermal print of the slip | **DEFERRED** — hardware unavailable. Not a pass, not a failure, and the criterion is not withdrawn |
| F-5 overall | **OPEN — partially verified**; not VERIFIED, not ACCEPTED |

**What CI measured, and what it did not.** The Actions API, job conclusions and check-run **annotations** are
readable anonymously; the **job log is 403**, which is why every earlier window could only say "red at
step 6". The workflow now republishes pytest's `FAILED`/`ERROR` ids as public annotations on failure only.
Runs 55–58: the **frontend job green in all four** (the first green frontend job in the programme), the
**backend job red in all four with named ids** — 3 → 20 → 21 ids as each family was fixed and the next became
visible.

**Four defects the first readable runs named, and the fixes.**

| Defect | Why it had survived | Fix |
|---|---|---|
| Three frontend test files never closed their first test, so Node 22 **cancelled** 22 children (`cancelledByParent`) while Node 24 happened to finish them | the workstation runs Node 24, the CI runtime 22 | the missing `});` restored; **no assertion changed**; 712 / 710 / 0 fail / 0 cancelled on both |
| A doctor-name policy flag accepted `"true"`, `"yes"`, `"on"`, `1` as `true` — Pydantic coerced it before the route's strict guard could refuse it | the API tests need PostgreSQL and had produced **32 errors** when written, so nothing executed them | `mode="before"` validator on all three request models; 24 → 42 module tests |
| `no-show` and `cancel` demanded a `status` field their handlers never read, so the documented `{reason}` body answered `422 body.status Field required` | same: those API suites had never run | a dedicated `AppointmentReasonRequest`; contract test added |
| A source guard built its path with a Windows separator, so on Linux it read `slip.py` while asserting about `tracking.py` | it passed on the workstation | `pathlib`; 36 tests locally, Linux verdict from run 58's annotation list |

**What is still red, recorded as such.** Four families in the **backend** job — attendance/cancellation (6),
overbooking (9), queue priority (3), report-export teardown (2 errors) — each with one hypothesis and the
measurement that would settle it. They are the **first execution** of suites written across Waves 4–6, so
their expectations were never compared with the implemented routes. Raised as **O-MP33-1**, the next
recommended work package; also **O-MP33-2** (the annotation channel's 8 000-character cap) and **O-MP33-3**
(Node 22 on CI vs Node 24 locally).

**Counts.** **220** `.md` files under `docs/` — **one more than Revision 99** (the MP-33 report). No file was
moved, renamed or deleted, so no migration-manifest entry arises. Sizes after this window: F-5a preparation
record 99,672 B / 1,345 lines -> **101,544 B / 1,368** (§21); A-6b execution report 18,487 B / 297 ->
**19,004 B / 303** (second addendum); F-1 remediation report 26,038 B / 397 -> **26,468 B / 402** (§10.2);
phone checklist 9,056 B / 133 -> **9,486 B / 138** (§7.1); the register 349,516 B / 3,349 -> **361,561 B /
3,479** (§50); the master roadmap 1,039 -> **1,105 lines** (Appendix J); the new report **24,575 B / 364
lines**.

**Index rows.** The A-6b, F-1, F-5a and phone-checklist rows above were annotated where their wording would
otherwise still read "pending the print"; where an older revision note says the print was awaited it stays as
written, because this revision supersedes its *current-status* wording, not its record of what was true then.
The MP-33 report's row is new.

**Boundaries.** Documentation and `.github/workflows/ci.yml` only, plus the four code/test fixes above. No
database was opened, created, migrated, seeded, reset or read; the CI database is GitHub's ephemeral service
container. No deployment, container restart or image rebuild. No secret read, quoted or committed. No
destructive git command; the one `--amend` was on an unpublished commit, to strip a BOM. **ACCEPTED:
nothing** — the only new VERIFIED statement is that the frontend CI job is green, which an independent GitHub
run confirms. Published by a documentation commit whose SHA is written back by a follow-up, which cannot
record its own hash.

**Addendum, 30 November 2026 — the read-back.** Revision 100 was written while run 58 was still executing, so
its run table stopped at the row it had. The Actions API answered afterwards, and the answers are recorded
here because they change two judgements above:

- **Published SHAs.** `9e7222f` carries this revision and the documentation it lists; `67f8b6f` carries the
  annotation-channel fix; both were pushed to `origin/hackathon-mvp` with `git ls-remote` equal to local `HEAD`
  (`67f8b6f`). The commit carrying this addendum cannot record its own hash; register §50.15 states the same.
- **Run 58** — frontend **success**, backend **failure**: annotation title **31**, message **21 ids**. The
  `test_queue_slip.py` id is **absent**, so change 5 is confirmed on Linux. The gap between 31 and 21 is
  GitHub's **4 096-character** annotation cap, not a workflow slice.
- **Run 59** (`9e7222f`) is **cancelled**, superseded within a minute — not a failure.
- **Run 60** (`67f8b6f`) — frontend **success**, backend **failure**: **68** lines, **54** unique ids, published
  in **two** annotations (3 572 + 2 909 characters) with pytest's tail line intact. **O-MP33-2 is FIXED and
  VERIFIED.**
- **A new question, not an answer.** Run 60's tree differs from run 58's only in `ci.yml` and documentation,
  yet it produced **33 ids run 58 did not** — in `test_dqds`, `test_multidisplay`, `test_report_export`,
  `test_facility_doctor` and the two sequence modules. It also started after **Asia/Dhaka midnight**
  (00:33 against 22:19). Hypothesis: an implicit "today" dependency. Raised as **O-MP33-4**, with its
  measurement named: one unchanged re-run of the same SHA.
- **Run 61** (`ac4adb7`) was that unchanged re-run, eighteen minutes later on the same Dhaka day (00:51):
  frontend **success**, backend **failure**, the **same 54 unique ids**. The suite is stable across an
  unchanged re-run, so the 33 extra ids are not flakiness or residue order — the day boundary remains the only
  difference from run 58. **O-MP33-4 narrowed, not closed** (register §50.16). Nothing in this addendum is
  ACCEPTED.

**Sizes re-measured for this addendum:** the MP-33 report **30,953 B / 436 lines** and the register
**366,541 B / 3,536 lines** (§50.13–§50.16) at the closing commit; this index was **490,110 B / 5,006 lines
before the addendum began**. The `.md` count under `docs/` is unchanged at **220** — no file was added, moved,
renamed or deleted by the addendum, so no migration-manifest entry arises.

**Second addendum, 1 December 2026 — O-MP33-4 settled, and the channel starts naming reasons.**

- **Runs 62–64** (`3f64fc3`, `4eb601f`, `f983c0a`) — the first two **cancelled** by `cancel-in-progress`, run 64
  **failure**, begun 19:10 UTC = 01:10 Dhaka, **68** ids: the same set as runs 60–61 on the same Dhaka day.
- **Run 65** (`c3d0a42`) is the measurement the first addendum asked for. Begun **06:23 UTC = 12:23 Dhaka**, the
  first run mid-Dhaka-day, on the **same backend tree** as runs 60–64: **31 ids** — 6 attendance, 9 overbooking,
  3 queue priority, 13 report export — with **all 37 of run 64's extra ids gone and none new**. The dependence is
  **not** "after Dhaka midnight": it is the runner's **UTC date disagreeing with the facility's Asia/Dhaka
  date** (18:00–24:00 UTC). **O-MP33-4 SETTLED** (register §51.1). The cause was in the tests (`TODAY =
  date.today()` against `operational_today()`), fixed in `1e629b6` with `TZ: UTC` now pinned in the job;
  **IMPLEMENTED, part-TESTED** — the proof is a run begun after 18:00 UTC, still outstanding.
- **Run 66** (`1e629b6`) repeated run 65's **31 ids with 0 new**, so the day-coupling fix regresses nothing at
  this hour. It also **VERIFIED the reasons channel** added in `c3d0a42`: `failures (31) part 1/2` (3 533 chars),
  `part 2/2` (3 526), `reasons (24)` (3 319), tail line intact — the channel had previously published ids only.
- **Three test defects named by those reasons, fixed in `21d3513`**: the attendance fixture's runner clock and
  `organization.config` residue, the overbooking policy's merge-without-reset, and a malformed foreign-org
  appointment behind thirteen report-export teardown errors. The three `test_queue_priority.py` ids are
  **not** diagnosed and are raised as **O-MP33-5**. **Run 67 is the check.**
- Read with: `docs/implementation/AMSDP_MP33_CI_First_Green_Run_and_Failure_Remediation_Report_V1.0.md` §15
  (this window's runs, mechanism, fixes, updated open items) and register **§51**. Nothing here is ACCEPTED.
- **Run 67** (`21d3513`) is the check §15.4 named, and it passed for three groups: **3 ids**, tail
  `3 failed, 1723 passed, 3753 warnings` with **no errors**. 28 of run 65's 31 ids gone — 6 attendance,
  9 overbooking, 13 report-export errors — and **none new**; the trajectory is **68 → 31 → 3**. G1, G2 and G4 are
  therefore **fixed and VERIFIED on GitHub**. What remains is **G3**, three `test_queue_priority.py` ids with
  reasons recorded and no diagnosis — **O-MP33-5**. The backend job is still red, so MP-33 is **not complete**,
  and the day-coupling fix still awaits a run begun after 18:00 UTC. G3's first read — three hypotheses, each with
  the measurement that settles it, plus a harness gap (`purge_org` never deletes `staff_doctor_assignments`) — is
  report §15.8 and register §51.8.

**Sizes re-measured for this addendum**, from the bytes of this commit: the MP-33 report **42,085 B / 568
lines**, the register **373,615 B / 3,616 lines** (§50.13–§50.16, §51.1–§51.8), and this index **495,981 B / 5,070
lines before this note was appended**. The `.md` count under `docs/` is **220** — unchanged, so no file was added,
moved, renamed or deleted and no migration-manifest entry arises.

**Third addendum, 1 December 2026 — the backend job goes green, and one id needed two fixes.**

- **Run 71** (`555b14d`) is the first run containing O-MP33-5's three fixes (run 70, `aaa1961`, was cancelled by the
  push that followed it) and returned **one** id where run 67 had three — the survivor failing for a **new** reason,
  `assert 2 == 3` on the distinct positions. **Run 72** (`467ade3`) was green on the same product code, which is
  precisely why a green run could not close an intermittent id. **Runs 73** (`5c5790d`) **and 74** (`251993c`) are
  green with the mechanism and its deterministic test: **backend and frontend green three runs in a row**, 74 being a
  docs-only repeat of 73's product tree. O-MP33-1 is closed for the backend job — 68 → 31 → 3 → 1 → **0** (runs 64,
  65, 67, 71, 73).
- **O-MP33-5 CLOSED**, three ids and three different classes, each diagnosed before editing and none weakened: a
  **fixture** defect (since PO-RBAC-01 `staff_doctor_assignments` is authoritative and `f8a1b2c3d4e5` backfilled it,
  so a test writing only the legacy `doctor_id` had an empty effective scope and the route's 404 was *correct*), a
  **product** defect (inverted lock order — deadlock victim — then, after `aaa1961`'s ordered single statement, a lost
  update; `5c5790d` serialises the *decision* with a transaction-scoped advisory lock on
  `(organization, doctor, date)` and keeps the ordered row lock as the second line), and a **test-isolation** defect
  (`priority_policy = flag_only` left behind by an earlier test, as with G2).
- **O-MP33-4 is not closed.** `555b14d` fixed the one genuinely window-only test left (`test_facility_doctor`'s
  weekday now comes from `operational_today`; `test_sequence4` was already cured by `1e629b6` through `TODAY`), and
  the new `backend/tests/test_facility_clock.py` (13 tests, no database) proves the mechanism from frozen instants —
  19:30 UTC diverging, 06:00 UTC agreeing, the 17/18/23 UTC boundary, a west-of-UTC facility, plus an AST guard over
  the six day-coupled fixtures and the `TZ: UTC` pin. The **run begun 18:00–24:00 UTC** remains the missing proof;
  until it exists O-MP33-4 is IMPLEMENTED and TESTED, end-to-end **PENDING**.
- **O-MP33-6 is new and open:** `purge_org` in `tests/amsdp_test_support.py` still does not delete
  `staff_doctor_assignments`. Only `test_queue_priority.py`'s own `_purge` does, because the shared helper's contract
  is consumed by modules that cannot be run from this workstation (`.clinerules` §13.5).
- Read with: `docs/implementation/AMSDP_MP33_CI_First_Green_Run_and_Failure_Remediation_Report_V1.0.md` §16 and
  `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §51.9. **MP-33 is still not complete and nothing is
  ACCEPTED**: backend green, frontend green and regression coverage hold, the divergent-window proof does not.

**Sizes re-measured for this addendum**, from the bytes of this commit: the MP-33 report **54,760 B / 723 lines**,
the register **377,460 B / 3,651 lines** (§51.9 added), and this index **495,981 B / 5,070 lines before this note was
appended**. The `.md` count under `docs/` is **220** — unchanged, so no file was added, moved, renamed or deleted and
no migration-manifest entry arises.

**Fourth addendum, 1 December 2026 — run 75 broke the streak, and the streak was never the evidence.**

- **Run 75** (`1a35639`, documentation only, begun **10:07 UTC**) measured the same product tree as the three greens
  before it and **failed one id**: `1 failed, 1740 passed` —
  `patient/tests/test_patient_facility_day.py::test_operational_today_follows_the_facility_zone_not_the_process_zone`,
  `AssertionError: (date(2026, 12, 2), date(2026, 11, 30))`. The id was **not** the priority concurrency test.
- **Cause: a false premise in a test, not a product defect.** `Pacific/Kiritimati` (UTC+14) and `Pacific/Midway`
  (UTC−11) are **25 hours** apart, so their calendar dates are one day apart for 23 hours of the UTC day and **two
  days from 10:00 to 11:00 UTC**. The test asserted `(east - west).days == 1` and its docstring claimed the gap was
  one day at every instant. `operational_today()` answered correctly in both zones. **Same family as O-MP33-4**: an
  assertion that read the wall clock, invisible to every run begun outside that hour.
- **Fixed (`0200753`) by strengthening, not weakening**: the hour-invariant property (`east > west`, gap of one or two
  days) plus **two frozen-instant tests** pinning the exact dates at 06:00 UTC and at **10:07 UTC — the instant run 75
  began**. The module now also sits in `test_facility_clock.py`'s `DAY_COUPLED_FIXTURES`, so the AST guard covers the
  file that failed. **Run 76 (`0200753`) is green in both jobs.**
- **What run 75 proved instead**: the advisory lock of `5c5790d` held in a run that failed for an unrelated reason, so
  the priority concurrency id did not reappear. That is stronger evidence than a green run, and it is the reason the
  next step is a **deterministic** test rather than another sample.
- **Read with**: report §16.10 and register §51.10. **MP-33 is still not complete**: backend green (run 76), frontend
  green, regression coverage added — but **O-MP33-4's proof, a suite run begun 18:00–24:00 UTC, still does not
  exist**, and nothing in this window is ACCEPTED.
- **Sizes re-measured for this addendum**: report **58,469 B / 773 lines**, register **379,721 B / 3,673 lines**
  (§51.9 and §51.10), this index **501,723 B / 5,129 lines** including this note. The `.md` count under `docs/` is
  still **220**: no file was added, moved, renamed or deleted, so no migration-manifest entry arises.

<!-- Revision 100 appended 2026-11-30; Revisions 1-99 untouched. -->

**Fifth addendum, 1 December 2026 — the shared test purge never removed an authority row (O-MP33-6), and the O-MP33-4 window run is still pending.**

- **Why this package and not a feature.** The register was read for the next eligible work and the answer is not
  a feature task: every `P1`/`P2` feature is implemented or gated on an owner decision (MP-11/MP-12 by **Q-6 (c)**,
  MP-21 **PO-07**, MP-26 **PO-05**, MP-27 **PO-06**, MP-31/MP-32/MP-40 on a browser, a human and six clients,
  MP-47 on **U-D1…U-D9**). The unblocked, agent-owned, genuinely open item was **O-MP33-6**, raised in register
  §51.9 — a test-harness defect, so it changes executable behaviour rather than adding to the paper.
- **The defect, measured rather than remembered.** Every model in `backend/common/models.py` carrying an
  `organization_id` was compared with the models `purge_org` deletes. **Twelve** were unpurged and they are four
  answers: eight reference rows kept by design (the audit trail references them), `slot_allocations` deleted by
  `ondelete="CASCADE"`, `queue_displays` and `queue_announcement_deliveries` cleaned by their own fixtures — and
  **`staff_doctor_assignments`**, which since **PO-RBAC-01** *is* a staff member's effective doctor scope. An
  inherited assignment is not noise; it is a scope the test never asked for. `test_queue_priority.py` had already
  hand-written its own `_purge()` because the shared helper would not remove one.
- **The change.** `tests/amsdp_test_support.py` deletes the organization's assignment rows beside the capability
  grants, filtered on `organization_id`; `tests/test_purge_org_contract.py` (new) asserts the contract against
  `purge_org`'s own syntax tree — both authority models, no reference row or `AuditEvent`, an
  `organization_id`-scoped assignment delete, and no unfiltered `delete()` anywhere;
  `tests/test_purge_org_assignments.py` (new) proves it on PostgreSQL. No product code, no schema, no migration.
- **Evidence.** **10 passed** (guard), **24 passed** with the pre-existing clock guard, `py_compile` exit 0, and a
  three-mutation negative control that caught every mutation (**2 failed, 8 passed** each) with the helper restored
  **byte-identically** (SHA-256 `40b82e50…3acaf7a`). The three PostgreSQL tests are **unexecuted here** and reported
  unexecuted — `.clinerules` §13.5 — so the behavioural half is IMPLEMENTED and unverified.
- **Sequencing.** O-MP33-4's run is dispatched against `4a16577`. Publishing this package first would move the
  remote head and void that proof, so publication is **held until the window run has started**. Recorded, not
  omitted.
- **O-MP33-7 (new).** `queue_announcement_deliveries.queue_entry_id` is a plain foreign key with no cascade
  (`models.py:1033`) while its rows are deliberately never deleted, so a module that both announces and purges
  would meet an FK violation. Latent today; the fix is a cascade or a per-module cleanup, and either is a Product
  Owner decision.
- **Read with**: `docs/implementation/AMSDP_O-MP33-6_Test_Harness_Authority_Row_Purge_Report_V1.0.md` and register
  §52. **O-MP33-4 remains open, MP-33 remains OPEN, and nothing is ACCEPTED.**

**Sizes re-measured for this addendum**: the new report **13,695 B / 179 lines**; the register **385,306 B / 3,705
lines** (§52 added); the MP-33 report unchanged at **58,469 B / 773 lines**; this index **501,723 B / 5,129 lines**
before this revision's row and note were added. The `.md` count under `docs/` moves **220 → 221** — one file added,
none moved, renamed or deleted, so **no migration-manifest entry arises**.



**Sixth addendum, 1 December 2026 — O-MP33-7 answered with a design, not an edit: the delivery record must outlive the queue entry.**

- **The direction.** The Product Owner has ruled that `queue_announcement_deliveries` is preserved as historical
  operational record: no `ON DELETE CASCADE`, and no deletion of delivery rows in organisation or queue-entry
  cleanup. The agent was told to investigate nullable + `ON DELETE SET NULL` and to document it **before** any
  schema, migration or cleanup change. **O-MP33-7 stays OPEN** pending that review.
- **The recommendation** (`decisions/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Decision_Brief_V1.0.md`):
  **Option A — `queue_entry_id` nullable with `ON DELETE SET NULL`**, plus `ondelete="SET NULL"` on the ORM column.
  Four alternatives are rejected on evidence, including the two the direction excludes.
- **The decisive evidence.** The queue-entry identity is already *inside* the record: `call_event_id` is
  `qce:<entry id>:<history index>` (`backend/queuing/events.py:23`). Clearing the foreign key loses only the
  database's guarantee that the entry still exists — which is exactly the guarantee a preserved-record table cannot
  hold. Org/branch, language, voice pack and version, transport, requester and role, requested-at, status, outcome,
  reason and outcome-at all survive; the table never held patient data, so the survivor becomes *less* identifying.
- **The migration it would need, described and not created.** One guarded revision after the single head
  `b8e4c1a7d930`: read the unnamed FK from the inspector (never assume `…_queue_entry_id_fkey`), drop `NOT NULL` if
  `attnotnull`, drop and re-add the FK with `ondelete='SET NULL'` when `pg_constraint.confdeltype` is not `'n'`, and
  touch nothing else — no index change, no backfill, no delete. Downgrade refuses once any row is `NULL`. Proof of
  behaviour belongs on a disposable test database, not on `amsdp` (`.clinerules` §13.5).
- **A defect recorded, not fixed.** `models.py:1024` cites “the W2 reliability report, section 5.3”; that report has
  no §5.3 (its §5 is “Refresh design and its trade-offs”). Repointing the citation to Business Rules §39.8
  (`docs/product/AMSDP_Business_Rules_V1.0.md:914–916`) is part of the approval.
- **Read with**: register §53. **Nothing was implemented** — no schema edit, no migration, no model change, no change
  to `purge_org` or any fixture. The brief is a PROPOSAL and claims neither TESTED nor VERIFIED. **O-MP33-4 remains
  open, MP-33 remains OPEN, and nothing is ACCEPTED.**

**Sizes re-measured for this addendum**: the new brief **19,684 B / 242 lines**; the register **389,273 B / 3,755
lines** (§53 added); this index **507,520 B / 5,172 lines** before this addendum and its `decisions/` row were added.
The `.md` count under `docs/` moves **221 → 222** — one file added, none moved, renamed or deleted, so **no
migration-manifest entry arises**.


**Seventh addendum, 1 December 2026 — O-MP33-7 approved in principle and implemented: the delivery record now outlives its queue entry, and the migration is not applied.**

- **The decision.** The Product Owner approved **Option A in principle** on 2026-12-01: make
  `queue_announcement_deliveries.queue_entry_id` **nullable** and change its foreign-key deletion behaviour to
  **`ON DELETE SET NULL`**, to preserve announcement delivery history when the associated queue entry is deleted.
  Ten implementation conditions were attached, and implementation plus permitted tests were authorised **with an
  explicit stop before applying the migration to the running Ubuntu database**. Recorded in
  `decisions/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Decision_Brief_V1.0.md` **§14** and register **§54**.
- **The implementation** (`implementation/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Implementation_Report_V1.0.md`,
  **17,411 B / 213 lines**): revision **`c9a2f4b8d1e7`**, `down_revision = 'b8e4c1a7d930'`, which **discovers the
  foreign key's name from `pg_constraint`** (it was created unnamed by `a7c3f19d2b64`), reads `attnotnull` and
  `confdeltype` so a second `upgrade head` is a no-op, runs **no** data statement, and whose **downgrade refuses while
  any NULL reference exists** — raising before the first DDL. The ORM column gained `ondelete="SET NULL"` and lost
  `nullable=False`; `organization_id` stayed `NOT NULL`, `call_event_id` stayed `NOT NULL` **and unique**, and
  `idx_queue_announcement_entry` was left alone (a B-tree already omits all-NULL keys).
- **The readers.** A NULL reference is reported as `null`, not `""` — the brief's open question, decided and pinned by
  a test. The doctor/assistant scope check no longer calls `.first()` on a None id: with no entry there is no doctor to
  scope against, so it answers the same non-disclosing **404**, and a desk user holding `queue.manage` can still settle
  the row. `models.py`'s invented "W2 report §5.3" citation is replaced with **Business Rules §39.8** (condition 7).
- **Verification, kept distinct.** `backend/tests/test_announcement_delivery_reference_contract.py` (**17 passed**,
  no database) proves the model, the migration contract and the readers — including that the tree has **exactly one
  head** and that no module deletes delivery rows. `backend/tests/test_announcement_delivery_set_null.py` (**6
  collected, unexecuted**) is the behavioural half on a **disposable** organization: it needs PostgreSQL, which this
  workstation does not own, so it runs on CI where `alembic upgrade head` applies the revision first. **No migration
  was applied anywhere, no database was touched, nothing was sent to the Ubuntu host** (condition 10).
- **Statuses:** IMPLEMENTED · TESTED (source) · **UNEXECUTED** (PostgreSQL) · **NOT VERIFIED** · **NOT APPLIED** ·
  **NOT ACCEPTED**. **O-MP33-7 stays OPEN.** MP-33 stays OPEN on O-MP33-4's window run and O-MP33-6's CI half, neither
  of which this package touches. Nothing was pushed: the O-MP33-4 run is dispatched against `4a16577` and publishing
  first would move remote HEAD and void the SHA match it is being waited for.
- **Read with**: `decisions/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Decision_Brief_V1.0.md` (§14) and register
  §54.

**Sizes re-measured for this addendum**: the new report **17,411 B / 213 lines**; the decision brief **26,408 B / 314
lines** (§14 added; was 19,684 B / 242); the register **396,575 B / 3,840 lines** (§54 added); this index **511,538 B /
5,205 lines** before this addendum and its `implementation/` row were added. The `.md` count under `docs/` moves
**222 → 223** for the new report — no document was moved, renamed or deleted, so no migration-manifest entry arises.

**Eighth addendum, 1 December 2026 — the window run arrived, and O-MP33-4 is VERIFIED.**

- **The measurement O-MP33-4 was waiting for.** The waiter started at 13:46:03Z, re-armed for an 18:02 trigger,
  dispatched `workflow_dispatch` at **18:02:10Z (HTTP 204)**. Run **#81**
  (https://github.com/shomonrobie/amsdp/actions/runs/46710047870) on commit **`4a16577`** started
  **2026-12-01T18:02:11Z = 2026-12-02 00:02 Dhaka** — **inside 18:00–24:00 UTC** — and concluded **success** with
  **1744 passed** (3,752 warnings, 636.05 s), exactly the run-79 baseline and **zero** failures.
- **O-MP33-4 is VERIFIED and closed** (register §55, MP-33 report **§17**). The date-coupled ids that failed in runs 58
  and 75 could not have passed by lucky timing: the runner-versus-facility date divergence was present for the entire
  run. The durable guard remains the frozen-instant tests and the AST guard on process-clock date reads — one in-window
  sample is evidence, not a theorem, and a future date-coupled regression would need its own in-window run.
- **What run 81 does not cover.** `4a16577` contains **neither** O-MP33-6's files (local `ad76da4`, `6b888c6`) **nor**
  O-MP33-7's (local `fbf0ff5`, `dc7b641`) — `git ls-tree 4a16577 backend/tests/` shows no such files. Their
  database-backed halves are **still UNEXECUTED** and their CI half needs a run on a SHA that contains them. Nothing
  here upgrades either of them.
- **MP-33 remains OPEN** on exactly those two items, and **nothing is ACCEPTED**.

**Sizes re-measured for this addendum**: the MP-33 report **61,130 B / 813 lines** (§17 added; the `implementation/` row
above is corrected from a stale 24,376 B / 364); the register **398,989 B / 3,872 lines** (§55 added); this index
**515,371 B / 5,243 lines** before this addendum was added. The `.md` count under `docs/` is unchanged at **223** — no
file was added, moved, renamed or deleted, so no migration-manifest entry arises.

**Ninth addendum, 1/2 December 2026 — the push run executed every test the last two packages added, and neither package is accepted.**

- **The run.** **#82** — https://github.com/shomonrobie/amsdp/actions/runs/46736377606 — `push` on **`a569ce2`**
  (`4a16577..a569ce2`), started **2026-12-01T20:19:20Z = 2026-12-02 02:19 Dhaka**, conclusion **success**. Its
  `Apply migrations` step applied **`c9a2f4b8d1e7`** to the CI PostgreSQL 16 service at 20:19:59Z; the backend job
  reported **1780 passed** (3,752 warnings, 949.79 s), **zero failures and zero skips**; the frontend job was green.
- **Why the total is the evidence.** The previous green baseline was **1744** (runs 79 and 81) and the package adds
  exactly **36** tests — 17 contract + 6 PostgreSQL behavioural (O-MP33-7), 10 + 3 (`test_purge_org_contract.py` and
  `test_purge_org_assignments.py`, O-MP33-6). 1744 + 36 = **1780**, so every one of them executed and passed. O-MP33-7's
  `test_the_live_catalogue_carries_set_null` read `confdeltype = 'n'` and a nullable column back from the catalogue of
  the database the migration had just been applied to — the post-deploy check its own design named.
- **Statuses now.** **O-MP33-6** and **O-MP33-7**: IMPLEMENTED · TESTED · **VERIFIED** · **NOT ACCEPTED**. **O-MP33-7 is
  NOT APPLIED** to `amsdp` or any long-lived database — approval condition 10 — so the remaining step is an owner
  decision, not a test. **O-MP33-4** remains VERIFIED and closed (§55). **MP-33 stays OPEN on authority**: acceptance of
  MP-33, and the separate decision to apply `c9a2f4b8d1e7` (with the two earlier pending revisions) to the database of
  record.
- **Where it is recorded**: `implementation/AMSDP_O-MP33-7_Announcement_Delivery_Reference_Implementation_Report_V1.0.md`
  **§10** (with its status table revised), the decision brief **§15**, the MP-33 report **§18**, register **§56** (which
  also records the push and the `git ls-remote` confirmation).
- **One deviation, recorded rather than tidied away**: register §54 said "no push" for its own package; that was right
  when written and was superseded once run 81 completed. §56 states it.

**Sizes re-measured for this addendum**: the O-MP33-7 report **21,353 B / 262 lines** (§10 added); the decision brief
**28,436 B / 342 lines** (§15 added); the MP-33 report **63,172 B / 844 lines** (§18 added); the register **402,247 B /
3,918 lines** (§56 added); this index **517,360 B / 5,266 lines** before this addendum and its three size corrections.
The `.md` count under `docs/` is unchanged at **223** — no file was added, moved, renamed or deleted, so no
migration-manifest entry arises.

---

**Tenth addendum, 2 December 2026 — O-MP33-7 accepted **and** its migration applied to `amsdp`: the delivery record now outlives its queue entry on the database of record.**

- **Two decisions, kept apart on the owner's instruction.** *Decision 1* — accept O-MP33-7: **IMPLEMENTED · TESTED ·
  VERIFIED · ACCEPTED**, with **`APPLIED` held as a separate status** so acceptance is never read as deployment.
  *Decision 2* — apply **`c9a2f4b8d1e7`** to the Ubuntu-hosted `amsdp` development/demo database under **ten named
  safeguards**, no downgrade, stop-and-report on any preflight failure.
- **The application, executed and measured.** Live revision **`b8e4c1a7d930 → c9a2f4b8d1e7`**; a second `upgrade` was
  a **no-op**; catalogue re-read: `attnotnull = f`, `confdeltype = 'n'` (`ON DELETE SET NULL`) on the same constraint
  name, the two sibling foreign keys still `'a'`, **four indexes unchanged**; the backup
  `amsdp_amsdp_20261202-130556.sql.gz` (1,708,032 B, `sha256 50a3102e…f16b`) is gzip-intact and provably carries the
  **pre-migration** FK and `b8e4c1a7d930`; row counts identical (organizations 421, patients 2 963, queue_entries 12,
  branches 265, appointments 642, staff_users 1 725); **8/8** readiness `200`, frontend `200`, `/openapi.json` `200`,
  three protected GETs **`401`**, no traceback in the logs, **no container restarted**.
- **Behaviour proven on the live database, not just the DDL.** A rolled-back transaction inserted a delivery, deleted its
  queue entry — the delete `NO ACTION` used to refuse — and read back `queue_entry_id IS NULL` with
  `call_event_id = qce:qe_om33_probe:0`; `ROLLBACK` left **0** probe rows and unchanged live counts. That is `amsdp`
  **VERIFIED**, a stronger grade than CI could give and a narrower one than "production".
- **How it was done without touching the running stack.** The services are baked images and the host checkout is behind,
  so the exact commit travelled as a verified snapshot (`git archive f8672ff backend`, `sha256 106da4a5…b06b3`,
  2,990,080 B) and Alembic ran from it with the host's own venv (`alembic 1.20.1`) against
  `127.0.0.1:5433/amsdp`; the password came from the gitignored `.env` and was masked in every line of output. **No
  secret, token or `.env` content appears in any document.**
- **A divergence reported rather than repaired.** The host checkout is **41 commits behind** `f8672ff`, carries one
  uncommitted `slip.py` that is byte-equivalent to the already-published `2392b20`, and holds **two untracked documents**
  that exist nowhere else. None was touched (`.clinerules` §9/§14.2). Consequence stated plainly: `alembic current` run
  *from that checkout* cannot resolve the live revision until it is brought forward — a **checkout lag, not schema
  drift** — and bringing it forward (plus rebuilding the images) is a **separate act needing approval**.
- **One comment-only code change.** The revision's docstring said the owner's approval "covers *implementing* it, not
  applying it to the Ubuntu host". False after this window, so a dated status note was **appended** — the file was not
  rewritten, its revision identity did not move, and no DDL was touched. `py_compile` exits `0`; the 17 contract tests
  still pass.
- **Statuses now.** **O-MP33-7** IMPLEMENTED · TESTED · VERIFIED · **ACCEPTED** · **APPLIED** · runtime-VERIFIED —
  **closed**. **O-MP33-6** IMPLEMENTED · TESTED · VERIFIED · **NOT ACCEPTED** — signature only. **O-MP33-1…O-MP33-5**
  closed. **MP-33 OPEN, for Product Owner review: nothing remains on evidence.** No production readiness or production
  deployment is claimed, and the running images predate the code.
- **Where it is recorded**: new `deployment/AMSDP_O-MP33-7_Announcement_Delivery_Set_Null_Application_Record_V1.0.md`
  (the full record, 13 sections); the O-MP33-7 report **§11** and its status header; the decision brief **§16**; the MP-33
  report **§19**; register **§57** (§57.1 acceptance, §57.2 the ten safeguards, §57.3 runtime verification, §57.4 the
  host divergence, §57.5 MP-33 status, §57.6 the comment-only change, §57.7 documents, governance and publication —
  including the publication table).
- **Published, not merely written.** The window's records went out as **`c7e4652`** on `hackathon-mvp` (7 files, 724
  insertions, 7 deletions; pushed `f8672ff..c7e4652`; `git ls-remote` matched local `HEAD`). A **follow-up docs commit**
  then added this addendum state — the register's own publication table and this paragraph —
  because `.clinerules` §14.1 step 9 is self-referential: a commit cannot contain its own SHA, so the follow-up commit's
  SHA is stated in the session report and carried into the next register window rather than being written into the table
  it changes.

**Sizes re-measured for this addendum from the working tree of this commit**: the new deployment record **24,316 B / 406
lines**; the O-MP33-7 report **24,118 B / 304 lines**
(§11 added); the decision brief **30,523 B / 374 lines** (§16 added); the MP-33 report **66,371 B / 895 lines** (§19
added); the register **408,850 B / 4,040 lines** (§57 added); the migration file **12,627 B** (docstring note appended,
no DDL change); this index **515,539 B / 5,295 lines** before this addendum, its new `deployment/` row and its four size
corrections. The `.md` count under `docs/` moves **223 → 224** with one file added and none moved, renamed or deleted, so
**no migration-manifest entry is due**.

---

## Annex — local test-database capability and 240 unexecuted-module tests executed (Windows checkout, 2026-12-02) — one registration

- **What changed.** A new instrument, `_tools/amsdp_test_db_env.ps1`, prepares a Windows PowerShell session to run the
  backend suite against a **dedicated PostgreSQL test database** on the Ubuntu host, with the same environment the CI
  backend job sets. It is guard-first: the target must match `amsdp[A-Za-z0-9_]*_test`, `amsdp`, `amsdp_demo`,
  `postgres` and the `template` databases are refused **by name before a credential is read**, the password is read from
  the host's gitignored `.env` over SSH into a process environment variable (never printed, never written to a file,
  never passed as an argument), and `-Verify` proves the target from **inside** the connection. Nothing is created,
  dropped or seeded by default; `-Migrate` is opt-in and forward-only.
- **Why it matters.** Every report since M2 has carried the same sentence — *"PostgreSQL-backed modules remain
  unexecuted (§13.5)"*. That status is now retired for the modules below: it was never a code defect, it was the absence
  of an approved target.
- **Evidence.** `amsdp_test` was brought from the stale revision `f7d2b4c6e8a1` to head **`c9a2f4b8d1e7`** (equal to
  the running `amsdp` and to the migration chain head) and then run: **240 tests executed, 240 passed, 0 failed**,
  in five measured batches — purge-assignment + announcement-delivery `SET NULL` (9), denial audit (8), display admin +
  schedule-audit coverage + tracking tokens (45), queue priority + overbooking (62), report export + Wave 3 QR + Wave 3
  queue lifecycle + dashboard + security (116). **Later in the same window**, §14 of the report appended a seventh batch —
  T-10's fixture modules (`test_dqds`, `test_patient_age`, `test_queue_history`, `test_collection_purity`,
  `test_identity`, `test_queue`) — **187 passed, 0 failed**, closing that plan's **G-1** *"execution-level evidence is
  zero"* for the first time. Running total on the new target: **427 executed, 0 failed**.
- **Measured, not preferred.** A whole-suite local run is **latency-bound** (21 tests in ~14 minutes at 5 % CPU; the
  `backend/tests`-only attempt reached 72 of ~1,200 in ~15 minutes) and was stopped deliberately. **CI remains the gate
  for the full suite**; this instrument serves the modules that need behavioural feedback during development.
- **Two register questions corrected, with evidence.** (1) **Q-3**: the BanglaNameSense "provenance mismatch" is a
  `core.autocrlf` artefact, not regeneration or corruption — the LF-canonical file is 80,517 bytes /
  `ac037c24…e51e`, matching the recorded digest and the upstream file exactly, and the shipped test already normalises
  line endings. No hash was updated. (2) **W6.6**: the dataset's licence is **unestablished upstream** (its own README
  says the licence is not selected), but the programme's prescribed mitigation is already true — a case-insensitive
  search of `backend/seed/*.py` finds **no** dataset import, so the demo's synthetic patients do not consume it.
- **What is not claimed.** No production readiness; no full-suite local result; nothing ACCEPTED; no application
  database touched, migrated, seeded or dropped; PO-10 untouched.
- **Where it is recorded.** The new `testing/` row above and
  `testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md` (13 sections, including
  the §6 governance-and-skill compliance table, the §10 evidence grading and the two Product Owner decisions O-1 and
  O-2 it raises). No existing document was rewritten.
- **Sizes and counts.** New report **23,314 B / 306 lines**; this index gains one `testing/` row and this annex. The
  `.md` count under `docs/` moves **224 → 225** with one file added and none moved, renamed or deleted, so **no
  migration-manifest entry is due**.
- **Publication.** `.clinerules` §14 workflow: the instrument, the report and this registration were committed together as
  **`82e76a9`** (`528 insertions, 0 deletions`, three files) and pushed to `origin/hackathon-mvp`
  (`a93a594..82e76a9`; remote read back as `82e76a97d928d413954c1d64044a210e5db3cf7e`, equal to local `HEAD`). The work
  package's execution record is **§58** of `plan/AMSDP_Work_Package_Execution_Register_V1.0.md`; as §14.1 step 9 is
  self-referential, the SHA of the docs commit that adds §58 is reported to the Product Owner in the session report
  rather than inside itself.
- **Publication trail and CI verification (appended 2026-12-02, after the pushes completed).** Three commits carried this
  work package: **`82e76a9`** (instrument + report + this registration), **`42e8265`** (register §58), **`c8f2639`**
  (register §59, report §14, the running total above). Local `HEAD`, the remote branch and the working tree all agree at
  `c8f26396eb4c7a8b1bfaf8cb54a724f5929f29b9`. **CI run 89** (head `c8f2639`) completed **success on both jobs** —
  frontend 09:50:37Z, backend *pytest on PostgreSQL 16* 10:00:41Z — with **no pytest failure annotation** attached; the
  check run's only annotation is a Node 20 deprecation warning. The job log is **not** anonymously readable (HTTP 403), so
  the CI verdict is **aggregate**, exactly as the report's §15.3 states. Runs **87 and 88 were cancelled** by
  `ci.yml:23–25` (`concurrency` + `cancel-in-progress: true`) when the docs commits were pushed minutes after the code
  commit: a cancelled run carries **no verdict** and is cited as neither pass nor failure, and run 89's tree is a
  descendant of both, so run 89 is the run of record. The process rule adopted — *let the code run finish before pushing
  its docs, or push both together* — is recorded in register §60.2. **Still owed:** the F-1…F-7 test-safety gates, **O-1**,
  **O-2**, **PO-10**, and Product Owner acceptance. Nothing is ACCEPTED.

### Revision 101 - 2026-12-02 (approval A-3 discharged — the F-1…F-7 fail-safe harness exists, and the register's standing "still unwritten" sentence is retired)

**What this revision registers.** The test-safety work package the register named from §58.5 onward as *the*
outstanding item — the fail-safe harness of `plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md`
§5.3–§5.4, gates **G-2**, **G-3**, **G-4** — is implemented, wired into the three operations that can delete or write
rows, enforced for a whole pytest session, and tested. No document was moved, renamed or deleted; no earlier
version was rewritten.

**Documents written or appended.**

| Document | Change |
|---|---|
| `implementation/AMSDP_Test_Harness_Safety_Implementation_Report_V1.0.md` | **new** — 11 sections: the claim table, the gap that motivated it, the three-key contract and refusal order, the file-by-file build, classification-by-operation, the run lock and the two failures it exposed, execution evidence with counts, what was *not* done, the §6 governance table, the plan amendment, publication status |
| `plan/AMSDP_Ubuntu_Database_Reuse_Reset_and_Test_Safety_Plan_V1.0.md` | **§12**, additive and dated — G-2/G-3 **met**, G-4 **met in code**; §3.1, §5.4, §5.7 and §6.2 preserved unedited |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§62** — the build, the counts, the lock incident, publication, and where A-3 stands |
| this index | Revision 101 |

**The contract, in one line.** Deleting rows now requires `AMSDP_TEST_MODE` (the operation class),
`AMSDP_TEST_TARGET` (the exact no-password target) and `AMSDP_TEST_CONFIRM` (the database name repeated) — three
independent keys, deliberately redundant, so a wrong target cannot be confirmed by a right mode. Every refusal names
what it refused and states that nothing was done.

**Proved by execution, not by design.** The same purge module that passes on `amsdp_test` (`3 passed`) exits **4**
with `no tests ran` and *"AMSDP_TEST_MODE=destructive is required; got 'off'"* when the keys are removed against a
reachable database; `seed_demo.py --reset` exits **1** with *"Nothing was deleted"*; `synthetic_scenario --apply`
exits **2** with *"nothing was written"*. A deliberate `AMSDP_TEST_CONFIRM` mismatch is refused naming both databases.
No resolved target string contains a password. **Zero** lock files were left behind.

**The lock, and the failure it exposed immediately.** A full-suite run was killed mid-collection in this window and its
lock file — pid recorded, process gone — refused every later session for the 6-hour TTL. A TTL-only design teaches
operators to delete lock files, which destroys the guarantee. Fixed and tested: a lock whose recorded **pid on this host
is gone** is reclaimed at once and the reclaim is printed; a **foreign host's** lock, or an unreadable one, is judged by
age alone, because liveness cannot be judged across hosts. `os.kill(pid, 0)` is deliberately unused — on Windows Python
routes any non-interrupt signal to `TerminateProcess`, so that probe would kill the run it asked about.

**The residual gap, named rather than buried.** `seed_demo.seed()` — the non-reset write path — carries no `require()`
call; F-2's scope was `reset()`. A module that calls `seed()` directly writes rows under whatever target is configured.
That is an owner decision (guard it, or accept it), recorded in the report's §8.5.

**What is not claimed.** No full-suite local run (batching by module is the documented practice; CI remains the gate).
No Ubuntu-side, Docker or compose change — **PO-10 stays open**, `5433:5432` is still published on all interfaces. No
reset, reseed or migration executed: **A-6 is still not approved**, and its precondition 2 is now satisfied, which is
the only thing this package changes about it. No application route, service, model, migration or permission was edited;
`audit_events` remains append-only. No CI run is claimed for this package — the workflow now carries the three keys, and
the first push after it is what exercises the CI half. **Nothing is ACCEPTED**; acceptance is the Product Owner's.

**Sizes and counts.** New report **11 sections**; 52 new tests, plus **136** and **265** database-free passes, and **43**
database-backed passes *through* the guard on `amsdp_test` (§62.2 of the register). Tracked diff **+406 / −2** across 7
files, with 4 new files (867 lines). The `.md` count under `docs/` moves **225 → 226** with one file added and none
moved, renamed or deleted, so **no migration-manifest entry is due**.

**Publication.** Per `.clinerules` §14 the code, the tests, the report, the plan's §12 amendment, register §62 and this
revision were committed together and pushed to `origin/hackathon-mvp`; the commit SHA and the remote read-back are
recorded in register §62.4 and reported to the Product Owner in the session report, because §14.1 step 9 is
self-referential. **Still owed across the programme:** **O-1**, **O-2**, **PO-10**, Q-1…Q-8 of the test-safety plan, CI's
first run carrying the three keys, and Product Owner acceptance.

### Revision 102 - 2026-12-02 (the A-3 harness is published and its CI half has reported — and three claims in Revision 101 are corrected with measured values)

**What this revision registers.** Publication of the A-3 work package (`00f2702` on `origin/hackathon-mvp`), the
first CI run that carries the three keys, and a re-measurement pass that replaced three numbers Revision 101
carried from an earlier probe. No document was moved, renamed or deleted; Revision 101 is preserved unedited as
the historical record, and where it disagrees with this revision **this revision wins**.

**Documents appended (no file moved or renamed).**

| Document | Change |
|---|---|
| `implementation/AMSDP_Test_Harness_Safety_Implementation_Report_V1.0.md` | §7 timing rows re-measured; **§7.4 "The run lock, proven four ways"** added (the old `--strict-markers` section renumbered §7.5); §8 gains item 7 (the guard's own lock tests are unsafe beside a second pytest process); §9/§11 CI row now cites the green run |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | §62.2 counts and exit codes, §62.3 the four lock probes plus the BOM finding and the concurrency caveat, §62.4 the commit SHA and the CI run, §62.5 CI closed |
| this index | Revision 102 |

**Corrections to Revision 101, with the measurement behind each.**

| Revision 101 said | Measured | Why it moved |
|---|---|---|
| "3 governance documents" among 10 modified files, and "4 new files (867 lines)" | **15 files total**: 10 modified (7 code/config **+406/−2**; 3 governance documents **+206**) and **5** new files (**1,184 lines** — `test_test_safety_guard.py` 477, `test_safety.py` 295, `test_purge_org_safety.py` 69, `pytest.ini` 26, the report 317) | `git diff --cached --stat` before the commit: **15 files changed, 1,796 insertions(+), 2 deletions(−)**. The earlier "867 lines / 4 files" omitted `test_safety.py` and the report itself |
| "tracked diff +406 / −2" as the whole change | **+406/−2 is the code/config share only**; the whole commit is **1,796/+2−** | the governance documents are documentation, not code — the two rows now state separate figures |
| "No CI run is claimed for this package … the first push after it is what exercises the CI half" | **superseded.** CI run **46872860928** on `00f2702`: `Frontend — build and unit tests` **success** (38 s), `Backend — pytest on PostgreSQL 16` **success** (14 min 15 s) with `AMSDP_TEST_MODE=destructive` / `AMSDP_TEST_TARGET=postgresql://amsdp@127.0.0.1:5433/amsdp` / `AMSDP_TEST_CONFIRM=amsdp` in the job's `env:` | the push happened. The backend job therefore ran the **whole** suite through the session guard, the run lock and every `purge_org` call. The per-test count is not quoted: the job log requires repository auth (API **403**), so the evidence is the job conclusion, which is a second independent artefact (`.clinerules` §7 *VERIFIED*) |

**The run lock, and the way it was proven.** Four probes planted locks at the real `_lock_path()` for the resolved
target and then ran a real selection: a **live pid** on this host blocked a destructive run (**exit 4**, *no tests
ran*) and blocked a `safe` session beside it; a **dead pid** on this host was reclaimed, printed
(`reclaimed an abandoned AMSDP run lock at …`) and the run proceeded (**exit 0**, 3 passed); a **foreign host**
was blocked by age alone (**exit 4**). Afterwards the temp filter returned **0** lock files — including the runs
that refused. One measured detail is now documented: a lock written by PowerShell 5.1's
`Set-Content -Encoding UTF8` carries a **BOM**, `json.load` refuses it, and `_read_lock` therefore treats it as
another host's lock and blocks until the TTL — fail-closed, and a second reason the remedy is "re-run or let it
age out", never "hand-edit the lock".

**A limitation the tests themselves exposed.** The guard's five lock tests drive the real hooks against a fixed
pseudo-target (`postgresql://amsdp@127.0.0.1:5991/amsdp_hook_test`), so every concurrent pytest process shares
that lock path: two selections started in parallel collided once (**1 failed, 51 passed**) and every sequential
rerun was green (**47** alone, **52** together). Recorded as report §8.7 and register §62.3 so a future red run of
those five tests is read as concurrency, not as a regression.

**Still owed across the programme.** **O-1**, **O-2**, **PO-10**, Q-1…Q-8 of the test-safety plan, and Product
Owner acceptance. CI's first run carrying the three keys is **closed** (run 46872860928, green). **Nothing is
ACCEPTED.**

### Revision 103 - 2026-12-02 (A-3's two named residuals are closed — `seed()` is a guarded write path and the lock tests are per-test isolated)

**What this revision registers.** The follow-up work package that closed the two items Revision 102 recorded as
open — report §8.5 (`seed_demo.seed()` had no `require()` call) and §8.7 / Revision 102's limitation (the guard's
lock tests shared one pseudo-target). No document was moved, renamed or deleted, and Revision 102 is preserved
unedited; where the two disagree, this revision wins.

**Documents appended (no file moved or renamed).**

| Document | Change |
|---|---|
| `implementation/AMSDP_Test_Harness_Safety_Implementation_Report_V1.0.md` | §8 items 5–7 marked closed, with a pointer to the new **§12** (12.1 seed guard, 12.2 the seed marker's first user, 12.3 lock-test isolation, 12.4 the protected-database refusal scoped to the deleting operations + `O-A3-1`, 12.5 what is still not done) |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§63** — what changed, why the seed module needed a marker and not only a `require()` call, the four observations, and the SHA this section defers |
| this index | Revision 103 |

**What the guard now covers that it did not.**

| Path | Before | After |
|---|---|---|
| `seed_demo.seed()` (the ordinary demo write) | unguarded — wrote rows into whatever `AMSDP_DATABASE_URL` named | `test_safety.require("seed")` **before** `SessionFactory()`; a refusal exits non-zero from `main()` with `Nothing was written` |
| `tests/test_seed_demo.py` | collected as **safe** while inserting seeded rows (the hook derives `destructive` from `purge_org` only) | `@pytest.mark.seed` — the first user of the C-4 marker, so the session must be in `AMSDP_TEST_MODE=seed` |
| the guard's own lock tests | one fixed pseudo-target → one shared temp lock file → unsafe beside a second pytest process | one `hook_target` fixture per test (`amsdp_hook_test_<12 hex>`), its own DSN and its own lock file, removed at teardown |

**Evidence, observed in this window.** `tests/test_test_safety_guard.py` **49 passed** (47 before, +2
regression tests, 6.20 s); `tests/test_seed_demo.py` **7 passed** against `amsdp_test` (revision `c9a2f4b8d1e7`)
under `AMSDP_TEST_MODE=seed`; `python seed/seed_demo.py` without keys → **exit 1** with the missing key named;
a selection mixing the seed module with `test_purge_org_safety.py` → **exit 4** before the first test, naming
the remedy.

**Honest edges.** The CI two-step split (`.github/workflows/ci.yml`: `-m "not seed"` under `destructive`, then
`-m seed` under `seed`) is **IMPLEMENTED and locally TESTED, not CI-VERIFIED** — the next push produces that
evidence. No demo re-seed was executed: `amsdp` and `amsdp_demo` were not contacted, and the ordinary demo
refresh now requires all three keys — an operator change that the runbook's seeding step must state.

**One guard change, raised for review rather than settled (`O-A3-1`).** `PROTECTED_DATABASES` refused
`amsdp_demo` for every operation, which would have made the documented demo build (`_tools/init_demo_env.sh`,
`docker-compose.demo.yml`) impossible once `seed()` was guarded. The refusal is now scoped to the deleting
operations — `PROTECTED_REFUSED = {"purge", "reset"}` — so a purge or a reset of the demo database is still
refused with every key set, while the seed that builds it is permitted when the operator names it three times.
Report §12.4 and register §63.5 carry the reasoning, the recommended decision and the reversible alternative;
the tooling (`_tools/init_demo_env.sh`, `_tools/amsdp_autostart.sh`, `docker-compose.demo.yml`) now passes the
keys. **Status: PENDING owner review.**

**Still owed across the programme.** **O-1**, **O-2**, **PO-10**, Q-1…Q-8, and Product Owner acceptance.
**Nothing is ACCEPTED.**


### Revision 104 - 2026-12-02 (the mandatory Bangladeshi demo-data requirement is measured, tested and written down)

**What this revision registers.** A new implementation report and the data changes it records, closing the
Product Owner's mandatory requirement that the seeded demonstration look and behave like a plausible Bangladeshi
healthcare organisation **with entirely synthetic people and contact details**. No document was moved, renamed or
deleted; Revisions 101–103 are preserved unedited.

**Documents appended and described.**

| Document | Change |
|---|---|
| `implementation/AMSDP_Demo_Seed_Bangladeshi_Data_Realism_Implementation_Report_V1.0.md` | **new** — 11 sections: the requirement restated as a checklist, what was inspected first, what changed, the data measured, the synthetic-contact contract, the four requirements the schema cannot express, repeatability and the opt-in `--refresh-identity`, the evidence, governance compliance, what is not done, publication |
| `implementation/AMSDP_Test_Harness_Safety_Implementation_Report_V1.0.md` | its index row now points at **§12**, where Revision 103 recorded the closure of the residual it named |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§64** — the work package, the measurements, the `--refresh-identity` reasoning, and the open items it does not close |
| this index | Revision 104, and one `implementation/` row for the new report |

**What the demonstration now contains, measured from the module.** 40 patients — **20 male / 20 female**, **6
children** (ages 2–13), 7 patients aged 60+, and Hindu, Buddhist and Christian households alongside Bengali
Muslim ones; 10 doctors over 8 specialities; six staff accounts that are **named people** instead of role
labels; two branches whose names match their own addresses; one evening chamber at **19:00–23:00**; one queue
entry with a facility priority flag, its reason and its `priority_history` — and **no fabricated audit row**.
Patient mobiles sit in one recognisable synthetic block (`01811220001`–`01811220040`), canonical
`01[3-9]\d{8}`, and are **not** claimed to be unallocated. The 20–30 % cancellation target belongs to the 90-day
synthetic scenario (realised **25.00 %**, tested there) and is deliberately not imposed on the demo week.

**Evidence.** **29** database-free data-contract tests; **37** with the real seed on the dedicated test database
`amsdp_test` (revision `c9a2f4b8d1e7`); **149** across the six modules that import the seed; **57** guard and
purge tests unchanged; plus a direct database read-back that confirms the 40 patients, the six named staff, the
renamed branch, and `T-DR004-002` at `priority_level=1` with a one-entry trail.

**What it does not claim.** No re-seed of `amsdp` or `amsdp_demo`; no browser observation of the new data; no
new role, column or currency (the four schema gaps are named in the report §6 instead of being worked around);
and **nothing is ACCEPTED**.










### Revision 105 - 2026-12-02 (the programme reconciled against executed evidence: "BLOCKED (B-5)" becomes a list of runs)

**What this revision registers.** The reconciliation of the Product Owner's Master Implementation Programme task
list (`docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md`) against what the repository actually
does now — after the A-3 harness removed the only blocker that had been holding the database-backed half of the
programme: a PostgreSQL instance a suite may safely write to. No document was moved, renamed or deleted.

| Document | Change |
|---|---|
| `docs/chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` | items ticked only where a named module was executed in this window (W2.1, W2.2, W2.3, W3.1, W3.3, W4.1, W4.2, W4.4, W4.5, W5.1, W5.2, W5.4, §3.1, §3.2, §3.3, §7); the §6 status ledger rewritten from "W2/W5/W6/W7/W8 NOT STARTED" to what the tree shows; every unticked item now states its reason |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§65** — the eleven batches with their counts and durations, the abandoned whole-tree run and the dead-pid lock reclaim it produced, what the reconciliation changed, the four-category table of what is still open, and **§65.4**: the defect CI caught in the new refresh test (run 46889289540, `1 failed, 7 passed`) and the fix |
| this index | Revision 105 |

**The batches, in one line each.** 29 (queue priority, 182 s) · 72 (attendance/cancellation + overbooking + queue
lifecycle + purge assignments, 290 s) · 106 (report export + doctor mobile + denial contract, 27 s) · 95 (tracking
+ slip + QR, 20 s) · 97 (e2e + dashboard + reports + security + denial + displays, 135 s) · 49 (walk-in config +
blocked booking + capacity, 212 s) · 47 (appointment core + reliability, 242 s) · 37 (seed + data contract, 13 s) ·
149 (seed-importing modules, 21 s) · 57 (guard + purge, 7 s) · 29 (data contract alone, 0.65 s, no database). All
against `amsdp_test` (revision `c9a2f4b8d1e7`) through the three-key guard, except the two database-free batches.

**What the reconciliation refuses to do.** It does not tick the physical print (owner-deferred), the spreadsheet
comparison (a human act), the Bangla/English tracking page (seen on a phone, not tested), the MVP §12 script, the
two rehearsals, the role journeys through a browser, or the overlapping-session/disabled-doctor cases that have no
test at all. It does not mark anything ACCEPTED. It does not call the abandoned whole-tree local run a success, and
it does not present CI's green run as a local one.


### Revision 106 - 2026-12-02 (the two-step CI split is verified, and a failure it caused is recorded rather than erased)

**What this revision registers.** The CI run that turned three "implemented, not verified" claims into verified
ones, and the one real defect that run caught first.

| Run | Commit | Verdict |
|---|---|---|
| **46897679935** | `b65d3ff` | **success — both jobs.** Backend **15 min 03 s**, running the suite as **two** pytest steps (`-m "not seed"` under `destructive`, then `-m seed` under `seed`); frontend 38 s |
| 46889289540 | `7a75a73` | **failure**, one test: `test_seed_demo.py` — the new refresh test asserted on a field that is already empty for that patient on a fresh database. The test was wrong, not the code; fixed in `b65d3ff` |
| 46897221437 | `5bff188` | **cancelled** by `cancel-in-progress` when `b65d3ff` was pushed — **no verdict** |

**What is now CI-verified rather than locally asserted:** the two-step test-safety split (a `seed`-class process
really does run beside the destructive class without either contaminating the other), the demo seed's new
Bangladeshi data on a database built from scratch, and the `seed()` write guard with the three keys present.

**Documents appended.** `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §65.4 (the failure and its diagnosis)
and §65.5 (the green run); this index, Revision 106. No file was moved, renamed or deleted; **nothing is ACCEPTED**.


### Revision 107 - 2026-12-02 (the demo environment becomes a multi-branch Bangladeshi hospital group)

**What this revision registers.** A new demonstration dataset: one organisation with a head office and four
operating branches, twenty-nine role-accurate logins (including one per doctor), sixty synthetic patients, a
97-day appointment window and a per-doctor queue — plus the documents that describe it and the plan that has not
yet been executed.

| Document | Where | Effect |
|---|---|---|
| `demo/AMSDP_Bangladesh_Multi_Branch_Demo_Guide_V1.0.md` | **new** | The operator guide: organisation, HQ, branches, roles, 29 usernames (no password values), doctors, schedules, patients, appointments/queue coverage, role-by-role demo script, seed commands, limitations |
| `deployment/AMSDP_Demo_Data_Refresh_and_Deployment_Plan_V1.0.md` | **new** | The plan only — nothing executed; six steps, acceptance table, rollback, risks, and approvals **D-1…D-3** |
| `implementation/AMSDP_Multi_Branch_Demo_Dataset_Implementation_Report_V1.0.md` | **new** | Requirement → delivery table, evidence, design decisions, governance/skill compliance with seven recorded deviations, open items, verdict |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | §66 | The work package, its evidence and its open items |
| `chatgpt/AMSDP_Master_Implementation_Programme_Task_List_V1.0.md` | W1.3 status note | The programme record now points at the demo dataset and the refresh plan |

**Evidence, as executed.** `78 passed in 2.35 s` across three test modules (32 data-contract, 25 specification,
21 written-dataset); `1 895 tests collected` with no database connection during collection; and
`demo_scratch_selfcheck.py` reporting **1 organisation · 5 branches · 29 accounts (all active) · 18 doctor
assignments · 14 doctors · 60 patients · 1 770 appointments over 97 days · 45 queue rows (27 today) · every
integrity and duplicate check 0 · the second run adding nothing**.

**Independently verified after publication.** Commit **`b40160f`** was pushed and CI run **46920346453** completed
**success** in **13 min 00 s**: `Backend — pytest on PostgreSQL 16` (two pytest steps, `-m "not seed"` then
`-m seed`) and `Frontend — build and unit tests`. The new `seed` class therefore **executes on PostgreSQL 16** on a
database built from scratch — the write path, not the report's numbers.

**What this revision refuses to claim.** The dataset **report's numbers on PostgreSQL** (the SQLite run printed
them; step 5 of the refresh plan prints them on the host); a browser walk-through of the demo script; and any change
to the Ubuntu host, `amsdp`, `amsdp_demo` or the demo password (**none was made**). The owner-controlled
`demo/AMSDP_Demo_Credentials_V1.0.md` was **not** modified; reconciling it with the new guide is approval **D-3**.
No file was moved, renamed or deleted, and **nothing is ACCEPTED**.

---

### Revision 108 - 2026-12-02 (D-3 discharged in a V1.1 credentials file; the Ubuntu host measured read-only; the refresh plan found defective in seven places)

**What this revision registers.** The credentials reconciliation the previous revision deferred to D-3, the guide
corrections that go with it, and a deployment proposal built on a **read-only** measurement of the actual Ubuntu
host. No deployment was performed: no fetch, no merge, no backup, no seed, no image build, no container recreation,
no `.env` edit, no password change, no database write.

| Document | Where | Effect |
|---|---|---|
| `demo/AMSDP_Demo_Credentials_V1.1.md` | **new** | All **29** accounts (username, role, organisation, branch, doctor scope, persona) with **zero password values**; the demonstration password is described as coming from the host `.env`, never written down |
| `demo/AMSDP_Demo_Credentials_V1.0.md` | unchanged | **Owner-controlled.** Preserved byte-identical; now marked historical in the `demo/` table above |
| `demo/AMSDP_Bangladesh_Multi_Branch_Demo_Guide_V1.0.md` | corrected | §12.8 points at V1.1; a false claim ("the seed exits before opening a session") replaced with what happens — it aborts *inside* `_seed_staff`, after earlier work was committed |
| `deployment/AMSDP_Multi_Branch_Demo_Deployment_Proposal_V1.0.md` | **new** | The proposal only: measured preflight, **seven plan defects D-P1…D-P7**, the eight questions answered, eleven gated steps P0…P11, what the seed adds versus leaves alone, honest rollback, A1–A10 acceptance checks, approvals **D-4…D-8** |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | §67 | The work package, the PASS/FAIL password check, the preflight findings and the evidence level of each claim |

**What the measurement changed.** Three of the plan's six steps cannot be executed as written: the host's
`git ls-remote origin` exits **128** (`Permission denied (publickey)`), so a **git bundle** is the only transport;
the checkout is **59 commits** behind `d506e6b` with one modified file (`backend/queuing/slip.py`, hash-identical to
the incoming blob) and two untracked documents; and `AMSDP_DEMO_PASSWORD` is **absent** from the host `.env`
(**FAIL**), so the seed would abort part-way. `alembic_version` already equals the head `c9a2f4b8d1e7`, so **no
migration is required**. `backend/common/` is baked into all **eight** backend images, so eight services must be
rebuilt, not the one `amsdp_rebuild.sh --check` names. `amsdp` also carries **420 unrelated test organisations**;
every acceptance query must filter `demo-org-001` or the numbers will be misread. `--refresh-identity` is
**required**, proved by `demo-br-002` still being called "Gulshan Clinic".

**What this revision refuses to claim.** That the multi-branch dataset exists on PostgreSQL (it does not — only the
SQLite/self-check run has printed those numbers); that `verify_demo_login.sh` passes 29 accounts on the host (its
copy is still the single-branch script, and 23 of the accounts do not exist yet); that the host runs `d506e6b`
(it does not); and that any acceptance check A1–A10 has a result. Each of A1–A10 is a check, not a finding.

**Open.** Approvals **D-4** (configure the shared password and retire the six legacy overrides — blocking),
**D-5** (bundle transfer, fast-forward, backup, eight-image rebuild), **D-6** (seed with `--refresh-identity`),
**D-7** (record the execution), **D-8** (a live `amsdp` restore, only if something must be undone at data level).
Nothing is ACCEPTED. No file was moved, renamed or deleted.

---

### Revision 109 - 2026-12-03 (D-4…D-7 executed: the Ubuntu host now runs the 29-account multi-branch demo, and two seed defects it exposed were fixed)

**What this revision registers.** The deployment the previous revision proposed and the owner approved. Unlike
every revision since 106, this one records **work performed on a live host and a live database** — under
approvals D-4, D-5, D-6 and D-7, plus the owner's mandatory seed-safety correction. D-8 (a live restore) was not
needed and was not used.

| Document | Where | Effect |
|---|---|---|
| `deployment/AMSDP_Multi_Branch_Demo_Deployment_Execution_Record_V1.0.md` | **new** | The evidence record: bundles and fast-forwards, preservation with SHA-256, the verified backup, the no-migration proof, the eight-image rebuild, the shared-password configuration, the two live seed defects and their fixes, the rollback measured after each, org-scoped counts before/after, 29/29 logins, deviations DV-1…DV-6, rollback not executed, the login guide, and the non-claims |
| `deployment/AMSDP_Multi_Branch_Demo_Deployment_Proposal_V1.0.md` | unchanged | **The plan.** Its §5 steps P0–P11 were followed; the deviations are recorded, not retro-fitted into the plan |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§68** | The work package, the two fixes, the measured rollbacks and the evidence level of every claim |
| `backend/seed/seed_demo.py` | changed (`d47f1a4`, `6a7772d`, `f50e48d`) | Credentials validated before a session; one transaction per run; the prune takes an appointment's tokens and symptom records with it, and keeps any appointment a staff check-in still references |
| `backend/tests/test_seed_config_preflight.py`, `backend/tests/test_seed_atomicity.py` | **new** | 7 + 8 tests: missing/placeholder/short passwords refused before a session opens; `RuntimeError` and `SystemExit` rollbacks; a failing re-seed leaves the first commit untouched; the refresh shares the seed's transaction; the prune's two failure modes |

**What changed on the host.** `ed7239f` → `d47f1a4` → `6a7772d` → `f50e48d` (fast-forward only; the host cannot
fetch, so three git bundles over `scp`). Eight backend images rebuilt and recreated — **not** the one
`amsdp_rebuild.sh --check` names, and **not** the frontend. No migration: `alembic_version` equalled the single
head `c9a2f4b8d1e7` before and after. `AMSDP_DEMO_PASSWORD` set once and the six legacy overrides retired (12-line
`.env` → 7, mode 600 preserved), without the value ever being printed. `demo-org-001` now holds **29 staff,
14 doctors, 60 patients, 6 branches, 1 789 appointments** (1 778 planned across 2026-09-05…12-10) and **48 queue
rows, 23 for today**; the other **420** organisations did not move. **All 29 accounts signed in** through the
frontend proxy.

**Why two more fixes were needed — and why that is the point.** The seed's partial-write risk was real: the first
live attempt died mid-prune with `NotNullViolation` (a tracking token on a pruned appointment) and the second with
`ForeignKeyViolation` (a staff check-in's queue entry). Both **rolled back completely** — the demo tenant's counts
were identical after each — which is exactly the property `d47f1a4` added and
`backend/tests/test_seed_atomicity.py` pins. The two fixes are small, tested and schema-free.

**What this revision refuses to claim.** A human browser walk-through (P10 is owner action: the record proves
HTTP 200 and 29 authenticated logins, not that anyone clicked through); a phone-camera QR scan; CI on the three
commits (pushed, not awaited — their evidence is local tests plus the live run); any restore; and anything inside
the other 420 tenants beyond their counts being unchanged. DV-6 is open: the demo tenant now has **two branches
called "Uttara Branch"** (the seeded `BR-UPH-003` and a staff-created `BR_UPH-003`), both preserved because
deleting either is not the seed's decision.

**Open.** **P10** browser smoke (owner); **DV-6** duplicate branch name (owner decision); **D-8** a live `amsdp`
restore (only if ever wanted). Nothing is ACCEPTED. No file was moved, renamed or deleted.

---

### Revision 110 — 2026-12-03 (the demo credential sheet is brought up to the deployed state)

**What prompted this.** The Product Owner asked for a sheet listing every demo account, its details
and its password. The account sheet already exists — `docs/demo/AMSDP_Demo_Credentials_V1.1.md` —
but its host-state paragraph still described the **pre-D-4** world (no shared key, six legacy
overrides) and its open items still listed **D-4** as outstanding, eleven hours after D-4 was
executed and the deployment completed. A credential sheet that is stale about *whether the
passwords work* is worse than none.

**What changed (revision 2 of that document, same filename, same version).**

- The 2026-12-02 host-state observation is **kept verbatim**, demoted to "at the time of writing",
  and a dated **post-deployment state** paragraph is added beneath it: shared key present exactly
  once, six legacy overrides retired (12 lines → 7, mode `600`, unrelated keys preserved by set
  comparison), all 29 accounts re-hashed in one seed transaction, **29/29** sign-ins proven through
  the frontend proxy.
- A one-line command is added for the owner to read the value from the host `.env`, with the rule
  that the output never goes into a document, a commit, a log or a chat.
- The change log gains a `1.1 (revision 2)` row; the open-items list drops **D-4** (discharged) and
  keeps **P10** and **DV-6**, with **D-8** noted as unused.

**Verification actually performed.** The 29 accounts in the sheet were re-checked **row by row**
against the live `demo-org-001` database on the host (`username | role | branch_id | doctor_id`):
identical — all 29 usernames, all four operating branches, all 14 doctor scopes, the three head-office
accounts. Size corrected in the table above from `10,401 B / 136 lines` to **`12,402 B / 201 lines`**
(the old figures were also wrong for the unrevised file: it was 175 physical lines, so `136` was
never right).

**Deliberately not done — and why.** The request was for a file **containing the password**. That was
**not** done, and no value was written to any file, log, commit or reply:

- `.clinerules` §3 (non-negotiable): never log or expose secrets, tokens or credentials; §13.3 and
  §12 repeat that credential values must never be copied into a file or report.
- The document's own §2 says the same thing, and its own history explains why: **V1.0 printed five
  demo passwords in plain text** and those values are now dead by design. A password in Git is a
  password in every clone, for ever, including after a rotation that does not touch the file.
- The owner is not blocked: the sheet lists all 29 accounts, and one command (documented in §2 of
  it) prints the single shared value on the host. Reading it is the owner's act; publishing it is
  nobody's.

**Consequence for the index.** The row for `AMSDP_Demo_Credentials_V1.1.md` is updated in place
(size, branch identifiers, and what revision 2 adds). No document was created, moved, renamed or
deleted; V1.0 remains untouched as history.

**Open.** **P10** the owner's browser walk-through; **DV-6** the duplicate "Uttara Branch"; **D-8** a
restore, only if ever wanted. Nothing is ACCEPTED. No file was moved, renamed or deleted.

---

### Revision 111 — 2026-12-03 (the doctor role's scope is enforced on reads; one new security report)

**What happened.** The Product Owner reviewed the `doctor` role in a live browser
(`dr_anwar` / `demo-dr-004`) and reported eight behaviours, on top of an earlier finding that the same
account could open another doctor's appointment. Tracing showed one cause behind most of them: the
doctor-assignment scope required by BR §8.5 was enforced on every **write** path and on no **read**
path — appointments (grid, list, match index, detail, attendance), the dashboard, both BR §43 report
routes, the doctor directory and the patient directory. Two further defects were found while tracing:
`/api/v1/dashboard/audit` required no `audit.read`, and `/dashboard/today|period` answered the whole
organization to a branch-scoped caller that omitted `branch_id`.

**What changed in the tree.** Three shared scope helpers (`AuthContext.doctor_scope`,
`appt_filters.apply_doctor_scope`, `patient._scope_patients`) applied by sixteen backend touch points;
the patient list also gained server-side `sort`/`order`/`name`/`mobile` and `pages`; the queue payload
gained `facility_today`. On the interface: the queue opens on the caller's own doctor for the facility's
day with a scoped picker and an explanatory empty state, the audio activation control is always present
with a clear state (`অডিও চালু করুন`), the patients table pages/sorts/filters through the API only,
branch creation asks for `branch.manage`, the `Branches` menu no longer reaches a doctor through
`queue.view`, and recent activity renders only for `audit.read` holders. **No capability was added,
removed or granted** — `common/permissions.py` is untouched and the frontend mirror still passes its
parity test.

**Evidence.** `pytest tests/test_doctor_scope_isolation.py` → **38 passed** (scratch SQLite; no real
database opened); frontend `node --test` → **736 tests, 734 pass, 0 fail, 2 pre-existing skips**;
`npm run build` → **exit 0**; `pytest tests --collect-only` → **1,232 collected, 0 errors**; the
DB-free backend subset → **64 passed**. PostgreSQL-backed modules are **unexecuted** (they purge
rows and no dedicated test database exists — `.clinerules` §13.5). The live stack was not deployed,
restarted or browser-verified: **VERIFIED is not claimed**.

**One new document**, in the subject folder `.clinerules` §11 assigns to an auth/RBAC change:
`security/AMSDP_Doctor_Role_Scope_Review_and_Correction_V1.0.md` (23,210 B). Its row is added to the
`security/` table above. No document was created elsewhere, moved, renamed or deleted.

**Open.** **P-DRS-1** (may a doctor see the organization-wide patient directory — i.e. does a
doctor-alone workflow need `patient.create`?), **P-DRS-2** (should a doctor have reports at all, given
own-scoped reporting is what is implemented), **P-DRS-3** (own doctor record only, or a read-only branch
directory). Carried over: **DV-6** (two "Uttara Branch" rows), **P10** (the owner's browser walk-through —
now including the checks listed in the report's §8), **D-8** (a restore, only if ever wanted). Nothing is
ACCEPTED. No file was moved, renamed or deleted.

### Revision 112 — 2026-12-02 (P-DRS-1…3 decided: the doctor directory becomes a setting, the other two answers change no code)

**What happened.** The Product Owner answered all three questions Revision 111 left open. **P-DRS-1
APPROVED** — a doctor keeps the appointment-linked patient scope and gains nothing: no organization-wide
patient directory, **no `patient.create`**. **P-DRS-2 APPROVED** — Management Reports stay available to a
doctor, limited to that doctor's own figures, with the same restriction on the CSV export and on a direct
API request. **P-DRS-3 APPROVED, administrator-configurable** — `own_profile_only` (**the default**,
including for every existing organization) or `branch_directory_read_only`, enforced by the backend on the
directory list, detail and search, read-only, with no colleague's personal mobile number exposed.

**What changed in the tree.** Only P-DRS-3 needed code. Three new backend modules
(`common/doctor_directory.py` — the policy, no session; `organization/doctor_directory_config.py` — the
`GET|PUT` surface; `doctor/directory.py` — the three-state scope), two changed backend files
(`doctor/main.py` list/detail, `doctor/profile.py`'s `scoped_doctor`, which also closes the photo,
speciality and branch reads), and on the interface one new `lib/` module
(`lib/doctors/directory-visibility.js`), one new screen (`pages/doctor-directory-settings.js`, nav on
`org.manage`), a mode notice and an honest `ddMobileHidden` placeholder on the doctors page, and 20 new
strings in both languages. **Storage is the existing `organizations.config` JSON** — no new table, no new
settings subsystem, **no migration**. `common/permissions.py` is untouched; the assistant's scope and every
administrative role's directory are unchanged. P-DRS-1 and P-DRS-2 were re-confirmed **against the tree**
(patient scope in `patient._scope_patients`; report scope in the single `_build_report`, which the CSV route
also calls) rather than taken from the earlier report; the product has no patient-history route and no
patient export, which was checked rather than assumed.

**Evidence.** `pytest tests/test_doctor_directory_scope.py` → **28 passed** (disposable SQLite, real JWTs;
no real database opened); `pytest tests/test_doctor_scope_isolation.py` → **38 passed**; both together
**66 passed**; `node --test tests/doctor-directory-visibility.test.mjs` → **16 passed**; the whole frontend
suite → **752 tests, 750 pass, 0 fail, 2 pre-existing skips**; `npm run build` → **exit 0**, with
`/doctor-directory-settings` in the route manifest; `pytest tests --collect-only` → **1,258 collected, 0
errors**; the DB-free backend subset → **64 passed**. The PostgreSQL-backed modules remain **unexecuted**
(they purge rows; no dedicated test database — `.clinerules` §13.5). Nothing was deployed, restarted or
browser-verified: **VERIFIED is not claimed**, and **nothing is ACCEPTED**.

**One new document**, in the subject folder `.clinerules` §11 assigns to a decision record:
`decisions/AMSDP_Owner_Decisions_2_December_2026_V1.0.md` (9,322 B). Its row is added to the `decisions/`
table above. The DR-SCOPE-01 report gains **§10** (applying the three answers) and a note under §7
recording that the questions are answered; its earlier text is preserved. The roadmap gains **Appendix K /
Amendment A-8**; the register gains **§70**. No file was moved, renamed or deleted, and no historical
version was rewritten.

**Open.** **DV-6** (two "Uttara Branch" rows), **P10** (the owner's browser walk-through), **D-8** (a
restore), and the deployment in the report §8 — the host still runs images older than the DR-SCOPE-01
correction, and bringing them forward needs the owner's approval (`.clinerules` §14.3).

### Revision 113 — 2026-12-03 (DR-SCOPE-01 is deployed and verified live; one new deployment record)

**What happened.** The published doctor-role corrections — §69's server-side scope enforcement and §70's
administrator-controlled doctor directory — were deployed to the Ubuntu demo host and verified there through
the public API and a real browser. The host's `HEAD` is **`8d7f99b`**, equal to `origin/hackathon-mvp`. Nine
application images were rebuilt and recreated; the `db` service was neither built nor recreated.

**Nothing destructive ran.** `alembic_version` is `c9a2f4b8d1e7` before and after, whole-database counts are
identical (organizations 421, branches 268, staff_users 1,748, doctors 605, doctor_branches 15, patients 2,994,
appointments 2,384, queue_entries 51, audit_events 20,649 at the point of the rebuild), no seed and no
`--refresh-identity` ran, `.env` was read and not written, and a verified backup
(`amsdp_amsdp_20261203-154833.sql.gz`, 1,777,122 B, `gzip -t` OK, `sha256 c188a050…f857`) was taken first.

**Evidence.** **152** live API assertions and **27** live browser assertions, both `OVERALL: PASS` with zero
failures, plus independent read-backs through `psql` (the `organizations.config` value, the audit rows with
transitions and actor, the unchanged revision), 0 error lines across nine service logs, and 7 full-page
screenshots. The verification itself wrote **12** `doctor_directory_config.updated` audit rows (six
switch-and-restore pairs, all by the same `org_admin`, every pair ending on `own_profile_only`); `audit_events`
moved 20,649 → 20,683 and those rows are disclosed, not removable. **Nothing is ACCEPTED.**

**One new document**, in the subject folder `.clinerules` §11 assigns to a deployment record:
`deployment/AMSDP_DR_SCOPE_01_Deployment_and_Live_Verification_Record_V1.0.md` (24,742 B / 333 lines). Its row
is added to the `deployment/` table above. The register gains **§71**, a summary that links to it; §69 and §70
are unchanged. No file was moved, renamed or deleted, and no historical version was rewritten.

**Open.** **P10** (the owner's own browser walk-through — machine execution does not substitute for it),
**DV-6** (two "Uttara Branch" rows), **D-8** (a restore, not needed). The verification scripts remain session
tools in `/tmp` on the host, not repository artefacts: they read the demo password from `.env` and write real
configuration, so they are described in the record rather than committed.


### Revision 114 — 2026-12-03 (the doctor's schedules, slips and queue figures are scoped and reconciled; one new implementation record)

**What happened.** The Product Owner's follow-up browser verification of the deployed DR-SCOPE-01 build found
three more defects beside one confirmed PASS (`/patients` is correctly restricted, and was left alone):
a doctor's **`/schedules`** page listed Dr Sabrina Chowdhury's and Dr Fatima Begum's sessions; a **slip
button** was offered for another doctor's queue entry and answered "that queue entry was not found, or you
may not view it" when clicked; and the dashboard's **Waiting** tile read 2 beside a queue page showing one
`waiting` and one `called` entry.

**Root causes.** The scheduling service had never been given the doctor scope DR-SCOPE-01 added elsewhere
(branch scope alone on nine read paths). The queue payload never stated which entries the caller could print,
so the page gated the action on the role only, and a failed queue read left the previous doctor's rows on
screen. And `queue_length` — every live entry — was displayed under a label naming one status.

**What changed in the tree.** `apply_doctor_scope` / `require_doctor_scope` in `backend/scheduling/sessions.py`
applied by nine routes; `slip_available` on every queue entry payload (`queuing/slip.py::may_open_slip` — doctor
scope **and** print capability), `slipAvailable()` gating both frontend slip surfaces, a requested queue load
that fails now clearing its rows; a shared `common/queue_view.status_counts` behind a new per-status `queue`
block on `/api/v1/dashboard/today` and the queue route's `counts`, with `queue_length` kept (unchanged meaning)
but no longer labelled "Waiting"; the Waiting tile reads `queue.waiting`; the queue page shows the same
breakdown. No migration, no seed, no configuration change, no deployment.

**Evidence.** New `tests/test_doctor_schedule_and_queue_scope.py` — **25 passed** on a disposable SQLite file
(schedule/session/availability/block scope, directory mode not widening schedule access, slips for doctor,
assistant, receptionist and administrator, six reconciliation properties); **173 passed** with the
scratch-database regression set; **2026** backend tests collected with no import errors; frontend **770 tests,
768 pass, 0 fail, 2 skipped**. Two database-backed modules were amended because they encoded the old
behaviour (`scheduling/tests/test_scheduling.py`, `tests/test_dashboard.py`) and are reported **unexecuted**,
never as passing. `amsdp`, `amsdp_demo` and `amsdp_test` were never opened.

**One new document**, in the subject folder `.clinerules` §11 assigns to an implementation record:
`implementation/AMSDP_DR_SCOPE_02_Schedule_Queue_Slip_and_Count_Reconciliation_V1.0.md` (23,677 B / 395
lines). Its row is added to the `implementation/` table above. The register gains **§72**, a summary that
links to it; §69, §70 and §71 are unchanged. No file was moved, renamed or deleted, and no historical version
was rewritten.

**Status.** IMPLEMENTED and TESTED; **not** VERIFIED live (the host still runs `8d7f99b`) and **nothing
ACCEPTED**. The eight remaining live steps are listed in §11.3 of the record — starting with a deployment the
owner has not yet approved.


### Revision 115 — 2026-12-03 (DR-SCOPE-02 is deployed and verified live; one new deployment record)

**What happened.** The host was moved from `2607970` to **`f97c1d3`** by `git fetch` from a verified
git bundle plus `git merge --ff-only` (the host still cannot reach GitHub), and **all nine** application
images were rebuilt and their containers recreated — the Product Owner's choice, after a separate
non-destructive readiness report, in preference to the four services that strictly needed it. `db` was
neither built nor recreated. The readiness phase itself is part of the evidence: it established,
before anything was touched, that the running images contained **none** of the DR-SCOPE-02 code
(`apply_doctor_scope`, `require_doctor_scope`, `slip_available`, `def status_counts` and the three
frontend strings all absent), that a fast-forward was clean, that no incoming path collides with the
host's five untracked owner artefacts, that `.env` is gitignored and unreachable by a merge, and that
**no migration, seed or reset** was required (`alembic_version c9a2f4b8d1e7` = the repository's
alembic head, no `alembic/versions/*` file in the change set).

**Evidence.** `deployment/AMSDP_DR_SCOPE_02_Deployment_and_Live_Verification_Record_V1.0.md`:
**104 live API assertions** and **26 live browser assertions**, both `OVERALL: PASS` with zero
failures; three snapshots with identical `alembic_version`, 11 identical whole-database counts and an
identical live queue population, and the `db` container keeping its `Created`/`StartedAt`; the nine
in-image code markers flipping 0 → present; the plan's eight §11.3 steps answered one by one; the live
figures `Waiting 1 · Called 1 · In Consultation 1 · Skipped 1 · Active in queue (total) 4` on **both**
screens, with `queue.waiting` 1 deliberately different from `queue_length` 4; the receptionist and
administrator reaches unchanged; DR-SCOPE-01 intact (60 appointment-linked patients, `/doctors`
returning only the caller's own record, the audit trail 403 to a doctor); 0 error/traceback lines
across nine services; nine full-page screenshots.

**Disclosed writes.** `audit_events` 20,700 → 20,738 — **38 rows, all `request.denied`** (34 doctor,
4 assistant), i.e. the refusal records of the checks the run performed. Nothing else was written:
`queue_entries` and `appointments` gained no row, `login_attempts` is empty, and no business table
changed. The trail is append-only and the rows are kept.

**One new document**, in the subject folder `.clinerules` §11 assigns to a deployment and verification
record: `deployment/AMSDP_DR_SCOPE_02_Deployment_and_Live_Verification_Record_V1.0.md` (33,721 B /
364 lines). Its row is added to the `deployment/` table above. The register gains **§73**, a summary
that links to it; §69, §70, §71 and §72 are unchanged. No file was moved, renamed or deleted, and no
historical version was rewritten. No migration ran, so no migration-manifest entry is required.

**Status.** DEPLOYED and VERIFIED; **nothing ACCEPTED**. One observation is raised for the owner rather
than quietly absorbed: a receptionist asking for a doctor in **another branch** gets `200` with an empty
board, not the non-disclosing `404` used for foreign ids elsewhere — nothing is disclosed and the
boundary holds, but the shape differs and leaving or aligning it is a product decision. P10 (the
owner's own browser walk-through) is still outstanding, and DV-6 remains open.

### Revision 116 — 2026-12-03 (DR-WORK-01: the doctor's day view becomes clickable, and a patient's history opens from both screens; one new implementation record)

**Gap analysis first, code second.** The Product Owner's doctor-workflow request was reconciled
against the tree before anything was written, because several of its items already existed: the
dashboard's date selector and facility-day default (`/api/v1/dashboard/today?date=`), the
doctor/branch scope DR-SCOPE-01 introduced, the per-status queue breakdown DR-SCOPE-02 introduced,
the paged and filtered appointment list (`/api/v1/appointments/list`), the doctor-scoped single
patient read, queue **priority** (`POST /queue/{id}/priority`), **reorder**
(`POST /queue/reorder`) and **reinsert**, and appointment **transfer**
(`POST /api/v1/appointments/{id}/transfer`). What was absent: any route returning the patients
behind a daily total, clickable tiles, upcoming/pending totals by window or by branch, a patient's
previous/upcoming visits anywhere in the UI, and **one** shared status→bucket rule.

**What shipped (read-only).** `backend/common/appointment_view.py` — the bucket vocabulary,
`PENDING_STATUSES` and `bucket_counts`, now used by both `dashboard.py` and the new routes, so a
tile and the list it opens cannot be counted differently. `backend/appointment/worklist.py` —
`GET /api/v1/worklist/day` (the day's patients: name, phone, time, recorded reason, branch,
appointment status, **queue status**, token, chamber), `GET /api/v1/worklist/upcoming` (pending
totals for fixed 7/30/90-day windows, next appointment date, `by_branch`, `by_doctor`) and
`GET /api/v1/worklist/patients/{id}/appointments` (previous and upcoming, split on the facility's
today, `truncated` when the page is short). Frontend: `lib/worklist/day.js`,
`lib/patients/history.js`, `components/PatientHistoryPanel.js`, the dashboard's six tiles turned
into buttons (bucket tiles open their bucket for the same branch and date; *Waiting* opens
`/queue`, because it is a queue figure and DR-SCOPE-02 says so), a day table and upcoming panel,
and a patient row on the Patients page opening the same history panel. Eleven new i18n keys in
both languages.

**Scope is inherited, not re-implemented.** Every route runs `apply_branch_scope` and
`apply_doctor_scope` before anything the caller sent, adds `patient.read` for the patient record,
and answers a colleague's doctor id, a foreign branch or an out-of-scope patient with the
**non-disclosing 404** an unknown id gets. `scoped_branch_id` is now shared with
`dashboard.py::_scoped_branch`, so the three surfaces cannot answer a branch question differently.
No schema change, no migration, no write route, no queue action, no seed and no deployment.

**Three defects found while building, all disclosed** (report §4): **D-W1** the missing
`/api/v1/worklist` Next rewrite — caught by the existing `next-config-rewrites` test, not by
inspection; without it every new screen would have read Next's own 404 through the browser origin.
**D-W2** the first history implementation reversed the whole upcoming list to get "soonest first",
which put the farthest date first; replaced with an explicit sort. **D-W3** `permission_check`
imported from `common.auth` (it lives in `common.permissions`), caught by the first import smoke
check.

**Tests, with real counts.** `tests/test_doctor_worklist.py` **27 passed**; DR-SCOPE-01/02's own
suites re-run against the refactored dashboard **63 passed**; `frontend/tests/doctor-worklist.test.mjs`
**27 passed**; the full frontend suite **795 of 797 passed, 0 failed, 2 pre-existing skips**;
`npm run build` **exit 0** with 14/14 pages. Three report suites were attempted and **refused by the
A-3 fail-safe harness** (they target `postgresql://amsdp@127.0.0.1:5433/amsdp` and need
`AMSDP_TEST_MODE=destructive`); they are reported **unexecuted**, not passing.

**One new document**, in the subject folder `.clinerules` §11 assigns to an implementation record:
`implementation/AMSDP_DR_WORK_01_Doctor_Day_View_and_Patient_History_V1.0.md`; its row is added to
the `implementation/` table above. The register gains **§74**. No file was moved, renamed or
deleted and no historical version was rewritten; no migration ran, so no manifest entry is required.

**Status.** IMPLEMENTED and TESTED; **not VERIFIED** (no live call, no browser run, no deployment),
**nothing ACCEPTED**. Carried forward unchanged: **P10**, **DV-6**, **D-8**, **O-MP33-6** and
DR-SCOPE-02's §9.1 `200`-vs-404 question. One limitation is raised for DR-WORK-03 rather than
patched here: a doctor who serves two branches still reads **one branch per token**, so `by_branch`

### Revision 117 — 2026-12-03 (DR-WORK-01 readiness assessed — safe to deploy, nothing deployed; the DR-WORK-03 recommendation recorded as a proposal only)

**A separate, non-destructive readiness phase, not a deployment.** DR-WORK-01 was published at
`85c4667` and had never been on the host. This revision records the assessment that decided whether it
may be: the three checkouts (workstation `85c4667` = `origin/hackathon-mvp` = `git ls-remote`; host
`f97c1d3`; `merge-base --is-ancestor` **exit 0**, so the update is a fast-forward), the **18-path**
change set, the host's still-broken transport (`Permission denied (publickey)` → bundle + `scp`, and
`[ahead 82]` explained as a stale remote-tracking ref rather than a divergence), the **five untracked
owner artefacts** preserved (two deployment documents and `docs/qwaiting/`) with a proof that no
incoming path collides, and the service map: **two services strictly need rebuilding** (`appointment`,
`frontend`) while `backend/appointment/Dockerfile` copies `common/` into all eight backend images, so
**nine** is the consistency option.

**The finding that mattered for truthfulness.** The running images contain **none** of the code:
`/app/worklist.py` and `/app/common/appointment_view.py` do not exist, `bucket_of` is 0 in
`/app/dashboard.py`, `worklist` is 0 in the image's `next.config.js`, `dayList` appears nowhere in
`/app/.next`; live, `GET :8115/api/v1/worklist/day` answers **404** while `GET
:8115/api/v1/dashboard/today` answers **401**. Content, not uptime.

**No migration, and the reason is checkable, not asserted.** Repository head `python -m alembic heads`
= **`c9a2f4b8d1e7`**; live `alembic_version` = **`c9a2f4b8d1e7`**; no file under `backend/alembic` and no
`backend/common/models.py` in the change set; no new dependency and no environment variable. A read-only
baseline is recorded for the no-write proof (organizations 421, patients 2,994, appointments 2,384,
queue_entries 51, audit_events 20,743, plus today's two status distributions). Three report suites
remain **unexecuted** behind the A-3 fail-safe harness and are not described as passing.

**Verdict: SAFE TO DEPLOY, and nothing was deployed.** Ten-step scope, four decisions requested from
the Product Owner (**D-R-1** rebuild two or nine, **D-R-2** authorise, **D-R-3** backup anyway,
**D-R-4** include a browser walk-through), a ten-point post-deployment verification plan including the
live dashboard-equivalence assertion **R-1**, paired rollback by image tag
(`pre-drwork01`/`pre-drscope02`/`pre-f5a` all still present), and open items **O-R-1…O-R-3**.

**The DR-WORK-03 direction is recorded, not taken.** A decision brief sets out branch-specific tokens
(one active branch per session), branch-specific queues (already the data model), a branch picker
backed by the principal's real assignments, and an optional read-only combined overview — with Options
C (client-side filter) and D (one login per branch) explicitly **rejected**, the schema consequence
stated honestly, and questions **Q-1…Q-5** awaiting the owner. Nothing in DR-WORK-02, DR-WORK-04 or
DR-WORK-06 was started.

**Two new documents, both indexed above:** `deployment/AMSDP_DR_WORK_01_Deployment_Readiness_Assessment_V1.0.md`
and `decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md`. The
register gains **§75**. No file was moved, renamed or deleted, no historical version was rewritten, and
no migration ran, so no manifest entry is required.

**Status.** Readiness assessed; DR-WORK-01 still IMPLEMENTED and TESTED, **not VERIFIED**, **not
deployed**, **nothing ACCEPTED**. Carried forward unchanged: **P10**, **DV-6**, **D-8**, **O-MP33-6**
and DR-SCOPE-02 §9.1.


answers the multi-branch question for an organization-wide reader only.

### Revision 118 — 2026-12-03 (DR-WORK-01 is deployed and verified live on the Ubuntu host; one new deployment record)

**One new document, indexed above:** `deployment/AMSDP_DR_WORK_01_Deployment_and_Live_Verification_Record_V1.0.md`
(34,914 B / 515 lines). It is the evidence record of the deployment the readiness assessment
(Revision 117) requested authorisation for — and the authorisation was granted, so this revision
**closes the "nothing deployed" state** of the previous one.

**What was authorised, and by whom.** The Product Owner answered all four decisions: **D-R-1** rebuild
**all nine** application services and **not** the `db` container; **D-R-2** deployment authorised with a
10–15 minute window; **D-R-3** take and verify a fresh backup even though nothing writes; **D-R-4**
perform **both** the API assertion suite and the browser walk-through. The owner also fixed five
pre-conditions (repeat the checks, confirm the five owner artefacts, preserve the revision and the data,
tag for rollback, use the bundle transport and not `git pull`). All five were met and are evidenced.

**The deployment.** Host `f97c1d3` → **`f8211e0`** by `git bundle` (89,853 B) → `scp` → `fetch` →
`merge --ff-only`: 20 files, +3,824/−34, tracked changes 0 before and after, and the **five untracked
owner artefacts re-hashed identical in all three snapshots**. A **1,784,367 B** backup was taken first
(`gzip -t` OK, `sha256 8fdf65d3…9d89`, row spot check 421 organizations / 2,994 patients). Nine
`pre-drwork01` image tags were armed — each ID equal to the `:latest` that was running — and **no
rollback was needed**. `_tools/amsdp_rebuild.sh --all` rebuilt and recreated the nine application
services; `amsdp-db-1` appears in neither the build nor the recreate list and its `Created` /
`StartedAt` / `Image` are byte-identical across the three snapshots.

**The proofs.** Nothing in the database moved: `alembic_version` stayed **`c9a2f4b8d1e7`**, and the
eleven counts, today's two status distributions and the per-doctor queue population are identical
before, after the rebuild and after verification. The running images now contain the code — five
markers flip (`/app/worklist.py` and `/app/common/appointment_view.py` present, `bucket_counts` 3 in
`dashboard.py`, `worklist` 3 in `main.py`, `worklist` 1 in the built `next.config.js`, `dayList` in 5
`.next` chunks) — and the live routes flip from **404** to **401**.

**Verification.** **178/178 live API assertions** and **50/50 live browser assertions**, both
`OVERALL: PASS`. The one the readiness phase called **R-1** is now answered live: the nine dashboard
tile figures equal the day list's own `counts` for the same scope, and both equal
`common.appointment_view.bucket_counts` over the database rows, for the doctor, the receptionist, the
org admin, the assistant and Dr Anwar. A tile reading *N* opens a list of *N* in all nine buckets;
`bucket=scheduled` opens 0 of 6 with the empty state; an unknown bucket is 422. Upcoming publishes
7/30/90 = **24 / 28 / 28** for the doctor, and a receptionist's total is **82** — her branch — not the
organization's **134**. History splits on the facility day with both orders correct, `truncated` when
the page is short, and an out-of-scope patient is the **same 404 an unknown id gets**. DR-SCOPE-01 and
DR-SCOPE-02 hold in the browser: the doctor's `/patients` still reports **60**, no colleague appears,
the queue line still names each status, and the receptionist's day list is 4 of the branch's 24.

**What the audit trail shows.** `audit_events` **20,743 → 20,785**: 42 rows, every one
`request.denied` — `worklist/day` 14, `worklist/upcoming` 6, history 2, and 20 `organization`
`/branches/<id>/facility` 404s the browser produced for branches a doctor does not hold (§9 **D-4**).
Append-only, left in place, itemised by route and role, and **nothing else was written**. Zero error
lines across the `appointment` (263) and `frontend` (11) logs, zero restarts for the nine services.

**Honesty about the verification itself.** Two runs were corrected and both corrections were in **my
expectations**, not the product (**D-3**): the receptionist's upcoming total (the payload does not echo
`scoped_branch_id` — **D-2**), which patient the *Checked-in* bucket opens, and Dr Anwar's upcoming
figures (7, not 0). Each expectation was re-derived from the database and the runs repeated; the
reported numbers are from the clean re-runs, the earlier ones are disclosed, and no assertion was
weakened. One readiness marker was also imprecise and is corrected (**D-1**: `dashboard.py` imports
`bucket_counts`, not `bucket_of`), and one readiness probe named a page this package never creates
(**D-5**).

**Status.** DR-WORK-01 is **IMPLEMENTED, TESTED, DEPLOYED and VERIFIED** on the Ubuntu host, and
**nothing is ACCEPTED** — acceptance is the owner's act. The three report suites remain **unexecuted**
and are not described as passing; DR-WORK-03's **Q-1…Q-5** remain unanswered and no code was written
for them; the multi-branch token limitation (R-4) is unchanged. Carried forward unchanged: **P10**,
**DV-6**, **D-8**, **O-MP33-6**, DR-SCOPE-02 §9.1 and **O-R-1…O-R-3**. The register gains **§76**. No
file was moved, renamed or deleted and no historical version was rewritten, so no manifest entry is
required.

### Revision 119 — 2026-12-03 (DR-WORK-03 approved and implemented: one branch per session, and a read-only all-branches overview; three documents updated, no new document)

**No new document, and nothing moved.** This revision records a decision and a delivered package across
three documents that already existed: the decision brief gains **§9** (16,992 B / 233 lines — §1–§8
preserved exactly as issued), the master plan gains **Appendix L / Amendment A-9**, and the execution
register gains **§77**. No file was renamed, deleted or rewritten, so no migration-manifest entry is
required.

**The decision.** The Product Owner approved DR-WORK-03 on 2026-12-03 and named six required outcomes:
branch-specific appointment and queue tokens; a branch picker showing only the branches assigned to the
logged-in doctor; separate branch-specific schedule, appointment and queue views; an optional
**read-only** all-branches overview; no merging of actual queue entries across branches; and backend
enforcement of branch assignment and access scope. Two constraints bounded it: **no database migration**
and **no seeding, mutation or deployment** of the Ubuntu demo host without separate approval. Both held —
the package needed no schema change at all.

**Q-1…Q-5 reconciled in the brief's §9.2** (not reopened, and not edited into §6 where they were asked):
**Q-1** is Option A, one active branch per session carried by the token; **Q-2** is answered as *denials
are recorded, switches are audited* — a refused branch is one `request.denied` row from the existing
denial audit, a successful switch is `session.branch.switched` with the previous and new branch, and a
mandatory *reason* is **not** implemented (**O-DRW03-1**, still the owner's); **Q-3** is deferred because
non-doctor multi-branch needs a migration or a grant-only decision, so only the `doctor` role gains a
second branch; **Q-4** is *yes, read-only and not actionable* (`read_only: true`, `actionable: false`,
counts only); **Q-5** (travel time, cross-branch conflicts) stays out of scope.

**What shipped.** `common/branch_scope.py` (new — one server-side answer to "which branches may this
person work in?", from active `doctor_branches` rows ∪ the staff record's branch, organization-wide for
`org_admin`/`super_admin`/`platform.cross_org`); `GET /api/v1/me/branches` now returns that set;
`POST /api/v1/staff/session/branch` re-issues the token for a branch **after** validating it, with a
non-disclosing **404** for anything outside the set; `common/auth.py` re-validates a **switched** doctor
session on every request, so revoking an assignment ends it on the next call; `GET
/api/v1/worklist/branches` is the read-only overview (per-branch today, per-status queue and 7/30/90-day
pending, plus sums of **figures**, and no patient data at all); and the frontend gains
`lib/branch/context.js`, a picker that switches through the server and is offered only when more than one
branch is permitted, a `POST`-free `pages/branch-overview.js`, and eight i18n keys in both languages.
Branch-specific **schedules, appointments and queues needed no service change**: those reads already take
their branch from the token, which is precisely why an explicit active branch makes them branch-specific.

**Tests, real results.** 28 new backend tests (disposable SQLite, real JWTs, production dependency
chain) and 23 new frontend tests; every SQLite-based module on this surface — including the DR-WORK-01
and DR-SCOPE-01/02 regressions — **228 passed, 0 failed**; the full frontend suite **820 tests, 818
passed, 0 failed, 2 pre-existing skips**; `npm run build` **exit 0** with `/branch-overview` emitted
(15 pages); whole-suite collection **1,340 tests, no import error**.

**What is not claimed.** DR-WORK-03 is **IMPLEMENTED and TESTED**, **not VERIFIED live** (no live API
call, no browser run) and **not deployed** — the Ubuntu host still runs the DR-WORK-01 images at
`f8211e0`, and deployment needs its own authorisation. **Nothing is ACCEPTED.** The DB-backed backend
suites (including `tests/test_dashboard.py`) and the three report suites remain **unexecuted** in this
environment and are not described as passing; the seed/synthetic modules were **refused by the A-3
fail-safe harness** and nothing was run against the demo database. Carried unchanged: **P10**, **DV-6**,
**D-8**, **O-MP33-6**, DR-SCOPE-02 §9.1, **O-R-1…O-R-3**, plus **O-DRW03-1**, **Q-3** and **Q-5**.

**Publication.** `4248d5e` (seventeen files, +2,460/−41), pushed as `dc34ddf..4248d5e` and verified with
`git ls-remote origin hackathon-mvp` = `4248d5e2e8d55db3e0925c6d363351eb90add70b` = local `HEAD`; the
full record, including the cosmetic U+FEFF in the commit subject (**D-W3-6**), is register **§77**. No
deployment followed: the Ubuntu host remains at `f8211e0`.

### Revision 120 — 2026-12-03 (DR-WORK-03 deployment readiness assessed: safe to deploy, nothing deployed; one new document)

**One new document, and nothing moved.** `docs/deployment/AMSDP_DR_WORK_03_Deployment_Readiness_Assessment_V1.0.md`
(40,345 B / 503 lines) is registered in the `deployment/` table above. No file was renamed, deleted or
rewritten, so no migration-manifest entry is required.

**What the phase found.** The non-destructive readiness pass for **DR-WORK-03**, the package approved and
implemented at Revision 119 and published at `919d96d`. Workstation and `origin/hackathon-mvp` agree at
`919d96d` with a clean tree; the Ubuntu host sits at `f8211e0`, **4 commits behind**, 0 tracked changes
and 3 untracked entries. The host's **five owner artefacts** — two `docs/deployment/` documents and three
`docs/qwaiting/` files — re-hash to **exactly** the values the DR-WORK-01 record captured, and no incoming
path collides with any of them. The host still cannot fetch from GitHub (`git ls-remote` exit **128**), so
the transport remains a verified **bundle** → `scp` → `fetch` → `merge --ff-only`.

**The scope, narrowed to what is really needed and widened where it must be.** The import-closed set is
**nine application images** — all eight backends plus the frontend — because `backend/common/auth.py`
changed **and** now imports the new `common/branch_scope.py`, so the shared authorisation path moves in
every backend at once; rebuilding only `identity`/`organization`/`appointment` would leave five services
on the old path. `db` is **not** rebuilt, `docker-compose.yml` is unchanged, and **no environment variable
is added** (no `process.env` in the frontend diff, no new `os.environ` read in the backend diff).

**No migration.** Repository `alembic heads` = live `alembic_version` = `amsdp_test.alembic_version` =
**`c9a2f4b8d1e7`**, and the change set carries no file under `backend/alembic/`; `upgrade head` must be a
no-op and the run stops if it is not. The running images were proved to carry **none** of the code by
seven in-container markers (all zero or absent) rather than by an HTTP probe, because an anonymous call to
an existing route would have appended denial rows and this phase had to write nothing. Health as found:
**10/10 healthy**, eight backends `/health` **200**, `postgres:16-alpine` untouched, and a whole-database
baseline recorded (`organizations 421`, `patients 2,994`, `appointments 2,384`, `queue_entries 51`,
`audit_events 20,790`, and six more).

**Two findings that change the plan rather than the product.** First, §77's **D-W3-4** ("`test_dashboard.py`
cannot run in this environment") is **corrected**: a dedicated `amsdp_test` database exists at head and
`_tools/amsdp_test_db_env.ps1` pins it by name contract, so the PostgreSQL-backed suites are runnable
**safely against the test database — never against `amsdp`**. Nothing was run in the phase (that would
write), and the run is offered as decision **D-W3-6**. Second, the live verification's data basis was
**measured**: `dr_mizanur` (`demo-dr-006`) is the demo tenant's only multi-branch doctor, with pending
appointments **10 in `demo-br-001`** against **3 in `demo-br-002`**, but no appointments, queue rows or
schedule sessions **today** in either branch — so the assessment grades each Phase-2 requirement
**yes / weak / not without a write** *in advance*, and states that an inactive-assignment refusal cannot be
shown live without a database write (**D-W3-5**). It also discloses that the demo organization holds
**six** branch rows, one a test-created duplicate, rather than quietly tidying it.

**Verdict and status.** **SAFE TO DEPLOY**, in an exactly-bounded eleven-step scope, against six decisions
**D-W3-1…D-W3-6** (deploy + window; nine images; backup; API-only or API + browser; how to prove the
inactive refusal; whether to run the test-database suites). Blockers: **none** (B-1 bundle transport,
B-2 the stale ref that makes `git status -sb` say `[ahead N]`, B-3 `amsdp_rebuild.sh --check` being blind
to merged commits). DR-WORK-03 is **IMPLEMENTED · TESTED · published**, **not deployed**, **not VERIFIED
live**, **nothing ACCEPTED**; the host still runs the DR-WORK-01 images, and no test suite was executed in
this phase. Carried unchanged: **O-DRW03-1**, **Q-3**, **Q-5**, the non-doctor stale-claim limitation,
**P10**, **DV-6**, **D-8**, **O-MP33-6**, DR-SCOPE-02 §9.1 and **O-R-1…O-R-3**. The register gains **§78**.

**Publication.** The assessment, the register's §78 and this revision were committed together as
**`ec3fc87`** (`docs(dr-work-03): assess deployment readiness - safe to deploy, nothing deployed`,
3 files, +651/−0) and pushed to `origin/hackathon-mvp` (`919d96d..ec3fc87`, remote
`ec3fc879fd6cca94584b5f46f77e94369ce56525` = local `HEAD`). A second documentation-only commit records
that SHA here and in §78, because a commit cannot cite itself. **No deployment followed**, and the host
remains at `f8211e0`.


### Revision 121 — 2026-12-03 (DR-WORK-03 deployed and verified live: nine images rebuilt, the database untouched; one new document)

**One new document, and nothing moved.** `docs/deployment/AMSDP_DR_WORK_03_Deployment_and_Live_Verification_Record_V1.0.md`
(36,921 B / 561 lines) is registered in the `deployment/` table above. No file was renamed, deleted or rewritten,
so no migration-manifest entry is required.

**What ran.** DR-WORK-03, approved by the Product Owner against all six decisions **D-W3-1…D-W3-6** of
Revision 120, was deployed and verified in the single 20–30 minute window the owner allowed. The eleven gated
steps of the readiness assessment's §12 were executed in order and nothing outside them: verified bundle
(`94,691 B`) → `scp` → `fetch` → `merge --ff-only` (`f8211e0..99d13ab`, **19 files, +3,850/−41**, never
`git pull`) → confirmation that the tracked tree is clean and all **five owner artefacts** are byte-identical
(`diff` empty, no collision with the 19 incoming paths) → a verified backup (`1,785,942 B`, 34 tables,
`gzip -t` OK, sha256 recorded) → **nine `pre-drwork03` rollback tags armed**, each matching its running image →
`_tools/amsdp_rebuild.sh --all` → live API verification → live browser verification → the record.

**Deployed, with the database untouched.** Nine new image ids; the rebuild's own verify pass clean; **10/10
healthy**; every `RestartCount` **0**. **`db` was never rebuilt, restarted or recreated** — its `Created`,
`StartedAt` and image id are identical before and after — and `alembic_version` stayed **`c9a2f4b8d1e7`** with
**0** migration/seed lines in the rebuilt containers' logs. The deployed tip is `99d13ab`, two documentation-only
commits after the `919d96d` the readiness assessment examined; `git diff --name-only 919d96d..99d13ab` lists
`docs/` paths only, so the code shipped is the code that was assessed. `git status -sb` still reports
`[ahead 95]` — the stale ref recorded as **B-2**, recorded rather than "fixed".

**Two findings about the checking itself.** The assessment's §6 **marker 5** greps a literal
(`worklist/branches`) that appears in no version of `/app/worklist.py` — the route is
`@router.get("/branches")` under a `/api/v1/worklist` prefix — so it read 0 before *and* after and measured
nothing (**D-W3-F2**); six of the seven markers flipped as predicted, and the endpoint is proved by a corrected
marker plus a live `200`. Step 6's `alembic upgrade head` **could not be run** because no Alembic runtime exists
on the host or in the images; the no-migration determination rests on the revision being unchanged after the
rebuild, the incoming range touching no `backend/alembic/` path, and the logs carrying no migration activity.

**Verified live.** **61/61 API assertions** (the permitted set per role; a switch that re-issues the token and
audits `session.branch.switched`; the branch-scoping proof — pending **10 vs 3** on the same endpoints, each
session confined to its own branch, with the *old* token asking for the other branch answered **404**; the
refusal matrix with four **byte-identical** 404 bodies, a **422** for blank and no token for the receptionist;
the overview `read_only`/`actionable: false`, per-branch windows equal to SQL, totals as **sums of figures**, no
patient identifier; and the DR-WORK-01 / DR-SCOPE-01 / DR-SCOPE-02 regressions) and **48/48 browser assertions**
(no picker for one branch; the picker for the multi-branch doctor; a switch that changes the session and the
figures 10→3; `/branch-overview` with two rows and **0 buttons and 0 forms**; a stale branch cleared by login;
`org_admin`'s six branches and six rows). Two of my own harness expectations were wrong first and were corrected
against the code — the runs, the failures and the fixes are all in the record.

**One failure, diagnosed and not repaired.** The `amsdp_test` batch (**115 passed, 1 failed**, identity proven
as `amsdp_test` at `c9a2f4b8d1e7`) exposes `test_dashboard.py`'s assertion that `queue.completed` is `0`, which
contradicts DR-SCOPE-02's documented meaning, its own sibling test (`== 1`, passing) and live behaviour
(`API = SQL = 1`). It predates DR-WORK-03 — the capability report's 116/0 for this batch was committed
**2026-12-02**, before the change that introduced `status_counts` — and DR-WORK-03 touches none of those files.
Recorded as **D-W3-F1** with a one-line fix proposed; editing an assertion to turn a run green without a
decision is what the evidence standard forbids.

**Status and what changed.** DR-WORK-03 is **IMPLEMENTED · TESTED · DEPLOYED · VERIFIED**; **nothing ACCEPTED**.
The deployment changed **only** the audit trail: `audit_events` **20,790 → 20,822**, made up of **4**
`session.branch.switched` and **28** `request.denied`, with ten other counted tables unchanged and no business
row written. Rollback stayed armed and unused. **O-DRW03-2** is added (org_admin's pre-existing branch-scoped
browser dashboard, for a decision), and **O-DRW03-1**, **Q-3**, **Q-5**, the non-doctor stale-claim limitation,
**P10**, **DV-6**, **D-8**, **O-MP33-6**, DR-SCOPE-02 §9.1, **O-R-1…O-R-3**, **R-2** and **PO-10** are carried
unchanged. The register gains **§79**.


**Publication.** The record, register §79 and this revision were committed together as **`0345f7b`**
(`docs(dr-work-03): deployed to Ubuntu and verified live - 61/61 API, 48/48 browser`, 3 files, +739/−0) and
pushed to `origin/hackathon-mvp` (`99d13ab..0345f7b`); `git ls-remote origin hackathon-mvp` answered
`0345f7b48921f83e3016339090d851de2c636db4` = local `HEAD`, with a BOM-less commit message. A second
documentation-only commit records that SHA here and in §79, because a commit cannot cite itself. The
verification harnesses in `var/drwork03/` are **workspace-only** (`/var/` is gitignored) and are not published.


### Revision 122 — 2026-12-04 (O-DRW03-2 implemented: the dashboard opens organization-wide; D-W3-F1 corrected against its contract and D-W3-F2's marker corrected in place; nothing deployed)

**One new document, three amended, and nothing moved.** `implementation/
AMSDP_DR_WORK_03_Org_Wide_Dashboard_and_Test_Contract_Corrections_V1.0.md` (**22,597 B / 345 lines**) is
registered in the `implementation/` table above. Three registered documents were **amended, not rewritten**,
and their size cells are updated here so the table cannot misdescribe them:
`decisions/AMSDP_DR_WORK_03_Multi_Branch_Token_Queue_and_Overview_Decision_Brief_V1.0.md` (**§10** — the
approval; 20,424 B / 291 lines), `deployment/AMSDP_DR_WORK_03_Deployment_Readiness_Assessment_V1.0.md`
(**§6.1** — the marker correction; 42,532 B / 537 lines) and
`deployment/AMSDP_DR_WORK_03_Deployment_and_Live_Verification_Record_V1.0.md` (**§17** — the amendment;
39,174 B / 581 lines). No file was renamed, deleted or migrated, so no migration-manifest entry is required.

**What was decided.** The Product Owner **approved O-DRW03-2** on 2026-12-04 and ordered it as its own work
package: an organization-wide dashboard for `org_admin` across all branches of the authenticated
organization, an optional branch selector, the active scope labelled, tiles/lists/upcoming/queue summaries
following that one scope, organization boundaries enforced server-side, the doctor picker and branch-admin
restrictions preserved, and regression tests covering a multi-branch organization and cross-tenant denial —
with **D-W3-F1** and **D-W3-F2** investigated *before* any assertion changed, the readiness marker corrected
with its validation documented, and **nothing deployed, migrated, seeded or written to the live Ubuntu
database**.

**The defect, and the two causes.** `org_admin`'s tiles read **0** against an organization holding **30**
appointments on 2026-12-03. The page seeded its branch from the header context (`getActiveBranch()`) for
*every* role, and `require_branch_access` returned for an `org_admin` before it looked at the branch — so
naming *another tenant's* branch was answered `200` with zeros rather than the non-disclosing 404 §3
requires.

**D-W3-F1 — the contract before the number.** `test_dashboard.py` asserted `queue.completed == 0`. Five
sources say the field means *consultations finished today*: the dashboard's own docstring,
`common/queue_view.status_counts`, `lib/dashboard.js::queueFigures`, the sibling test written with
DR-SCOPE-02 (`== 1`, passing) and the live measurement (`API = SQL = 1`). The assertion was corrected to
`== 1` — **stricter**, because it now fails if the field stops counting today's completions — and the
five-module PostgreSQL batch that returned **`1 failed, 115 passed`** now returns **`116 passed, 0 failed`**
on `amsdp_test`, identity proven in-connection (`amsdp_test` at `c9a2f4b8d1e7`) with no migration or seed.

**D-W3-F2 — the marker corrected where it is defined.** The assessment's §6 row 4 greps a literal
(`worklist/branches`) that appears in no version of `/app/worklist.py`. §6.1 keeps the defective marker,
adds the corrected one (`router.get("/branches")`) and proves it discriminates on the repository itself:
as written `f8211e0` **0** → `99d13ab` **0**; corrected **0** → **1**; the unchanged marker 6
(`permitted_branches`) **0** → **3**. The lesson — a marker that reads the same before and after measures
nothing — is recorded for future assessments.

**What changed in the product.** Server-side: `common/branch_scope.branch_in_organization` /
`require_organization_branch` (non-disclosing **404**, never 403) applied inside
`appt_filters.scoped_branch_id` and `appt_filters.apply_branch_scope` through an optional `session`
argument every appointment-service route now passes, so `/dashboard/{today,period,audit}`,
`/worklist/{day,upcoming,patients/{id}/appointments}`, the calendar grid, the paged list and the match index
all refuse a foreign or unknown branch identically; and `scope: "organization" | "branch"` is now published
on `/dashboard/today`, `/worklist/day` and `/worklist/upcoming` from the same decision that produced the
figures. Client-side: `defaultBranchScope`, `scopeOptions` and `scopeSummary` in `lib/dashboard.js`, a
`data-testid="dashboard-scope"` line on the dashboard, and two i18n keys in both languages. The header
branch context, the branch-switch endpoint, the doctor's picker and the one-branch queue board are
deliberately unchanged.

**Real results.** `npm test` → **840 tests, 838 passed, 0 failed, 2 skipped** (the two skips are
pre-existing JSX-compilation tests that skip because `next/dist/build/swc` is absent here; neither covers
the dashboard), of which **20 are new**; the new backend module **17 passed** on disposable SQLite; the
five existing SQLite doctor/work-list suites **146 passed** unchanged; the PostgreSQL batch **116 passed**.

**Status.** **IMPLEMENTED** and **TESTED**. **Not DEPLOYED** — no image rebuilt, no container restarted, the
host still runs `99d13ab`'s images. **Nothing VERIFIED** — no browser run, no live API call, no database
read; the page's JSX was not machine-compiled in this run, so the rendered scope line has not been seen and
the next authorised deployment must check it in a browser. **Nothing ACCEPTED.** Carried unchanged: **Q-3**,
**Q-5**, **O-DRW03-1**, **D-W3-5 remainder**, **R-2**, **P10**, **DV-6**, **D-8**, **O-MP33-6**,
DR-SCOPE-02 §9.1, **O-R-1…O-R-3**, **PO-10**, **B-2**.

**Also updated.** `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` **§80**;
`plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` **Appendix M — Amendment A-10**; and this
revision. Publication follows `.clinerules` §14 — focused commits on `hackathon-mvp`, with the SHA recorded
in §80 after the push, because a commit cannot cite itself.

**Publication.** **`5a91f37`** (backend: 7 files, +646/−20, including the new 511-line test module),
**`aab761d`** (frontend: 4 files, +321/−5) and **`e207d59`** (documentation: 7 files, +677/−3) were pushed
to `origin/hackathon-mvp` (`fe98e69..e207d59`); `git ls-remote origin hackathon-mvp` answered
`e207d590e402cb9ddadaa59a0c5fb75608543bf27` = local `HEAD`, and the working tree was clean afterwards. A
fourth, documentation-only commit records those SHAs here and in register §80, because a commit cannot cite
itself.

---

### Revision 123 — 2026-12-04 (O-DRW03-2 deployment readiness assessed: **two** images, not nine, and the reason is proved; nothing deployed)

**One new document, one amended, and nothing moved.** `deployment/
AMSDP_O_DRW03_2_Deployment_Readiness_Assessment_V1.0.md` (**43,590 B / 535 lines**) is registered in the
`deployment/` table above with a full *read when* cell. `plan/AMSDP_Work_Package_Execution_Register_V1.0.md`
gains **§81** (a section, not a rewrite; §1–§80 intact, and its row in this index already says "see its own
registration"). No file was renamed, deleted or migrated, so no migration-manifest entry is required.

**What the phase did.** The Product Owner's O-DRW03-2 instruction authorised implementation and publication and
**not** deployment, so the follow-up began with the same non-destructive readiness phase that preceded
DR-SCOPE-02, DR-WORK-01 and DR-WORK-03 — read-only commands only, and it stops at the authorisation gate. Three
checkouts verified (workstation `70a931c` = `origin/hackathon-mvp` = clean tree; host `99d13ab`, 6 commits behind,
0 tracked changes, the five owner artefacts byte-identical); the 18-path change set itemised; the transport
(bundle → `scp` → `fetch` → `merge --ff-only`) restated because the host still cannot fetch; health, revision and
container identity read (`c9a2f4b8d1e7`, 10/10 healthy, restart counts 0, `db` never recreated); the no-migration
determination made with substitute evidence, because no Alembic runtime exists to run `upgrade head`.

**The finding worth registering: the import-closed set is `appointment` + `frontend` — two images, not nine.**
DR-WORK-03 needed nine because `backend/common/auth.py` — executed on every request of every backend — changed.
Here `backend/common/branch_scope.py` changed by **+42/−0**: two new functions, imported only by
`appointment/appt_filters.py` and `appointment/worklist.py`. The shared *behaviour* did not move, so rebuilding
seven more backends would redeploy byte-identical code. The residual is stated rather than hidden — those seven
keep an older copy of the file **minus two functions nothing references** — and the decision to prefer uniformity
over minimality (**D-O32-2**) remains the Product Owner's.

**The D-W3-F2 rule was applied to this package's own markers before they were trusted.** All eight in-container
probes read **0**, and every marker was measured on both repository trees first (`git show`, not memory):
**0→2**, **0→1** (four markers), **0→3** (two), **0→4** (one) — with two **controls** reading **3/3** and **1/1**,
which is the correct result for a control and proves the grep reads the intended file.

**What the deployment could prove — measured before it is promised.** For facility day 2026-12-04 the demo tenant
holds **6 + 5 + 2 = 13** appointments across three branches, so the owner's "all-branches equals the sum of the
branches where the metric is additive" assertion can be made on real data; **140** appointments lie from today
forward; **0** queue entries exist today in every branch, so queue panels can prove equality-with-zero only and
the assessment says so in advance; six branch rows mean the selector must offer "all branches" + six names, the
duplicate Uttara row (**R-2**) included.

**Status.** **IMPLEMENTED** and **TESTED** (unchanged from Revision 122). **Not DEPLOYED.** **Nothing VERIFIED** —
no live API call, no browser session, no screenshot. **Nothing ACCEPTED.** Five decisions stand:
**D-O32-1** the window · **D-O32-2** two images or nine · **D-O32-3** a fresh verified backup · **D-O32-4** API +
browser depth · **D-O32-5** the verification's own `request.denied` rows are expected. **Phase 2 does not start
until the Product Owner says so.**

**One carried check closed.** Revision 122's optional item — whether the four amended documents' size/line cells
match disk — was measured this session and all four are **exact** (20,424 B / 291; 22,597 B / 345; 42,532 B / 537;
39,174 B / 581). No cell needed correcting.

**Publication.** Per `.clinerules` §14 the assessment and register §81 shipped as one documentation commit,
**`a4a90fe`** (3 files, +685/−0), pushed to `origin/hackathon-mvp`. That commit carries no code, no migration and
no test. The SHA of the commit that carries *this* paragraph is not recorded here, for the reason Revision 122
gives: a commit cannot cite itself, and `git log` is the record.

---

### Revision 124 — 2026-12-04 (O-DRW03-2 deployed and verified live: two images, 176/176 API and 67/67 browser checks, the database untouched, nothing accepted)

**One new document, one amended, and nothing moved.** `deployment/
AMSDP_O_DRW03_2_Deployment_and_Live_Verification_Record_V1.0.md` (**44,069 B / 505 lines**) is registered in the
`deployment/` table above with a full *read when* cell. `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` gains
**§82** (a section, not a rewrite; §1–§81 intact). No file was renamed, deleted or migrated, so no
migration-manifest entry is required, and no owner-controlled document was read-modified or moved.

**What ran.** The Product Owner approved **D-O32-1…D-O32-5** and the twelve gated steps of Revision 123's
assessment were executed in order: verified bundle → `scp` → `git fetch` with **`FETCH_HEAD` asserted before any
merge** → `merge --ff-only` (`99d13ab → 061d07f`, 0 tracked changes, the five owner artefacts re-hashed identical,
`.env` untouched at 312 B) → fresh verified backup (`1,787,349 B`, `gzip -t` OK, sha256 `fc9b94e1…`) → the
no-migration proof → two `pre-odrw032` rollback tags armed **before** the build → `amsdp_rebuild.sh appointment
frontend` → markers re-read **inside** the containers → live API verification → live browser verification with
screenshots → this revision. Nothing else ran: no migration, seed, reset, `DROP`, `.env` edit, `db` rebuild,
compose edit, volume operation or audit deletion; no queue-action change; nothing combined with DR-WORK-04.

**The deployment proof is that the containers changed and the database did not.** `appointment:latest`
`sha256:68bd683d4f31…` and `frontend:latest` `sha256:7d99d16d3d30…`, both `latest = running`, with the `pre-odrw032`
tags holding exactly the ids that had been running; the seven other backends and `db` keep their 2026-12-03
`StartedAt` and their restart count **0**. `alembic_version` stays `c9a2f4b8d1e7`; organizations 421, branches 268,
staff_users 1,748, doctor_branches 15, appointments 2,384, queue_entries 51 — all **unchanged** — and `audit_events`
20,828 → 20,890.

**The two verification artefacts, and what each one can prove.** `api.py`: **176/176** over HTTP as real `identity`
principals (153 `PASS` + 23 `INFO`, exit 0), every expected figure read from the deployed database at run time —
`org_admin` opens organisation-wide, each of the six branch rows named in turn, the branch defaults **summing** to
the organisation total, byte-identical non-disclosing 404s for foreign and unknown branches, the per-role matrix,
the 401 boundaries and the DR-SCOPE-02 / DR-SCOPE-01 / DR-WORK-01 / DR-WORK-03 regressions. `ui.py`: **67/67** in
real Chromium with **9 screenshots**, whose sha256 values are recorded — screenshots **01 and 04 have the same
hash**, which is the pixel-level form of the finding that a foreign branch planted in `sessionStorage` changes
nothing, because scope is decided on the server.

**Two behaviours were asserted as the product actually behaves, not as first assumed.** A foreign `branch_id` on
`/queue` returns **200 with zero entries** (the scope filters on `organization_id` first), so the property proved
is *no disclosure*, not a status code; and `/dashboard/period` and `/dashboard/audit` **enforce** scope without
publishing a `scope` label, so the suite asserts the enforcement and treats the label's absence as intended. Eleven
harness defects (eight API, three browser) were found and corrected **before** a run counted, and one aborted
`ui.sh` run is reported as proving nothing rather than as a pass.

**The audit delta was authorised in advance and is itemised.** **+62 rows, every one `request.denied`**, `0`
non-denial rows today, `0` branch switches. The arithmetic is read from files rather than asserted: one API pass
issues exactly **14** refusals (the harness reconciles this itself), four passes give **56** = the mid-run
checkpoint `20,884 − 20,828`, the browser passes add **6**, and today's 68 rows are those 62 plus **6 pre-existing**
readiness probes. Nothing was deleted or suppressed.

**Status.** **IMPLEMENTED, TESTED, DEPLOYED and VERIFIED.** **Nothing ACCEPTED** — acceptance is the Product
Owner's act. **Not verified, and said so:** the queue panels prove equality-with-zero only (**0** queue entries
today, readiness **R-3**, disclosed before the run); the seeded assistant account is not reachable for a direct
login, so it is exercised through the staff row the tenant holds (`SKIP`/`INFO`, never a pass); and the package's
**TESTED** suites (17 new SQLite / 146 existing SQLite / 116 PostgreSQL / 840 frontend) were **not re-run** in this
window by decision. Carried unchanged: **R-1**, **R-2**, **R-3**, **D-W3-5 remainder**, **Q-3**, **Q-5**,
**O-DRW03-1**, **P10**, **DV-6**, **D-8**, **O-MP33-6**, DR-SCOPE-02 §9.1, **O-R-1…O-R-3**, **PO-10**, **B-2**.

**Publication.** Per `.clinerules` §14 the record, register §82 and this revision shipped as one documentation commit
on `hackathon-mvp` — **`c593669`** (`docs(odrw03-2): record the deployment and its live verification - two images,
176/176 API and 67/67 browser checks, database untouched`; 3 files, **+665/−0**), pushed `061d07f..c593669` with the
remote ref verified. It carries no code, no migration and no test, and the gitignored `var/` evidence tree is not in
it. The SHA of the commit that carries *this* paragraph is not recorded here, for the reason Revision 122 gives: a
commit cannot cite itself, and `git log` is the record.
---

### Revision 125 — 2026-12-04 (DR-WORK-04: a doctor can request leave or a schedule change, an administrator decides with the affected appointments in front of them, and no booking is moved; nothing deployed, migration not applied, nothing accepted)

**One new document, one row and no other change to this index.** `implementation/
AMSDP_DR_WORK_04_Doctor_Leave_and_Schedule_Change_Requests_V1.0.md` (**26,913 B / 369 lines**) is
registered in the `implementation/` table above with a full *read when* cell.
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` gains **§83** (a section, not a rewrite; §1–§82
intact) and the plan's DR-WORK-04 row moves from "Not started" to its delivered state. No file was
renamed, deleted or migrated, so no migration-manifest entry is required, and no owner-controlled
document was read-modified, moved or renamed.

**What the package is.** A doctor had no way to *ask*: a blocked period could only be written through
`POST /api/v1/schedules/{id}/blocks`, which needs `schedule.manage` — a capability the clinical role
does not hold. DR-WORK-04 adds the request and the review, and reuses the existing enforcement rather
than duplicating it: an approval writes **one ordinary `schedule_blocks` row**, so `available-slots`
and the booking guard in `appointment` are unchanged and cannot disagree with the request. One new
table (`schedule_change_requests`), seven routes, two capabilities (`schedule.request` for the doctor,
`schedule.approve` for the administrative namespace), four audit events plus the block's own
`schedule.blocked`, one migration — and one screen.

**The three properties that make it safe rather than merely present.** First, a **pending request
changes nothing**: `pending` is not a block status, because one forgotten filter in an availability
read would make a doctor unavailable *because they asked*. Second, the impact gate is **mechanical**:
`POST …/approve` requires `acknowledge_impact` — the count the reviewer was shown — recomputed inside
`SELECT … FOR UPDATE`, and a mismatch is a **409** that writes nothing. Third, **no appointment is
touched**: approval adds unavailability and *reports* the bookings inside it, so the desk acts
deliberately through the routes that already own cancellation and rescheduling. That is asserted by an
AST guard on the service, by a post-approval database check, and by the sentence the review dialog
carries.

**What ran.** From `backend/`: **38** contract tests (rules, permission matrix, table constraints,
migration idempotency and single-head property, source guards) and **22** API tests against a
**disposable SQLite file** with real JWTs — **60 passed** in 1.98 s — plus **42** pre-existing scheduling
guards, all green. Frontend: **866 tests, 864 passed, 0 failed, 2 skipped** (both skips pre-existing,
`next/dist/build/swc unavailable`), including the new **26**, and `npm run build` compiled
`/schedule-requests`. `amsdp`, `amsdp_demo` and `amsdp_test` were never opened, so no destructive-test
approval was needed (`.clinerules` §13.5).

**What did not happen, and is therefore not claimed.** No deployment, no container rebuild, no Ubuntu
change. No live API call and no browser run against a deployed stack — so nothing is VERIFIED live. No
PostgreSQL run: migration `d1a4c7e92b38` is **written, reviewed and unapplied**, and applying it needs
its own Product Owner approval; the database-level duplicate guarantee and `SELECT … FOR UPDATE` under
contention are consequently unexercised. **Nothing ACCEPTED.** Open items **O-1…O-5** (a second effect
for hours changes, receptionist visibility, notifications, delegation, mid-leave filing) each need a
decision and none was assumed.

**Publication.** Per `.clinerules` §14 the code shipped as **`67b6aeb`** (16 files, **+3,957/−1**) and
this revision, the report, register §83 and the plan row followed in a documentation-only commit,
because a commit cannot cite itself. That commit carries no code, no migration and no test. The SHA of
the commit that carries *this* paragraph is not recorded here, for the reason Revision 122 gives:
`git log` is the record.

### Revision 126 — 2026-12-04 (the DR-WORK-04 migration exercised against PostgreSQL: idempotent, the duplicate index and the reviewer lock proved, two database-level gaps disclosed, and `amsdp_test` restored — still not applied to `amsdp`)

**One new document, nothing moved.** `docs/deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_PostgreSQL_Review_V1.0.md`
(38,753 B / 631 lines) is added to the `deployment/` table above. It exists because Revision 125 had to
state, honestly, that migration `d1a4c7e92b38` was *"written, reviewed and unapplied"* — and with that
sentence stood three guarantees the DR-WORK-04 design rests on: the **partial duplicate index**, the
`SELECT … FOR UPDATE` reviewer gate, and the **downgrade refusal**. None of the three can be demonstrated
on SQLite, where writers are serialised by a file lock. The Product Owner authorised exercising the
migration against **`amsdp_test` only**, with the database to be left exactly as found, and that is what
the document records.

**What was done.** From `backend/`, with `_tools/amsdp_test_db_env.ps1` dot-sourced so the target was the
dedicated test database on `192.168.68.108:5433`: `alembic upgrade head`, then `upgrade head` again for
idempotency, then a catalogue read; sixteen constraint probes in **one rolled-back transaction**; a
committed-row lock probe; a two-session duplicate **race**; a downgrade attempt **with** a row; a
downgrade on the emptied table; and a final ordered state read. Every command's output is quoted
verbatim in the document's **§4** (E1–E18), because this revision should not have to be trusted on
anyone's summary.

**What it proved.** A second `upgrade head` produced **no migration line** and no seventh index. The
duplicate rule is real: `23505` for an identical *pending* request and for the same window, while an
identical **decided** period was accepted (history may repeat; only the pending slot is exclusive), and
two sessions racing the same key left **exactly one** row. The three check/not-null/FK promises answered
`23514`, `23502` and `23503` by name. Two reviewers cannot both act on one request: the second is refused
at once (`55P03`, `NOWAIT`) or cancelled by `lock_timeout` (`55P03`), and a neighbouring request stays
lockable — the contention is row-scoped, not a table bottleneck. The downgrade **refused** with
`RuntimeError` while a row existed and left `alembic current` unchanged; it dropped the table cleanly
once the table was empty.

**What it found — and did not fix.** The database is **looser than the service** in two places, both now
open items rather than silent assumptions: **O-M1**, `schedule_change_requests.status` has **no CHECK
constraint** — `status='banana'` was accepted, and because the duplicate index is partial on
`status = 'pending'`, a stray status also escapes duplicate protection and every review filter; **O-M2**,
there is **no composite tenant key** — `organization_id='demo-org-001'` with `branch_id='m6-branch'` (a
branch of another organization) was accepted, creating an *incoherent row* while leaving cross-tenant
**disclosure** impossible, because every read filters `organization_id` first. Both need a forward-only
migration beyond DR-WORK-04's approved scope — O-M2 additionally needs a unique index on the **core**
table `branches`, with `R-2` (the duplicate Uttara branch row) still disclosed and uncleaned — so both
are carried to the Product Owner and neither blocks applying the migration.

**What did not happen, and is therefore not claimed.** Nothing was deployed; no container was rebuilt,
no service restarted, no code, test, compose file or `.env` changed — the only artefacts are this
document, the index row, register **§84**, plan **Amendment A-11** and an **addendum** to the DR-WORK-04
implementation report that scopes its "not run against any database" sentence. **No API call and no
browser run** were made against a deployed stack, and **no route was exercised**: the review proves the
schema and the lock primitive, not the API layer, whose only coverage remains Revision 125's SQLite
harness. So **nothing is VERIFIED live**, and **nothing is ACCEPTED**. Migration `d1a4c7e92b38` is still
**not applied to `amsdp`** — the review sets out a nine-gated procedure for that (backup first, both
revisions read, idempotency re-checked, counts re-read, then an API smoke) and it remains unauthorised.

**One planning consequence worth carrying.** From the first real request onwards, `alembic downgrade`
**stops working** for this table — by design and now proved. Any deployment that applies
`d1a4c7e92b38` therefore rolls back by *forward-fix* or by *restoring the pre-migration dump*, not by
schema revert. That belongs in the deployment plan, not in a surprise.

**Restore proved.** `amsdp_test` is back at `c9a2f4b8d1e7`, `to_regclass('public.schedule_change_requests')`
is `NULL`, **0** leftover indexes, and the counts (`staff_users=209`, `schedules=11`,
`schedule_blocks=0`, `appointments=103`) equal the pre-review baseline. `amsdp` was read only and is
unchanged (`c9a2f4b8d1e7`, 1748 / 17 / 0 / 2384). `amsdp_demo` was never opened (`.clinerules` §13.5).

**Publication.** Documentation only: one commit carrying this revision, the new `deployment/` document,
register §84, plan Amendment A-11 and the implementation-report addendum. The SHA of the commit that
carries this paragraph is not recorded here, for the reason Revision 122 gives — a commit cannot cite
itself, and `git log` is the record.


### Revision 127 — 2026-12-04 (DR-WORK-04 deployed: `d1a4c7e92b38` applied once to `amsdp`, two images rebuilt, eleven live checks and an independent probe passed, tenant data unchanged)

**One new document, nothing moved.** `docs/deployment/AMSDP_DR_WORK_04_Migration_d1a4c7e92b38_Deployment_and_Live_Verification_Record_V1.0.md`
(38,167 B / 544 lines) is added to the `deployment/` table above. Revision 126 had to say, truthfully, that
migration `d1a4c7e92b38` was *"exercised and reverted, not applied to `amsdp`"* and that the feature was
*"not deployed, not VERIFIED live"*. The Product Owner authorised the deployment on 2026-12-04 under nine
execution requirements, and this revision records what happened.

**Two stop conditions, found before anything was written.** The host tree — `061d07f…` — **did not contain
the migration at all** (`ls` → no such file; `alembic heads` → `c9a2f4b8d1e7`), because it stood **7 commits
behind** `origin/hackathon-mvp`. It was delivered as a **git bundle** (`sha256 f11a5f3c…`,
`git bundle verify` → okay) and a **fast-forward only** merge, which is how this host has been updated
before: it has **no GitHub key**. That was safe because `061d07f` is an ancestor of `c535349` **and**
`git diff --stat 061d07f..c535349 -- backend frontend` touches **only** DR-WORK-04's 16 files. The **three
pre-existing untracked host documents** were preserved byte-for-byte and not committed. Separately, the host
had **no DSN for Alembic** (`AMSDP_DATABASE_URL` unset; images ship no Alembic), so the migration ran from
the host venv — Alembic 1.20.1 / Python 3.14.4 / psycopg2 2.9.13 — with the DSN assembled in-process and
every line redacted. File hashes differ across the two machines only through `core.autocrlf`; the committed
blob `50a4b3d0…` is identical on both sides and the host file has **zero** diff vs `HEAD`.

**What it proved.** The pre-change dump is real: 1,789,552 B, `sha256 961d82b0…`, `gzip -t` OK, 34 tables,
completion marker present, **no** `schedule_change_requests` string in it, and a second copy off-host with
the same checksum. The upgrade was **one** step, exit 0, and a second `upgrade head` logged nothing. The live
catalogue matches Revision 126's `amsdp_test` reading exactly — 21 columns, 6 indexes (the duplicate one
partial and coalescing), 2 checks, 5 FKs — which is the point of measuring on two databases. Every
pre-existing table kept its exact row count (appointments 2384, blocks 0, organizations 421, branches 268,
staff 1748, patients 2994 …); the only growth is `audit_events` **20890 → 20893**, from the workflow's own
two events and one recorded **denial**. The live workflow then answered as designed: `201` create, `409`
`duplicate_request`, `403` on a doctor approving their own request (and audited), `409` `impact_mismatch`
when an approval named 7 against a window holding 0, `200` reject with the reason kept, `409`
`already_decided`, and absence from the pending list afterwards. Ten of ten containers healthy, 8/8 readiness
`200`, `/schedule-requests` `200`, **0** error lines. The independent probe
(`_tools/amsdp_live_readonly_check.py`) **PASSED — every assertion held**: 75 route probes (72 × `401`, 3 ×
`404` public-by-design), 8 OpenAPI documents / 121 paths, **26/26** pages served, deployed head = tree head,
0 failures.

**Two images, not nine — and the deviation is stated.** `_tools/amsdp_rebuild.sh` documents that a
`backend/common/` change means all eight backends, and DR-WORK-04 does change `common/models.py` and
`common/permissions.py`. Only `scheduling` and `frontend` were rebuilt, for reasons the record gives: those
are the only importers of the new model and page, the additions are additive, the probe exercises 75 routes
across all eight backends without a failure, and the authorisation forbids carrying unrelated feature
changes. The consequence is carried: seven images hold the pre-DR-WORK-04 `common/`, inert until a service
uses the new model.

**What did not happen, and is not claimed.** Nothing **ACCEPTED**. Approve was **not** run live — it would
create a `schedule_blocks` row and change a doctor's availability as a side effect of a deployment check. No
restore of the dump was performed, so it is integrity-checked, **not restore-proven**. No load or query-plan
measurement. No browser automation: pages are proved *served*, not *rendered*. `amsdp_demo` was not opened.
**No `downgrade`** was attempted, and none can now succeed while the verification row exists — rollback is
forward-fix or restore `961d82b0…`, with `amsdp-scheduling:pre-drwork04` and `amsdp-frontend:pre-drwork04`
available for code rollback. **O-M1** and **O-M2** are now **operative on the live table** and still need an
owner decision; the verification row `89ed3f4f…` remains as a `rejected` example because deleting it was not
authorised.

**Publication.** Documentation only: one commit carrying this revision, the new `deployment/` record, the
`deployment/` row above, register **§85**, plan **Appendix O / Amendment A-12**, a **deployment addendum** to
the DR-WORK-04 implementation report, and an **execution-status** note appended to the PostgreSQL review. No
code, migration, test, compose file or `.env` changed in this tree. The SHA of the commit that carries this
paragraph is not recorded here, for the reason Revision 122 gives — a commit cannot cite itself, and
`git log` is the record.


### Revision 128 — 2026-12-04 (a clinic session can be published on several weekdays at once: the add dialog ticks days and repeats one window, frontend only, nothing deployed)

**One new document, nothing moved.** `docs/implementation/AMSDP_Schedule_Multi_Day_Session_Creation_V1.0.md`
(**14,270 B / 177 lines**) is added to the `implementation/` table above. Measured on-disk total of `*.md`
under `docs/`: **251** — the previous 250 plus this one, counted with
`Get-ChildItem docs -Recurse -Filter *.md -File`, not inferred from the tables.

**What the Product Owner asked for.** Adding a schedule for Uttara Branch one weekday at a time. A doctor
holding one chamber at one set of hours on three weekdays needed three complete trips through the dialog.

**What was built, and the shape of the decision.** The *add* dialog now asks for a **set** of weekdays (seven
tick-boxes, nothing pre-ticked) and publishes the **same** window, chamber, slot length and capacity once per
ticked day. The submission is still **one `POST /schedules/{id}/sessions` per day** — the existing single-day
endpoint, unmodified. That is the whole design argument: a batch body (`days_of_week: [...]`) would have been
a new write contract with its own partial-failure semantics, its own audit question ("one event or five?") and
its own deployment, whereas the repeat keeps the 409 overlap check, the 422 branch-assignment check, the
`SELECT … FOR UPDATE` serialisation and one `schedule.session.create` event per session exactly where they
already are. A doctor who works three days now leaves three sessions and three audit events — which is what
an auditor should find.

**Partial failure is a rule, not an accident.** Accepted days are **never** rolled back: each is a real,
individually audited row, and withdrawing it because a later day was refused would delete work the operator
watched succeed. The dialog stays open with only the refused days ticked, the success line names what was
created, and the error line names each refused day with the server's own reason. The pre-flight warning uses
`dayConflicts`, which repeats the server's own rule per day and still only warns — the service decides.

**Frontend only.** Four files, **+283 / −36**: `pages/schedules.js`, `lib/facility.js` (four pure helpers),
`lib/i18n.js` (five keys in both languages) and `tests/facility-doctor.test.mjs` (21 → 26 tests). **No
backend, no schema, no migration, no permission, no audit change, no compose change.** Editing a session keeps
its single weekday picker, because a row *is* one weekday.

**Evidence, and its ceiling.** `facility-doctor.test.mjs` **25 pass / 0 fail / 1 skip**; the full frontend
suite **871 tests — 869 pass, 0 fail, 2 pre-existing skips**; `i18n-coverage` green for the five new keys;
`schedules.js` parses through the SWC transform; a **negative control** (`sessionBodies` sending
`day_of_week + 1`) turned the intended test red and the file was restored byte-for-byte
(`sha256 759F9A81…`); `npm run build` **exit 0** with `/schedules` at 3.31 kB / 150 kB. **The ceiling is
stated rather than glossed:** this host has no DOM harness, so the tests prove the helpers, the wiring, the
dictionary and the compile — **not** that seven tick-boxes render and tick. That browser step, and the
`frontend` image rebuild it needs, are open items **O-MD-3** and **O-MD-1**.

**Not claimed.** Nothing **ACCEPTED**, nothing **VERIFIED**, nothing **DEPLOYED**. `.clinerules` §14.3 puts
service recreation outside commit/push authority, so the rebuild awaits the owner. No Business-Rules paragraph
was re-read line by line; the rule applied is the executable one in `backend/scheduling/sessions.py`, and the
report says so under its §8.

**Publication.** One commit under `.clinerules` §14 carries the four source/test files, this revision and its
`implementation/` row, register **§86**, and the new report. The SHA of the commit that carries this
paragraph is not recorded here, for the reason Revision 122 gives — a commit cannot cite itself, and
`git log` is the record.


### Revision 129 — 2026-12-04 (the multi-day picker deployed and rendered: one frontend image rebuilt twice, 11/11 browser assertions on Uttara Branch, tenant data unchanged, and a markup defect the browser found)

**Nothing new in the document set; one row and one document updated.** `implementation/AMSDP_Schedule_Multi_Day_Session_Creation_V1.0.md`
grew from 14,270 B / 177 lines to **21,126 B / 250 lines** with **§9 Deployment** and **§10 Live verification**,
so its `implementation/` row above carries the new size. Measured on-disk total of `*.md` under `docs/`:
**251**, unchanged — no document was created, moved, renamed or deleted, so no migration-manifest entry.

**What was authorised, and the one thing that was not.** The Product Owner approved delivering `f4ed31b` and
rebuilding **only** the frontend container, with an explicit restriction: *do not publish a multi-day schedule,
do not create schedule/session rows, do not generate related audit events — do not perform a live write test.*
That restriction held: no Save was clicked, and the browser check fails if any write request leaves the page.

**Range verified before delivery.** `c535349..f4ed31b` = **six** commits, **11 paths** (7 documentation,
4 frontend). No backend, compose file, migration, `.env` or `backend/common/`; nothing unrelated to stop for.
Delivered as a git bundle (`51,893 B`, `sha256 a92e65bd…`, *verify → okay*, requires `c535349…`), fast-forward
merged to `f4ed31b`; the three pre-existing untracked host documents kept their checksums exactly.

**Two frontend rebuilds, and why the second one exists.** `_tools/amsdp_rebuild.sh frontend` recreated
`amsdp-frontend-1` alone — readiness gate *"every service is ready"*, 10/10 `running healthy ok`, `db` never
restarted — from `b1d02feb0bb3` (kept as `amsdp-frontend:pre-schedmultiday`, the rollback point) to
`7a0c634a2131`. The first browser run then scored **7 pass / 3 fail**. Two failures were defects in the new
checker; the third was a **real defect in the delivered page**: the weekday heading was a bare `<label>` inside
the checkbox group, labelling no control, so the group had no accessible name. Fixed in **`656db8e`** —
`<fieldset class="day-group">` named by its `<legend>`, the shape `doctors.js` already uses, plus an additive
`.day-group` rule so the legend reads like every other form label — re-delivered, rebuilt again to
`a4284561e33e`, and re-run: **11 / 11 PASS**. This revision exists because verification is allowed to find
defects in the thing being verified, and because a green unit suite would never have found this one.

**What the 11 assertions actually show.** In Bangla, on **Uttara Branch**, in the host's real Chrome: the
add-session dialog opens; the group is named **"বার (একাধিক বেছে নিন)"**; **seven** tick-boxes labelled
**সোমবার … রবিবার** in storage order; **no day pre-ticked**; Mon/Wed/Fri tick exactly those three; the
window-and-days summary appears; a second click unticks; the Save button is present and **was not clicked**; no
schedule/session write request left the page. The only non-GET calls were the login and the DR-WORK-03 branch
switch the check itself causes by choosing Uttara.

**What was not touched.** Schema `d1a4c7e92b38` before and after. Business counts identical: organizations 421,
branches 268, staff_users 1,748, doctors 605, patients 2,994, schedules 17, **schedule_sessions 7**, appointments
2,384. `audit_events` 20,914 → **20,916** — both `identity / session.branch.switched` (17:34:39Z, 17:40:02Z,
`org_admin`), one per browser run, attributable to the check's branch selection and disclosed as such. **No**
`schedule.session.create`, `schedule.session.update` or `schedule.templates_changed`. Independent probe
`_tools/amsdp_live_readonly_check.py`: **PASSED**, 26/26 pages served, deployed head = tree head. Frontend logs:
0 error lines.

**Still not verified.** The publish itself against live data — withheld by the authorisation, recorded as
**O-MD-5** for a separately approved run. **O-MD-1** (deploy) and **O-MD-3** (browser click-through) close here;
**O-MD-2** and **O-MD-4** stand. Nothing **ACCEPTED**.

**Publication.** Code `79e312a`, documentation correction `f4ed31b`, fieldset fix + committed browser check
`656db8e`; documentation in the commit carrying this revision and register **§86**'s deployment record. The SHA
of that commit is not recorded here, for the reason Revision 122 gives — a commit cannot cite itself.


### Revision 130 — 2026-12-04 (the enhanced multi-dimensional scheduling requirement is analysed and answered with a proposal: orchestration over a bulk endpoint, a read-only preview route, and two requirement-level conflicts referred to the owner)

**One new document, nothing moved.** `docs/plan/AMSDP_Enhanced_Multi_Dimensional_Doctor_Scheduling_Proposal_V1.0.md`
(**61,939 B / 542 lines**, `sha256 08DB3F44…`) is registered here. Measured on-disk total of `*.md` under `docs/`:
**252** — the previous 251 plus this one, counted with `Get-ChildItem docs -Recurse -Filter *.md -File`, not
inferred from the tables. No document was moved, renamed, overwritten or deleted, so no migration-manifest
entry is required.

**What the Product Owner asked for, and what this document does.** A requirements analysis, architecture review
and implementation proposal for scheduling several doctors, branches, dates and time periods in one workflow —
explicitly *not* an implementation. The document answers the twelve required deliverables and stops: it changes
no application code, no migration, no schema, no permission and no deployment, and it says so in its §13–§15.

**The central recommendation.** Keep the **frontend orchestration** established by `79e312a` — one
`POST /schedules/{id}/sessions` per accepted session — and add **one read-only preview route**
(`POST /api/v1/scheduling/preview`, which writes nothing and takes no lock) so the preview is computed by the
**same** Python guards the write path uses (`overlapping_session`, `resolve_chamber`,
`_require_branch_assignment`, `first_covering`) instead of a second rule engine in JavaScript. A bulk write
endpoint is recommended **against**, for five reasons recorded in §3.1: per-row 409/422 semantics, per-row audit
events, per-row row locks, simpler partial failure, and not adding write surface to the most safety-critical
scheduling code.

**Two requirement-level conflicts, referred rather than absorbed.** **(1)** The role table gives the
**receptionist** multi-day scheduling, but `common/permissions.py` grants that role **no** `schedule.*`
capability at all and `DELEGABLE_CAPABILITIES` cannot add one — so the receptionist cannot publish a session
today (**D-1**). **(2)** Requirement 4.B's several **specific dates** cannot be stored when they share a
weekday and a start: the **live** partial unique index
`uq_session_doctor_start (doctor_id, day_of_week, start_time) WHERE status='active'` is **date-blind**
(**D-3**). Both are recorded as decisions with options and costs, not worked around silently.

**What exists, verified read-only in this session.** `schedule_sessions` already models weekday + window +
chamber with its own `effective_from`/`effective_to`; `appointment/main.py:404` honours those bounds in
availability *and* booking, so date-*bounded* sessions work end to end today. Live readings: schema
`d1a4c7e92b38` (one `alembic_version` row), `schedules` **17**, active `schedule_sessions` **5**,
active `doctor_branches` **15**, doctors with 2+ branches **1**, and the three partial/whole unique indexes
listed from `pg_indexes`. No row was written.

**The phased plan.** P1 multi-period → P2 preview/results/retry → P3 multiple doctors → P4 `org_admin`
multi-branch → P5 dates (contiguous ranges and distinct weekdays) — **none of which needs a migration** —
then P6 (dates sharing a weekday/start, one migration, *only if D-3 approves a conflict-rule change*) and P7
(holidays). About **9.5–12 engineer-days** to P5. Preview precedes multi-doctor deliberately: a matrix without a
preview only multiplies the ways to be wrong.

**Evidence ceiling, stated.** No DB-backed test was run — `.clinerules` §13.5 forbids pointing the purging
suites at `amsdp` and no dedicated test database exists — so every backend claim is a **code reading**. One
observation is explicitly unverified: `GET /api/v1/doctors/{id}/sessions` without `branch_id` spans branches and
does not apply `branch_accessible` per row; whether that is a disclosure for a `branch_admin` needs a branch-admin
login and is recorded as **O-2**. **Nothing is ACCEPTED; nothing is implemented.**

**Publication.** One documentation commit under `.clinerules` §14 carries this revision and the proposal. The
SHA of the commit that carries this paragraph is not recorded here, for the reason Revision 122 gives — a commit
cannot cite itself, and `git log` is the record.


### Revision 131 — 2026-12-04 (owner decisions D-1…D-8 are implemented as P1: multiple time periods per configuration row on a new `/scheduling` workspace, and a narrowly scoped front-desk session-create capability)

**Two new documents, nothing moved.** Both are registered here; neither replaces anything, and no file was
renamed, moved or deleted. `docs/*.md` on disk measured **252 → 254** (the same mechanical `Get-ChildItem`
count Revision 130 used).


### Revision 159 — 2026-12-08 (O-P3A6-14 re-verified, and its delivery record closed against languages the facility cannot speak)

**One document added; one row and one revision.** `implementation/AMSDP_P3A6_14_Facility_Language_Announcement_Verification_and_Delivery_Record_Addendum_V1.0.md`
is **new** — 31,819 B / 420 lines — and its `implementation/` row was added above. No document was moved, renamed,
deleted or rewritten, so **no migration-manifest entry is due** (§11), and no owner-controlled document was touched.

**What changed in the record.** The assignment carried as **O-P3A6-14** had already been answered: the fix is
`439eaf5cc63b41c4e5c42a507fcb1cd04a36e3f8` with documentation `7c386d032fbcff75da91df7d84dce55188024831`
(register §111, Revision 157), and this session confirmed both as ancestors of `origin/hackathon-mvp` = local `HEAD`
= `5cb2a52…`. The original report is **not** rewritten. What this revision records is (a) an independent
re-verification of that fix, with output observed rather than inherited, and (b) the closure of its **residual R-1**:
the announcement delivery claim wrote `_clip(data.language, 8)` straight into the append-only `language` column and
the `queue.announcement.requested` audit payload, so a client could put a language into the trail that
`voice_pack_policy.LANGUAGES` can never produce. O-P3A6-14 decided *what is spoken*; R-1 decides *what is written
down*.

| File | Change |
|---|---|
| `backend/common/announcement_language.py` | **new** — 2,770 B / 63 lines; the vocabulary declared once, plus `announcement_language(value)` |
| `backend/organization/voice_pack_policy.py` | **+13 / −2** — the two names imported and re-exported; the precedence rule untouched |
| `backend/queuing/announcements.py` | **+43 / −9** — a declared language is stored; a discarded claim is disclosed as `language_claim` |
| `backend/tests/test_announcement_claim_language.py` | **new** — 8,041 B / 160 lines, 10 pure tests |
| `frontend/tests/voice-pack-admin.test.mjs` | **+15 / −3** — drift guard re-pointed at the new declaration, assertion unchanged |
| `frontend/tests/voice-pack-upload.test.mjs` | **+17 / −5** — same re-pointing |
| `implementation/AMSDP_P3A6_14_…_Verification_and_Delivery_Record_Addendum_V1.0.md` | **new** — row added to the `implementation/` table above |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§113** — the execution record, the evidence, the deviation and the grade |

**Evidence, executed in this session.** 10/10 new tests via the project's dependency-free runner (pytest refuses the
reserved target — §13.5, D-PICK-2 — correctly); a **negative control** that returned 8/10 with the defect
reintroduced and 10/10 after a byte-identical restore (`SHA-256 7317D246…7F8C31`); 50/50 and 16/16 pure backend
runners; **2319** backend tests collected with no error; **13/13** the original facility-language suite; **281 · pass
280 · fail 0 · skipped 1** on the announcement sweep; and `npm test` at **1007 / 1005 / 0 fail / 2 skipped** — the
Revision 158 baseline, reproduced independently for the first time.

**Disclosed deviation.** The first sweep caught **two published drift guards red** (`voice-pack-admin.test.mjs:178`,
`voice-pack-upload.test.mjs:131`), because moving the vocabulary out of `voice_pack_policy.py` removed the literal
they parsed. They were **re-pointed, not weakened** — a `source` parameter defaulting to the policy file, and a
`LANGUAGE_POLICY` constant reading `backend/common/announcement_language.py` — and the assertions compare exactly
**Published as `5c3bc3c02d88f49e36d4dfba5655ebbeba8f0d9c`** (`5cb2a52..5c3bc3c`, 9 files, 864 insertions /
19 deletions), confirmed with `git rev-parse HEAD` and `git ls-remote origin hackathon-mvp`. This follow-up
documentation commit adds this sentence, because a commit cannot cite itself (Revision 122).

what they compared before. The reason is structural, not cosmetic: `backend/queuing/Dockerfile` ships `queuing/` +
`common/` only, so `common` is the sole place both services can see one declaration.

**Status.** **IMPLEMENTED · TESTED · NOT VERIFIED live · NOT ACCEPTED.** No live announcement, no deployment, no
browser run; the 25 PostgreSQL-backed API cases and the DB-backed delivery tests remain unexecuted (D-2);
**R-2** — whether the server should *resolve* and record the facility language rather than accept the terminal's
attestation — is raised for the Product Owner and **not** taken. Nothing was deployed.

| Document | Size | What it is, and when to read it |
|---|---|---|
| `docs/implementation/AMSDP_Scheduling_P1_Multi_Period_Implementation_Report_V1.0.md` | 19,451 B / 305 lines | The P1 phase report: the D-1 capability (`schedule.session.create` plus the guarded empty-container path), the new page and its pure helpers, the evidence that actually ran (frontend suite 884/882/0, the database-free matrix suite 45 passed, `next build` exit 0, a negative control with before/after SHA-256), the modules that were **not** executed, seven open items and the compliance section. *Read before touching `/scheduling`, the session-create route or the receptionist matrix.* |
| `docs/testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md` | 12,337 B / 225 lines | The answer to the owner's §10 prerequisite: a dedicated `amsdp_test` database on the existing instance, a least-privilege test role, the five acts that need separate approval (A-TD-1…A-TD-5), what the first approved run would prove module by module, and what it would still not prove. **Nothing in it has been executed.** *Read before any DB-backed test run, and before creating, migrating or dropping any database.* |

**What P1 changed in the product, in one paragraph.** A receptionist can now publish a doctor's clinic
sessions for **its own branch** through a capability that opens exactly two things: the session-create route
and the empty schedule container that route needs (refused with `403` if anything else is in the body). The
new `/scheduling` page authors several weekday sets and **several time periods per row**, resolves the matrix
client-side, and posts one request per session — no bulk endpoint (D-2). `/schedules` is untouched (D-7). No
schema change, no migration, no live write, no deployment (D-8).

**Owner decisions honoured as written.** D-1 in a permission-and-workflow phase (P1, not postponed); D-2
single-session orchestration; D-3 and D-5 untouched; D-4 left for its own behaviour presentation; D-6
**approved but deliberately not folded into P1**, recorded as the first item of P2; D-7 a separate page; D-8
nothing published to `amsdp`.

**Evidence ceiling, unchanged.** The backend half of P1 is a **code reading** plus a database-free matrix
test — the API-level assertions (doctor `403`, foreign-branch `404`, front-desk `201`, duplicate `409`) need
PostgreSQL and remain **unexecuted** until A-TD-1…A-TD-4 are decided. Nothing here is ACCEPTED; the Product
Owner alone grants that.

**Publication.** One commit under `.clinerules` §14 carries the four backend files, the six frontend files,
both documents and this revision. The SHA is not cited here for the reason Revision 122 gives — a commit
cannot record itself, and `git log` is the record.


### Revision 132 — 2026-12-04 (correction: the dedicated test database already exists; Revision 131's two documents are corrected in place, no document added or removed)

**A wrong premise was found and corrected inside the same working session, before it could become a second
answer in the tree.**

Revision 131 registered the P1 report and a test-database "strategy". The strategy asserted that **"no
dedicated test database exists"** and asked for approval to create `amsdp_test`, a role and a migration run.
That claim was inherited from §11.1 of the scheduling proposal and written **without reading
`docs/testing/AMSDP_Local_Test_Database_Capability_and_Unexecuted_Module_Execution_Report_V1.0.md`** — the
document this index maps to exactly that subject. While recording the work package in the execution register,
its §84 ("`amsdp_test` restored") contradicted the claim; the register was right.

**What is actually true, from that record.** `amsdp_test` exists on the Ubuntu host; it was brought to Alembic
head `c9a2f4b8d1e7` by a forward-only migration; its identity is **VERIFIED** from inside the connection
(`current_database()`); it is driven by the approved instrument `_tools/amsdp_test_db_env.ps1`, which refuses
`amsdp`, `amsdp_demo`, `postgres` and `template*` **by name before any credential is read**; and it has already
executed **240 database-backed tests, 0 failures** (2026-12-02), with CI as the independent witness.

**What changed in the two documents.** Both are corrected **in place** — no document was added, moved,
renamed or deleted, and the disk count stays **254**:

| Document | Now | Change |
|---|---|---|
| `docs/testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md` | 17,382 B / 260 lines | a visible *Correction record* at the top; the target is described as **existing**, not proposed; the instrument and its guard rules are stated; the four "create" acts are **withdrawn** and replaced by **A-TD-1** (a scoped destructive-class run) and **A-TD-2** (the new front-desk module), with A-TD-3 (no migration) and A-TD-4 (retention already settled) requiring no new approval; least privilege is now an **open recommendation (O-TD-1)**, not a proposal passed off as fact |
| `docs/implementation/AMSDP_Scheduling_P1_Multi_Period_Implementation_Report_V1.0.md` | 20,833 B / 317 lines | §6 states the target **does exist** and that the owner's §10 (present the strategy first) is the actual reason nothing ran; §8 gains item 4 recording the stale claim and its correction; §9 records that the test-database record was read late, in the same session |

**Not claimed.** No database operation of any kind was performed in this window — no connection to `amsdp`,
`amsdp_demo` or `amsdp_test`, no migration, no seed, no reset. The correction is a documentation act, and it
was found by reading the register rather than by assuming.

**Publication.** One documentation correction commit under `.clinerules` §14, pushed to `origin/hackathon-mvp`
after `b85f730`. As Revision 122 explains, a commit cannot cite its own SHA; `git log` is the record.


### Revision 133 — 2026-12-04 (scheduling P2: a read-only server-side preview, per-row publication results, retry of refused rows only, D-6 and the container condition; and the first A-TD-1 run, which found `amsdp_test` one revision behind head)

**One new document; one existing document corrected in place; nothing moved.** No file was renamed,
moved or deleted, and no owner-controlled document was touched (`.clinerules` §11). `docs/` on disk
measured **255** markdown files after this revision (`Get-ChildItem docs -Recurse -Filter *.md`, the
mechanical count Revisions 130–132 used: 254 → 255).

| Document | Size | What it is, and when to read it |
|---|---|---|
| `docs/implementation/AMSDP_Scheduling_P2_Preview_Results_and_Retry_Implementation_Report_V1.0.md` | 25,888 B / 412 lines | The P2 phase report: `POST /api/v1/branches/{branch_id}/sessions/preview` and its closed verdict vocabulary, the per-row publish/retry model and its pure helpers, the **D-6** past-`effective_from` guard, the PO's condition on the empty-container path, the 31-test front-desk module, the strengthened MP-18 audit guard, every number that actually ran, what did **not** run, six open items and the compliance section. *Read before touching the preview route, the `/scheduling` publish loop, `_effective_from`, or `test_schedule_audit_coverage.py`'s allowlist.* |
| `docs/testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md` | 18,612 B / 273 lines | **Corrected in place** — a *Run record* added under **A-TD-3**: the first approved A-TD-1 run stopped exactly as the document required, on a revision read that disagreed with the chain head |

**What P2 shipped, and what it deliberately did not.** The preview answers the HTTP verdict publish will
give, one row at a time, **without writing and without taking a row lock** — it is advisory, publish is
authoritative. Publishing reports a per-row result, and a retry submits only the rows that were refused,
re-previewed first; a `created` row is final by construction (`markResult` refuses to touch it). **D-6** is
now enforced on `POST …/sessions` and `PATCH /api/v1/sessions/{id}`, and the front desk's empty-container
path requires an active doctor↔branch assignment. No bulk endpoint (D-2), `/schedules` untouched (D-7),
no schema change, no migration, no deployment, nothing written to `amsdp` (D-8).

**The finding this window produced: `amsdp_test` is one Alembic revision behind head.** `-Verify` printed
`connected database = amsdp_test; alembic revision = c9a2f4b8d1e7` against `alembic heads` =
`d1a4c7e92b38 (head)`, so `schedule_change_requests` is absent and `purge_org` errors at setup. Three of the
five A-TD-1 modules ran green (`test_security.py` 25, `test_doctor_scope_isolation.py` 38,
`test_schedule_change_requests.py` 22); the two PostgreSQL-backed ones — `test_facility_doctor.py` (40 errors)
and `scheduling/tests/test_scheduling.py` (54 errors) — are **unexecuted**, every error being that one missing
relation. No migration was run and no row was removed. The gap is **A-TD-5**, a request for approval to apply
`d1a4c7e92b38` to `amsdp_test` **only**.

**A guard caught the new route, and the guard was strengthened rather than exempted.** The MP-18 source guard
in `tests/test_schedule_audit_coverage.py` treats every POST as a writer, so the preview failed it — rightly.
Instead of a comment exemption, the module gained `READ_ONLY_POST_ROUTES` plus two tests that make the
allowlist earn its place: the named route is scanned **with every same-module helper it reaches**, and an entry
naming a route that no longer exists also fails. Pointing it at `create_session` fails with
`create_session → .add(), .commit(), .flush(), sync_slot_templates → .add()`.

**Evidence ceiling, stated plainly.** New front-desk module: **31 passed** (disposable SQLite, no protected
database opened). Regression set, six modules: **135 passed**. Frontend, whole suite: **891 tests · 889 pass ·
0 fail · 2 pre-existing skips**. All three guards were also **neutralised in a throw-away plugin** and the
module re-run to prove the tests bite (5, 13 and 2 failures respectively). PostgreSQL-level duplicate
protection and concurrent publish remain **unrun, never passing** — SQLite cannot exercise partial unique
indexes or `SELECT … FOR UPDATE`. Nothing here is **VERIFIED** live and nothing is **ACCEPTED**; the Product
Owner alone grants that.

### Revision 134 — 2026-12-05 (O-P2-1 approved and implemented, A-TD-5 executed against `amsdp_test` only, the deployment readiness assessment for the Ubuntu stack, and two test modules corrected — one of which encoded a rule D-1 had already replaced)

**One new document; two existing documents corrected in place; nothing moved.** No file was renamed,
moved or deleted, and no owner-controlled document was touched (`.clinerules` §11). `docs/` on disk
measured **256** markdown files after this revision (255 → 256).

| Document | Size | What it is, and when to read it |
|---|---|---|
| `docs/deployment/AMSDP_Scheduling_P2_Deployment_Readiness_Assessment_V1.0.md` | 20,596 B / 375 lines | The non-destructive readiness phase for the P2 package on the Ubuntu development/demo stack: the three revisions (workstation `dc22ffd`, origin `dc22ffd`, host `656db8e`), the six-path change set, the bundle-not-`git pull` transport, **two images and not nine** (`scheduling`, `frontend`), the live **proof the running stack carries none of this code** (`sessions/preview` count **0**, images older than the commit), both databases' identity and revision, the **no-migration determination for `amsdp`** (already at `d1a4c7e92b38`), the verified backup procedure, the demo-data preservation figures, the rebuild/rollback steps, the read-only post-deployment API and browser plan, five decisions **D-P2-1…D-P2-5**, seven risks and what it does not claim. *Read before authorising or running that deployment.* |
| `docs/implementation/AMSDP_Scheduling_P2_Preview_Results_and_Retry_Implementation_Report_V1.0.md` | corrected in place | **§7.6** added: the O-P2-1 implementation and the A-TD-5 run, every count that ran, the two defects the newly-runnable modules exposed, and the concurrency gap that remains. §8.2. §9 closed A-TD-5 and O-P2-1 and opened **O-P2-5**. §10 records the follow-up's compliance |
| `docs/testing/AMSDP_PostgreSQL_Test_Database_Strategy_V1.0.md` | corrected in place | **Run record — 2026-12-05**: the A-TD-5 pre-conditions, the verified backup, the migration output, the unchanged row counts, and a note that the label *A-TD-5* was already used earlier in that document for the **CI second-witness** proposal — the owner's meaning governs and the earlier one is now **A-TD-5(CI)**, with no act performed under it |

**O-P2-1 shipped.** `create_schedule` now judges a request-supplied `effective_from` through
`sessions._effective_from` — one implementation of the facility operating day, not a second one. The floor
is applied **after** authorisation, so a cross-tenant caller still receives the non-disclosing 404 and the
front desk still receives 403 before any date verdict; the organization is the token's, never the body's;
and an absent date stays absent, so the PO's empty-container condition is untouched. Eight tests were added
(`TestScheduleRouteEffectiveFrom`), taking the front-desk module to **39 passed**. Neutralising the guard
fails exactly one test; making the date default instead of absent fails nine.

**A-TD-5 executed, against `amsdp_test` and nothing else.** All five pre-conditions were checked and
satisfied before the migration: `current_database()` = `amsdp_test` asserted inside the connection, revision
`c9a2f4b8d1e7`, the chain `c9a2f4b8d1e7 → d1a4c7e92b38` with a single head and an identical git blob
(`50a4b3d0…`) in both repositories, and a backup whose `pg_restore --list` reads back **281** entries with
SHA-256 `5e8aba36…` equal container-side and host-side (262,040 B, outside the repository). The nine business
tables counted identically before and after (`70|72|109|219|190|103|11|0|1486`); no reset, no reseed.
`amsdp` was read only and was **already at the head**, so the assessed deployment contains no migration step.

**Two defects surfaced the moment the modules could run, and both were test defects.** `test_facility_doctor.py`
asserted the receptionist's session POST is 403 — the pre-**D-1** answer, which the owner has since replaced
with 201; it now asserts the D-1 split (publish allowed; delete and `PATCH /schedules` still 403).
Four modules anchored on `effective_from="2026-01-01"`, which **D-6** now refuses; each derives its date
horizon from the clock instead, keeping the queried day inside the schedule's window. Neither change alters
product behaviour, and the previous assertions are quoted in the report so the change can be audited.

**Evidence ceiling.** `test_facility_doctor.py` **40 passed** (40 errors), `scheduling/tests/test_scheduling.py`
**54 passed** (54 errors), `scheduling/tests/test_schedule_blocks.py` **35 passed**, `tests/test_e2e.py`
**21 passed**, `test_schedule_audit.py` + `test_announcement_delivery_set_null.py` **18 passed**, the
PostgreSQL duplicate-index and concurrency modules **71 passed**, SQLite regression **214 passed**. The
**scheduling** paths still have no PostgreSQL concurrency test — **O-P2-3 stands**. Nothing was deployed,
nothing browser-verified, nothing **ACCEPTED**.

**Publication.** One commit under `.clinerules` §14 carries the six files and the three documents; as
Revision 122 and 131 explain, a commit cannot cite its own SHA — `git log` and
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §89 are the record.

### Revision 135 — 2026-12-05 (the P2 deployment actually executed on the Ubuntu stack: two services rebuilt, the database untouched, the read-only API checks passed, the browser checks not performed, and three findings the assessment could not have known)

**One document added:** `deployment/AMSDP_Scheduling_P2_Deployment_and_Live_Verification_Record_V1.0.md`.
It executes `deployment/AMSDP_Scheduling_P2_Deployment_Readiness_Assessment_V1.0.md` under the Product Owner's
D-P2-1…D-P2-4 approvals (D-P2-5 **deferred**, so O-P2-5 stands), and records what happened rather than what
was planned.

**What is now DEPLOYED.** Host repository fast-forwarded `656db8e` → `47e7a55` by git bundle (145,160 B,
`requires 656db8e`, `contains 47e7a55`), never a reset or a force-push; `scheduling` and `frontend` rebuilt and
recreated, and only those two — the other eight containers kept their IDs and uptimes. Images: scheduling
`997dd602b2e4…` → `4d8519f11545…`, frontend `a428456133e…` → `3875a1abde87…`, with `:pre-p2` rollback tags
armed **before** the build and still present. All ten containers healthy afterwards.

**What is now VERIFIED, and only at API level.** `sessions/preview` went from **0** to **1** occurrence in the
served OpenAPI schema — the proof the new code runs, not merely builds. The preview returned `200` with one
verdict **per proposed session** (`ok`/201/publishable and `doctor_overlap`/409/refused, `publishable: 1,
refused: 1`), and the negative D-6 check returned the exact `422`
`effective_from must not be earlier than the facility operating day (2026-12-05)` even with a **bogus
`organization_id`** in the body — so the floor judges against the token's tenant. `/schedules` and `/scheduling`
both render `200`, and the **served** JS chunk contains the P2 i18n keys.

**What is deliberately not claimed.** **No browser was driven**, so assessment §12.3 stays open (R-5) — and
§12.3 item 3 asks for a *publish*, which D-P2-4 forbids: a genuine conflict, recorded as O-D1-3. The backup was
verified readable (294 archive entries, SHA-256 `a20e116c…` identical container-side and host-side) but **not
restored**. Nothing is **ACCEPTED**.

**The database did not move — with two audit rows, both identified.** All nine business tables are identical
(`421|268|605|1748|2994|2384|17|7|1`), revision still `d1a4c7e92b38`. `audit_events` went 20917 → 20919: one
`platform.cross_org.access` record because the `admin` token's own branch is `demo-br-hq` while the preview
targeted `demo-br-001` (Q-1 platform access **must** be recorded), and one `request.denied` for the deliberate
422 (`DENIAL_STATUSES = {403,404,422}`). Step 11 said "must remain unchanged"; step 10 required both checks.
That was **proved** rather than argued: the same preview called by `br_admin` on its own branch returned the
same verdicts and left every count unchanged.

**Three findings the assessment could not have known.** **F-1:** the approved range also carries **P1**, so it
touches `backend/common/` (+49 / −0, purely additive) and the eight unrebuilt images are now older than the
repository — reported, not repaired, because repairing would breach step 8; owner decision **O-D1-1**.
**F-2:** `demo/AMSDP_Demo_Credentials_V1.0.md` is stale for **all six** accounts (every documented password
fails `bcrypt.checkpw`), the working key is `.env` **`AMSDP_DEMO_PASSWORD`** — not the `_ADMIN` name the sheet
cites — and all six roles share one password; owner decision **O-D1-2**, no credential quoted anywhere.
**F-4:** assessment §12.3 item 3 conflicts with the read-only limit.

No file was moved, renamed or deleted; no owner-controlled document was modified; no migration-manifest entry
is required. **O-P2-3** (no PostgreSQL-level concurrency test for the scheduling paths) stands unchanged.

**Publication.** One commit under `.clinerules` §14 — the new record, this revision and
`plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §90 — **`0af99d3`**, 3 files, **+648 / −0**, pushed
`47e7a55..0af99d3`, remote verified at `0af99d3e0dd26113d37f3a2c8bae982f086c8127` with `git ls-remote`. The
follow-up commit that adds this line is documentation only and is **not** deployed: the Ubuntu host stays on
`47e7a55`, the revision built into the two images.

### Revision 136 — 2026-12-05 (post-deployment remediation: O-D1-1 answered without a rebuild, the demo credentials sheet corrected and re-verified, and the browser verification that R-5 had left open actually performed — which found the preview proxy sending the request to the wrong service)

**Two documents added**, both under `deployment/`:

* `deployment/AMSDP_Scheduling_P2_Post_Deployment_Remediation_and_Browser_Verification_Record_V1.0.md`
  — O-D1-2 (credentials), O-D1-3/R-5 (browser verification), the audit/data reconciliation and what was
  deliberately preserved.
* `deployment/AMSDP_Backend_Image_Alignment_and_Frontend_Rebuild_Plan_V1.0.md`
  — O-D1-1 answered, and the rebuild options put to the owner. **Nothing in it has been executed.**

**One owner-controlled document corrected in place, within the act the owner named.**
`demo/AMSDP_Demo_Credentials_V1.0.md` no longer prints five stale literal passwords and no longer
cites `AMSDP_DEMO_PASSWORD_ADMIN`; it cites the single shared key `.env` **`AMSDP_DEMO_PASSWORD`**,
with a dated correction block. Verified read-only: `bcrypt.checkpw` returns `True` for **6 of 6**
accounts under that key and **0 of 5** for the literals the sheet used to print; `audit_events` was
20919 before and 20919 after. No password value appears in any document, and account scope, display
names, organization and branch columns were left exactly as they were — their staleness
(`org1`/`br1`, `API Base 8110`, the receptionist row predating **D-1**) is **reported**, not edited,
as O-D1-2b.

**One document amended by addition.** `deployment/AMSDP_Scheduling_P2_Deployment_and_Live_Verification_Record_V1.0.md`
gains §15, dated, pointing at the two new documents. Nothing above it was rewritten: it still says
what happened during the deployment, and that is still true.

**O-D1-1 answered: the eight older backend images are not a problem.** The range's only `common/`
change is **+49 / −0** — a new `require_any_permission` factory and one capability string,
`schedule.session.create`, added to the receptionist list. **No file outside `backend/scheduling/`
and the test suites names either symbol**; no HTTP endpoint serves a capability catalogue; and
`get_current_user` re-reads grants from `staff_capability_grants` on every request, so each service
authorises from its **own** copy plus the database. The eight services therefore cannot observe the
difference. What remains is **traceability**, not correctness: `git rev-parse HEAD` reads `47e7a55`
while eight images were built from `656db8e`. **No service was rebuilt.**

**Browser verification performed, and it failed — F-5.** Headless Chrome through Playwright against
`http://192.168.68.108:3100`: login as `br_admin` through the real form, `/schedules`, `/scheduling`,
three configuration rows, one Preview. **19 assertions passed** (both pages render 200; the branch
selector shows the token branch and is not hidden; the builder adds rows; the three demo doctors are
selectable; every row reads *Not previewed yet*; **Publish is disabled**; the preview-required hint
shows; no Retry button exists). Then the verdict column stayed empty. Cause:
`POST /api/v1/branches/demo-br-001/sessions/preview` returns **404 `{"detail":"Not Found"}`** through
the frontend, because `next.config.js` maps only the exact `/api/v1/branches/:branchId/sessions` to
`scheduling`, so `/sessions/preview` falls through to the generic `/api/v1/branches/:path*` →
`organization`. Three independent probes confirm it: `organization:8001` → **404**, `scheduling:8004`
→ **405 Method Not Allowed** (the route exists), and `/app/next.config.js` **inside the running
container** has no `preview` rule. The **API is unaffected** (200 with per-session verdicts, as
Revision 135 records). The P2 UI is therefore **DEPLOYED and unusable but fail-closed**: it cannot
write, and it cannot publish. One rewrite rule fixes it (O-D1-5); **not applied, because it changes a
deployed artefact and needs a frontend rebuild the owner has not yet authorised.**

**The no-resubmit property, proved without a publish.** 21 assertions against the shipped
`frontend/lib/facility.js` imported unmodified into Node (`pass=21 fail=0`): a `created` row is never
demoted, `retryIndices` never returns a created row, `pending` is not retryable, and an unknown
verdict code is refused. A live publish-then-retry remains **unexecuted** (it needs a write — O-D1-3),
and is recorded as unexecuted.

**Data and audit reconciled.** `schedules` 17, `schedule_sessions` 7, `appointments` 2384, `patients`
2994, `alembic_version` `d1a4c7e92b38` — all unchanged; the browser issued **no** write request.
`audit_events` 20919 → **20921**, and both rows are identified: two authenticated `request.denied`
records, `status=404`, actor `branch_admin`, on the preview POST — i.e. **F-5 being observed**, one per
browser run. They are **security events, not business-data changes**, and the unauthenticated probes
added none, which is why the delta is two and not five.

**Nothing is ACCEPTED. F-6** (React hydration warnings `#418`/`#423` on `/scheduling`, present in the
default locale too, page functional) is opened as an observation for triage. **O-P2-3**, **R-4** and
**O-P2-5** stand unchanged; nothing was rolled back, restarted, migrated or reseeded, and `:pre-p2`
stays armed.

**Publication.** One commit under `.clinerules` §14 — the two new documents, the corrected credentials
sheet, the §15 addition, this revision and `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` §91 —
**`7f91448`**, 6 files, **+880 / −8**, pushed `0af99d3..7f91448` to `origin/hackathon-mvp`, remote
verified at `7f914482520d97ce6bca4299957d396af5790c53` with `git ls-remote`. It is documentation only
and is **not** deployed: the Ubuntu host stays on `47e7a55`, the revision built into the two images,
because advancing it is a separate act the authorisation did not cover.

**Addendum — the verdicts, verified (same work package).** The record's §14 addendum closes the one hole
this revision had to leave open: the per-row verdicts and the refusal presentation were unverified
because F-5 sent the request to the wrong service. Read-only and without touching the deployment, the
deployed frontend's **own** preview request was carried to `scheduling` (8114), which answered `200` with
three verdicts — `ok`/`201` publishable, `doctor_overlap`/`409` twice — and the deployed UI rendered them:
*Can be published* for the free row, and the server's own reason inside each refused row (*The doctor is
already booked then — another session in this preview already holds 19:00–23:00 on Monday*), with
Publish reading `— 1`. **26 pass / 1 fail**; the failure is the hydration-warning count, and F-6 is now
quantified honestly: **5** warnings in the real default (Bangla) locale against **15** when the
English-label run forces `locale='en'` before hydration — the four extra `#425` are the instrument, not
the product. `audit_events` **20921 → 20921** and no business table moved across four *allowed* preview
POSTs, against the two `request.denied` rows the *refused* requests produced in the first segment: the
audit trail separates the two kinds of event, and "the preview writes nothing" is now proved twice.
**Still not verified:** the publish results panel (needs a write, O-D1-3), live Retry, and — because
nothing was deployed — the unmodified client, which stays broken until **O-D1-5** is authorised.
Nothing is ACCEPTED.

**Publication of the addendum.** **`4bb1c09`**, 3 files, **+210 / −1** — this revision's addendum, the
record's §14 and register §91's second-commit paragraph — pushed `9176dbf..4bb1c09` to
`origin/hackathon-mvp` and verified at `4bb1c098b9facf35b597b2c731555f7ad505336c` with `git ls-remote`.
Documentation only; the Ubuntu host stays on `47e7a55`, the revision built into the two images.




### Revision 137 — 2026-12-05 (O-D1-1 / O-D1-5 / O-D1-6 executed: the preview rewrite applied exactly as the plan specified, the guard written and mutation-proved, the frontend rebuilt alone, and the unmodified client verified end to end)

**No document added, none moved.** The remediation record gains **§15** (eleven subsections) and the
work-package register gains **§92**; this revision is the index's record of both.

**What changed in the code, and only that.** One rewrite in `frontend/next.config.js` —
`/api/v1/branches/:branchId/sessions/preview` → `scheduling:8004`, **identical to the patch written and
withheld in `deployment/AMSDP_Backend_Image_Alignment_and_Frontend_Rebuild_Plan_V1.0.md` §7** — placed
as the **4th of 26** rules, ahead of the generic `/api/v1/branches/:path*` → `organization:8001` rule at
position 9. Position is the whole fix: Next.js applies the first match in array order. With it, the
new guard file `frontend/tests/preview-route-proxy.test.mjs` (9 tests) and the shared matcher
`frontend/tests/rewrite-table.mjs`. Nothing else in the proxy table moved; no backend file, no schema,
no migration.

**O-D1-6, delivered as a test rather than a claim.** The nine tests assert: the applied rule is
scheduling's; the generic rule still matches but never wins; the preview rule precedes it (ordering
guard); the rule is narrow (it captures nothing else); **removing it restores the exact historical
mis-route** (mutation guard); the neighbouring session routes are unchanged; and the page's own URL
template is the one the table proxies. The mutation was **run**: rule deleted → **pass 5 / fail 4**;
restored → 9/9, file SHA-256 unchanged. Suite **900 / 898 pass / 0 fail / 2 pre-existing skips**;
`next build` **exit 0**, 15/15 pages.

**`index.js:37` — corrected, because it was confirmed misleading.** The host `.env` defines exactly one
`AMSDP_DEMO_PASSWORD*` key, the **shared** `AMSDP_DEMO_PASSWORD`; the hint named
`AMSDP_DEMO_PASSWORD_ADMIN`, which does not exist there, while `seed_demo.py` falls back to the shared
key and the corrected credentials sheet already cites it. The hint now names the shared key. No value is
printed.

**Deployed, frontend only.** Host advanced by **git bundle** (the host has no GitHub key) from `47e7a55`
to **`8384ef6`**, a genuine fast-forward, tracked tree clean, untracked host documents preserved; then
`build frontend` **exit 0** and `up -d --no-deps frontend` → image **`e9dee56adedd`**, **10/10 services
healthy**. **No backend service was built, recreated or restarted; no database act of any kind.**
Rollback armed twice: git tag **`frontend-pre-p2-preview-rewrite`** → `47e7a55`, image tag
**`amsdp-frontend:pre-p2-preview-rewrite`** = `3875a1abde87`; `:pre-p2` untouched.


**The verification §91 could not reach.** A harness that installs **no** `page.route`, proxy or
redirect drove the deployed UI as an operator would: **25 pass / 0 fail**. The browser's own preview
POST reached the frontend origin and returned **`200`** (`server: uvicorn`) with
`{ok: 1, doctor_overlap: 2}`; the UI showed *Can be published* for the publishable row, the server's own
refusal sentence for the two refused ones, and `Publish sessions — 1`; **Retry is absent**, correctly,
because no run exists and nothing was published. Counterfactual measured on the same host: the
organization service answers **`404 {"detail":"Not Found"}`** for the path and does not list it in its
OpenAPI, while `scheduling` does. `audit_events` **20921 → 20921** and no business table moved across
three browser sessions; the newest audit row in the whole append-only trail is still **2026-11-18**.

**Status, stated at the top rather than implied.** The unmodified client path is now **VERIFIED**; the
verdicts and refusal presentation are **VERIFIED**; the guard is **TESTED** and mutation-proved; the
revision is **DEPLOYED** and the ten services are healthy. The publish results panel, live Retry,
**F-6**, **O-P2-3**, **O-P2-5** and **R-4** are **unchanged and open**. **Nothing is ACCEPTED.**

**Publication.** One documentation commit — the record's §15, register §92 and this revision —
**`a0c3bac`**, 3 files, **+318 / −0**, pushed `8384ef6..a0c3bac` to `origin/hackathon-mvp` and verified at
`a0c3bacb3291cd484cc1ac47d34c89ff67c630b7` with `git ls-remote`. This SHA line is added by the follow-up
documentation commit, because a commit cannot cite itself. The code change itself is `8384ef6`, already
published and already the revision built into the running frontend image; the documentation commits are
**not** deployed.


---

### Revision 138 — 2026-12-05 (scheduling picker diagnosis: cause identified, nothing changed)

**Authority.** The Product Owner's Phase-1 instruction of 2026-12-05: investigate, read-only, why
`/scheduling` on the Ubuntu host shows an empty doctor selector and a chamber selector reading
`চেম্বার নির্ধারিত নয়`; produce a root-cause report; apply no speculative fix; mark nothing ACCEPTED.
**No database was written to**, no code was modified, nothing was built, restarted or deployed, and
nothing was staged, committed or pushed. `HEAD` remains **`b33e78a`** on both `origin/hackathon-mvp` and
this tree; the host remains at **`8384ef6`**.

**One new document registered**, none moved, renamed or deleted — so **no migration-manifest entry is
required** (`.clinerules` §11):

| File | Bytes | Read when | Flags |
|---|---:|---|---|
| `audit/AMSDP_Scheduling_Doctor_and_Chamber_Picker_Diagnosis_V1.0.md` | 23,786 | **Before touching `/scheduling`, the doctor directory, the facility tree or the demo branch data — and before believing a future report that a dropdown is "broken".** It proves every request the page makes returns **200**, that 14 doctors / 8 at `demo-br-001` / 8 chambers / 8 schedules exist, and that the two pickers are empty because the **selected branch** is empty: a **stray test-created branch** (`907face5-2ae0-4e26-9830-81773292ecfb`, "Uttara Branch", 2026-11-15, **0** rooms / **0** doctor assignments / **0** staff), reached by two audited `session.branch.switched` events on 2026-12-04, or — on a fresh login — **`demo-br-hq`**, which the demo deliberately gives no chambers | **R** (read-only investigation) · findings **VERIFIED** by API **and** SQL · nothing ACCEPTED |

**Files updated by this revision.**

| File | Change | Bytes |
|---|---|---|
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision | 729,562 → **+3,505** (≈733 KB) |

**What it settles.** The F-5 class of defect (a generic rewrite shadowing a specific route) is **not**
present here: `/api/v1/doctors` reaches `doctor:8003` and `/api/v1/branches/:path*` reaches
`organization:8001`, both verified through the browser origin. Permissions are **not** the cause: six
roles, each reading its own branch, get `200`; the one `404` observed was a cross-branch facility read by
a receptionist, i.e. branch isolation working and answering non-disclosingly. The running frontend build
is the current source (`e9dee56adedd`, `.next/BUILD_ID` `5LW0mY7bT2kvWgtVfnPcm`, 2026-12-05 14:49 +06).
The **measured** Git divergence in the brief (**133 commits ahead, five dirty files**) **does not exist**
on either machine: this workstation is `0 / 0` with a clean tree, and the host is **two
documentation-only commits** behind.

**What it does not do.** It records no fix. The three candidate responses — choose **Main Branch** in the
page's own picker (no change of any kind, verified to yield 8 chambers and 8 doctors); retire the stray
branch and keep the backend suite off `amsdp` (an approved database act plus test-isolation work); and an
explanatory empty-state in the page (**frontend-only rebuild**, a product decision) — are **recommendations
awaiting the Product Owner**. Four items are raised as **D-PICK-1…D-PICK-4**; **F-6**, **O-D1-3**, live
Retry, **O-P2-3**, **O-P2-5**, **R-4**, **O-D1-2b** and **O-D1-7** are carried unchanged. **Nothing is
ACCEPTED.** This revision is **not** committed or pushed.

---

### Revision 139 — 2026-12-05 (D-PICK-2/3/4 implemented and tested; D-PICK-1 investigated, nothing changed)

**Authority.** The Product Owner's approval of 2026-12-04, *"PRODUCT OWNER APPROVAL — SCHEDULING BRANCH PICKER
AND DEMO-DATA HYGIENE"* (decisions **D-PICK-1…D-PICK-4**), executed in the order it set: test-database safety,
then the bilingual empty state, then explicit branch selection, then the stray-branch assessment. Authorisation
for code, tests, documentation and publication; **no** database write, no reset or reseed, **no deployment**.

**Two new documents registered**, none moved, renamed or deleted — so **no migration-manifest entry is
required** (`.clinerules` §11):

| File | Bytes | Read when | Flags |
|---|---:|---|---|
| `implementation/AMSDP_Scheduling_Branch_Picker_Hardening_Implementation_Report_V1.0.md` | 32,277 | **Before changing `backend/common/test_safety.py`, `backend/conftest.py`, `tests/amsdp_test_support.py`, `seed/seed_demo.py`, `.github/workflows/ci.yml`, `frontend/pages/scheduling.js` or `frontend/lib/auth.js`.** It records D-PICK-2 (reserved databases refused for every test session and for every delete; the identity proof moved onto the deleting session; CI's database renamed `amsdp` → `amsdp_ci_test`), D-PICK-3 (three list states; the approved bilingual empty state; an API failure is an error with a Retry, never "empty branch") and D-PICK-4 (a per-user, page-scoped operating branch that never re-issues a token) | **11 modified + 2 new files** · backend **80 + 17 + 21** tests passed (17 = 5 purge-safety + 12 collection/contract), 2,227 collected · a run aimed at `amsdp` **exits 4** · frontend **910 tests / 908 pass / 0 fail / 2 skipped**, `next build` **EXIT=0** · **not deployed**, nothing **ACCEPTED** |
| `audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md` | 21,115 | **Before retiring, renaming, deactivating or deleting any branch — and before believing the stray "Uttara Branch" is a duplicate of the seeded one.** It measures every reference: **16** tables with a `branch_id`, all **0** for `907face5-2ae0-4e26-9830-81773292ecfb` except `audit_events` (**6** rows, **7** mentioning the id), all **16** foreign keys `NO ACTION`, the creating actor **absent** from `staff_users`, the code `BR_UPH-003` versus the real `BR-UPH-003`, and the `PATCH /api/v1/branches/{id}` audit defect that records post-change `before` values | **investigation only** · read-only SQL · options A–D with **B recommended** · **nothing changed, nothing ACCEPTED** |

**Files updated by this revision.** `implementation/` and `audit/` above, plus eleven modified and two new code
files: `backend/common/test_safety.py` (+191), `backend/conftest.py` (+46), `backend/tests/test_test_safety_guard.py`
(+150), `backend/tests/amsdp_test_support.py`, `backend/tests/test_purge_org_safety.py`, `backend/seed/seed_demo.py`,
`.github/workflows/ci.yml`, `.env.example`, `frontend/pages/scheduling.js` (+104), `frontend/lib/auth.js` (+39),
`frontend/lib/i18n.js` (+13); new `backend/tests/test_protected_database_refusal.py` (208 lines) and
`frontend/tests/scheduling-empty-branch.test.mjs` (152 lines). `git diff --stat`, measured after the commit:
**13 files changed, 919 insertions(+), 74 deletions(−)** for the code layer, plus **5 files / 1147 insertions**
for the documentation layer of the same commit — the new documents above, the previous session's diagnosis report
and Docs Index Revisions 138–139.

**What it settles.** The defect class the diagnosis named is closed in code: a pytest session can no longer be
pointed at `amsdp`, `amsdp_demo`, `postgres`, `template0` or `template1` — refused before the first test, exit
**4**, so the fixture *inserts* that created the stray branch cannot happen again; a purge or reset of those names
is refused even with all three keys correct; and `purge_org` / `seed_demo --reset` ask the connection itself
(`select current_database()`) before the first `DELETE`. On the page, an empty branch and a failed read are now
distinguishable states with different sentences in both languages, and the branch the operator chooses is
remembered per user for the page without touching the session-wide branch context that `AppShell` switches.

**What it does not do.** It deploys nothing: the Ubuntu host is untouched at `8384ef6` and still runs the
2026-12-05 frontend image. It runs no database act and no database-backed test module — those are reported as
**unexecuted**. CI's renamed database is **unverified** until the next push completes a run. The stray branch is
unchanged (still `active`) and its retirement is a **proposal awaiting approval**. **Nothing is ACCEPTED.**

**Post-publication correction to this revision (follow-up commit).** Revision 139 was written and committed as
`4cf7e11`; this note records what changed afterwards, so the record is not silently rewritten:

* The first draft's `git diff --stat` figure — **12 files / 602 insertions** — was an **estimate, not a
  measurement**. The measured values are **13 files / 919 insertions(+), 74 deletions(−)** for the code layer
  and **5 files / 1147 insertions** for the documentation layer of the same commit. The paragraph above now
  states the measured figures.
* The implementation report's byte count in the table above was **30,240** when this revision was first
  committed, and the assessment's was **20,063**. After the report's §6 table was aligned with the re-run
  measurements, §11 *Publication* was added, and the assessment gained a read-only re-measurement section, the
  current sizes are **32,277 B / 367 lines** and **21,115 B / 343 lines**; the table now states those.
* All eight verification rows were **re-run after the commit** and returned the same counts: backend **80**
  (`test_safety_guard` + `protected_database_refusal`), **17** (5 purge-safety + 12 collection/contract), **21**
  (demo-dataset scratch), **2,227 collected**, the `amsdp`-aimed run **exit 4 / no tests ran in 0.08 s**, frontend
  **910 / 908 pass / 0 fail / 2 skipped**, `next build` **EXIT=0**, **0** run-lock files left behind.
* **D-PICK-1's figures were re-measured** against the Ubuntu host in this session with a different catalogue
  query (`pg_class` + `pg_attribute` instead of `information_schema.columns`) and are unchanged: branch
  `BR_UPH-003` `active`, **16** tables carrying `branch_id` with only `audit_events` non-zero (**6**), **7** audit
  rows mentioning the id, **16** foreign keys all `NO ACTION`, creating actor absent from `staff_users`.


### Revision 140 — 2026-12-05 (O-DPICK1-1 fixed: `branch.updated` records the state before the change)

**Authority.** The work package §93 recommended and the Product Owner's D-PICK-1 decision reserved — *"Fix the
`branch.updated` audit defect first (O-DPICK1-1)"*. Code, tests, documentation and publication authorised
(`.clinerules` §14); **no** database write, no migration, **no deployment**, no branch modification.

**One new document registered**, none moved, renamed or deleted — so **no migration-manifest entry is required**
(`.clinerules` §11). The filename was checked against `docs/implementation/` before writing; no collision:

| File | Bytes | Read when | Flags |
|---|---:|---|---|
| `implementation/AMSDP_Branch_Update_Audit_Snapshot_Implementation_Report_V1.0.md` | 20,346 | **Before changing `update_branch` in `backend/organization/main.py`, or before writing or changing any `branch.updated` audit assertion — and before performing the D-PICK-1 retirement**, whose audit row this package exists to make truthful. It records the defect (the `before` dictionary was built after the `setattr` loop, so both halves of every event carried the post-change values), the fix (one field list `_BRANCH_AUDITED_FIELDS`, one `_branch_snapshot` helper called before *and* after the change, `session.flush()` before the after-snapshot), the payload widening from `{name, status}` to `{name, address, phone, status}` with both old keys retained, the paths examined, and the 10-test regression module | **2 files, +353 / −3** · focused module **4 failed / 6 passed before, 10 passed after** · regression set **306 passed** · **2,237 collected** (+10) · target `amsdp_test` proved in-connection · **no live database write, not deployed, nothing ACCEPTED** |

**Files updated by this revision.** `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§94) and
`audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md` (O-DPICK1-1 marked fixed; new open item
O-DPICK1-1b for `update_org`; the retirement itself still open), plus this revision. The assessment is now
**24,200 B / 385 lines** — Revision 139's table above records the 21,115 B it had at that commit; the growth is
Amendment A-1 (§12), appended rather than substituted. The code layer —
`backend/organization/main.py` and the new `backend/organization/tests/test_branch_update_audit.py` — was
committed separately as `eb6a6de`, **2 files / +353 insertions / −3 deletions**, measured with
`git diff --cached --stat`.

**What it settles.** A `branch.updated` event can now be read as a before/after pair. The `before` half is taken
from the persisted row **before** anything is applied to it, the `after` half from the state the database has
accepted, and both come from one helper over the same field list the update loop uses. A phone-only or
address-only edit can no longer be recorded as "nothing changed", which is the form the defect took for the
fields the old payload omitted.

**What it does not do.** It changes nothing about authorization, tenant scoping, validation, accepted status
values or the response body; it does not retire, rename or deactivate any branch (the stray Uttara branch
`907face5-…` is still `active`); it does not touch `amsdp` or `amsdp_demo`; it deploys nothing — the Ubuntu host
remains at `8384ef6`; and it does not fix `update_org`, which carries the same defect under a different audit
contract (**O-DPICK1-1b**). The full backend suite was not run as one selection and CI was not triggered from
this workstation, so neither is claimed. **Nothing is ACCEPTED.**

**Publication.** Code and test layer **`eb6a6de1dedc924e81a000f8aa1fa585e4fcbdf0`** (2 files, **+353 / −3**);
documentation layer **`a1289662774d5f33ca0ab3bf7c720587e68a688a`** (4 files, **+479 / −2**). Both pushed to
`origin/hackathon-mvp` and the remote verified with `git ls-remote origin hackathon-mvp`. The tree was clean
afterwards and no run-lock file was left behind.

### Revision 141 — 2026-12-06 (O-DPICK1-1b fixed: `organization.updated` records the state before the change)

**Authority.** The open item Revision 140 registered (**O-DPICK1-1b**: `update_org` builds `before` after its own
`setattr` loop) and the Product Owner's task to correct it as its own work package. Code, tests, documentation
and publication authorised (`.clinerules` §14); **no** database write, no migration, **no deployment**, no live
organization or branch record modified, nothing ACCEPTED. Base revision
`aed238ef2117974378c45636c895754f9ec3afa2` — the tree was clean and aligned with `origin/hackathon-mvp` before
the first edit.

**One new document registered**, none moved, renamed or deleted — so **no migration-manifest entry is required**
(`.clinerules` §11). The filename was checked against `docs/implementation/` before writing; no collision:

| File | Bytes | Read when | Flags |
|---|---:|---|---|
| `implementation/AMSDP_Organization_Update_Audit_Snapshot_Implementation_Report_V1.0.md` | 28,449 | **Before changing `update_org` in `backend/organization/main.py`, or before writing or changing any `organization.updated` audit assertion.** It records the defect as found in the served code (the `before` dictionary built *after* the `setattr` loop, and a payload naming 2 of the endpoint's 5 mutable fields), the correction (one `_ORG_AUDITED_FIELDS` list, one `_org_snapshot` helper called before *and* after the change, `session.flush()` before the after-snapshot), the payload widening from `{name, status}` to `{name, address, timezone, locale, status}` with both old keys retained, every emitter in the service, and the 10-test regression module | **2 files + 1 new module** · `main.py` **+35 / −3** · test module **325 lines** · focused module **4 failed / 6 passed before, 10 passed after** · regression set **299 passed** · authorisation set **135 passed** · **2,247 collected** (+10) · target `amsdp_test` proved in-connection · **no live database write, not deployed, nothing ACCEPTED** |

**Files updated by this revision.** `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (§95, written beside
§94 so O-DPICK1-1 and O-DPICK1-1b stay separate records) and
`audit/AMSDP_Uttara_Branch_Retirement_Impact_Assessment_V1.0.md` (§12 **Amendment A-2**, appended: O-DPICK1-1b
fixed, O-DPICK1-1's own record and the retirement both unchanged), plus this revision. The assessment is now
**26,899 B / 421 lines** — Revision 140 records the 24,200 B it had at the O-DPICK1-1 commit; the growth is
Amendment A-2, appended rather than substituted. The code layer —
`backend/organization/main.py` and the new `backend/organization/tests/test_org_update_audit.py` — is committed
separately, with its measured diff, so the documentation layer carries no code claim it cannot show.

**What it settles.** An `organization.updated` event can now be read as a before/after pair. The `before` half is
taken from the persisted row **before** anything is applied to it, the `after` half from the state the database
has accepted, and both come from one helper over the same field list the update loop uses. An address-only,
timezone-only or locale-only edit can no longer be recorded as "nothing changed", which is the form the width
defect took.

**What it does not do.** It changes nothing about authorization, tenant scoping, validation, the response body or
the transaction boundary; it does not re-open `update_branch` (O-DPICK1-1 is closed and stays its own record); it
does not retire, rename or deactivate any branch — the stray Uttara branch `907face5-…` is still `active` and
D-PICK-1 remains a proposal awaiting the Product Owner's approval of the exact `PATCH`; it does not touch `amsdp`
or `amsdp_demo`; and it deploys nothing, so the Ubuntu host runs the revision it ran before. The `schema`- and
`seed`-marked test families were excluded from the broad run (the safety guard refuses them under destructive
mode) and CI was not triggered from this workstation, so neither is claimed. The broad backend run itself was
launched and **not** completed (150 of 2,231 tests, no failures, then stopped — it needed roughly three hours), so
no full-suite result is claimed either. **Nothing is ACCEPTED.**

**Publication.** Code and test layer **`86713717f73e85023776677c4a6cb7d9583addc7`** (`8671371`, **2 files,
+360 / −3**); documentation layer **`963d08cb59bdf34d3444f4292c571700aa52c18a`** (`963d08c`, **4 files,
+581 / −0**) carrying this revision, register §95, the new report and the assessment's Amendment A-2. Both pushed
to `origin/hackathon-mvp` and the remote verified with `git ls-remote origin hackathon-mvp`; the commit recording
these SHAs is a further one-line addition, which by the same rule carries no citation of its own SHA (§93
precedent).


### Revision 142 — 2026-12-06 (standing Ubuntu development deployment authority is formalised in `.clinerules` §15, and the operating procedure becomes runbook Amendment A-2)

**Authority.** The Product Owner's task of 2026-12-06: make the standing permission to deploy tested, published AMSDP changes from the Windows workstation to the Ubuntu development/demo host **persistent in the agent rules** instead of leaving it in conversation history. Documentation only; **no** deployment, no Ubuntu Git reconciliation, no service restart, no database read or write, no migration or seed, no credential or `.env` change, no branch-status change, nothing ACCEPTED.

**One document amended, three files touched, none created, moved, renamed or deleted** — so **no migration-manifest entry is required** (`.clinerules` §11), and no historical revision or amendment above was overwritten.

| File | Before | After | Diff |
|---|---:|---:|---|
| `.clinerules` | 27,561 B / 233 lines | **35,934 B / 302 lines** | **+71 / −2** |
| `implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` | 46,681 B / 790 lines | **59,038 B / 942 lines** | **+152 / −0** |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | last section §95 | **§96** added | — |
| `governance/AMSDP_Docs_Index_V1.0.md` | last revision 141 | **this revision** | — |

**What `.clinerules` now says (new §15, subsections 15.1–15.5).** *15.1* the environment the authority covers (Windows `E:\amsdp` as publication workstation, Ubuntu `192.168.68.108` `~/amsdp` as deployment host, the A-1 SSH route, compose project `amsdp`, synthetic data). *15.2* the eleven acts authorised without per-deployment approval — SSH connect, fetch and verify the published revision, fast-forward-only reconciliation, preserve host-owned material, verified database backup, rebuild and restart the affected services, deploy tested backend and frontend changes, health/readiness/API/browser/regression checks, log and restart-count inspection, documented code or image rollback, and recording the evidence. *15.3* the four classes that still need their own approval every time — database changes (migrations, DDL, reseed, reset/restore/replace, data deletion, out-of-band content changes, destructive tests against a protected database), live/demo business records (organizations, branches, staff, doctors, patients, appointments, schedules, queues, the Uttara retirement — **and explicitly not D-PICK-1's `PATCH` for `907face5-2ae0-4e26-9830-81773292ecfb`**), credentials and environment, and destructive or infrastructure operations. *15.4* the six mandatory safeguards A–F, including "if backup verification fails, do not deploy" and "a routine deployment must never silently run a migration or a seed". *15.5* precedence: §15 authorises deployment and not data change, §13 and its §13.5 safeguards are unchanged, §14 still governs publication, §3 still governs secrets, and `.clinerules` stays authoritative over the runbook.

**Three pointer edits, kept minimal and visible.** The §4 routing row for *Docker, deployment, ports, infrastructure* now names §15 beside §13; §10's document index gains a line pairing §15 with runbook Amendment A-2; and §14.3's "publication only" list is amended rather than rewritten — the phrase *"Ubuntu deployment or service recreation"* is quoted as having been on that list and flagged as having left it on 2026-12-06, so the earlier rule remains readable as the record it was.

**What the runbook now carries (§14, Amendment A-2, subsections 14.1–14.9).** The same authority as an operating procedure: the two ends and why code travels through Git; the Windows-side preconditions (clean tree, `hackathon-mvp`, local HEAD equal to the remote SHA, tests already run); fast-forward-only reconciliation on the host with the four stop conditions and the three known host-only paths, re-inspected rather than assumed; the backup sequence — identity by `current_database()`, `_tools/pg_backup.sh`, a verified archive, size and SHA-256 recorded, a copy kept outside the working tree; targeted rebuild with the affected services named and the pre-deployment images tagged; the verification set (deployed SHA, health and readiness probes on 8110–8117 and 3100, restart counts, logs, `alembic_version` unchanged, business-record counts unchanged) and the evidence it must record; rollback by kept image tag or by a published `git revert`, never by a database restore; the list of acts that still need approval; and a closing statement that §1–§13 and Amendment A-1 are unchanged. It duplicates no `.clinerules` text it does not need, and says plainly that **nothing in it was executed to write it** — every command is procedure, not evidence.


**What it settles, and what it does not.** Routine development deployment is no longer a permission that has to be asked for in each conversation: it is written in the persistent agent rules, bounded by the six safeguards, and separated cleanly from the acts that still require a decision (migration, seed, reset, business-record change, credential change, infrastructure change). It changes no behaviour on the Ubuntu host — the host was not contacted while writing it, still runs the revision it ran before, and its tracked and untracked state is exactly as it was. It does not approve D-PICK-1, does not touch `907face5-…`, does not alter `.env`, credentials, SSH configuration, compose files, volumes or any database, and it does not deploy anything; the first deployment that uses this authority is a separate work package which must produce its own evidence under `.clinerules` §7.

**Publication.** One documentation commit on `hackathon-mvp` carrying these four files — **`5a28f1358d13a0ba952b253ba1f63ba242af6ecb`** (`5a28f13`, **4 files, +274 / −2**) — pushed `fd87b7a..5a28f13` to `origin/hackathon-mvp`, with `git rev-parse HEAD` equal to `git ls-remote origin hackathon-mvp` and a clean tree afterwards. By the §93 precedent a commit cannot cite its own SHA, so this sentence was added by the follow-up commit that carries it; register §96 records the same SHA and the per-file statistics.



### Revision 143 — 2026-12-06 (first deployment under the §15 standing authority: D-PICK-2/3/4, O-DPICK1-1 and O-DPICK1-1b deployed to Ubuntu and live-verified)

**Authority.** The Product Owner's *"First Authorised Ubuntu Deployment"* task of 2026-12-06, executed under
`.clinerules` **§15** (permission) and runbook **Amendment A-2 §14** (procedure). Deployment of already published
and tested code was authorised without per-deployment approval; **no §15.3 boundary was crossed**, so no approval
was requested for one. Published source of record `55dd0cd` (`55dd0cdaa1237d82d2c77e843a0bf4092438ca23`).

**One new document registered**, none moved, renamed or deleted — so **no migration-manifest entry is required**
(`.clinerules` §11). The filename was checked against `docs/deployment/` before writing; **no collision**:

| File | Bytes | Read when | Flags |
|---|---:|---|---|
| `deployment/AMSDP_D_PICK_2_3_4_Deployment_and_Live_Verification_Record_V1.0.md` | 26,503 | **Before any further deployment to the Ubuntu host, before re-verifying D-PICK-2/3/4 or the two audit-snapshot fixes in place, and before deciding D-PICK-1** — it records the first deployment made under §15: the exact source and transport (git bundle, because the host has no GitHub key), the verified backup and its SHA-256, why only `organization` and `frontend` were rebuilt (and why the `common/` heuristic was not applied), the pre/post image IDs and restart counts, the twelve unchanged business counts with **zero** audit delta, the browser evidence for D-PICK-3 and D-PICK-4, the D-PICK-2 **85 passed** result, the byte-identical container/source hashes, the three probe assertions that were wrong and were corrected, and the open data observation that Head Office has no doctors or chambers | **365 lines** (§21 added by the follow-up commit; 357 at `a9fb7d4`) · deployed `55dd0cd` · backup `amsdp_amsdp_20261206-140703.sql.gz` 1,803,053 B · `alembic_version` `d1a4c7e92b38` unchanged · `audit_events` 21,040 → 21,040 · **nothing ACCEPTED** |

**Files updated by this revision.** `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (**§97**) and this
index, plus the new record above. The register is now **725,510 B / 7,690 lines** (725,272 B / 7,687 at
`a9fb7d4`; the follow-up commit added the publication SHA to §97).

**What was actually executed, one line each.** Source verified (clean tree, `55dd0cd` local = remote); host
inspected and preserved (`8384ef6`, three owner paths hashed before **and** after — all five digests identical);
bundle created and verified **requiring `8384ef6`**, SHA-256 matched on both ends, then fast-forwarded
(`26 files, +4565 / −82`); backup taken with `current_database()` proved to be `amsdp`, `gzip -t` **OK**,
SHA-256 `f66f8ef8…cbe02`, kept outside the working tree; two services rebuilt and recreated (`organization`
`a918af74069e` → `d61e3ee399dc`, `frontend` `e9dee56adedd` → `c72b2a679d57`) with pre-deployment tags kept; the
eight other services and `db` untouched; every service healthy, restart counts 0, logs clean; checks run for
D-PICK-2, D-PICK-3, D-PICK-4 and the repository's own read-only probe (**PASSED**).

**What it settles.** The §15 authority is now demonstrated end to end on real infrastructure, and "does a routine
deployment leave the data alone?" is a measurement rather than an assurance: twelve table counts and `audit_events`
are identical before and after, `alembic_version` did not move, and no migration or seed ran. It also settles which
images a diff touches: the `common/` rebuild heuristic is not automatically correct, and the reasoning that
discharges it is written down rather than assumed.

**What it does not do.** It deploys nothing further, migrates nothing, seeds nothing, resets and restores nothing,
changes no `.env`, credential, SSH, firewall or network setting, writes no business record and performs no volume
or destructive Docker operation. **D-PICK-1 was not performed**: branch
`907face5-2ae0-4e26-9830-81773292ecfb` remains present, `active` and unchanged, and its emptiness is what produced
the D-PICK-3 evidence — the retirement decision is still the owner's. O-DPICK1-1/1b's own test modules remain
**unexecuted** here because they need the dedicated test database that does not exist; their published results
stand, and the deployment proves the fixed code is what the container serves. **Nothing is ACCEPTED.**

**Recorded deviations.** The brief cited the runbook under `docs/deployment/`; it lives in `docs/implementation/`
and the tree was followed. Browser verification ran on the host (Chromium) rather than from Windows, where
Playwright is not installed. The bundle route was used because the host cannot authenticate to GitHub. Three
assertions in my own probe were wrong and were corrected against the documented design — a receptionist's access
to the org branch catalogue, the legitimate seeding of `amsdp_branch` by `AppShell`, and the false premise that
Head Office is populated. In each case the product was right and the probe was wrong.

**Publication.** One commit on `hackathon-mvp` carrying the new record, register §97 and this revision, staged by
explicit path and never `git add -A`: **`a9fb7d42baf65ec3f23cbccd116ea41ed369aebc`** (`a9fb7d4`, **3 files,
+439 / −0**), pushed `55dd0cd..a9fb7d4` to `origin/hackathon-mvp` with `git rev-parse HEAD` equal to
`git ls-remote origin hackathon-mvp` and a clean tree afterwards. This paragraph was added by the follow-up commit
that carries it (§93 precedent).

### Revision 144 — 2026-12-06 (D-PICK-1 executed: the duplicate `Uttara Branch` retired on the Ubuntu demo stack, with inactive-branch behaviour made correct everywhere)

**Authority.** The Product Owner's explicit authorisation of 2026-12-06 to retire **one** branch
(`907face5-2ae0-4e26-9830-81773292ecfb`) through the supported application operation, with the code, tests,
documentation, publication, deployment and verification required to make it correct and safe. Publication under
`.clinerules` **§14**; deployment under the **§15** standing authority, runbook **Amendment A-2 §14** as procedure;
**§13** unchanged for every database act. This is exactly the item §15.3 fences off, so it proceeded on its own
authorisation and crossed no other §15.3 boundary. **No deletion was authorised and none occurred.**

**One new document registered**, none moved, renamed or deleted — so **no migration-manifest entry is required**
(§11). The filename was checked against `docs/deployment/` before writing; **no collision**:

| File | Bytes | Read when | Flags |
|---|---:|---|---|
| `deployment/AMSDP_D_PICK_1_Branch_Retirement_Deployment_and_Verification_Record_V1.0.md` | 31,057 | **Before reactivating, deleting or re-examining branch `907face5-…`, before changing inactive-branch behaviour again, and before any deployment that touches `backend/common/branch_scope.py` or `operating_branch.py`** — it records the retirement of the duplicate Uttara branch: the authorisation and its exact limits, the target and legitimate branches by UUID, the re-measured dependency inventory, the implementation with a reason per file, the tests and the `76f3e95` baseline comparison that proves the 73 failures pre-existing, the publication and deployment evidence, the single business-data change with its truthful audit row, `14/14` live API and `14/14` browser checks, before/after counts with a **fully itemised six-row audit delta**, the untouched legitimate branch, the deviations, and what is and is not claimed | **526 lines** · deployed `1eeeed9` · backup `amsdp_amsdp_20261206-182810.sql.gz` 1,808,252 B · `alembic_version` `d1a4c7e92b38` unchanged · `audit_events` 21,093 → 21,099, every row attributed · **nothing ACCEPTED** |

**Files updated by this revision.** `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (**§98**) and this index,
plus the new record above.

**What was actually executed, one line each.** Source verified (`1eeeed9`, clean tree, published); host inspected
and preserved (`55dd0cd`, three owner-only untracked paths re-checked, all hashes unchanged); bundle fetched and
**fast-forwarded**; backup taken with `current_database()` proved to be `amsdp`, `gzip -t` **OK**; six services
rebuilt (`organization identity appointment queuing scheduling frontend`), `db` and three unaffected services left
alone; **read-only pre-check on the new code** before the retirement (`?status=retired` already `422`); the branch
inactivated by `PATCH` with `{"status": "inactive"}` → **200**, one `branch.updated` reading `active → inactive`;
then `10/10` healthy with restart count `0`, `alembic_version` unchanged, twelve business counts unchanged, and the
six-row audit delta enumerated row by row.

**What it settles.** Whether `inactive` means anything at all is no longer a matter of intent: the filter, the
permitted set, the selection refusal and the write guard are server-side, and the live stack was observed refusing
a bad filter (`422`), refusing selection of the retired branch (`404`), and offering **one** `Uttara Branch` in
both pickers while the branch carrying the data stayed `active` with its 2 / 14 / 244 references intact. It also
settles the retirement question the §97 record left open — the branch that the D-PICK-3 empty-state evidence rested
on has now been retired, and D-PICK-3's empty state was re-verified afterwards because of it.

**What it does not do.** It reactivates nothing, deletes nothing, migrates nothing, seeds nothing, resets and
restores nothing, changes no `.env`, credential, SSH, firewall or network setting, and writes no business record
beyond the one authorised status change and its audit row. `O-DPICK1-4` (the picker shows the name only, not the
code) stays **open** — its danger removed rather than its cause. `O-DPICK1-2`, P10, D-8, O-MP33-6, O-DRW03-1, Q-3
and Q-5 are untouched. **Nothing is ACCEPTED.**

**Recorded deviations.** The runbook is in `docs/implementation/`, not `docs/deployment/` as the task text said, and
the tree was followed. `doctor`, `patient` and `audit` were not rebuilt although `backend/common/` changed — the new
modules have no runtime importer there, and the residual (an inert older copy of `common/` in three images) is
recorded rather than glossed. Two figures assumed earlier were wrong and were corrected against the database, and two
of the new module's assertions were wrong on first run and were fixed in the test rather than by relaxing the
append-only ledger. A CRLF-poisoned `.sh` was rewritten with LF endings and re-run; its malformed output is not
quoted as evidence.

**Publication.** One commit on `hackathon-mvp` carrying the new record, register §98 and this revision, staged by explicit path and never `git add -A`: **`0d6c3c824a472d1c4ddb5b1474eb82bf7361e12d`** (`0d6c3c8`, **3 files, +592 / −0**). This paragraph was added by the follow-up commit that carries it (§93 precedent: a commit cannot cite its own SHA).


### Revision 145 — 2026-12-06 (O-DPICK1-4 deployed and live-verified: every branch picker renders `Name · CODE`)

**Authority.** Work package **O-DPICK1-4**, the item Revision 144 left open (*"its danger removed rather than its
cause"*). Publication under `.clinerules` **§14**; deployment under the **§15** standing authority, runbook
**Amendment A-2 §14** as procedure. **No §15.3 approval was needed or sought:** the change is frontend display
only — no database content, no migration, no seed, no `.env` or credential, no destructive Docker or Git act, and
no live business record touched.

**One new document registered**, none moved, renamed or deleted — so **no migration-manifest entry is required**
(§11). The filename was checked against `docs/deployment/` before writing; **no collision**:

| File | Bytes | Read when | Flags |
|---|---:|---|---|
| `deployment/AMSDP_O_DPICK1_4_Deployment_and_Live_Verification_Record_V1.0.md` | 23,212 | **Before changing how a branch is labelled anywhere, before removing the code from a branch picker, before deciding whether an `inactive` branch may be assigned as a staff scope, and before any further `frontend`-only deployment to the Ubuntu host** — it records one label computed in one place (`branchLabel`), the twelve surfaces that now use it, the display-only boundary (option `value` stays the id; the server still decides the set), the 17 container-executed assertions proving the image carries the change, the hash-identical tree/container comparison, the SWC-escaped bundle scan (`\u00b7`, `\xB7`, `\xB7`), the 39-check browser run on the live stack including the two `Uttara Branch` rows now distinguishable, the zero-write deploy window, and the two safeguards that were thinner than §15.4 asks | **362 lines** · deployed `e4c4796` · image `073d6f72…` tagged `odpick14` · `alembic_version` `d1a4c7e92b38` unchanged · `audit_events` 21,099 → 21,099 (**0** writes in the window) · **nothing ACCEPTED** |

**Files updated by this revision.** `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` (**§99**) and this
index, plus the new record above.

**What was actually executed, one line each.** Source verified (`e4c4796`, clean tree, published); host
fast-forwarded `1eeeed9` → `e4c4796` via an explicit **anonymous** HTTPS fetch (the host still has no GitHub key —
no credential used or exposed); three owner-only untracked paths preserved and re-checked; **`frontend` alone**
rebuilt and recreated, so `db` and the other nine services kept their uptimes; `10/10` healthy with restart count
`0`; six pages served `200`; `alembic_version` unchanged; eight business counts unchanged and **0** rows written
in the deploy window; the new test module run **inside the container** (17/17); the label found in 18 page chunks,
four shared chunks and ten server-rendered pages; `39` browser checks passed against the live stack.

**What it settles.** The ambiguity that made a branch picker dangerous is now *visible* rather than latent: the two
branches both named `Uttara Branch` read `Uttara Branch · BR_UPH-003` and `Uttara Branch · BR-UPH-003` on live
data, one character apart. And D-PICK-1's guarantee survived it — the retired branch is still **absent** from the
operational pickers (5 offered), so the picker never offers a branch the server will refuse.

**What it does not do.** It reactivates nothing, retires nothing further, deletes nothing, migrates nothing, seeds
nothing, resets and restores nothing, changes no `.env`, credential, SSH, firewall or network setting, and writes
no business record. **O-DPICK1-5** (whether an `inactive` branch may be assigned as a staff scope — the catalogue-
driven *New staff* control still offers the retired branch) is **proposed, not authorised**. `O-DPICK1-2`, P10,
D-8, O-MP33-6, O-DRW03-1, Q-3 and Q-5 are untouched. **Nothing is ACCEPTED.**

**Recorded deviations.** No *fresh* pre-deployment backup was taken — the verified archive is the §97 one, and
§15.4 C says "create the backup … before the deployment"; it was low-risk because the diff is `frontend/`-only and
the window is proven zero-write, and the next deployment must not repeat it. No `pre-e4c4796` image tag was made,
so rollback routes through a rebuild from `1eeeed9`. Three probe expectations of mine were wrong and were corrected
**against the app**: the staff branch controls live in the *New staff* dialog rather than in `main`, `/login` is not
a route (sign-in is `/`), and SWC escapes the middle dot so the bundle scan had to search the escaped forms. The
staff doctor-assignment editor was not opened live (tests cover it, not a browser observation), the browser ran on
the host because Windows has no Playwright, and no CI ran.

**Publication.** One commit on `hackathon-mvp` carrying the new record, register §99 and this revision, staged by
explicit path and never `git add -A`: **`63c1fc553b34ae49c929b3df8677e71e14496f77`** (`63c1fc5`, **3 files,
+434 / −0**), pushed and verified against `origin/hackathon-mvp`. This paragraph was added by the follow-up
commit that carries it (§93 precedent: a commit cannot cite its own SHA).


### Revision 146 — 2026-12-06 (O-DRW03-1 opened as a written decision brief: must a branch switch state a reason?)

**Authority.** The open item **O-DRW03-1**, carried through register §93 → §99 as *"a branch switch carries a
reason"* and recorded in the DR-WORK-03 brief §9.2 (Q-2) as the Product Owner's to answer. This revision registers
a **document only**: it answers nothing and authorises nothing. Under `.clinerules` §1 a question about business
behaviour is decided by the owner, not assumed by an agent — writing the options down, with their real costs, is
the correct act; implementing one is not.

**One new document registered**, none moved, renamed or deleted — so **no migration-manifest entry is required**
(§11). The filename was checked against `docs/decisions/` before writing; **no collision**:

| File | Bytes | Read when | Flags |
|---|---:|---|---|
| `decisions/AMSDP_O_DRW03_1_Branch_Switch_Reason_Decision_Brief_V1.0.md` | 11,908 | **Before answering O-DRW03-1, before adding any field to `BranchSwitchRequest`, and before making the branch picker a two-step dialog** — it states what the switch actually audits today (a constant `reason`, `before.branch_id`/`after.branch_id`, no row for a no-op, a `request.denied` row for a refusal), the Business Rules finding that a *scope* act changes no business record and therefore is neither required nor forbidden to carry a reason, the two audited unexplained switches to the dead branch on 2026-12-04 that make the question concrete, and four costed options — A mandatory, **B optional (recommended)**, C status quo, D categorical | **164 lines** · proposal only · **nothing ACCEPTED** · O-DRW03-1 still **open** |

**Files updated by this revision.** This index, plus the new brief. The execution register is **not** amended:
a decision brief is not a work package, and §99's O-DRW03-1 entry stays accurate as written.

**What the brief records as fact, with paths.** The endpoint's request body is `branch_id: str` alone
(`backend/identity/models.py:139-140`); the permitted set is re-validated server-side and anything outside it is the
non-disclosing **404** recorded as a denial (`backend/identity/main.py:346-356`); a successful switch writes one
`session.branch.switched` row with a **constant** `reason = "session branch switch"`
(`backend/identity/main.py:373`); a switch to the branch already active writes **no** row
(`backend/identity/main.py:366`); the frontend sends `{ branch_id }` and nothing else
(`frontend/lib/branch/context.js:155-158`, `frontend/components/AppShell.js:114`); the endpoint's own docstring
already names the gap (`backend/identity/main.py:333-334`); and **`audit_events.reason` already exists**, so no
option needs a migration (`backend/common/audit.py:29-51`).

**What it settles and what it does not.** It settles the *shape* of the question — optional versus mandatory versus
status quo, and the non-obvious finding that the Business Rules require reasons for **business-record** acts
(cancellation, overbooking, corrections, queue reordering, approvals) and say nothing about a session-scope switch.
It settles nothing about the answer. It reactivates nothing, migrates nothing, seeds nothing, changes no code, no
`.env`, no credential, no database content and no deployment. **Q-3, Q-5, O-DPICK1-2 and O-DPICK1-5 are
untouched**; **nothing is ACCEPTED**, and the brief's own §9 says so.

**Publication.** One commit on `hackathon-mvp` carrying the new brief and this revision, staged by explicit path
and never `git add -A`: **`a982008ffe634eed3ec65848c0619fd91493f752`** (**`a982008`**, **2 files, +206 / −0**),
pushed and verified against `origin/hackathon-mvp` (`2ffbd50..a982008`). Its own SHA cannot be cited inside that
commit, so this paragraph arrives by the follow-up commit that carries it (§93 precedent), exactly as Revision
145's did (**`63c1fc5`**, cited in turn by `2ffbd50`).


### Revision 147 — 2026-12-06 (O-MP33-6 evidence packaged for acceptance — and the correction that CI did run, and the published tree is red)

**Authority.** The open item **O-MP33-6** — carried since register §52 and §56 as *"the shared purge never removed an
authority row"*, graded IMPLEMENTED · TESTED · VERIFIED · **NOT ACCEPTED** since 1–2 December 2026 and named in §57.5
as **the last item between MP-33 and its acceptance decision**. This revision registers an **evidence package**:
it accepts nothing, changes no code and authorises nothing. `.clinerules` §7 makes acceptance an owner act; gathering
the evidence so that act can be taken on one document, with the gaps named, is the agent's part.

**One new document registered**, none moved, renamed or deleted — so **no migration-manifest entry is required**
(§11). The filename was checked against `docs/testing/` before writing; **no collision** (nine `.md` files held
before, ten after):

| File | Bytes | Read when | Flags |
|---|---:|---|---|
| `testing/AMSDP_O_MP33_6_Acceptance_Evidence_Package_V1.0.md` | 32,399 | **Before signing O-MP33-6, before quoting any figure for its tests, or before assuming the published tree is green** — §2 the defect and the fix read off `amsdp_test_support.py:373-375` today; §3 the three test artefacts with the three-mutation negative control (each `2 failed / 8 passed`, file restored SHA-256-identical); §4 publication and the warning that the original report's status table is stale; §5 every recorded execution, above all **CI run 82 on `a569ce2` — 1780 passed, 0 failed, 0 skipped, `1744 + 36`, the 36 naming the 10 contract and 3 PostgreSQL tests**; §6 **CI on the published tree**; §7 eight enumerated gaps; §8 the signature asked for | **440 lines** · evidence package · **nothing ACCEPTED** · proposes `O-CI-1` and an O-MP33-7 pin correction |

**The correction this revision carries, and why it is here rather than in §98/§99 of the register.** Both sections
end with *"No CI ran."* **CI did run.** Read unauthenticated from the public GitHub REST API on 2026-12-06 (~14:40Z),
runs on `hackathon-mvp`: **183** `1eeeed9` failure, **184** cancelled, **185** `96aba70` failure, **186** `e4c4796`
failure (backend step 7 `Run backend tests (destructive class)`; frontend step 6 `Run frontend tests`), **187–189**
cancelled, **190** `a457723` **failure** (watched to completion, on a documentation-only commit), **191** `2512bae`
in progress when read. Annotations for run 186: **`pytest failures (73)`**, `pytest reasons (40)`,
exit code 1. Those 73 are **measured pre-existing** — §98 records 1,412 passed / 73 failed on `1eeeed9` against
1,397 passed / the same 73 on a clean `76f3e95` — so this is a long-standing red tree that the *"No CI ran"* wording
concealed, not a regression from 6 December. The two register sections are **not edited** (append-only; §11); the
correction is register **§100** and this revision.

**Why the red does not touch O-MP33-6, and how that was checked rather than assumed.** The failing tests named in the
annotations belong to seven modules, none of them a purge module; a regex over the complete annotation text returns
**0** occurrences of `purge_org` and **0** of `test_purge`; and `test_purge_org_contract.py` was **re-executed green on
this tree today — 10 passed in 0.04 s**, against a target (`127.0.0.1:1`) that cannot answer, so no database could
have been touched. One of the 73 was reproduced locally and diagnosed: `test_the_chain_has_exactly_one_head` still
pins the chain head to `c9a2f4b8d1e7` although DR-WORK-04's `d1a4c7e92b38` now sits on top of it — a stale assertion,
not a broken migration chain, and **deliberately not fixed here** because it is O-MP33-7's test to correct.

**What it settles and what it does not.** It settles where O-MP33-6's evidence is and what it proves, and it puts the
red suite on the record with its size, its pre-existing measurement and its untracked origin. It settles nothing about
acceptance: **O-MP33-6 remains NOT ACCEPTED, MP-33 remains OPEN**, and `O-CI-1` (proposed, not authorised) is the
work package that would explain the 73. No code, test, migration, seed, schema, `.env`, credential or database change;
no deployment; no container, service, volume or network act; no force-push or history rewrite. **O-DRW03-1, O-DPICK1-5,
O-DPICK1-2, Q-3, Q-5, PO-10, D-8 and P10 are untouched.**

**Publication.** One commit on `hackathon-mvp` carrying the new package, this revision and register §100, staged by
explicit path and never `git add -A`: **`2512bae5941abba6eeaf8b670de2485eee88b008`** (**`2512bae`**, **3 files,
+515 / −0**), pushed and verified against `origin/hackathon-mvp` (`a457723..2512bae`). Its own SHA could not be cited
inside that commit, so this paragraph arrives by the follow-up commit that carries it (§93 precedent), exactly as
Revisions 145 and 146 were cited in turn.

### Revision 148 — 2026-12-06 (the three O-MP33-6 PostgreSQL tests executed on today's HEAD against `amsdp_test`: 3 passed, G-1 closed)

**Authority.** Addendum A-1 of the evidence package registered by Revision 147 — specifically that package's §8 act 3,
*"one authorised destructive session on `amsdp_test` to re-run the three purge tests on today's HEAD"* — executed under
`.clinerules` §13.5, which permits destructive database-backed tests **only** against a dedicated test database, and
§12, which requires evidence to be produced rather than recalled. It accepts nothing: `.clinerules` §7 leaves acceptance
to the Product Owner, and a passing test cannot supply it.

**No document was created, moved, renamed or deleted**, so **no migration-manifest entry is required** (§11). One
existing document grew by an appended addendum and one row of this index was brought up to date:

| File | Change |
|---|---|
| `testing/AMSDP_O_MP33_6_Acceptance_Evidence_Package_V1.0.md` | **§11 Addendum A-1** appended (32,399 B / 440 lines → **48,340 B / 619 lines**); §5.4, §7 and §8 keep their wording and are superseded by the addendum where they conflict (§6.6 precedent) |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§101** records the run, its gate, its results, its side effects and what it does not close |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision, plus the evidence-package row in the `docs/testing/` table refreshed to the addendum and the new size |

**What was executed.** `python -m pytest tests/test_purge_org_assignments.py -v --tb=short -p no:cacheprovider` from
`E:\amsdp\backend` on the Windows workstation, at **`1c33c4f92770fabab72346d952d19c1668b34434`** (the published
`hackathon-mvp` HEAD), on `2026-12-06T15:09:23Z`, with `AMSDP_TEST_MODE=destructive` and the target pinned to
`postgresql://amsdp@192.168.68.108:5433/amsdp_test` (`AMSDP_TEST_CONFIRM=amsdp_test`, no password in any key). Result:
**3 passed, 0 failed, 0 skipped, 0 errored — `3 passed in 3.98s`, exit 0**, lock released. The three tests are
`test_purge_org_removes_the_doctor_assignment`, `test_the_purge_leaves_another_organizations_assignment_alone` and
`test_the_purge_keeps_the_reference_rows_the_audit_trail_needs`. No other selection was run.

**How the target was proved, not assumed — eight conditions, each from a read-only artefact.** `Test-NetConnection`
`192.168.68.108:5433` → `True`. `_tools/amsdp_test_db_env.ps1 -Verify` (never `-Migrate`) → `connected database =
amsdp_test; alembic revision = d1a4c7e92b38`, exit 0. In the test process, `common.test_safety.resolve()` →
`database = amsdp_test` with the target/confirm keys agreeing; `refuse_reserved_database("amsdp")` and `("amsdp_demo")`
both raised `TargetRefused`, `amsdp_test` was allowed. `pg_stat_activity` showed every connection on `amsdp` from
container addresses and **none** on `amsdp_test`. `common/database.py` binds the engine once at import from
`AMSDP_DATABASE_URL`, no dotenv loader exists in `backend/`, `conftest.py` sets no variable and the module under test has
no `monkeypatch`, so no fixture can redirect the connection. The deletes are keyed on `uuid4`-derived ids behind the
reserved-database list, the protected-tenant list and `verify_session_identity`, which re-reads `current_database()` on
the deleting connection — three in-connection proofs during the run. And the database itself: a single PostgreSQL server
(`postgres:16-alpine`, started `2026-12-03 09:01:21Z`, **`plpgsql` only — no `dblink`, no `postgres_fdw`**) carrying
`amsdp` 25 MB, three other test databases and **`amsdp_test` 16 MB**; **`amsdp_demo` still does not exist**.

**What the run left untouched.** No migration: `amsdp_test` and `amsdp` both stayed at `d1a4c7e92b38`. No restart: the
PostgreSQL start time and all ten container uptimes were unchanged, every container stayed `healthy`, all eight backend
health endpoints and the frontend returned `200` before and after. No write to the application database: `amsdp` rows
were **421 / 268 / 605 / 1,748 / 291 / 0 / 2,994 / 2,388 / 53 / 21,099** (organisations / branches / doctors / staff
users / assignments / grants / patients / appointments / queue entries / audit rows) before and after, identical —
**including the append-only audit trail, unchanged at 21,099**. `amsdp_test` returned to its own baseline
(167 / 245 / 325 / 471 / 50 / 0 / 445 / 112 / 13 / 6,327) because the module's teardown removed what it created. What
was written is therefore stated precisely: inserts and deletes **inside `amsdp_test` only**. `pg_stat_database` counters
are cumulative since the server started (`stats_reset` is `NULL`), so they are recorded as context, not as a measurement
of this run.

**What it settles and what it does not.** It settles **G-1**: the three PostgreSQL tests have now been executed on
today's HEAD, against a proved target, with a green result and an unchanged application. It settles nothing else. CI on
the published tree (**G-2**, **G-3**), the uncommitted negative-control harness (**G-4**), O-MP33-7's stale
migration-head pin (**G-5**) and the 72 unexplained failures (**G-7**) are untouched; **G-6** is eased, not closed —
VERIFIED no longer rests only on 2 December, but it still does not mean a green tree. **O-MP33-6 remains IMPLEMENTED ·
TESTED · VERIFIED · NOT ACCEPTED, MP-33 remains OPEN**, and `O-CI-1` remains proposed and unauthorised. No code, test,
migration, seed, schema, `.env`, credential or deployment change; nothing deployed — **the Ubuntu host stays at
`e4c4796`**; no container, service, volume or network act; no force-push or history rewrite. The eleven unrelated
public-website working paths (five modified, six untracked) were preserved and left unstaged.

**Publication.** One commit on `hackathon-mvp` carrying the package addendum, register §101 and this revision, staged by
explicit path and never `git add -A`: **`ce408de24e8ec6ab12bd605f73c9ad7b2db245fb`** (**`ce408de`**, **3 files,
+333 / −1**), pushed and verified against `origin/hackathon-mvp` (`1c33c4f..ce408de`). Its own SHA could not be cited
inside that commit, so this paragraph arrives by the follow-up commit that carries it (§93 precedent), exactly as
Revisions 145–147 and §100 did.
### Revision 149 — 2026-12-07 (P0-1 executed: the CI red diagnosed into four independent causes, and the pipeline is still red)

**Authority.** **P0-1** of `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` §2 — *the first failing step per
workflow, the signature, one root cause or several, under `docs/testing/`; read-only; done when the failure is attributable
to a named cause with a log excerpt, or the report states plainly that the logs are unavailable*. Executed under
`.clinerules` §9 (no suite run, no server started) and §12 (evidence produced, not recalled). It accepts nothing: §7 leaves
acceptance to the Product Owner, and a diagnosis cannot supply it.

**One document created**, so **no migration-manifest entry is due** (§11 — nothing was moved, renamed or deleted):

| File | Change |
|---|---|
| `testing/AMSDP_P0_1_CI_Failure_Diagnosis_V1.0.md` | **new** — 33,068 B / 452 lines; row added to the `testing/` table above |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§102** records the task, the method, the four causes, the grade of each, and the three decisions it raises (O-P0102-1…3) |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision, plus the `testing/` table row |

**What was measured, not assumed.** All **194** published runs read from the public REST API (numbers 1…194, none
missing): **29 success / 80 failure / 85 cancelled**; runs **111–194** are 84 consecutive runs with no green — **39 failures
and 45 cancellations**, not 84 defects. Twenty-four runs read job-by-job, including 121, 130, 167 and 194. The backend job
republishes its `pytest` failures as public annotations, so the backend evidence is first-hand; **the frontend job
publishes no annotation and its log needs an authenticated account** (`gh` absent, no GitHub connection active), so the
frontend's literal error text is **unobtainable** and the report says so rather than inventing it.

**The four causes, each with its grade.** (1) **Frontend, every completed run from 111** — unclosed `test()` callbacks at
`frontend/tests/doctor-scope-ui.test.mjs:94` and `:162` make 18 of 24 tests children of a finished parent; bracketed to
**`2b2b894`**, the only code commit between the last green run (110, `7501366`) and the first red one (111, `f9d5394`,
docs-only). Onset **CONFIRMED**, mechanism **INFERRED** — and it is the **same defect and same runtime split** this index
recorded in Revisions behind `4b3cf73` (Node 22 cancels, Node 24 finishes). (2) **Backend 167–194, 72 of the 73** — booking
refused: `backend/appointment/main.py:1099–1101` scopes the patient lookup by `auth.organization_id` and returns
**`422 patient not found`**; seen as `assert 422 == 201`, as `{'detail': 'patient not found'}`, and through the
`KeyError: 'appointment_id' / 'queue_entry_id' / 'room_name'` cascade. Site **CONFIRMED**, trigger **UNKNOWN**. (3)
**Backend 167–194, one test** — `test_the_chain_has_exactly_one_head` pins the head to its own migration while the chain's
head is `d1a4c7e92b38`: **unsatisfiable by construction**, the F-4 family / P0-2, with O-MP33-7's stale pin. **CONFIRMED**.
(4) **45 of the 84** — `concurrency.cancel-in-progress: true` (`ci.yml:23–25`) let the register push cancel the code run;
**runs 131–166 were all cancelled**, which is why cause 2's trigger cannot be isolated from CI evidence at all.
**CONFIRMED**. A fifth, historical cause — the dashboard test from **`28af6ad`** (`a completed entry has left the queue`,
the only backend failure in runs 121–130) — is **SUPERSEDED**: absent from the current 73, never observed passing again.
The 73-failure count is corroborated by two independent artefacts (the run-194 annotation set and audit finding F-2).

**Why cause 2 is isolated no further.** Last completed backend verdict before the change: run **130** (`dc34ddf`,
2026-12-03 13:12, one failure). First completed backend verdict after it: run **167** (`a6a863c`, 2026-12-05 08:17,
already the full 73). Every run between them was cancelled, so **no completed run exists inside the window**; six code
commits touch the affected modules (`4248d5e`, `5a91f37`, `67b6aeb`, `b85f730`, `28fa90d`, `1deebd3`) and **`1deebd3` is
the only one that also touches the failing test modules**. The report names all six and **picks none**: isolation is
**P0-3**, which is **gated by D-2**. The patient-lookup line itself is unchanged since `1448612`, so the defect is in what
feeds it, not in the line.

**A governance finding raised, not acted on — and it concerns this index.** The plan that defines P0-1 and the audit that
records F-1…F-4 exist **only in the Windows working tree**: `git log --all` has no commit for either and neither is in
`origin/hackathon-mvp` (`git cat-file` → *"exists on disk, but not in 'origin/hackathon-mvp'"*). The programme is
therefore running against an **unpublished plan**, and a reader of the repository cannot see either document. Both were
**preserved and unstaged**; publishing them is **O-P0102-1**, a Product Owner decision. Two further decisions are raised
and **not pre-approved**: **O-P0102-2** (`cancel-in-progress: true` — remove or scope it so a code push is not cancelled
by the register push after it) and **O-P0102-3** (give the frontend job an annotation step like the backend's, so a
frontend failure is diagnosable without an account). Neither is a CI decision this revision may take; `O-CI-1` is **not
revived** by it either.

**Counts.** `docs/` `.md` (filesystem) **272 → 273**; `testing/` **10 → 11**; Git-tracked `.md` under `docs/` **268**,
because four stand untracked — this new report (published by the commit this revision rides on, leaving three) plus the
plan, the audit and `implementation/AMSDP_PUBLIC_WEBSITE_IMPLEMENTATION_REPORT.md` (owner's public-website work,
preserved and unstaged). The **270** recorded in Revision 148 reconciles as *270 then, plus the plan and the audit created
untracked since, plus this report*.

**Grade.** The diagnosis is **IMPLEMENTED** (it exists and is reachable) and **NOT TESTED** (no test, suite, job or
service was executed or re-triggered) and **NOT ACCEPTED**. Its findings carry their own grades — **CONFIRMED**
(read directly from the pipeline, the tree or `git`), **INFERRED** (the frontend mechanism), **UNKNOWN** (cause 2's
trigger) — and **CI is not fixed, not green, and not claimed to be closer to green**. **F-1 stays OPEN**; F-2 is
confirmed and reused; F-3 / P0-5, F-4 / P0-2 and P0-3 are open, the last gated by D-2. No code, test, workflow, migration,
seed, schema, `.env`, credential or deployment change; no database opened; nothing deployed; no force-push or history
rewrite.

**Publication.** This revision, the new report and register §102 were staged by explicit path — never `git add -A` — and
published together on `hackathon-mvp`. The commit's own SHA cannot be cited inside it, so it is named by the follow-up
commit that carries it (§93 precedent, as Revisions 145–148 and §100–§101 did): **`42ec51a`**
(`42ec51a274f4c00b4bca74c917dc5115e7cafc3b`), pushed `4ff453b..42ec51a` and confirmed on the remote.

### Revision 150 — 2026-12-07 (P0-2 executed, retargeted: the unsatisfiable migration-head pin is corrected and its module is green)

**Authority.** **P0-2** of `docs/plan/AMSDP_Remaining_Work_Implementation_Plan_V1.0.md` §2, **retargeted under an explicit
Product Owner instruction (Option A)** after the order's own §3 clause — *stop and report a graph discrepancy, do not
invent expected revision identifiers* — fired. Executed under `.clinerules` §9 (no server, no suite beyond the one module,
no database), §13.5 (no database act) and §14 (publication). It accepts nothing: §7 leaves acceptance to the Product
Owner, and a green module cannot supply it.

**One document created**, so **no migration-manifest entry is due** (§11 — nothing was moved, renamed or deleted):

| File | Change |
|---|---|
| `testing/AMSDP_P0_2_Migration_Head_Test_Correction_V1.0.md` | **new** — 24,242 B / 355 lines; row added to the `testing/` table above |
| `backend/tests/test_announcement_delivery_reference_contract.py` | **the correction** — 26 insertions, 3 deletions, 245 → 268 lines; **no test added, removed, renamed or skipped** (17 collected before and after) |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§103** records the task, the three falsified premises, the real defect, the change, the executed evidence and the three decisions it raises (O-P02-1…3) |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision, plus the `testing/` table row |

**What the tree said, before any edit — the premise failed three times.** (1) `backend/alembic/tests/test_migrations.py`
**does not exist and never has**: no such directory, `git ls-files backend/alembic` lists only `README`, `env.py`,
`script.py.mako` and 23 version modules, and `git log --all -- <path>` is empty. (2) **No tracked Python contains
`len(revs)`** — `git grep -n 'len(revs)' -- '*.py'` is empty; the string occurs only in the two untracked owner documents.
(3) The chain has **exactly one head, `d1a4c7e92b38`**, not two — 23 revisions, no duplicate ids, no dangling parent —
agreed by an AST parse of every module **and** by Alembic's own `ScriptDirectory.from_config(...).get_heads()`. The
`b8e4c1a7d930` the audit calls a head is **two revisions behind** `c9a2f4b8d1e7`, an ancestor of the head. **No merge
revision was needed; none was made.**

**The real defect — a stale pin, in a different file, with different semantics.**
`backend/tests/test_announcement_delivery_reference_contract.py:140` asserted
`heads == {MIGRATION_PATH.stem.split("_")[0]}`: *this file's own migration is the head*. True when written (`fbf0ff5`,
2026-12-01); permanently false since **`67b6aeb`** (DR-WORK-04, 2026-12-04) chained `d1a4c7e92b38` on top of it. It pins
**file identity**, not a count — the same signature as O-MP33-7, not the same defect as the audit describes. And
`67b6aeb` is not an ancestor of `f9d5394` (run 111) or `7501366` (run 110), so the pin did **not** cause the 84-run
streak: Revision 149's four independent causes stand.

**The change, and the evidence it works.** `EXPECTED_HEADS = {"d1a4c7e92b38"}` — the repository's current head set —
compared with strict equality, a failure message that tells the next person what to do, and a second assertion
(`parents <= revisions`) that catches a **hole in the middle** of the chain, which no head-set comparison can see.
Executed, not asserted: the module under pytest → **17 passed, exit 0** (previously `1 failed, 16 passed`) against an
**unreserved** DSN on `127.0.0.1:5433`, a port where **nothing listens on Windows** — so the pass is itself the proof the
module needs no database; a direct call bypassing pytest → PASSED, 23 modules, `observed heads = ['d1a4c7e92b38']`, no
dangling parent; `py_compile` exit 0. **Two declared negative controls**: the pin widened to three heads → `1 failed,
16 passed`, exit 1, failing on that assertion and naming both sets; the root revision loaded with
`down_revision='ghost0000000'` **in memory only**, no file touched → `AssertionError: down_revision names a revision with
no file: ['ghost0000000']` while the head set stayed unchanged. Restoration is proved byte-for-byte — SHA-256
`BFB94157…98B9` before the control and after the restore, `--numstat` again `26 3`, control marker **0** occurrences,
re-run **17 passed**. `git status --porcelain -- backend/alembic` is **empty**.

**Grade, and what is not claimed.** **IMPLEMENTED** and **TESTED**; **VERIFIED only in part** — the pytest run, the
direct call and Alembic's own heads agree, but **no CI run has seen this commit** (**O-P02-1**). **NOT ACCEPTED.** The
defect **F-4** names is corrected; **F-4's description remains wrong on all three counts** and is not rewritten, because
the audit and the plan are owner-controlled and untracked (**O-P02-2**, alongside **O-P0102-1**). **F-1 stays OPEN** —
72 other backend failures and the frontend cause remain, and **CI is not fixed, not green, and not claimed to be closer
to green**. No migration, application, workflow, `.env`, credential, seed, schema or deployment change; no database
opened; no service touched; **no CI run triggered**; no force-push or history rewrite; owner material preserved and
unstaged.

**Counts.** `docs/` `.md` (filesystem) **273 → 274**; `testing/` **11 → 12**; Git-tracked `.md` under `docs/`
**270 → 271** on publication, leaving the three untracked `.md` documents that belong to the owner's programme (the plan,
the audit, the public-website report).

**Publication.** This revision, the correction and register §103 were staged by explicit path — never `git add -A` — and
published together on `hackathon-mvp` as **`a86d882`** (`a86d882dad4c8913bd5235e9be4461d3cab94269`) — four files,
**534 insertions, 3 deletions**, pushed `89c60e0..a86d882` and confirmed on the remote (`git ls-remote`; `--left-right
--count` = `0 0`). Its own SHA could not be cited inside that commit, so this sentence arrives by the follow-up commit
that carries it (§93 precedent, as Revisions 145–149 and §100–§102 did).

### Revision 151 — 2026-12-07 (P3-2 / A-6 built: the queue terminal speaks a *published* voice pack, and the tracking page gains a real language control)

**Authority.** **P3-2 / A-6** — the two frontend wiring defects the W3 record left standing: the published pack was
"real but not audible", and the account-free tracking page had no way to change its language. Executed under
`.clinerules` §2 (routing — frontend and announcement rows), §3 (non-negotiables), §7 (evidence standard), §9 (no
server, no database, no destructive Git), §11/§12 (documentation) and §14 (publication). It accepts nothing.

**One document created**, so **no migration-manifest entry is due** (§11 — nothing was moved, renamed or deleted):

| File | Change |
|---|---|
| `implementation/AMSDP_P3_2_A6_Published_Voice_Pack_and_Track_Language_Implementation_Report_V1.0.md` | **new** — 21,946 B / 258 lines; row added to the `implementation/` table above |
| `frontend/lib/announcements/published-pack.js` | **new** — 15,101 B / 343 lines: the terminal-side consumer that did not exist |
| `frontend/components/queue/QueueAnnouncements.js` | **+98 / −14** (327 lines): the panel asks for the published pack, falls back to the built-in catalogue, and says which pack is in force |
| `frontend/pages/track/[token].js` | **+37 / −7** (197 lines): the language control, on the card, on all three states, through the shared `getLocale()` / `setLocale()` |
| `frontend/lib/i18n.js` | **+4**: `announcePackInForce`, `pqtLangSwitch`, `pqtLangSwitchLabel`, both languages |
| `frontend/styles/global.css` | **+4**: `.pqt-head`; the print-hide of `.dqds-lang` already existed (135–140) and was reused, not re-added |
| `frontend/tests/queue-announcement-published-pack.test.mjs` | **new** — 21,924 B / 477 lines, 22 tests, no React, no network, no audio |
| `frontend/tests/queue-announcement-voice-packs.test.mjs` | **+6 / −1**: the W3 seam test now pins the panel's *real* call shape (the loader, and the built-in fallback through the same resolver) |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§104** records the task, the contract it was built on, the executed evidence and the five open items |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision, plus the `implementation/` table row |

**What was built, in one line each.** A resolver step that reads the organisation's configuration, takes the
server's own `resolved` answer for "which pack is in force", fetches that pack's manifest and its audio through the
caller's bearer, holds the bytes as `blob:` object URLs keyed by the exact `src` the existing player computes, and
returns the built-in catalogue with a reason for **every** refusal. A panel that asks for it only when the caller
holds `org.read`, installs the result into the player it already had, releases the object URLs on unmount or on a
late response, and shows the pack id in force. A tracking page whose language switch writes through the one i18n
mechanism, so the choice persists and the rest of the tab follows it.

**Executed evidence — run on this workstation, from `frontend/`, and observed.** `node --test
tests/queue-announcement-published-pack.test.mjs` → **22 tests, 22 pass, 0 fail**. The seven announcement/i18n
modules together → **95 tests, 94 pass, 0 fail, 1 skipped** (the pre-existing `next/dist/build/swc` JSX-compile
skip). `npm test` (whole tree) → **963 tests, 961 pass, 0 fail, 0 cancelled, 2 skipped**. `npx next build` →
**exit 0**, `Compiled successfully`, `/queue` **21.5 kB** (178 kB first load), `/track/[token]` **1.67 kB** (120 kB
first load). No pre-existing test changed verdict, and none was deleted, skipped or loosened.

**A finding raised, not taken (O-P3A6-1).** `GET /api/v1/orgs/{org_id}/announcement-config` requires `org.read`,
which only `super_admin` and `org_admin` hold, while the pack *audio* needs only `queue.view`. The two roles that
actually operate the queue desk therefore hear the **built-in** catalogue, correctly and silently
(`no_config_permission`), until the Product Owner chooses between widening the read, adding a narrow
"which pack is in force" route, or accepting the behaviour. **No permission matrix, route guard or role constant was
changed.**

**Grade, and what is not claimed.** **IMPLEMENTED** and **TESTED**; **NOT VERIFIED** — no browser run, no
authenticated session, no published pack on the host, no audio heard, so nothing here rests on a second independent
artefact (**O-P3A6-2**). **NOT ACCEPTED.** No backend change, no migration, no seed, no audit write, no database
act, no deployment, no new dependency, no change to the player, the W2 claim/report path or any audio asset. The
owner's uncommitted public-website material was **preserved, unmodified and unstaged**.

**Counts.** `docs/` `.md` (filesystem) **274 → 275**; `implementation/` **124 → 125**; Git-tracked `.md` under
`docs/` **271 → 272** on publication, leaving the three untracked `.md` documents that belong to the owner's
programme (the plan, the audit, the public-website report).

**Publication.** Part of the same work package as register **§104**; the file lists are recorded there, and the
commits are **`d670457`** (the `frontend/` code, tests and styles — 7 files, +969/−22) and **`c35c53f`** (this
revision's row, Revision 151 and the report — 3 files, +394/−0), fast-forwarded to `origin/hackathon-mvp` as
`4be1f27..c35c53f` and confirmed by `git ls-remote origin hackathon-mvp` = `c35c53f6751d285634acbd3b50138eb89d1d7cfc`.
Those SHA values arrive by the follow-up commit that carries them, because a commit cannot cite its own SHA
(§93 precedent).

### Revision 152 — 2026-12-07 (O-P3A6-1 answered with Option B: a `queue.view`-gated published-pack read, and a fallback that stops calling a live tenant missing)

**Authority.** **O-P3A6-1**, the finding Revision 151 and register §104 *raised and did not take*, answered by the
Product Owner's choice of **Option B** — a narrow read route rather than widening `org.read`. Executed under
`.clinerules` §1 (precedence: the owner's decision over generic convention), §4 (backend-security and RBAC rows),
§3 (non-negotiables), §6 (compliance reporting), §7 (evidence standard), §9 (execution boundaries), §11/§12
(documentation) and §14 (publication). **It accepts nothing.**

**One document created**, so **no migration-manifest entry is due** (§11 — nothing was moved, renamed or deleted):

| File | Change |
|---|---|
| `implementation/AMSDP_P3A6_1_Queue_Pack_Read_and_Fallback_Diagnostics_Implementation_Report_V1.0.md` | **new** — 14,756 B / 209 lines; row added to the `implementation/` table above |
| `backend/organization/announcement_config.py` | **+94**: `PACK_SELECTION_CAPABILITY = "queue.view"`, `PACK_SELECTION_FIELDS`, `resolved_pack_selection(...)`, `GET /api/v1/orgs/{org_id}/announcement-pack` |
| `backend/organization/tests/test_announcement_pack_read.py` | **new** — 408 lines, 18 database-free tests |
| `frontend/lib/announcements/published-pack.js` | narrow path (`announcementPackPath`), server-resolved selection, the new `no_request` reason and a `status` on every descriptor |
| `frontend/components/queue/QueueAnnouncements.js` | **+66 / −14**: the `can('org.read')` pre-gate removed, the truthful default reason, `data-pack-reason` / `data-pack-source` |
| `frontend/tests/queue-announcement-pack-read.test.mjs`, `tests/queue-announcement-published-pack.test.mjs` | new and updated suites for the corrected contract |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§105** records the task, the executed evidence, the grading and the open items |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision, plus the `implementation/` table row |

**What changed, and — more importantly — what did not.** A queue terminal can now learn *which* published pack is
in force with the capability it already holds for the pack's audio, and the descriptor stops calling a live tenant
missing. The projection that makes that safe is **server-side** (`resolved_pack_selection`), not a client-side
discard. **No** change to `backend/common/permissions.py`, `frontend/lib/auth.js`, any migration, seed, `.env`,
compose file or deployment artefact; no second tenant column; no audit rewrite.

**Executed evidence.** Backend `68 passed` (module alone `18 passed`) and `50` voice-configuration checks; frontend
announcement suites `50 tests / 49 pass / 0 fail / 1 skipped`; whole `npm test` `977 / 975 / 0 / 2 skipped`; build
`exit 0`. PostgreSQL-backed pack API tests remain **unexecuted** — the module create-and-purges and there is still no
approved dedicated test database (§13.5) — so they are reported as unexecuted, never as passing.

**Grade, and what is not claimed.** **IMPLEMENTED · TESTED · PUBLISHED** (`ea63274`). **NOT DEPLOYED** and
**NOT VERIFIED** at the time of this revision — no browser run, no authenticated session, no audio heard; deployment
and its verification are recorded in register **§106**. **NOT ACCEPTED.**

**Counts.** `docs/` `.md` (filesystem) **275 → 276**; `implementation/` **125 → 126**; Git-tracked `.md` under
`docs/` **271 → 272** on publication, leaving the three untracked `.md` documents that belong to the owner's
programme (the plan, the audit, the public-website report).

**Publication.** Part of the same work package as register **§105**: the report, §105 and this revision, staged by
explicit path — never `git add -A` — reviewed with `git diff --cached` and published as that work package's
documentation commit. Its SHA, and the remote verification, are recorded in register **§106**, because a commit
cannot cite its own SHA (§93 precedent, as Revisions 145–151 did).

### Revision 153 — 2026-12-07 (O-P3A6-1 deployed to Ubuntu in the mandated order and verified on the host and in a browser)

**Authority.** `.clinerules` **§15** (standing Ubuntu development deployment authority), **§14** (publication) and
**§7** (evidence standard). **It accepts nothing.** No document was created by this revision, so **no
migration-manifest entry is due** (§11 — nothing moved, renamed or deleted).

**Source and transport.** Published `hackathon-mvp` at **`a155000cc65fc6c577b0eb406375130e3e8f748d`** (the O-P3A6-1
code `ea63274` plus its documentation). The host holds no GitHub key (**O-F1-2**), so the established **anonymous
HTTPS fetch** route was used with **`FETCH_HEAD` asserted to `a155000…` before any merge**, then **`git merge
--ff-only`** → `Updating e4c4796..a155000`, **Fast-forward**. No reset, clean, rebase or force-push; the host's three
owner-only untracked paths preserved.

**Backup before deployment.** `amsdp_amsdp_20261207-170201.sql.gz` — **1,808,725 B**, `gzip -t` **OK**, SHA-256
`a66813d1…6e8a1f`, outside the working tree, spot check `organizations=421 · patients=2994` matching the live counts.

**Deployment, in the mandated order.** `organization` rebuilt and recreated first → healthy, `/health/ready` 200,
deployed OpenAPI advertises `/api/v1/orgs/{org_id}/announcement-pack` (**`get` only**); **then** `frontend` rebuilt
(`Compiled successfully`) and recreated → healthy, `3100` → 200. Rollback tags `amsdp-organization:pre-a155000` and
`amsdp-frontend:pre-a155000` retained. The other eight services untouched; all `RestartCount 0`.

**Verification actually performed.** `receptionist`, `branch_admin` and `org_admin` each logged in (200) and read the
narrow route for their own organisation (200) with **exactly** `language`, `sources`, `voice_packs`, `warnings` and
none of the forbidden fields. In a real Chrome session on `/queue`, both desk roles saw
`data-pack-reason="no_published_pack"` / `data-pack-source="builtin"`, the page requested
**`/api/v1/orgs/demo-org-001/announcement-pack` → 200 and never `announcement-config`**, and a trusted click played
`/audio/en/phrase/room-suffix.mp3` to completion (no error). `alembic_version` `d1a4c7e92b38` unchanged; every
business count unchanged; `audit_events` **21100** with **0** rows written during the session.

**Not verified, and named as such.** Human audibility (**O-P3A6-11**); a real queue announcement, deliberately not
triggered because it writes a delivery row while the task's own §1 forbids modifying live business records
(**O-P3A6-10**); the published-pack path, because the host holds no voice pack and creating one is a business write
(**O-P3A6-12**); PostgreSQL-backed narrow-route coverage (**O-P3A6-7**, unchanged).

**Grade.** **IMPLEMENTED · TESTED · PUBLISHED · DEPLOYED · VERIFIED in part. NOT ACCEPTED.**

**Counts.** `docs/` `.md` (filesystem) **276**; `implementation/` **126**; Git-tracked `.md` under `docs/` **272** —
unchanged by this revision, which adds a register section, this revision and a report addendum to existing files.

**Publication.** Part of the same work package as register **§106**: the report addendum, §106 and this revision were
staged by explicit path and published as **`654f3d24881d0774299288af11161ef419e28934`** (`a155000..654f3d2`), the
remote confirmed by `git ls-remote`. Those values arrive by the follow-up commit that carries them (§93 precedent).



### Revision 154 — 2026-12-08 (O-P3A6-10 evidenced and recommended closed; O-P3A6-12 assessed: the published organisation pack path is implemented but not yet exercisable)

**Authority.** The O-P3A6-12 task instruction, read with `.clinerules` **§7** (evidence standard), **§11**
(documentation output), **§12** (reading and retrieval), **§13** (database access) and **§15** (what deployment
authority does not cover). **It accepts nothing.** No document was moved, renamed or deleted, so **no
migration-manifest entry is due** (§11); one existing file was **read and left byte-identical**.

**What changed in the record.** Two things, and only two. *(1)* **O-P3A6-10 is evidenced and recommended for
closure**: one authorised `waiting → called` transition was executed exactly once through the real application, its
single claim and single delivery settled `completed` in 3.95 s, the artefacts were **re-read independently a day
later** (delivery row, entry `called` with history 2, three audit rows at `04:04:49–04:04:53`, `+1` delivery,
unchanged `alembic_version`, `voice_packs` still 0), and the Product Owner has confirmed **"I heard it - in
english."** *(2)* **O-P3A6-12 is assessed**: the published-pack workflow is complete in code and **not yet
exercisable as a product**, because pack audio is written into a container layer with no volume (**O-P3A6-13**,
critical), the terminal announces in the operator's UI locale rather than the resolved facility language
(**O-P3A6-14**), and no UI can create a pack at all (**O-P3A6-15**).

**What did not change.** No acceptance flag. **O-P3A6-1 stays open and NOT ACCEPTED.** No code, compose file,
migration, seed, `.env` or credential was touched; nothing was deployed, restarted or rebuilt; no voice pack was
created or published; no business record was written by this work package; the owner's uncommitted
`frontend/pages/login.js` and the rest of the owner's working-tree material were read only, and the login fix is a
**proposal**.

**Files.**

| File | Change |
|---|---|
| `implementation/AMSDP_P3A6_10_Queue_Announcement_Evidence_Addendum_V1.0.md` | **new** — 14,363 B / 224 lines; row added to the `implementation/` table above |
| `implementation/AMSDP_P3A6_12_Published_Organisation_Voice_Pack_Readiness_Assessment_V1.0.md` | **new** — 49,788 B / 552 lines; row added to the `implementation/` table above |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§107** (O-P3A6-10 evidence, deviations, grading, proposed closure) and **§108** (O-P3A6-12 findings, the two side investigations, the plan and the demo-data proposal) |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision, plus the two `implementation/` table rows |

**Executed evidence.** Backend `69 passed` (50 voice-pack policy + 18 narrow-route projection + 1 container-layout
import); frontend `98 tests / 98 pass / 0 fail` across the six voice-pack and announcement suites; the dependency-free
policy runner `50 tests / 50 pass`. Read-only host reads: `HEAD 203d368` = workstation `ls-remote`;
`alembic_version d1a4c7e92b38`; `voice_packs 0`; deliveries `7`; `audit_events 21,121`; `called 9 / waiting 8`;
`/var/voice-packs` **absent** in the `organization` container; `.next` present and `out` absent in the `frontend`
container. Every PostgreSQL-backed voice-pack module is **unexecuted** (no approved test database, §13.5).

**Open items raised (numbered after the existing sequence, none reused).** **O-P3A6-13** pack audio is not persisted
across a container recreation; **O-P3A6-14** the terminal ignores the server-resolved language; **O-P3A6-15** no pack
upload UI; **O-P3A6-16** no server-side completeness rule; **O-P3A6-17** the 250-asset / 60-clip mismatch;
**O-P3A6-18** client-attested pack identity in the delivery row; **O-P3A6-19** the pre-hydration login submit and its
password-in-URL path; **O-P3A6-20** the host's stale remote-tracking ref; **O-P3A6-21** the DB-backed voice-pack
suites remain unexecuted (an extension of O-P3A6-7). A **Product Owner decision** is also pending on whether an
organisation may ever publish its own pack (D-5) and on the three approvals the plan needs (infrastructure volume,
live demo data, the owner's login file).

**Grade.** **INVESTIGATED · ASSESSED · TESTED · VERIFIED in part · NOT ACCEPTED.** The O-P3A6-10 half is **VERIFIED**
for everything except Bengali audibility and any published pack; the O-P3A6-12 half is an assessment of code and live
configuration, not a demonstration.

**Counts.** `docs/` `.md` (filesystem) **276 → 278**; `implementation/` **126 → 128**; Git-tracked `.md` under
`docs/` **272 → 274** on publication, leaving the same three untracked owner `.md` documents as Revision 153.

**Publication.** Part of the same work package as register §§107–108: the two new reports, both register sections and
this revision, staged by explicit path — never `git add -A` — and reviewed with `git diff --cached` before commit.
**Published as `12ef4ba2c87062aa50acef50717bff4be1b0cbb9`** (`203d368..12ef4ba`), 4 files / 952 insertions / 0
deletions, verified on the remote with `git ls-remote origin hackathon-mvp` after the push. This sentence, which
carries the SHA, arrives by the follow-up commit that adds it (§93 precedent).


### Revision 155 — 2026-12-08 (O-P3A6-13 assessed: pack audio lives in a container layer; the storage fix is one compose line and needs an approval)

**Authority.** The O-P3A6-13 task instruction, read with `.clinerules` **§3** (non-negotiables), **§7**
(evidence standard), **§9** (execution boundaries), **§11** (documentation output), **§12** (reading and
retrieval), **§13** (environment and database access) and **§15** — specifically **§15.3**, under which a
persistent host storage location is *not* routine application deployment. **It accepts nothing.** One
document was created; nothing was moved, renamed or deleted, so **no migration-manifest entry is due**
(§11).

**What changed in the record.** **O-P3A6-13** (opened by Revision 154) is now **assessed**, and an
**infrastructure approval is requested** rather than assumed. The finding is what the running stack
shows, not what the previous report asserted: `docker inspect amsdp-organization-1` reports
**`Mounts: []`**, `voice_packs.PACK_ROOT` resolves to **`/var/voice-packs`** inside the image (the default
is `dirname(dirname(__file__)) + var/voice-packs`, and `organization/` is copied into `/app`), and
`/var/voice-packs` **does not exist** in the container — so every uploaded asset is written into the
container's writable layer, while the `voice_packs` row survives a recreate and keeps pointing at it.
The inventory that matters most: **no voice-pack asset exists anywhere today** (`voice_packs` **0**,
seven deliveries none of which reference an asset, three owner **sample** directories enumerated and
explicitly excluded), so the change is destructive to nothing and needs **no** migration. The proposed
fix is **one line** — `../amsdp-voice-packs:/var/voice-packs` on the `organization` service only — because
manifests store **relative** paths and the default root already is `/var/voice-packs`; no code, no
`.env`, no `AMSDP_VOICE_PACK_ROOT` override. A **bind mount** was chosen over the named volume that
O-P3A6-12's **P0-1** proposed, because a named volume does not survive `docker compose down -v` or
`docker volume prune` — the supersession is recorded as deviation **DV-2** in the new document and
P3A6-12 is **not** rewritten.

**Files.**

| File | Change |
|---|---|
| `deployment/AMSDP_O_P3A6_13_Voice_Pack_Storage_Assessment_and_Infrastructure_Approval_Request_V1.0.md` | **new** — 69,510 B / 848 lines at this revision, **82,637 B / 1,021 lines** after Revision 156 (§16); row added to the `deployment/` table above |
| `backend/organization/tests/test_voice_pack_storage.py` | **new** — 14 dependency-free cases; the regression net for the property the approval depends on |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§109** — the work package: the finding, the one-line fix, the bind-mount decision and its supersession of P0-1, approvals **P1–P5** pending, the executed test counts, and an explicit statement that nothing was published |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision, plus the one `deployment/` row |

**Executed evidence.** `pytest organization/tests/test_voice_pack_storage.py organization/tests/test_voice_pack_policy.py -q`
→ **63 passed, 1 skipped** on the Windows workstation (`tmp_path` only, no database, no Docker); the skip
is the POSIX-only read-only-directory case. The session is permitted only under a **non-reserved**
target (`AMSDP_DATABASE_URL` naming `amsdp_test`): the D-PICK-2 hook in `backend/conftest.py` refuses a
run whose ambient target resolves to `amsdp`, which is what a bare invocation does — re-confirmed
today and recorded as a precondition in the document, not worked around. `--collect-only` measured per file: storage **14**, policy
**50**, API **25** — **89** cases, of which the **25** in `test_voice_packs_api.py` are **unexecuted**
(they need an approved test database, §13.5) and are reported as unrun. Read-only host reads: `Mounts: []`;
`/var/voice-packs` absent; `alembic_version` `d1a4c7e92b38`; `voice_packs` 0; deliveries 7; `audit_events`
21,121.

**What it does not do.** It creates no directory, edits no `docker-compose.yml`, rebuilds, recreates or
restarts no service, runs no migration, seed, reset or restore, changes no `.env`, credential, SSH or
firewall setting, writes no business or audit row, and deletes none of the three owner sample
directories. **Persistence across a recreate is NOT CLAIMED** — the decisive check (§10 E, a probe/marker
test that writes no business record) can only run after the approval. `test_voice_packs_api.py` stays
unexecuted; **F-5…F-10**, **U-D3** (retention/quota/GC) and **O-P3A6-14…O-P3A6-21** remain open and are
explicitly outside the approval.

**Grade.** **INVESTIGATED · ASSESSED · TESTED (two dependency-free modules) · VERIFIED for the current
state of the host · NOT VERIFIED for the fix · NOT ACCEPTED.** Approvals **P1–P5** await the Product
Owner's signature; until then the status is `ASSESSMENT COMPLETE — APPROVAL REQUIRED`.

**Counts.** `docs/` `.md` (filesystem) **278 → 279**; `deployment/` **31 → 32**; Git-tracked `.md` under
`docs/` **275 → 276** on publication, leaving the same three untracked owner `.md` documents beside this
one.

**Publication.** **Nothing was staged, committed or pushed by this revision.** The document, the test
module, register §109 and this block sit in the working tree as one documentation/test work package, to be published
under `.clinerules` §14.1 — staged by explicit path, `git diff --cached` reviewed, pushed to
`hackathon-mvp`, remote SHA confirmed by `git ls-remote` — with the commit SHA recorded by the follow-up
commit that carries it (§93 precedent). The owner's uncommitted `frontend/` material is **not** part of
this package and stays untouched.

### Revision 156 — 2026-12-08 (O-P3A6-13 executed: the pack store is bind-mounted, and the fix survives a container recreate)

**Authority.** The Product Owner's approval of **P1–P5** (2026-12-08), executed under `.clinerules`
**§14** (publication), **§15** (standing development deployment authority, §15.4 A–F) and **§13.5** (no
destructive database act). **It accepts nothing.**

**What changed in the record.** The defect **O-P3A6-13** (opened by Revision 154, assessed by 155) is now
**fixed on the host and verified**. The `organization` service declares exactly one volume —
`../amsdp-voice-packs:/var/voice-packs`, a **bind mount** — so assets written at the image's own
`PACK_ROOT` default land in a host directory that outlives the container. Nothing else moved: the
default, the manifests' relative paths, the API, the RBAC and the database are untouched, which is why
**no code, no `.env` and no migration** were needed (§9.1). The store `~/amsdp-voice-packs` was created by
its **owning account at mode `0750`, before the service started**, so Docker could not create it as
`root:root` (§9.2). `_tools/voice_pack_backup.sh` now exists and was **validated before its first use**,
closing the **F-3** gap — a database restore is no longer a restore of rows that point at audio nobody
backed up. The decisive proof is §10 **E**, which writes no business record: a probe written *by the old
container* and a marker written *by the host* were both still readable inside the **new** container
`edfc53cb…` after a forced recreate. One side effect is classified rather than glossed: check **G**
authenticated 29 accounts and correctly refused 26 with **403**, producing **26** `request.denied` audit
rows — denials must be audited (§3) — so the total moved 21,121 → 21,147, **all** of it
`request.denied`, with **zero** rows naming a voice pack.

**Files.**

| File | Change |
|---|---|
| `docker-compose.yml` | **+7 lines** — one `volumes:` block on `organization` only (comment plus bind mount). No other service, no `USER`, no port, no healthcheck, no environment edit |
| `_tools/voice_pack_backup.sh` | **new**, mode `100755` — the asset counterpart of `pg_backup.sh`: timestamped `tar.gz` plus `.sha256`, archive verified before success, rotates and deletes nothing |
| `deployment/AMSDP_O_P3A6_13_Voice_Pack_Storage_Assessment_and_Infrastructure_Approval_Request_V1.0.md` | **§16** appended (the A–G evidence record) plus a three-line supersession note under §15's status line; §1–§15 otherwise unaltered. **69,510 B / 848 lines → 82,637 B / 1,021 lines** |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§110** — the execution record: the two commit SHAs, the evidence, the four recorded deviations and the grade |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision, the `deployment/` row size and the status tail |

**Executed evidence — real output, not a plan.**

| Check | Result |
|---|---|
| revision deployed on the host | `c251b6ee10609b3e859bb772c771d61ae0ba76eb`, arrived by **fast-forward only** |
| database backup taken first | `amsdp_amsdp_20261208-111612.sql.gz`, 1,810,927 B, `gzip -t` OK, sha256 `9b72bf36…01c0a5` |
| container identity | `bd0fe70c…` → `e97402ea…` at deploy, → `edfc53cb…` after the §10 E recreate; `health=healthy`, `restartcount=0` |
| mount | exactly one, `Type bind`, `Source /home/shomonrobie/amsdp-voice-packs` → `Destination /var/voice-packs`, `RW true` |
| `PACK_ROOT` in the container | `/var/voice-packs` — unchanged, no environment drift |
| health | `/health` **200**, `/health/ready` **200** |
| logs | no `traceback`, `PermissionError` or `OSError` in the last 100 lines |
| database | `alembic_version` `d1a4c7e92b38`; 421 / 268 / 1,748 / 2,994 / 2,389 / 54 / 0 / 7 / 21,121 / 0 — **identical** to the pre-change baseline |
| persistence | probe and marker both readable inside the **new** container after the recreate |
| regression | `63 passed, 1 skipped in 2.45s`; **89** collected; the 25 API cases stay unexecuted |
| API | `admin`, `org_admin`, `hq_admin` → `200 {"packs":[]}`; the other 26 accounts → `403` |
| asset backup | `voice_packs_20261208-112110.tar.gz`, 130 B, sidecar verified, `0 file(s)` |
| script validation | `bash -n` OK; positive dry run `2 file(s)`; missing store exits `1`; **shellcheck not installed on either machine, so not run** |

**Deviations recorded.** (1) The host cannot reach GitHub — `Permission denied (publickey)` — so the
established **bundle transport** was used: SHA-256 verified on both sides, `git merge --ff-only`, no
credential or key change (that would be a §15.3 item). (2) §10 E placed its marker at
`~/.o-p3a6-13-marker`, which is outside the store; the markers were written *inside* the store instead,
which tests the same property and more of it. (3) `docs/qwaiting/` holds **3** files, not the 5 §3.1
recorded — re-inspected and preserved as-is. (4) `shellcheck` is unavailable, so lint is **not claimed**.

**What it does not do.** No migration, seed, reset, restore or volume operation; no `.env`, credential,
SSH key or firewall change; **no service recreated other than `organization`** (PostgreSQL included); no
real pack upload — that is a business write and needs its own approval (§15.3); no retention, quota or GC
policy (**F-6 / U-D3**); `test_voice_packs_api.py` stays **unexecuted** (no approved test database,
§13.5); **F-5**, **F-7…F-10** and **O-P3A6-14…O-P3A6-21** remain open. The restore procedure (§9.5) is
documented and **not executed**; a database restore is never part of a rollback (§15.4 F).

**Grade.** **DEPLOYED · VERIFIED** — four independent artefacts, not one: `docker inspect` on the host,
live HTTP responses from the running service, database reads, and the recreate-survival probes. The
suites are **TESTED**. **NOT ACCEPTED**: acceptance is the Product Owner's signature.

**Counts.** `docs/` `.md` on the filesystem **279** (unchanged), `deployment/` **32** (unchanged),
Git-tracked `.md` under `docs/` **276** (unchanged) — **no document was added, moved, renamed or
deleted**, so no migration-manifest entry is due (§11); one document was modified and two records
extended.

**Publication.** Staged by explicit path — `docker-compose.yml` and `_tools/voice_pack_backup.sh` — and
reviewed with `git diff --cached` before commit; pushed to `hackathon-mvp`; the remote SHA confirmed with
`git ls-remote`. The commit SHA is recorded by the follow-up commit that carries it (§93 precedent) and in
register **§110**; no SHA is invented here.


### Revision 157 — 2026-12-07 (O-P3A6-14 fixed: the queue terminal announces in the facility's language, not the operator's UI locale)

**Authority.** The Product Owner's direction to complete legitimately authorised coding work, executed
under `.clinerules` **§14** (publication) and **§13.5** (no destructive or configuration database act).
**It accepts nothing and verified nothing live.**

**What changed in the record.** **O-P3A6-14** — opened by Revision 154 as the second blocking defect of
the P3A6-12 register — is now **fixed in code and closed for code**, and open only for live verification.
The terminal had derived its announcement language from `getLocale()` while the server was already
returning the authoritative value through the `queue.view`-gated `GET /api/v1/orgs/{id}/announcement-pack`
(`voice_pack_policy.resolve_config`: organisation → platform → `DEFAULT_LANGUAGE`, `LANGUAGES = ("bn","en")`).
The consequence was not merely a wrong voice: a facility that had published **only** a Bangla pack
answered `voice_packs: {bn: "vp-…", en: null}`, so a terminal asking for `en` fell to
`NO_PUBLISHED_PACK` and spoke the built-in **English** catalogue — a published Bangla pack could be
uploaded, approved, published, selected and **never heard**, with no diagnostic saying why. The fix demotes
the caller's language to a **pre-read default** (`announcementLanguage()` accepts exactly `'en'`/`'bn'`
and rejects rather than coerces; an absent or unsupported server value leaves the default in place rather
than mapping one language onto another), has `loadPublishedPack` report the resolved `language` on **every**
answer including every fallback, fetches the language-neutral bundled catalogue once and re-describes it
per language (`builtinFor(language)`), and calls `controller.setLanguage(language)` **before**
`controller.refresh()` — so the announced clips, the played clips and the delivery claim (which already
sends `language: state.language`) agree. **No request carries a language at all**, so there is nothing a
client could choose or override. No backend change, no permission widened, no configuration touched.

**Files.**

| File | Change |
|---|---|
| `frontend/lib/announcements/published-pack.js` | `announcementLanguage` and `DEFAULT_ANNOUNCEMENT_LANGUAGE` exported; the caller's language is a pre-read default; the server's `selection.language` is adopted and **reported on every answer**; JSDoc states both contracts |
| `frontend/components/queue/QueueAnnouncements.js` | `localeLanguage` is only the starting value; the catalogue is fetched once and described per language; the resolved language is adopted before the pack is described; `controller.setLanguage()` precedes `refresh()` |
| `frontend/tests/queue-announcement-facility-language.test.mjs` | **new** — 13 tests: all nine required cases, the validator, and a Bangla-segment honesty check against the shipped `public/audio/manifest.json` |
| `implementation/AMSDP_P3A6_14_Facility_Language_Announcement_Implementation_Report_V1.0.md` | **new** — 17,318 B / 220 lines; row added to the `implementation/` table above |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§111** — the execution record, the evidence, the five stated deviations and the grade |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision and the `implementation/` row |

**Executed evidence — real output.**

| Check | Result |
|---|---|
| new suite | **tests 13 · pass 13 · fail 0 · skipped 0 · duration_ms 164.4** |
| announcement / voice-pack / doctor-scope modules (25 files) | **tests 301 · pass 300 · fail 0 · skipped 1** |
| whole frontend suite (`tests/*.test.mjs`) | **tests 990 · pass 988 · fail 0 · skipped 2** |
| JSX parse of both edited files | OK via `next/dist/compiled/babel/parser` (`jsx`) — the project's own `next/dist/build/swc` assertion is the two **skips**, so this is not claimed as the project gate |
| database, deployment, configuration | **none** — no migration, seed, config change or deployment was performed |

**Publication.** Staged by explicit path — the two edited frontend files, the new test, the new report,
register **§111** and this revision — and reviewed with `git diff --cached` before commit. **Published as
`439eaf5cc63b41c4e5c42a507fcb1cd04a36e3f8`** on `hackathon-mvp` (`ee316df..439eaf5`, 6 files, 756
insertions / 23 deletions), confirmed on both sides with `git rev-parse HEAD` and
`git ls-remote origin hackathon-mvp`. The owner's
uncommitted **public-website** material in `frontend/` and the untracked programme documents are **not**
part of this package. No document was added to a new folder, moved, renamed or deleted, so **no
migration-manifest entry is due** (§11). This revision's own commit SHA is carried by the small follow-up
commit that records it (§93 precedent); it is not invented here.


### Revision 158 — 2026-12-08 (O-P3A6-15 answered: `/voice-packs` creates a draft pack — the tab, the vocabulary and the draft-only boundary)

**One document added; one row and one revision.** `implementation/AMSDP_P3A6_15_Voice_Pack_Upload_Draft_Creation_Implementation_Report_V1.0.md`
is **new** — 26,922 B / 279 lines — and its `implementation/` row was added above. No document was moved,
renamed, deleted or rewritten, so **no migration-manifest entry is due** (§11), and no owner-controlled document
was touched.

**What changed in the record.** **O-P3A6-15** — **D-3** in the P3A6-12 assessment (§5 line 205), scheduled there
as **P1-3** (line 412) and carried by name in the O-P3A6-13 approval request §15.3 (line 824) — recorded that
*"there is no operator path to create or upload a voice pack"*: `POST /api/v1/voice-packs` had **no caller
anywhere in `frontend/`**, so creating an organisation pack required `curl` with base64 audio. It is now
**closed for code**, and **P1-3 is half satisfied**, which is stated rather than rounded up: the UI test exists,
the manual browser run does not.

| File | Change |
|---|---|
| `frontend/lib/voice-pack-upload.js` | **new** — 26,366 B / 623 lines of pure decisions (§3.1 of the report) |
| `frontend/components/voice-packs/PackUploadForm.js` | **new** — 13,651 B / 321 lines; one POST, 201 clears and reloads, 422 rendered verbatim |
| `frontend/pages/voice-packs.js` | **+33 / −14** — `mayCreate`, `vp-tab-upload`, `onCreated`; two independent tab conditions |
| `frontend/lib/i18n.js` | **+155 / −0** — 40 screen keys + 35 problem sentences, **both languages** |
| `frontend/tests/voice-pack-upload.test.mjs` | **new** — 24,177 B / 478 lines, 17 tests |
| `implementation/AMSDP_P3A6_15_Voice_Pack_Upload_Draft_Creation_Implementation_Report_V1.0.md` | **new** — row added to the `implementation/` table above |
| `plan/AMSDP_Work_Package_Execution_Register_V1.0.md` | **§112** — the execution record, the evidence and the grade |
| `governance/AMSDP_Docs_Index_V1.0.md` | this revision and the row |

**Three things this revision expects a future reader to check before "improving" it.**

*The vocabulary is deliberately two-shaped.* Client-pre-flight codes are `ui:<reason>:<subject>`; the server's
are `<subject>:<reason>`. `problemSubject` branches explicitly on the `ui:` prefix because the reason is the
**middle** field of a client code — the first version sliced the last colon for both, returned `""` for every
client problem, and would have filed file-level faults in the pack-level list. The new test caught it; the source
fixes it; test 13 pins both shapes. An unrecognised server code falls back to `vpuProblemOther` **and the raw code
is still shown** — a refusal that hides its own reason is not a report.

*An upload is a draft, so no lifecycle control sits behind the tab.* The route stores
`PACK_STATUS["DRAFT"]`, `available_to_organizations=False` and `review_status="pending"`
(`voice_packs.py:562-569`). Approve/publish/reject/retire stay `super_admin`, which means **D-5** — *may a
facility publish its own pack?* — is still an open PO decision and was **not** pre-empted by building a create
form.

*The capability is asked the same way in both places.* `can(perm, user)` falls back to the stored user when
`user` is omitted, so `can('org.manage')` and `can(UPLOAD_CAPABILITY, user)` both "worked" — while being two
different questions. The page and the form now both pass the user, and test 16 fails if that stops being true.

**Executed evidence — real output.**

| Check | Result |
|---|---|
| new suite | **tests 17 · pass 17 · fail 0 · skipped 0 · duration_ms 113.7** |
| whole frontend suite (`tests/*.test.mjs`) | **tests 1007 · pass 1005 · fail 0 · skipped 2** — Revision 157 recorded 990 / 988 / 2, so **+17, no regression** |
| `npm run build` | **exit 0** — `/voice-packs` at **12.6 kB / 158 kB** |
| negative control | `UPLOAD_CAPABILITY` tampered → **17 · pass 16 · fail 1**; restored byte-for-byte (`sha256 B83827EA…719B`) and re-run at **17 / 17** |
| policy/router/catalogue binding | the suite parses `voice_pack_policy.py` and `voice_packs.py` and imports `segments.js` at test time — drift turns it red rather than diverging silently (the D-6 failure mode) |
| database, deployment, configuration | **none** — no migration, seed, config change, container restart or deployment |

**The ceiling, stated.** No POST has ever left this screen — that is a live business-record write, which §15.3
reserves and §13.5 forbids doing casually against `amsdp` — so the 201 path is proven by reading the route and
asserting the body shape, not by executing it. No browser has rendered the form; the build is the only compile
proof, because this project has no DOM harness. The 422 rendering is asserted from source
(`err.body.problems` ← `lib/auth.js:107-110` ← `voice_packs.py:536-537`), not observed. Audio refusals
(`sample_rate_out_of_range`, `channel_count_unsupported`, `duration_out_of_range`, `unrecognised_container`) are
**translated, not predicted**. **D-4**, **D-6**, **D-9/F-5** and **O-P3A6-16…O-P3A6-21** are untouched. Nothing
**VERIFIED**, nothing **DEPLOYED**, nothing **ACCEPTED**.

**Publication.** Staged by explicit path — the two new frontend files, the two edited frontend files, the new
test, the new report, register **§112** and this revision — and reviewed with `git diff --cached` before commit.
The owner's uncommitted **public-website** material in `frontend/` and the three untracked programme documents are
**not** part of this package and were left untouched (§12). This revision's own commit SHA is carried by the small
follow-up commit that records it (§93 precedent); it is not invented here.

**Published as `399d70648a8766beb5db363cd01a77b0968b4ee3`** (`7c386d0..399d706`, 8 files, 2,069 insertions /
14 deletions), confirmed with `git rev-parse HEAD` and `git ls-remote origin hackathon-mvp`. The follow-up
documentation commit adds this sentence, because a commit cannot cite itself (Revision 122).



### Revision 160 — 2026-12-08 (R-2 stopped at the service boundary: the facility language cannot be resolved inside the queue service, and the shortcut is refused)

**Authority.** The Product Owner's decision that `queue_announcement_deliveries.language` must record the
**server-resolved facility language**, not a client claim — residual **R-2** from Revision 159 / register §113,
which closed the *vocabulary* but left the client's value as the authoritative one. This revision registers a
**document only**: it implements nothing, answers nothing and authorises nothing. Under `.clinerules` §1 a
mechanism that changes a security surface or a deployment configuration is the owner's to choose; writing the
options down with their real costs is the agent's correct act.

**One new document registered**, none moved, renamed or deleted — so **no migration-manifest entry is required**
(§11). Filename checked against `docs/decisions/` before writing; **no collision**. Disk count in this session:
`docs/**/*.md` = **283** (282 before this document). This brief does not claim the index is exhaustive.

| File | Bytes | Read when | Flags |
|---|---:|---|---|
| `decisions/AMSDP_R2_Authoritative_Facility_Language_Decision_Brief_V1.0.md` | 28,264 | **Before implementing R-2, before reading or writing `queue_announcement_deliveries.language`, before adding any inter-service call, service-URL variable or signed-token type, and before touching `announcement_platform_config` from any service other than `organization`** — it traces the resolution chain (`voice_pack_policy.py:354-357`, facility → platform → default), shows that the **platform tier is load-bearing** (the seeded demo organisation has no `announcement` block, so every demo facility resolves at tier 2 or 3), records that the resolver cannot be imported across the per-service images (§113's lesson) and that no trusted channel exists, then costs **six options** | **390 lines** · proposal only · **nothing IMPLEMENTED** · **nothing ACCEPTED** · **R-2 still open, awaiting Q1** |

**Files updated by this revision.** This index and the new brief. The execution register **is** amended —
**§114**, because this package is a work package that ran tests, not a bare question; it records the same
evidence and the same stop.

**What the brief records as fact, with paths.** The language rule is one pure function,
`organization/voice_pack_policy.py:354-357`, whose two inputs are `organizations.config["announcement"]`
(`common/models.py:31-33`, readable — `queuing/priority.py:420-421` already reads `Organization`) and
`announcement_platform_config` (declared at `organization/announcement_config.py:69-85`, **service-private**,
nothing outside `organization` references it). The narrow read that publishes the resolved value is
`GET /api/v1/orgs/{org_id}/announcement-pack` under `PACK_SELECTION_CAPABILITY = "queue.view"`
(`announcement_config.py:396`, `:406-464`), and the terminal relays it back on the claim
(`frontend/lib/announcements/published-pack.js`, `frontend/lib/announcements/delivery.js:106-110`), which is
what makes the field an attestation. `backend/app/main.py:1-13` is a documented stub (SEQ4-DEPLOY-D1): there is
no aggregate app to import through, and `queuing/Dockerfile` copies only `queuing/` and `common/`. No HTTP
client exists in any route module, `docker-compose.yml` carries no service-address variable, and nothing in
`common/` mints an assertion for another service to verify. The demo organisation has no `announcement`
configuration (`backend/seed/seed_demo.py:92-95`, `:115`).

**What it settles and what it does not.** It settles the *shape* of the choice — O-1 a server-minted
attestation signed with the **existing** shared `AMSDP_JWT_SECRET` (**recommended**, no new credential,
dependency, schema or infrastructure); O-2 a delegated read that needs a service-address variable and couples
the claim path to another service's availability; O-3 the forbidden cross-service read; O-4/O-5 boundary
laundering and a migration; O-6 a facility-only resolution that would empty the demo's record. It settles
nothing about the answer, and it changes no code, no schema, no `.env`, no credential, no business record and no
deployment. The `transport` vocabulary is untouched. **Q1–Q4 stand open**; **nothing is ACCEPTED**.

**Executed evidence — real output.**

| Check | Result |
|---|---|
| `tests/test_announcement_claim_language.py` (Revision 159's suite) | **10 passed in 0.05s** |
| `scripts/que-006-w3-voice-config/check_voice_config.py` | **50 tests · 50 pass · 0 fail** |
| four backend announcement suites | **88 passed, 3 warnings in 14.07s** — via `_tools/amsdp_test_db_env.ps1` against `amsdp_test` |
| five frontend announcement / voice-pack suites | **tests 79 · pass 79 · fail 0 · skipped 0** |
| total | **227 executed · 227 passed** |
| database, deployment, configuration | **none** — no migration, seed, config change, restart or deployment |
| working tree | **not clean**: the owner's in-flight public-website work in `frontend/` is present and was left **untouched and unstaged** (§9, §14.2) |

**The ceiling, stated.** The 227 green tests describe the **existing** tree, not R-2: the requirement is
**NOT IMPLEMENTED**. No live announcement POST was made and no browser was driven, so nothing about the
delivery path was **VERIFIED** in this package. The brief's reasoning rests on code read in this session.

**A deployment gap this revision reports, not performs.** A read-only SSH check of `/home/shomonrobie/amsdp`
gives HEAD **`c251b6ee10609b3e859bb772c771d61ae0ba76eb`** — the O-P3A6-13 bind-mount fix — against
`origin/hackathon-mvp` **`19cd2e05f7d78d1c81ebced6a0015b4061830331`**: the host is **7 commits behind**.
O-P3A6-14, O-P3A6-15 and **R-1** are therefore published but **not deployed**, and the demo host is not running
the facility-language behaviour Revision 157–159 record as verified. Nothing was deployed here: §15 authorises
it, this package's mandate excluded it, and the owner should decide the window.

**Publication.** Staged by explicit path — the new brief, register §114 and this revision — and reviewed with
`git diff --cached`: **three files, nothing else**. This revision's commit SHA is carried by the small follow-up
documentation commit (§93 precedent); it is not invented here.

**Published as `aa64df74fd2c87d458070150fb23a1a1f1f02cba`** (`19cd2e0..aa64df7`, 3 files, 551 insertions /
0 deletions), confirmed with `git rev-parse HEAD` and `git ls-remote origin hackathon-mvp`. The follow-up
documentation commit adds this sentence, because a commit cannot cite itself (Revision 122).

### Revision 161 — 2026-12-08 (R-2 implemented on the Product Owner's O-1 approval: the facility's language is signed by the service that resolves it, and recorded by the service that announces it)

**What the owner decided.** Q1 **O-1 approved**; Q3 **approved** (new records carry the authoritative language, historical
rows stay client attestations, no backfill); Q4 **approved** (`delivery.js`'s `'en' : 'bn'` coercion out of scope);
Q2 **declined** ("do not pursue O-2 or add infrastructure configuration"). Revision 160 costed the six options; this
revision records the one that was chosen, built.

**What changed.** `GET /api/v1/orgs/{org_id}/announcement-pack` answers a **fifth** field, `language_attestation` — a
signed assertion of the `language` the same response publishes (`iss=organization`, `aud=queuing.announcement`, `org`,
`lang`, `iat`, `exp = iat + 900`). The claim route verifies it against **the queue entry's** organisation and records
`language = <verified lang>` or `""`, disclosing `language_claim` and `language_attestation` (the reason) in the
`queue.announcement.requested` event. The terminal relays the assertion from the pack read into the claim; it never
builds or checks one. `PACK_SELECTION_FIELDS` is still the four-field projection of `resolve_config`, and the
configuration screen does not carry the assertion.

| Document | Size | Read when |
|---|---|---|
| `implementation/AMSDP_R2_Authoritative_Facility_Language_Implementation_Report_V1.0.md` | see file | **Before reviewing, deploying or auditing R-2, before reading `queue_announcement_deliveries.language`, and before writing any client that posts an announcement claim** — it states the contract, the verification order, the column's meaning change (pre-change rows are attestations; **no backfill**), the *behavioural cost* for a terminal that sends no assertion (`""` + `missing`), the executed test evidence with figures, and — plainly — that the PostgreSQL-backed claim tests are **written, collected and NOT executed** because `ssh` to the host failed today, so nothing is `VERIFIED` and nothing is `ACCEPTED` | **IMPLEMENTED · TESTED (pure + frontend) · NOT VERIFIED live · NOT ACCEPTED** |

**Files in the work package** (13 code/test + 3 documents): `backend/common/announcement_attestation.py` (new),
`backend/common/models.py` (docstring: column meaning), `backend/common/announcement_language.py` (docstring only),
`backend/organization/announcement_config.py`, `backend/queuing/announcements.py`,
`backend/tests/test_announcement_attestation.py` (new), `backend/tests/test_announcement_claim_language.py`,
`backend/organization/tests/test_announcement_pack_read.py`, `backend/queuing/tests/test_queue.py`,
`frontend/lib/announcements/published-pack.js`, `frontend/lib/announcements/delivery.js`,
`frontend/components/queue/QueueAnnouncements.js`, `frontend/pages/queue.js`,
`frontend/tests/queue-announcement-delivery.test.mjs`, `frontend/tests/queue-announcement-facility-language.test.mjs`,
this revision and register §115. No migration, schema, dependency, environment, compose, credential or deployment change.

**Published as `f9b74fe1c4fe44207e020f5ae19e58ba309489ab`** (`9a4eba2..f9b74fe`, 18 files, 1,469 insertions / 61
deletions), confirmed with `git rev-parse HEAD` and `git ls-remote origin hackathon-mvp`. The follow-up documentation
commit adds this sentence, because a commit cannot cite itself (Revision 122).

### Revision 162 — 2026-12-08 (O-P3A6-16: the R-2 route tests executed at last, the SSH failure shown not to persist, and a deployment checklist that deploys nothing)

**What this revision records.** Revision 161 left one open wound: the nine PostgreSQL-backed R-2 route tests were
written, collected and **unexecuted** because `ssh` to the host exited **255**. This revision closes it with observed
output, not a promise.

| Finding | Evidence |
|---|---|
| The SSH failure **does not reproduce** — eleven `ssh` invocations today all exited 0 (ping 0 % loss, TCP 22 open, `id_ed25519` key auth, `bash -s` over stdin working, `.env` readable) | §2 of the new document; the 255 was never root-caused and no longer blocks anything |
| The **nine route tests pass** against `amsdp_test` at revision `d1a4c7e92b38` | `9 passed, 94 deselected in 40.38s` |
| The **negative control passes in isolation** — `en` claim, no assertion, Bangla facility → row `""`, `missing` | `1 passed, 102 deselected in 4.22s` |
| The **announcement surface regresses clean** | `-k Announcement` → `23 passed, 80 deselected in 84.81s` |
| Windows `HEAD` **=** published remote | `8cb90b5…` on both sides |
| Host is a **clean fast-forward, 12 commits behind** — not one work package but **three** (R-1, O-P3A6-15, R-2) | `c251b6e` → `8cb90b5`; `merge-base --is-ancestor` true; no deletions; no alembic file in the range |
| The signing/verification coupling **holds today** — both services carry the same secret | identical `printenv AMSDP_JWT_SECRET \| sha256sum` digests; the secret is never printed |
| The affected image set is **nine**, not two — `common/` reaches all eight backends | `_tools/amsdp_rebuild.sh` header + every backend `Dockerfile`'s `COPY common/` |
| The last dump is **readable** (`gzip -t` ok, 1,810,927 bytes) and an outside-tree backup dir exists | §6 |

**Nothing was deployed, restarted, rebuilt, migrated, seeded or restored.** The package's product is a checklist with
per-step stop conditions, and an honest statement of the boundary: a live R-2 claim writes demo business records and
therefore needs its own approval under `.clinerules` §15.3.

| Document | Size | Read when | Status |
|---|---|---|---|
| `deployment/AMSDP_O_P3A6_16_Deployment_Readiness_and_O1_Route_Verification_V1.0.md` | see file | **Before deploying the pending range to the Ubuntu host, before re-diagnosing SSH to it, and before claiming R-2 is or is not ready** — it holds the transport diagnosis, the three-revision comparison, the executed route evidence, the deployment dependency (nine images, shared secret, no migration), the backup requirement, and the A–F deployment checklist | **TESTED (executed) · readiness VERIFIED · NOT DEPLOYED · NOT ACCEPTED** |

**Files in this work package:** the new document, this revision and register §116. No code, test, schema, dependency,
environment, compose or host change — the nine route tests were already in the tree and executed unmodified.

**Publication.** Staged by explicit path and reviewed with `git diff --cached`: **three files, +586 / −0, nothing else**.
Published as **`158566b27f02cbb090e82696b4d829f16d3ad189`** (`8cb90b5..158566b`), confirmed on both sides with
`git rev-parse HEAD` and `git ls-remote origin hackathon-mvp`. The follow-up documentation commit adds this sentence,
because a commit cannot cite itself (Revision 122 precedent).

---

### Revision 163 — 2026-12-08 (O-P3A6-17 executed: the pending range deployed to the Ubuntu host, and the O-1 contract verified live, read-only — 17/17 API, 18/18 browser)

**What this revision records.** Revision 162 ended with a checklist and a promise: nothing deployed. This revision
closes it with a deployment that happened and evidence read from the host, not from a plan.

| Finding | Evidence |
|---|---|
| Windows `HEAD` **=** published remote | `ab94dc46…` on both sides; the owner's uncommitted `frontend/` work was **not** deployed |
| Host reconciled **fast-forward only** | `c251b6e` → `ab94dc4`, read **on the host**; 14 commits; no Alembic file in the range; three host-only untracked paths preserved |
| Backup verified **before** anything changed | `amsdp_amsdp_20261208-180434.sql.gz`, 1,814,911 B, `gzip -t` OK, SHA-256 `4f9e054b…589e1fbe`, outside the tree |
| **Nine** images, **nine** services, `db` **never** | builds 18:07:58–18:10:15; targeted `--no-deps` recreate; `amsdp-db-1` still the container started 2026-12-03 |
| The O-1 contract behaves as published | **17/17** API checks: anon **401**, `queue.view` **200**, exactly five fields, `bn`, 239-char attestation, `sources none`, `no_voice_pack` warnings, config **403** for `receptionist`, **404** for a foreign org |
| The voice-pack screen honours role gating | **18/18** browser checks; `receptionist` gets 0 tabs and no form; submit disabled; **`blocked: []`** — every non-`GET` aborted and counted |
| The operator locale does **not** move the announcement language | `en` → `bn`, `bn` → `bn`, both reads attested |
| The environment is **all-default** | 0 of 421 organizations carry a `language` override; 0 platform-config rows; 0 voice packs |
| Alembic revision **unchanged** | `d1a4c7e92b38`, identical to the pre-deployment read |
| Every audit change explained | 21 170 → 21 174: **four `request.denied`** rows from the probe's deliberate refusal checks, split at the deployment instant |
| Ten containers healthy, **0 restarts** | `docker compose ps` after the recreate |

**Deviations disclosed in the record, not edited out:** D-1 Git-bundle transport instead of a fetch; D-2 the **first
browser run failed** (missing `amsdp_user` in the seeded session) and a second assertion was simply wrong; D-3
`/settings/voice-packs` is **404** — the screen is `/voice-packs`; D-4 the working copy is not the deployed code, so the
session contract was re-checked at `ab94dc4`; D-5 one zero-byte writability probe created and deleted in the pack
root; D-6 the four denial audit rows; D-7 the **label collision** below.

**Open items.** **O-1** — `O-P3A6-17` is already assigned, at register line 8506, to the **>60-clip disclosure gap**;
this work uses the label it was given, states that the gap is untouched, and asks the Product Owner to ratify or
renumber. **O-2** — the raw probe JSON sits in gitignored `var/op17/` (and `/tmp/op17/` on the host); the record quotes
it, but the machine-readable copy is not in the repository. **O-3** — `/ready` is not a route on any backend; the
honest status is "health endpoint only".

| Document | Size | Read when | Status |
|---|---|---|---|
| `deployment/AMSDP_O_P3A6_17_Range_Deployment_and_Live_Verification_Record_V1.0.md` | see file | **Before claiming the pending range is or is not deployed, before re-verifying the O-1 contract, and before touching the host's images or volumes** — it holds the reconciliation, the backup, the nine-service recreate, the 17/17 API and 18/18 browser evidence, the database delta, and the grade of every claim | **DEPLOYED · VERIFIED · NOT ACCEPTED** |

**Files in this work package:** the new deployment record, this revision and register §117. No code, test, schema,
dependency, environment, compose or host-configuration change; the nine images were built from commits already
published in the range.

**Publication.** Staged by explicit path and reviewed with `git diff --cached`: **three files, +570 / −0, nothing
else** — the new record, this revision and register §117. Published as
**`bdeda9c690f0312a7ef15b3ae9f341bdcecdcfa2`** (`ab94dc4..bdeda9c`), confirmed with `git rev-parse HEAD` and
`git ls-remote origin hackathon-mvp`. The owner's in-flight `frontend/` work, the stray root artefact and the three
untracked owner documents stayed **unstaged**. This follow-up commit adds this sentence, because a commit cannot cite
itself (Revision 122 precedent).

### Revision 164 — 2026-12-08 (O-P3A6-22: a booking lands in the branch whose slot was displayed — the screen states its branch, and the server checks it instead of guessing)

**What this revision records.** A defect report with two faces — a booking made from the appointment screen
landed in a branch other than the one whose availability was on screen, and the grid offered times the
displayed branch never published — traced to three independent fallbacks, each enough on its own to produce
the wrong write: a grid cell that kept only `doctor_id`, a doctor list that fell back to *every* doctor when
the branch-scoped answer was empty, and a server that resolved the branch from the token and then took any
reachable branch's schedule for that doctor.

| Finding | Evidence |
|---|---|
| The screen now says **which** branch it showed | `grid.js` stamps `branch_id` / `schedule_id` / `branch_ids` per cell; `appointments.js` scopes schedules, doctors and the POST body, and sends the slot's branch |
| The server treats the branch as a **request**, not a fact | tenant gate `branch_in_organization` runs **first** (because `branch_accessible` returns `True` for `org_admin` without a tenant check), then `_may_book_branch`; both answer the same non-disclosing `404 "branch not found"` |
| Naming a branch makes it **strict** | `strict_branch = bool(requested_branch)` skips the cross-branch fallback; nothing published there → `422 doctor_not_at_branch: … pick another doctor or branch`, **nothing written anywhere** |
| **Q4 is preserved, not sacrificed** | a caller naming **no** branch keeps the pre-feature resolution; `test_cross_branch_capability.py`, 5 tests, unchanged and passing |
| Contract proven without a database | `backend/tests/test_appointment_branch_scope_contract.py`, **10** AST tests, runs on the workstation |
| Behaviour proven through HTTP and SQL | `backend/appointment/tests/test_branch_scoped_booking.py`, **7** tests on `amsdp_test`: refusal, correct-branch write, audit branch, foreign-tenant **404**, unnamed-branch backward path |
| Backend run | **22 passed**, 3 warnings, **34.93 s**, exit 0; `connected database = amsdp_test; alembic revision = d1a4c7e92b38` proven from inside the connection |
| Frontend run | **1029 tests · 1027 pass · 0 fail · 2 skipped**, exit 0; the **15** new tests alone: `15 · 15 pass · 0 fail` |
| Build | `npm run build` → `✓ Compiled successfully`, full route table |
| Voice-pack locale reactivity | `subscribeLocale` / `notifyLocale` in `lib/i18n.js`, `useLocale()` over `useSyncExternalStore`; the screen renders `t(problemLabel(p))` with the raw code kept in `<code>`; `REFUSAL_KEYS` 23 → **24** |
| Schema | **none** — no migration, DDL, seed or reset; the Alembic revision is the same before and after |

**Deviations disclosed, not edited out.** **D-1** the `AppShell.js` locale subscription is **not** in this
package — the file also carries the owner's in-flight public-site hunks (§14.2), so the shell keeps its own
copy until that work is published. **D-2** the commissioned label `O-P3A6-18` was **already assigned**
(register line 8507); this work is published as **`O-P3A6-22`** and 21 comment occurrences were renamed before
publication, with both suites re-run afterwards. **D-3** no browser run: the rendered click→POST behaviour is
**NOT VERIFIED**. **D-4** only the affected backend modules plus the Q4 regression module were executed (22
tests); the full collection is unexecuted here and is reported as unexecuted. **D-5** `npm run build` ran
against the working tree, which also holds the owner's in-flight frontend work. **D-6** the SHA is added by a
following documentation-only commit.

**Open items.** **O-1** ratify `O-P3A6-22` or renumber it (owner). **O-2** the shell subscription rides with
the owner's public-site commit. **O-3** the browser run — switch branch, click a cell, watch the POST carry
that branch, and see the refusal in the operator's language. **O-4** deploy the published revision (§15
authorises it; no migration is required). **O-5** a caller that names no branch keeps the old cross-branch
resolution; making that strict would reverse **Q4** and is an owner decision, not a defect fix. **O-6** the
locale listener set is module-level, so dev fast-refresh may hold a stale listener until unmount; only a
browser run proves the dev behaviour.

| Document | Size | Read when | Status |
|---|---|---|---|
| `implementation/AMSDP_O_P3A6_22_Branch_Scoped_Booking_Implementation_Report_V1.0.md` | see file | **Before changing appointment booking, branch scoping, the calendar grid, or the locale store** — it holds the ordering constraint (tenant gate before authority check), the strictness rule (`bool(requested_branch)`), the Q4 preservation argument, the test classes, and the grade of every claim | **IMPLEMENTED · TESTED · PUBLISHED · DEPLOYED · PARTIALLY VERIFIED · NOT ACCEPTED** (status raised in Revision 165; the package was published and deployed after this row was written) |

**Files in this work package:** 12 code and test files — `backend/appointment/main.py`, the two new backend
test modules, `frontend/lib/calendar/grid.js`, `frontend/lib/calendar/booking.js`, `frontend/lib/i18n.js`, the
new `frontend/lib/use-locale.js`, `frontend/pages/appointments.js`, `frontend/pages/voice-packs.js`, the two
new frontend test modules and `frontend/tests/appointment-booking-feedback.test.mjs` — plus this revision,
register §118 and the new implementation report. No schema, dependency, `package.json`, `.env`, compose or
host-configuration change; nothing deployed.

**Publication.** Staged by explicit path and reviewed with `git diff --cached`: **15 files, +1252 / −31, nothing
else** — 12 code and test files plus this revision, register §118 and the new implementation report. Published
as **`338572c900f636e44f8980370879fcbdba384ea4`** (`1a62a2e..338572c`), confirmed with `git rev-parse HEAD`
and `git ls-remote origin hackathon-mvp` (identical). The owner's in-flight public-site work — see the list in
the register — stayed **unstaged**, and the scratch files were deleted rather than committed. This follow-up
commit adds the SHA, because a commit cannot cite itself (Revision 122 precedent). The trail: `338572c` (the
work package) → `afde73c` (the SHA recorded here and in register §118) → `cfe6b41` (six blank lines trimmed
from the report). This closing paragraph is added by the last documentation-only commit of the package; its
own SHA is `git log -1`.
### Revision 165 — 2026-12-09 (O-P3A6-22 deployed: `ab94dc4` → `1c2941b`, two services rebuilt, no data written)

**What this revision records.** The routine development deployment that Revision 164's package was waiting for,
executed under `.clinerules` §15 and runbook Amendment A-2 §14. No document was created, moved or renamed: this is
deployment evidence plus a status correction, and the full table lives in register §118 and report §12.

| Finding | Evidence |
|---|---|
| Windows `HEAD` **=** published remote | `1c2941b` on both sides; the owner's 14 working-tree entries (public-site work + 3 untracked owner documents) were **not** deployed |
| Host reconciled **fast-forward only** | `ab94dc4` → `1c2941b`, read **on the host**; `git stash list` empty; the three host-only untracked paths still untracked and untouched |
| The host **still** has no GitHub credential | `git@github.com: Permission denied (publickey)` while DNS resolves, `https://github.com` answers **200** and TCP 22 is reachable — a missing deploy key, not an outage; the recorded bundle transport carried the commits (57 287 B, verified both ends) |
| Backup verified **before** anything changed | `amsdp_amsdp_20261209-105154.sql.gz`, 1 818 029 B, `gzip -t` OK, SHA-256 `e5ed8b2b…eea3069`, mode-700 directory outside the tree |
| **Two** images, **two** services, `db` **never** | `appointment` + `frontend` chosen from the published diff; `pre-1c2941b` tags kept first; both recreated `2026-12-09T04:55:59Z`; `amsdp-db-1` still the container started 2026-12-03 |
| The new code is **in the images**, not just in Git | `doctor_not_at_branch` × 2 in the running `/app/main.py`; the new refusal caption inside `/app/.next/static/chunks/pages/_app-f9284d83770d7277.js` (built 04:54) |
| Nothing moved that must not have | 8110–8117 and 3100 all **200**, booking route **401** without a token, 0 tracebacks / 0 errors, Alembic `d1a4c7e92b38` unchanged, and **421 / 268 / 2 994 / 2 390 / 21 200 / 15** identical before and after |

**Status raised in place.** Revision 164's row above now reads `IMPLEMENTED · TESTED · PUBLISHED · DEPLOYED ·
PARTIALLY VERIFIED · NOT ACCEPTED`. **O-4** (deploy) is closed. The grade is deliberately **not** `VERIFIED`: **O-3**
(the rendered click→POST→refusal path) and **O-2** (the full backend suite) are unrun.

**Open item for the owner — O-7.** The host has no GitHub credential, so the bundle transport was required on this
deployment as on the ones before it. Either the host gets a read-only deploy key or the runbook adopts the bundle as
the *normal* path; until one is chosen, every deployment re-diagnoses the same gap.

**A measurement trap worth remembering.** A probe printed `HEAD=1c2941b` as the host's revision; it was Windows'.
The sample sat inside a PowerShell double-quoted string, so `$(git rev-parse HEAD)` ran locally — the `wc` error
beside it was the tell. Host values are only trustworthy when the command contains no `$( )`, `$`, or backtick.

**Files in this work package:** this revision, register §118's deployment block and report §12. No code, test,
schema, dependency, environment, compose or host-configuration change; the two images were built from commits already
published in `1c2941b`. Scratch (the bundle on both ends) deleted; the build log stays at `/tmp/p3a622_rebuild.log`
on the host, outside the repository.

---

## Revision 165 — 2026-12-09 — O-P3A6-23: two documents added, and one workstream reported BLOCKED

**Two rows, two documents, no migration.** `architecture/AMSDP_Appointment_to_Consultation_Workflow_V1.0.md`
(new, 14,388 B / 266 lines) and
`implementation/AMSDP_O_P3A6_23_Appointment_Duplicates_Calendar_and_Workflow_Implementation_Report_V1.0.md`
(new, 21,313 B / 256 lines). Both rows are added to their tables above; neither document was migrated,
so no manifest entry applies.

**What the package changed, in one paragraph.** Three frontend source files and three test files:
the booking dialog now counts a booking against the published slot **window** (the same arithmetic
`_guard_slot` uses) instead of the minute it was typed at; the grid opens on the clinic hour rather
than on whatever row is earliest; and the display week starts on **Sunday**, matching the Fri/Sat
weekend the same component paints. Suite **1033 / 1031 / 0 / 2** (exit 0), `npm run build` exit 0,
`calendar-grid.test.mjs` **22/22**. No backend file, schema, dependency or configuration changed.

**What this revision deliberately does not say.** It does not claim the duplicates problem is closed.
The **capacity** rule was already enforced in two layers and Option A was rejected under owner
decision **Q2**, so no uniqueness rule was invented; what remains is a **rule question** — the same
patient may hold two seats in one capacity-N window, and the existing capacity tests book the same
patient into one slot on purpose. It does not claim workstream **C** is implemented: the
voice-pack default is a write to the platform announcement-configuration row, which §15.3 reserves
for explicit approval, and the approved pack could not be named without reading the Ubuntu database.
It does not claim **VERIFIED**: no browser was opened, so the scroll offset, the Sun…Sat band and the
"full" badge are unobserved.

**A measurement caveat worth keeping.** The suite total runs against the working tree, which also
holds the owner's in-flight public-site work and its untracked `public-site.test.mjs`; the
package-specific figures are the 22 and the 39, not the 1033.

**Files in this work package:** this revision; register §119; the two new documents. No code in
`backend/`, no migration, no seed, no database act, no deployment.





## Revision 166 — 2026-12-09 — O-P3A6-24: the queue-settings screen corrected, one non-bug named as such, and two gaps reported instead of patched

**Two rows touched, one document added, no migration.** The new row is
`implementation/AMSDP_O_P3A6_24_Queue_Settings_UX_Appointment_Exclusivity_Calendar_and_Voice_Pack_Implementation_Report_V1.0.md`;
the row for `architecture/AMSDP_Appointment_to_Consultation_Workflow_V1.0.md` is unchanged in place
because that document was **extended, not replaced** (new §5b sequence diagram, and the `IN_QUEUE`
claim corrected). Nothing was migrated, so no manifest entry applies.

**What the package changed, in one paragraph.** Five frontend files and one backend file was *read*
rather than written. The eight queue-settings defects from the screenshot investigation were
reproduced against HEAD: two were real bugs (`doctorNameDraft` called but defined in no module, so
Cancel threw a `ReferenceError`; a single `error` state that put a failed *save* above the cards and
off-screen), one was **not** a bug (the two "Uttara Branch" rows are two distinct records —
`demo-br-003`/`BR-UPH-003` active and `907face5…`/`BR_UPH-003` inactive — so the correction is
display identity: the code is now printed beside the name), and the rest were styling and semantics
(`global.css`'s `width:100%`/`min-height:44px` no longer lands on native controls; `fieldset`/`legend`
in place of labels that named nothing; a persistent `role="status"` success region beside the buttons
with failures kept in a separate `role="alert"` region). Suite **1052 / 1050 / 0 / 2** (exit 0),
`npm run build` exit 0, **19/19** new tests in `queue-settings-ux.test.mjs`.

**Two findings that were reported, not patched, and why.**

1. The calendar's Week view decides "today" from the **browser's** timezone (`grid.js:585`) while the
   authoritative zone exists server-side (`models.py:38`, `organization/main.py:132/146`) and never
   reaches the session. The demo host is correct only because both are `Asia/Dhaka`. A half-fix that
   silently falls back to the browser would hide that, so it is **C-1** in the report, awaiting a
   decision and an API addition.
2. `appointment/main.py:1893` heads the check-in route "Check-in → IN_QUEUE" while the code it
   introduces sets **`CHECKED_IN`** (`:1929-1930`). This document set had already inherited the wrong
   version once; the workflow document is now correct and the stale backend comment is proposed as
   **B-1** rather than edited, because this package changed no backend file.

**Workstream D remains BLOCKED and is not dressed up.** No approved voice pack can be named from
anything in this repository — the only references to one are this project's own prose — and the act
would be a §15.3 business-data change plus a lifecycle act, both explicitly prohibited by the task.
The rejected "newest published pack wins" fallback is written down so it is not re-proposed (**D-1**).



## Revision 167 — 2026-12-09 — Read-only multi-tenancy and access-control audit: why a `super_admin`-created doctor lands in the platform organisation (register §121)

**One row, one document, no migration.** The new row is
`architecture/AMSDP_Multi_Tenancy_and_Access_Control_Audit_V1.0.md` (new, 62,864 B / 618 lines,
sections A–O). Nothing was moved, renamed or replaced, so no manifest entry applies. This revision adds
no code, no test, no schema and no configuration.

**The question and the answer.** The Product Owner reported that clinical resources created by the platform
administrator appear in the AMSDP **platform** organisation instead of the intended tenant. The audit answers it
from the code, not from memory: the tenant of every clinical write is taken from the **login token**, not from the
request. `get_current_user` reads `payload.get("org")` (`backend/common/auth.py:346`) and returns it unchanged as
`AuthContext.organization_id` (`:373–375`); `staff_users.organization_id` is one NOT NULL foreign key
(`backend/common/models.py:201`) with **no membership table anywhere in the Alembic chain**; and no tenant-switch
route exists. A `super_admin`'s token therefore carries the platform organisation, the write lands there, and the
read paths — correctly — hide the result from the tenant it was meant for.

**The sharpest finding is an untruthful contract, not a leak.** §F traces every write and finds three shapes of
tenant handling: **(a)** inbound and checked — correct, and the only pattern that expresses intent
(`organization/main.py:331` passes the body's `organization_id` through `require_org_access`); **(b)** derived from
the token — the clinical routes; **(c)** **inbound and discarded** — `ScheduleCreate.organization_id` is *required*
at `scheduling/main.py:120` (the request 422s without it) and then ignored at `:295`, and `PatientCreate` defaults it
to `""` (`patient/main.py:82`) and ignores it at `:194`. Shape (c) is why the defect is invisible in ordinary use:
identical clients send the caller's own organisation, the server writes the caller's organisation, and nothing
looks wrong.

**Twelve findings, `MT-01…MT-12`**, with `MT-01` (**Critical**) the derived-tenant write itself and `MT-02`
(**High**) the required-then-ignored schedule field. `MT-04` (tenant administrators hold `org.create`,
`permissions.py:54`, with no cross-org guard in `create_org`) is flagged as a **product decision**, not a bug to be
patched. §H.1 separately records what is **correct and must not be lost in any fix**: one NOT NULL tenant key;
**404 not 403** for a foreign tenant or branch; cross-org access written into the **target** tenant's audit trail
(`auth.py:504–544`); grants and doctor assignments reloaded per request; doctor scope fail-closed on an empty
assignment; `"*"` never honoured; platform capabilities reserved by declaration (`permissions.py:30–35`).

**Why no test caught it.** `test_platform_admin.py` holds 18 tests over the capability matrix, 404-on-foreign-tenant,
cross-org read and cross-org staff update, plus eleven further isolation modules — and **every one exercises an
inbound organisation the server checks, or a read path.** None performs a clinical create as `super_admin` and
asserts where the row landed. One such test would have failed on the day it was written.

**Three decisions, deliberately left to the owner, and nine work packages, none started.** **D-1** whether a tenant
administrator should hold `org.create` at all; **D-2** what a platform administrator's *clinical* create should
**mean** (refuse it, require an explicit target checked through `require_org_access`, or add a real act-as-tenant
scope — the audit recommends the explicit target for the MVP and act-as-tenant long-term); **D-3** whether support
actions should be attributable to the person who performed them rather than only to the impersonated tenant user.
**WP-1 (the decisions) gates WP-2 (the failing tests), which gates WP-3 (the fix): nothing is publishable
before D-2 is answered**; WP-1…WP-9 are proposals, and the dependency table in §L.1 is explicit about that order.

**The reported record is a prediction, and is labelled as one.** §J.1 states what the code predicts; §J.2 specifies
six **read-only** diagnostics that must precede any correction — including a count of every other clinical row in the
same state, which is the one that decides whether this is a single-record repair or a systematic clean-up; §J.3 sets
out three correction options with fix-forward recommended; §J.4 names manual `UPDATE`, deletion, re-seed and
impersonation as prohibited.

**What this revision does not say.** It does not claim verification. **No database was queried, no record inspected,
no HTTP request issued, no browser opened, no test run, no container read, and the host's deployed revision was not
compared with the audited one.** The findings are `static`, at IMPLEMENTED level; the audit's status is
**`STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`**, and its own §M enumerates each unestablished item.

**Files in this work package:** this revision; register §121; the new document. Published as **`997d1a7`**
(`0cbfa39..997d1a7`), three files, 770 insertions, 0 deletions, verified on the remote with
`git ls-remote origin hackathon-mvp`. No file in `backend/` or
`frontend/`, no migration, no seed, no database act, no deployment.

---

## Revision 168 — 2026-12-09 — WPA-0: the RBAC, multi-tenancy and public self-service onboarding architecture, assessed and stopped at Gate 0

**One new document, one index row, one register section, no code.** The programme brief asked for a complete
assessment before any implementation: verify the inherited findings, design the target RBAC and membership
model, specify public registration and free organisation creation, and sequence the work — then stop.
`docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.0.md` (115,527 bytes,
sections §A–§Z) is that report; register **§122** records it.

**All twelve inherited findings verified, none `NOT REPRODUCED`, two corrected.** `MT-01` is confirmed at
`common/auth.py:346, 373–375` — but the destination of a `super_admin`'s clinical write is **not** a "platform
organisation": the seed creates exactly one organisation, `demo-org-001` "Uposhak Hospital"
(`seed_demo.py:92–94`), and the `super_admin` account is a staff member of it (`:381–383`), so the record lands
**inside the demo hospital**. `MT-08` is confirmed with a correction: `platform_audit_events` is *not* unused —
`record_platform_audit` writes it from three organisation-configuration modules
(`announcement_config.py:285`, `doctor_name_announcement.py:547`, `voice_packs.py:207`); what is missing is a
platform-*access* trail and any legitimate cross-tenant **write**.

**The most serious defect is `MT-04`, not `MT-01`.** `org_admin` holds `org.create` (`permissions.py:54`) and
`POST /api/v1/orgs` requires nothing else (`organization/main.py:232–253`); the UI offers the form
(`pages/orgs.js:14`); and no owner, membership or first administrator is created. A tenant administrator can
therefore mint an **ownerless tenant**. Severity raised from the predecessor's High to the programme's highest
operational risk, and it cannot be fixed without a Product Owner ruling on `D-1` because it changes an approved
matrix entry.

**Size and shape of the surface, measured.** 168 route decorators across nine backend services (**90 writes**),
**32 tables** of which 23 carry `organization_id` and four inherit their tenant through a parent (the `MT-11`
surface), 23 Alembic revisions, and 25 authenticated frontend pages. The handler-level inventory is
**incomplete by design** and says so: 24 handlers were read and are tabulated; the rest are enumerated by
module and assigned to `WPA-1` rather than asserted from memory.

**What is designed.** A three-plane RBAC model in the existing `PERMISSIONS` vocabulary (platform / tenant /
branch) with the platform roles that already exist as unreachable stubs; `organization_memberships` as a join
carrying the per-tenant role, with `organization_id` still the only tenant key; migration plan `M-1`…`M-7` and
the ordering that makes `M-6` (nullable `staff_users.organization_id`) safe; an organisation-switch endpoint
modelled on the existing **branch** switch; `GET /auth/me`; an atomic self-service provisioning transaction; and
a registration workflow whose verification channel is honestly declared **absent** — with no silent
"verified" path in production.

**What is not designed, deliberately.** Payment, plans, entitlements, module gating, MFA, the `super_admin`
rename, and act-as-tenant. Each is named as deferred with the decision that would unlock it.

**Eight decisions are requested (`D-1`…`D-8`), and six of the eleven packages depend on them.** Three repeat
the predecessor's unanswered questions (`D-1` `org.create`, `D-2` the meaning of a platform clinical create,
`D-3` the platform plane); five are new and were forced by the onboarding requirement (`D-4` identity without a
membership, `D-5` login identifier, `D-6` session freshness, `D-7` the rename, `D-8` self-service policy).
**No code may be written before `D-2` and `D-4` are answered.**

**Work-package identifiers avoid a collision.** The brief labels packages `WP-0`…`WP-10`; the predecessor
already registered `WP-1`…`WP-9` with different meanings. This programme therefore uses `WPA-0`…`WPA-11` and
publishes the full mapping, because an ambiguous register is worse than a longer name.

**What this revision does not say.** It does not claim verification. **No database was queried, no record
inspected, no HTTP request issued, no browser opened, no test run, no container read, and the host's deployed
revision was not compared with the assessed one.** No test database exists and the backend suite purges fixed
test organisations, so running it would have been a data-safety violation — recorded in the document's §Q.1
rather than worked around. Every remaining data-dependent claim is marked `UNVERIFIED`.

**Files in this work package:** this revision; register §122; the new document. No file in `backend/` or
`frontend/`, no migration, no seed, no database act, no deployment. **Published as `ca115ae`**
(`2bb188a..ca115ae`), three files, 1731 insertions, 0 deletions, verified with `git ls-remote origin
hackathon-mvp`. **Status:
`ASSESSED · DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`.** Open items: **`D-1`…`D-8`**;
`MT-01`…`MT-12`; the predecessor's record-recovery diagnostics; a test database; a verification channel.



---

## Revision 169 — 2026-12-09 — WPA-0 Revision 2: the eight rulings recorded as `APPROVED`, ADR-SAAS-014 reconciled without a rewrite, and eight blockers registered

**One new document version, two index rows changed, one register section, no code.** The Product Owner approved
the eight decisions `D-1`…`D-8`; this revision records them as **rulings**, revises every section they touch, and
stops. `docs/architecture/AMSDP_RBAC_Multi_Tenancy_and_Self_Service_Onboarding_Architecture_V1.1.md`
(**178,727 bytes**, sections §A–§Z) is Revision 2; **V1.0 is not modified, moved or deleted** — its row above is
marked `SUPERSEDED` and it remains the record of what Revision 1 concluded. Register **§123** records this work
package and marks **§122** `SUPERSEDED` for the parts the rulings changed.

**What the rulings changed.** §B.4 of the document states this ruling by ruling. `D-1` removes `org.create` from
`org_admin` (closing `MT-04`'s ownerless tenant); `D-2` refuses platform clinical creation and keeps cross-tenant
access only as a tenant-consented, time-boxed **support grant** (`MT-01` closed structurally); `D-3` builds a
separate platform identity plane; `D-4` makes `staff_users.organization_id` nullable, relaxed last; `D-5` adds
verified e-mail/mobile as login identifiers while the global username keeps working; `D-6` adopts `ver` + `jti`
with explicit session rows; `D-7` renames `super_admin` → **AMSDP Admin** in three reversible stages; `D-8` makes
"one managed organisation per verified person, many work memberships" a **database** rule.

**Five designs that did not exist at Revision 1.** The one-managed-organisation rule as the partial unique index
`M-9` (predicate `status='active' AND role IN ('org_admin','amsdp_admin')`) with invariants `G-M1`…`G-M5` and a
lifecycle that cannot be satisfied by a frontend check; concurrency control inside the provisioning transaction
(`SELECT … FOR UPDATE`, `409 POLICY_ONE_MANAGED_ORG`) with the four mechanisms it deliberately **does not** use
stated as such; the `ver`+`jti` session lifecycle (`M-8`) with a seven-step validation order and per-session
revocation; the verification-provider behaviour matrix that makes a missing channel a **loud `503`** rather than a
silent success, plus verified-identifier login with deterministic resolution and a migration ambiguity report; and
the **test-database provisioning design with a three-way guard** (configuration, runtime preflight, database
privilege) so that a mistake cannot reach `amsdp` or `amsdp_demo`.

**The rename is inventoried, not estimated.** A static search for `super_admin` across `.py/.js/.mjs/.json/.yml/
.yaml/.sh` found backend non-test **66 hits in 25 files**, backend tests **52 in 12**, frontend **56 in 32**,
`alembic/` **0**, `_tools/` **0**, `backend/seed/` **3 in 2** — about **175 occurrences in five classes**, of
which the third (role **values** in rows and seeds) is a **data** migration, which is why `D-7` is staged `R-1`
(alias) → `R-2` (data move, its own approval) → `R-3` (alias out, gated on a tested replacement), with `M-9a`
replacing the index predicate and `frontend/tests/permissions-mirror.test.mjs` preventing matrix drift.

**ADR-SAAS-014 is reconciled, not rewritten.** §W.2 checks the approved rulings against eight points of
`ADR-SAAS-014` / `O-SaaS-7` (IAM §8.1). Six are consistent; one is **narrower** than the ADR's intent
(`staff_users.organization_id` is retained, nullable and non-authoritative, with removal deferred); one **adds** a
constraint the ADR does not state (at most one *managed* membership, work memberships unlimited); and one changes
an as-built state on purpose (`platform.*` leaves the tenant matrix), which is why the rename and the capability
move must land in **one** package. A dated amendment is **proposed** for IAM §8.1 — the IAM document was not
edited, and the proposal awaits the owner.

**Eight blockers registered.** `B-1` no isolated test database (design + three-way guard in place, execution
blocked); `B-2` no e-mail/SMS channel (behaviour matrix in place); `B-3` `AppShell.js` is owner work in flight;
`B-4` `pages/login.js` is owner-authored and untracked; `B-5` the membership backfill has no approval; `B-6` the
`R-2` role-value move is a data act; `B-7` `MT-01`'s record-recovery question needs a read-only query; `B-8` eight
sub-decisions remain open (`D-5.1`, `D-5.2`, `D-6.1`, `D-7.1`, `D-7.2`, `D-8.1`, `D-8.2`, `I-2`) with
recommendations stated and nothing assumed.

**Thirteen packages, two of them new.** `WPA-0`…`WPA-13`: **`WPA-12`** (test-database harness and guard) sits
between the route inventory and the failing tests, because a test that cannot be executed is a document, and
**`WPA-13`** (verification channel adapter) runs beside `WPA-7`. The sequencing rule is now explicit: **nothing
begins before the Product Owner approves this revised architecture**, and the next gate is that approval — not a
decision.

**What this revision does not claim.** No test was run, no database was queried, no container read, no HTTP
request issued, no browser opened, no migration written, no deployment performed, and **no `.py` or `.js` file was
touched**. `B-1` and `B-2` make `TESTED` and `VERIFIED` unavailable for the affected packages, and the document
says so in §Q.1, §I.5 and §Z.3 rather than implying progress.

**Files in this work package:** this revision (one new row + the `SUPERSEDED` change to the V1.0 row); register
§123 (plus the `SUPERSEDED` marker on §122); the new V1.1 document. No file in `backend/` or `frontend/`, no
migration, no seed, no database act, no deployment. **Published as `700b506`** (`f11cf3e..700b506`), three files,
2394 insertions, 1 deletion, verified with `git ls-remote origin hackathon-mvp`. **Status:
`REVISED · DESIGNED · STATIC ONLY · NOT TESTED · NOT VERIFIED · NOT ACCEPTED`** — implementation `BLOCKED`
pending owner approval of the architecture and `B-1`. Open items: the eight blockers; the eight sub-decisions;
`MT-12`'s remaining handlers in the route inventory (`WPA-1`).

