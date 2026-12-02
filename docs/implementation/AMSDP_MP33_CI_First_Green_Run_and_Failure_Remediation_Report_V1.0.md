# AMSDP — MP-33: the CI first green run, and the failures it named

**Document** `docs/implementation/AMSDP_MP33_CI_First_Green_Run_and_Failure_Remediation_Report_V1.0.md`
**Date** 30 November 2026
**Work package** MP-33 (WP-I, P2) — *"CI first green run, or an explicit statement that it cannot be
executed in this environment"* (`docs/plan/AMSDP_Master_Implementation_Plan_and_Roadmap_V1.1.md` §6 WP-I)
**Authority** The Product Owner's instruction of 30 November 2026 to resume the approved, unblocked
implementation roadmap after the F-5 print half was deferred (`.clinerules` §1 level 2, §14)
**Register entry** §50 of `docs/plan/AMSDP_Work_Package_Execution_Register_V1.0.md`
**Status** **PARTIAL — frontend job GREEN (first time in the programme); backend job still RED.** MP-33
stays **OPEN**, narrowed from "no observable run" to a named, grouped list of backend failures. **Nothing is
ACCEPTED.**

---

## 1. What MP-33 asked for, and what was actually possible

The plan's acceptance is *"a green run URL/log, or a recorded BLOCKED with the reason — never a claim"*.
The blocker recorded since Wave 7 was *"CI stays 'believed fixed', not green"*: the pipeline exists, 28 runs
had happened, four were green before the feature waves, and none since.

Two facts were established in this window before any change:

1. **The repository is public**, so the Actions **API** is readable anonymously
   (`https://api.github.com/repos/shomonrobie/amsdp/actions/runs`). Run numbering, conclusions, step
   conclusions and **check-run annotations** are all available without a credential.
2. **The job log is not.** `GET /repos/…/actions/runs/{id}/logs` answers **403** anonymously, the job HTML
   page carries no log text (checked for `test session starts`, `short test summary`, `platform linux`: all
   absent), and check-run `output.title/summary/text` are `null` for Actions runs. Without an account on
   this workstation, a red pytest run was **unreadable** — which is why every previous window could only
   report "the frontend job is red at step 6".

That asymmetry is the whole reason the workflow was changed (§2) before anything was "fixed".

---

## 2. Change 1 — failure visibility (`4b3cf73`)

`.github/workflows/ci.yml`, backend job:

| Step | What it does |
|---|---|
| `Run backend tests` | `set -o pipefail; python -m pytest -q 2>&1 \| tee "$RUNNER_TEMP/pytest.log"` — keeps pytest's own output and writes it where the next step can read it |
| `Report pytest failures as annotations` (`if: failure()`) | Parses the `FAILED `/`ERROR ` lines and publishes them as **public check-run annotations**, plus the same list in `$GITHUB_STEP_SUMMARY` |

The reporting step runs **only** on failure and cannot change a job's conclusion (a job's status is decided
by the failing step). It masks nothing: the ids it publishes are the ids pytest already printed.

Verified: YAML parses (`npx js-yaml ci.yml`, rc=0); the reporting script was executed against a synthetic
pytest log and produced

```
::error title=pytest failures (2)::FAILED tests/test_a.py::test_one | ERROR tests/test_b.py::test_two | …
```

and the matching job summary (two bulleted ids). The step ran for real in runs 55, 56, 57 and 58 — its
annotations are the evidence base for §5 and §6.

**Known limit, stated rather than hidden.** An annotation message is capped (8 000 characters in this
implementation, 120 ids). Run 55's list was therefore **truncated** and must not be read as "only three
tests failed"; from `4b3cf73`+ the ids are stripped of their messages, so the same cap carries far more of
the list. Open item **O-MP33-2**.

---

## 3. Change 2 — the frontend job, which is now green (`4b3cf73`)

**Reproduced on the CI runtime, not guessed.** The runner uses Node 22 (`22.23.4`); this workstation has
24.12.0 and the local suite was green, which is exactly why the failure had never been diagnosed. Running the
same command under Node 22.23.5 via `npx node@22`:

| Runtime | tests | pass | fail | cancelled | skipped | rc |
|---|---|---|---|---|---|---|
| Node 24.12.0 (`npm test`), before | 712 | 710 | 0 | 0 | 2 | 0 |
| Node 22.23.5 (`node --test tests/*.test.mjs`), before | 712 | **685** | **3** | **22** | 2 | **1** |

All three failures were `failureType: cancelledByParent` — *"test did not finish before its parent and was
cancelled"* — in three files, and each had the same cause: **a missing `});`**, so every following test in
the file was registered as an un-awaited child of the first one. Node 24 happens to finish those children
before the parent exits; Node 22 does not.

| File | Parent test that never closed | Effect |
|---|---|---|
| `frontend/tests/queue-priority.test.mjs` | `:95` "the staff-facing reason is trimmed and safe when absent" | 6 children cancelled |
| `frontend/tests/queue-slip.test.mjs` | `:149` "the paths are the queue service paths" | 11 children cancelled |
| `frontend/tests/voice-pack-versions.test.mjs` | `:98` "rows without a numeric version are ignored…" | 5 children cancelled |

The fix adds the missing closer and removes the now-stray closer at end-of-file, restoring flat nesting.
**No assertion was changed, relaxed or removed**; the totals are identical before and after
(712/710/2), and `cancelled` goes **22 → 0**.

| Runtime | tests | pass | fail | cancelled | skipped | rc |
|---|---|---|---|---|---|---|
| Node 22.23.5, after | 712 | **710** | **0** | **0** | 2 | **0** |
| Node 24.12.0 (`npm test`), after | 712 | 710 | 0 | 0 | 2 | 0 |

All test files were then scanned for the same signature (`});` blank-line `});` at end-of-file): none
remains.

**Result: the frontend job has been green in every run since** — 55, 56, 57 (`Build` and `Run frontend
tests`, both success). Before this commit the frontend job had never been green in this programme.

---

## 4. Change 3 — a policy flag Pydantic was silently coercing (`972c9b8`)

With failures readable, run 55 named three tests, all in
`organization/tests/test_doctor_name_announcement_api.py`:
`TestOrganizationScope::test_a_non_boolean_value_is_a_422`,
`TestBranchOverride::test_a_branch_value_that_is_not_a_decision_is_a_422`,
`TestPlatformPolicy::test_a_malformed_value_is_a_422`. Each expected `422` and received `200`.

**The cause is a real defect, not a strict test.** That feature's implementation report states the contract
as *"strictly a boolean (`422` otherwise)"*, and the module already carries `_strict_flag` / `_branch_flag`
helpers that raise `422` — but the request models declared `Optional[bool]` and
`Union[bool, Literal["inherit"], None]`, and **Pydantic v2's lax mode coerces `"true"`, `"false"`, `"yes"`,
`"on"` and `1` into a real `bool` before the handler runs**. The guard could not fire: the value was already
a `bool`.

Probe, before → after (same interpreter, same tree):

```
org       'true'     -> ACCEPTED as True      -> REFUSED (ValidationError)
org       1          -> ACCEPTED as True      -> REFUSED (ValidationError)
branch    'on'       -> ACCEPTED as True      -> REFUSED (ValidationError)
branch    1          -> ACCEPTED as True      -> REFUSED (ValidationError)
platform  'yes'      -> ACCEPTED as True      -> REFUSED (ValidationError)
org       True       -> ACCEPTED as True      -> ACCEPTED as True
branch    'inherit'  -> ACCEPTED as 'inherit' -> ACCEPTED as 'inherit'
```

**Why it survived review:** the API tests that assert it produced **32 errors** when the feature was written
— they need PostgreSQL and no authorised database was available, so nothing had ever executed them. Same
class as Amendment A-6 §I.3: *a green suite proves only the import graph the suite uses.*

**Fix:** a `mode="before"` `field_validator` on each of the three models — a real `bool` (or `"inherit"`
where that is a decision) passes, anything else is a validation error and therefore `422`, `None` still
means "not supplied". The route helpers stay as defence in depth; the frontend already sends real booleans
or `"inherit"`, so no client changes.

**Behavioural change, recorded as one:** a body that previously worked because Pydantic guessed its meaning
(`{"include_doctor_name": 1}`) is now refused. That is the documented contract, and the safer direction —
this flag makes a terminal **speak a doctor's name aloud**.

Regression tests where they can run without a database:
`backend/tests/test_doctor_name_announcement_policy.py::TestMalformedBodiesAreRefused` — 16 parametrised
malformed-body cases plus the legitimate-value cases. Module: **24 → 42 passed**. Run 56's annotation no
longer contains any of the three ids.

---

## 5. Change 4 — the body two routes document and did not accept (`4a62990`)

Run 56 named twenty failures: 11 in `tests/test_attendance_cancellation_api.py`, 9 in
`tests/test_overbooking_api.py`. The first group had two message shapes:

```
{'detail': [{'type': 'missing', 'loc': ['body', 'status'], 'msg': 'Field required', …}]}
AttributeError: 'list' object has no attribute 'startswith'
```

The second is the test reading a validation-error list where it expected a sentence — the same root cause.

`POST /api/v1/appointments/{id}/no-show` and `POST /api/v1/appointments/{id}/cancel` both declared
`AppointmentStatusUpdate`, whose `status: str` is **required** — and **neither handler reads
`data.status`**: cancel always writes `CANCELLED`, no-show always writes `NO_SHOW`. The documentation
(W5.3/W5.4 report §4: *"a reason (unchanged from before this release)"*; *"keeps its two existing
requirements — `appointment.modify`, a reason"*) and both suites send `{"reason": …}`. The **documented call
answered `422 body.status Field required`.**

**Fix:** a dedicated `AppointmentReasonRequest(reason, actor)` used by both routes. The general status route
keeps `AppointmentStatusUpdate`; the no-show route keeps its own "reason required" `422` and its grace gate;
a caller that already sends `status` is unaffected (an unknown field is ignored). Recorded as a behavioural
change: the two routes no longer demand a field they ignore.

Regression test:
`tests/test_attendance_cancellation_contract.py::test_the_two_fixed_status_routes_take_a_reason_and_never_a_status`
— both signatures take `AppointmentReasonRequest`, neither takes `AppointmentStatusUpdate`, and the model's
fields are exactly `{reason, actor}`. Run 57's attendance ids no longer carry the `Field required` /
`'list' object` class.

---

## 6. Change 5 — a guard that checked the wrong file on Linux (`719bd1c`)

Run 57 also named `tests/test_queue_slip.py::test_the_standalone_route_delegates_to_the_one_url_builder`,
which passes on this workstation. Read from the code rather than guessed:

```python
tracking_source = open(slip_module.__file__.replace(
    "queuing\\slip.py", "appointment\\tracking.py"), encoding="utf-8").read()
```

On Linux `__file__` has forward slashes, the backslash replacement never matches, and the test reads
**`queuing/slip.py`** while asserting a property of **`appointment/tracking.py`** — so it passed on Windows
and failed on the runner. The failure message quoted slip.py's own docstring, which is what proved the
substitution wrong.

**Fix:** `Path(slip_module.__file__).resolve().parent.parent / "appointment" / "tracking.py"` with
`read_text(encoding="utf-8")`. No assertion changed. Verified locally: `tests/test_queue_slip.py` **36
passed**, and the asserted string (`return tracking_url(raw_token)`) is at `appointment/tracking.py:186`, so
the guard now reads the file it names. All other test files were scanned for the same Windows-only pattern:
none remains.

---

## 7. The runs, measured

All figures read from `https://api.github.com/repos/shomonrobie/amsdp/actions/runs` and the runs'
`/jobs` and `/check-runs/{id}/annotations` endpoints, anonymously, on 30 November 2026.

| Run | SHA | Frontend job | Backend job | Named backend failures |
|---:|---|---|---|---|
| 54 | `af27a68` | **failure** (step 6 `Run frontend tests`) | cancelled — superseded | log unreadable (403) |
| 55 | `4b3cf73` | **success** | failure | 3 ids — all `test_doctor_name_announcement_api.py`. The rest of the list was lost to the annotation cap (4 096 characters, measured below) and could not be recovered |
| 56 | `972c9b8` | **success** | failure | 20 ids — 11 `test_attendance_cancellation_api.py`, 9 `test_overbooking_api.py`; **no doctor-name id** |
| 57 | `4a62990` | **success** | failure | 21 ids — 9 overbooking, 6 attendance (none with `Field required` / `'list' object`), 3 `test_queue_priority.py`, 2 `test_report_export_api.py` (errors), 1 `test_queue_slip.py` |
| 58 | `719bd1c` | **success** | failure — **31 failures/errors in the title**, of which **21 ids were visible** | 6 `test_attendance_cancellation_api.py`, 9 `test_overbooking_api.py`, 3 `test_queue_priority.py`, 3 `test_report_export_api.py` (errors); **no `test_queue_slip.py` id** |

**What run 58 answered.** Two of this report's open questions closed with that single read:

- **The `test_queue_slip.py` fix holds on Linux.** Its id is absent from run 58's list. It had failed in run
  57, it passed here, and nothing else about the file changed — the `pathlib` substitution was the fix.
- **The annotation channel under-reports, and by how much.** Run 58's annotation title said **31** failures
  while its message carried **21** ids: GitHub truncates an annotation message at **4 096 characters**, not at
  the 8 000 the workflow sliced to. The ten missing ids were the tail of the list — precisely the ones the
  next fix would need. That is O-MP33-2, and it is now measured rather than suspected.

**Runs 59 and 60 — publication, and the channel's live check.**

| Run | SHA | Frontend job | Backend job | Named backend failures |
|---:|---|---|---|---|
| 59 | `9e7222f` | — | — | **cancelled** one minute after starting: run 60 superseded it (`concurrency.cancel-in-progress`). Not a failure and not counted as one |
| 60 | `67f8b6f` | **success** | failure | **68 FAILED/ERROR lines, 54 unique ids, in two annotations of 3 572 and 2 909 characters — nothing truncated** (the pytest tail line `55 failed, 1 658 passed, 3 753 warnings, 13 errors in 742.36s` arrived intact at the end of part 2/2) |

**So the chunked channel works, and it immediately showed something the old channel hid.** Run 60's ids are a
**superset** of run 58's 21 (none of the earlier ids disappeared) plus 33 new ones:

| Module | Run 58 (visible) | Run 60 |
|---|---:|---:|
| `queuing/tests/test_queue.py` | 0 visible (in the hidden 10) | included in part 1 |
| `tests/test_attendance_cancellation_api.py` | 6 | 6 |
| `tests/test_overbooking_api.py` | 9 | 9 |
| `tests/test_queue_priority.py` | 3 | 3 |
| `tests/test_report_export_api.py` | 3 errors | 13 errors + 6 parametrised failures |
| `tests/test_multidisplay.py` | 0 | 12 |
| `tests/test_dqds.py` | 0 | 8 |
| `tests/test_facility_doctor.py` | 0 | 1 |
| `tests/test_sequence3.py`, `tests/test_sequence4.py` | 0 | 1 each |

**Between runs 58 and 60 no backend file changed** — only `ci.yml` and documentation did. So the 33 extra ids
are either flakiness or an environmental boundary. The one boundary that separates the two runs is real and
recorded: run 58 started **16:19 UTC = 22:19 Asia/Dhaka**, run 60 started **18:33 UTC = 00:33 Asia/Dhaka the
next day**. Runs 54–58 all ran inside one Dhaka day; run 60 ran in the next one. The new ids sit exactly where
"today" is computed — `test_dqds_timezone_today_only`, the export day counts, multidisplay's "today's
completed consultations" estimate, and the walk-in "today's chamber". **Hypothesis, not diagnosis:** the suite
carries an implicit dependency on the facility's calendar day, and the fixtures build instants in a zone that
disagrees with `operational_now` (§8's G1 hypothesis, now with a second, independent observation). **The
measurement that settles it:** re-run the same tree (`67f8b6f`) unchanged — if the id set moves again with no
code change, it is time-dependent; if it is stable, it is residue order.

**Run 61 answered that measurement.** The documentation commit `ac4adb7` changed no backend file, so its run
was the unchanged re-run. It began **18:51 UTC = 00:51 Asia/Dhaka** — eighteen minutes after run 60, on the
same Dhaka day — and produced the **same 54 unique ids** (68 lines; the messages differ only in ordering and
pytest's timing tail), frontend **success**, backend **failure**, completed 19:04:26 UTC.

| Run | Started (UTC / Dhaka) | Lines | Unique ids | Id set |
|---:|---|---:|---:|---|
| 58 | 16:19 / **22:19, 30 Nov** | 31 | ≥21 (10 truncated) | smaller |
| 60 | 18:33 / **00:33, 1 Dec** | 68 | 54 | superset of 58's |
| 61 | 18:51 / **00:51, 1 Dec** | 68 | 54 | **identical to 60** |

So the suite is **stable across an unchanged re-run**: residue order and run-to-run flakiness are excluded as
the explanation for the 33 extra ids. The only remaining difference between run 58 and runs 60–61 is the
facility's calendar day. That is still correlation, not diagnosis — the day has not been proven to be the
cause, and one run of the same SHA in the middle of the Dhaka day (or `TZ` pinned in the job) is the next
measurement. **O-MP33-4 narrows from "flaky or clock" to "clock, or state that changes once a day".**

Runs 47, 48, 50, 51, 53 were `cancelled`, not failed: the workflow sets
`concurrency: {group: ci-${{ github.ref }}, cancel-in-progress: true}`, so a push that supersedes another
cancels the older run. That is by design and is not counted as a failure anywhere in this report.

**The one number that matters:** the frontend job's `Build` and `Run frontend tests` have been **green in
every run since `4b3cf73`**. Before it, the frontend job had never been green in this programme.

---

## 8. What is still red, and what each group looks like

Grouped by the id's module from run 57. **These are observations plus hypotheses, not diagnoses**: every one
of them needs a database the suite may write to, which §13.5 of `.clinerules` does not permit on this
workstation. Each hypothesis names the measurement that would confirm or kill it.

**G1 — attendance / cancellation (6 in run 57).**

| Id | Failure |
|---|---|
| `test_a_visit_that_has_not_started_is_not_flagged` | `assert True is False` — a visit 60 minutes in the future is reported as a potential no-show |
| `test_a_configured_grace_moves_the_threshold` | `assert True is False` |
| `test_a_no_show_cannot_be_confirmed_before_the_grace` | `assert 200 == 422` — a confirmation *before* the grace was accepted |
| `test_a_no_show_confirmed_after_the_grace_is_recorded_with_its_numbers` | `assert 120 == 15` — default grace, not the configured one |
| `test_the_policy_endpoint_publishes_and_bounds_both_features` | `assert 120 == 15` — the written grace is not the one read back |
| `test_outside_the_deadline_a_receptionist_may_still_cancel` | `assert 403 == 200` |

Two hypotheses fit the first three and the last: the fixtures build their instants in one zone while the
service reads `operational_now` from the facility's (`Asia/Dhaka`), so a "future" visit is already hours
overdue and the grace/deadline gates decide the opposite of what the test intends. The `120 == 15` pair is
separate: the policy written through the endpoint is not the policy the gate reads. **Measurement that
settles it:** one run with `TZ=Asia/Dhaka` in the job, or one assertion comparing
`make_appointment(start_offset_minutes=60)`'s stored `start_time` against the service's
`operational_now`.

**G2 — overbooking (9).** Every id is `overbooking_not_in_scope: … not permitted for this doctor`, although
the test configured an allowance through the policy endpoint. Hypothesis: the policy the booking path reads is
not the one the endpoint wrote (same shape as G1's `120 == 15`), or the scope keys (doctor / schedule /
branch / date window) do not match how the guard resolves them. **Measurement:** read the organisation's
policy block back after the PUT and compare it with what `_overbooking_allowance(...)` sees.

**G3 — queue priority (3).** `assert 404 == 200` (a granted doctor may not prioritise), a concurrent-assignment
assertion of `[200]`, and an order assertion `['P-001','P-002','P-003'] != ['P-003','P-001','P-002']`.
Hypothesis: the doctor-scope fixture grants the capability on a different branch than the entry's, and the
ordering assertions depend on that first case. **Measurement:** print the entry's `branch_id` and the grant's
scope in the failing test.

**G4 — report export (2 in run 57, 3 in run 58; errors, not failures).**
`sqlalchemy.exc.IntegrityError … appointments_patient_id_fkey` during teardown: the suite deletes patients
while appointments still reference them. Hypothesis: cleanup order in the shared fixture. **Measurement:** the
fixture's delete order, read from source.

**Fixed in this window:** G5 (`test_queue_slip.py`, the Linux path defect, §6) and the `422 body.status` class
(§5), and the doctor-name coercion class (§4) — each confirmed by the disappearance of its ids between runs.
G5's disappearance is the cleanest of the three: run 57 named it, run 58 did not, and no other change touched
that file.

**G6 — the day-boundary family (new in run 60, §7).** Eight `tests/test_dqds.py`, twelve
`tests/test_multidisplay.py`, six parametrised and nine further `tests/test_report_export_api.py` ids, one
`tests/test_facility_doctor.py`, one each in `tests/test_sequence3.py` and `tests/test_sequence4.py`, plus
`queuing/tests/test_queue.py` ids that run 58 had hidden. They had **no** code change between runs 58 and 60;
what changed is that run 60 started after **Asia/Dhaka midnight**. Hypothesis: implicit "today" dependence.
**Measurement:** one unchanged re-run of `67f8b6f`; a stable id set means residue, a moving one means clock.

---

## 9. Statuses, at the grade `.clinerules` §7 permits

| Item | Before this window | After | On what evidence |
|---|---|---|---|
| **MP-33 — CI first green run** | BLOCKED: *"no observable run"* | **OPEN — narrowed twice over**: the **frontend job is green** and the **backend job is red with named, grouped failures** | runs 55–58, read from the Actions API |
| Frontend suite under the CI runtime (Node 22) | 712 tests, 3 failed, 22 cancelled | **712 / 710 / 0 fail / 2 skipped**, on Node 22 **and** Node 24 | two local runs + the CI job |
| CI failure visibility | none: the log answers 403 anonymously | **annotations + job summary**, verified live in four runs | the `Report pytest failures` step in runs 55–58 |
| Doctor-name policy validation | Pydantic coerced `"true"`, `"yes"`, `"on"`, `1` | **strict** — validation error, hence `422` | probe before/after, 42 module tests, run 56's list |
| No-show / cancel request body | required `status`, which the handler ignores | **reason-only** (`AppointmentReasonRequest`) | 85 tests, run 57's list |
| `test_queue_slip.py` tracking-source guard | read the wrong file on Linux | **reads `appointment/tracking.py` on both platforms** | 36 tests locally, **and its id is gone from run 58's list** — the Linux verdict |

**Frontend job = VERIFIED**: the GitHub run is a second, independent artefact, not this workstation.
**Backend job = still red.** MP-33 as a whole is therefore **not** complete, and **ACCEPTED: nothing** — no
owner signature exists for any row above, and acceptance is the Product Owner's separate act.

---

## 10. Boundaries actually observed

- **No database was opened, created, migrated, seeded, reset or read** on this workstation.
  `backend/tests/test_queue_slip.py`, `test_attendance_cancellation_contract.py` and
  `test_doctor_name_announcement_policy.py` are database-free; the one run that could have reached a
  database was pointed at a deliberately unreachable DSN
  (`postgresql+psycopg2://amsdp:…@127.0.0.1:59999/never`) and produced **11 connection errors**, reported
  as **unexecuted, not as passing**.
- **The CI database is GitHub's, not the project's.** The workflow's `services: postgres:16-alpine` is an
  ephemeral service container created and destroyed inside each run; nothing in this window touched `amsdp`,
  `amsdp_demo`, the Ubuntu host, or any deployed service.
- **No migration, no deployment, no container restart, no image rebuild.**
- **No secret was read, quoted or committed.** The only credential-shaped strings in the workflow are CI-only
  literals on the ephemeral service container (`ci-not-a-secret`), already in the file before this window.
- **No destructive git command.** `--amend` was used once on an **unpublished** commit to remove a UTF-8 BOM
  from its subject; every pushed commit is append-only, and no force-push, reset, clean, stash or branch
  deletion occurred.

---

## 11. The F-5 instruction this window also carried

The Product Owner recorded the **physical thermal print** as **DEFERRED** (hardware unavailable), keeping the
phone scan and the rendering **VERIFIED** and **F-5 OPEN — partially verified**, with no further request for a
print confirmation while the printer is absent. Recorded in F-5a preparation record **§21**, the A-6b report
(a second addendum), the F-1 remediation report **§10.2**, the phone checklist **§7.1**, register **§50** and
the master roadmap **Appendix J (Amendment A-7)**. **F-5 is not VERIFIED and not ACCEPTED**; only its print
criterion is deferred, and deferral is not a pass.

---

## 12. Governance and skill compliance (`.clinerules` §6)

| Requirement | How it was met |
|---|---|
| §2 — automatic routing | Domains: CI/quality gates, backend API validation, multi-tenant policy routes, documentation. `docs/governance/AMSDP_Docs_Index_V1.0.md` read first; plan V1.1 (Appendices A–I), register §§31–49, the Wave 7 readiness plan and the W5.3/W5.4 report were read in this session |
| §2 step 4 / §5 — skills | **No skill package is installed** (no `.clinerules/skills/`, `.claude/skills/`, repo `skills/`). None is claimed; governance documents were used instead |
| §3 — non-negotiables | No secret quoted; `organization_id` remains the only tenant key; nothing outside `docs/` and the five code/test files was written; no audit row was written or edited |
| §7 — evidence standard | IMPLEMENTED / TESTED / VERIFIED / ACCEPTED kept apart in §9; hypotheses labelled as hypotheses in §8; the annotation channel's cap stated in §2 |
| §9 — execution boundaries | Tests were run because the Product Owner's instruction explicitly asks for them (item 3). No server, container, deployment or database was started here; output was kept to summaries, no log dumps |
| §13 — environment and database access | §13.5 governed: no test database was created, no purging suite was pointed at `amsdp`, and the one potentially database-touching run used an unreachable DSN |
| §14 — git authority | Four code/test commits plus documentation commits, each a coherent step, each reviewed before staging, each pushed to `hackathon-mvp` with `git ls-remote` verified equal to local `HEAD` |
| §11 / §12 — documentation | This report is written to `docs/implementation/` (its subject folder); the index gained a revision in the same task; no file was moved, renamed or deleted, so no migration-manifest entry arises |

---

## 13. Open items

| ID | Item | Status |
|---|---|---|
| **O-MP33-1** | The backend job's remaining failures (G1–G4, §8) are the **first execution** of suites written across Waves 4–6; nothing had ever run them, so their expectations were never compared with the implemented routes. Fixing them needs a package that can execute database-backed tests — a disposable database, or CI runs used as the loop, as this window began to do | **NEW, OPEN — the next recommended work package** |
| **O-MP33-2** | The annotation channel under-reported: GitHub caps an annotation message at **4 096 characters** (run 58: 31 failures, 21 ids visible). **Fixed in `67f8b6f`** — the ids are split across annotations inside a 3 600-character budget, each titled `part k/n`. Verified locally against synthetic logs (31 short ids → one 1 239-character annotation; 31 long ids → 3 497 + 407) and **live in run 60**: 68 lines / 54 unique ids in two annotations of 3 572 and 2 909 characters, pytest's own tail line intact | **FIXED — VERIFIED (run 60)** |
| **O-MP33-4** | Run 60, whose tree differs from run 58 only in `ci.yml` and documentation, produced **33 ids run 58 did not** — and it started just after Asia/Dhaka midnight. Either the suite depends on the facility calendar day or on residue order. Settling it needs one unchanged re-run of the same SHA, or `TZ` pinned in the job | **NEW, OPEN** |
| **O-MP33-3** | The frontend job pins Node 22 while this workstation runs 24.12.0 — the divergence that hid the `cancelledByParent` defects. Either pin the workstation or add a Node 24 job | **NEW, OPEN** |
| **O-F5-1** | Redacted phone screenshot for F-5 | OPEN (unchanged) |
| **O-F5a-5**, **O-F1-1**, **O-F1-2** | Demo overlay base URL; test-suite residue in `amsdp`; no GitHub credentials on the Ubuntu host | OPEN (unchanged) |

---

## 14. Publication

| Commit | Subject | Files |
|---|---|---|
| `4b3cf73` | `fix(ci): close the swallowed test blocks, and make pytest failures public` | 3 test files + `ci.yml` |
| `972c9b8` | `fix(organization): refuse a coerced doctor-name policy value` | 1 module + 1 test module |
| `4a62990` | `fix(appointment): give the no-show and cancel routes the body they document` | 1 module + 1 test module |
| `719bd1c` | `fix(tests): build the tracking-source path with pathlib, not a Windows string` | 1 test module |
| `9e7222f` | `docs: record F-5's deferred print half and MP-33's first measured CI state` | this report, register §50, roadmap Appendix J, Docs Index Revision 100, the F-5 deferral in four documents, `ci.yml` annotation format |
| `67f8b6f` | `fix(ci): publish every pytest failure id, not the first 4 KB` | `ci.yml` annotation step |
| `ac4adb7` | `docs: read back runs 58-60 and record what the fixed channel showed` | this report, register §50.13–§50.15, Docs Index Revision 100 addendum |

Each code commit was pushed to `origin/hackathon-mvp` with `git ls-remote origin hackathon-mvp` equal to the
local `HEAD` at the time of writing. The documentation commit's own SHA cannot appear inside itself; it is
written back by a follow-up commit, as every earlier register section does.

---

## 15. Second window — run 65 settles the day question, and the reasons name three defects

### 15.1 The runs

| Run | SHA | Begun (UTC / Dhaka) | Frontend | Backend | Lines / unique ids | Notes |
|---:|---|---|---|---|---:|---|
| 62 | `3f64fc3` | 19:07 / 01:07 | — | cancelled | — | superseded by 63/64 (`cancel-in-progress`) |
| 63 | `4eb601f` | 19:09 / 01:09 | — | cancelled | — | superseded by 64 |
| 64 | `f983c0a` | 19:10 / 01:10 | success | failure | 68 / **68** | documentation only; same backend tree as 60-61 |
| 65 | `c3d0a42` | 06:23 / **12:23** | success | failure | 31 / **31** | first run mid-Dhaka-day: **37 ids gone, 0 new** |
| 66 | `1e629b6` | 06:52 / 12:52 | success | failure | 31 / **31** | after the day-coupling fix: identical set, 0 new |

### 15.2 O-MP33-4 is settled, and it was never "after midnight"

Run 65 is the measurement §7 asked for: the same backend tree as runs 60, 61 and 64, begun in the middle of the
Dhaka day. It returned **31 ids and not one new one**; all **37** of run 64's extra ids were absent. So the suite
does not change overnight — it changes when the **runner's UTC date and the facility's Asia/Dhaka date disagree**,
which is 18:00–24:00 UTC (00:00–06:00 Dhaka). Runs 60, 61 and 64 began inside that window and carried the 37;
runs 58, 65 and 66 began outside it and did not.

**The cause was in the tests, not the services.** `TODAY = date.today()` is the runner's date; the queue board
(`queuing/display.py:407`), the DQDS board and walk-in registration all date a visit with `operational_today()`
— `organizations.timezone`, Asia/Dhaka — and `/queue/enqueue` stamps the entry with the facility day. Inside the
window the fixtures filed their rows under a day no board reads.

**Fixed in `1e629b6`** — `tests/test_dqds.py`, `tests/test_multidisplay.py`, `tests/test_sequence3.py` (whose
`TODAY` `test_sequence4.py` imports) and `queuing/tests/test_queue.py`, 27 call sites — with no assertion and no
service changed, plus `TZ: UTC` pinned in the job so a test that reaches for the process clock fails on every run
rather than on six hours of them. **Status: IMPLEMENTED, part-TESTED.** Run 66 shows no regression at this hour;
the proof that the 37 stay gone is a run begun after 18:00 UTC, and it has not happened yet.

### 15.3 The annotation channel now carries reasons (`c3d0a42`)

The step had been keeping the left half of each `FAILED … - <reason>` line — ids without reasons. A run of **68
ids and not one reason** cannot be fixed: an id says which test to open, only the reason says what is wrong. The
step now publishes two series — `pytest failures` (id **and** reason, 200 characters each) and `pytest reasons`
(the one-line tracebacks `--tb=line` produces, the only evidence an ERROR carries) — chunked inside the same
3 600-character budget, capped at 8 annotations, with warning-shaped lines (including Pydantic's
`…DeprecatedSince20`) excluded. Run 66's shape: `failures (31) part 1/2` 3 533 chars, `part 2/2` 3 526,
`reasons (24)` 3 319 — nothing truncated, pytest's tail line intact.

**That channel found all three defects below in one read.** The 24 reasons were 18 failure lines plus 6 Pydantic
deprecations; the 13 report-export ids are ERRORs whose reason pytest prints on the id line itself.

### 15.4 What the reasons said — three defects, all of them in the tests

| Group | Ids | What the reason showed | Fix |
|---|---:|---|---|
| **G1** attendance | 6 | `assert True is False` twice on a visit *not yet started*: `make_appointment` built the start from `datetime.now()` (runner, UTC) while `attendance.py` compares against `operational_now()` (Dhaka), so "+60 minutes" was hours overdue. Separately `assert 120 == 15` twice: `set_policy()` writes `organization.config` and nothing restored it, so a `no_show_grace_minutes=120` written by an earlier test was still in force for a later test asserting the documented default | start built from `operational_now()`; `organization.config` snapshotted and restored per test |
| **G2** overbooking | 9 | every refusal read `overbooking_not_in_scope: … not permitted for this doctor` on tests that had configured a **branch** or a **date** scope: `set_policy()` *merges* into the block, so a doctor scope written by one test survived into every test after it; the ceiling test found overbooking already enabled (`assert True is False`), and an in-window override expected `201` and got `422` | the same snapshot/restore, over both organizations |
| **G4** report export | 13 (ERRORs) | `appointments_patient_id_fkey`: the organization-isolation test inserted an `OTHER_ORG` appointment naming **this** organization's patient — not a valid business row. `purge_org()` deletes patients, the key refused it, and because the failure landed in fixture setup every later test in the module errored on the same row | the foreign row is well formed (its own organization's branch, doctor and patient); `purge_org()` also removes an appointment naming one of the organization's patients even when it claims another organization |
| **G3** queue priority | 3 | `assert 404 == 200` for a doctor holding the grant, `[200]`, and an order that did not change. Not diagnosed beyond those three reasons — the next read is the prioritise route's scope resolution against the grant the fixture writes | **open — O-MP33-5** |

**Fixed in `21d3513`.** No service was changed in this window: all three diagnosed groups were defects in what the
suite *assumed* — about the clock, about state inherited from the previous test, and about a row that was never
valid. **Run 67 is the check**; until its ids disappear these are IMPLEMENTED and not VERIFIED.

### 15.5 The §13 table, updated

| ID | Status after this window |
|---|---|
| **O-MP33-1** | **OPEN, reduced.** 68 → 31 in the window (37 day ids fixed, `1e629b6`); 31 → pending run 67 (G1, G2, G4 fixed in `21d3513`). G3 (3 ids) still undiagnosed |
| **O-MP33-2** | **CLOSED — extended.** The cap was fixed in `67f8b6f` (VERIFIED, run 60); the channel now also carries **reasons** (`c3d0a42`), verified live in run 66 |
| **O-MP33-4** | **SETTLED.** Not "after Dhaka midnight" but *UTC date ≠ facility date* (18:00–24:00 UTC), proven by run 65's 31 against run 64's 68 on the same backend tree. Mechanically fixed in `1e629b6`; **the fix is not yet verified inside the divergent window** |
| **O-MP33-5** | **NEW, OPEN.** The three `test_queue_priority.py` ids, with their reasons recorded and no diagnosis yet |
| **O-MP33-3**, **O-F5-1**, **O-F5a-5**, **O-F1-1**, **O-F1-2** | OPEN (unchanged) |

### 15.6 Publication in this window

| Commit | Subject | Files |
|---|---|---|
| `c3d0a42` | `ci: publish the reason each test failed, not only its id` | `ci.yml` |
| `1e629b6` | `test: read the facility clock, not the runner's, for "today"` | 4 test modules + `ci.yml` |
| `21d3513` | `test: stop the runner's clock and one test's policy deciding another test's answers` | 4 test modules |

Each was pushed to `origin/hackathon-mvp` with `git ls-remote` equal to local `HEAD`. Nothing in this window is
**ACCEPTED**, and the day-coupling fix is the one item whose proof is still outstanding.

### 15.7 Run 67 — the check, and it passed for three of the four groups

| Run | SHA | Begun (UTC / Dhaka) | Frontend | Backend | Ids | pytest tail |
|---:|---|---|---|---|---:|---|
| 67 | `21d3513` | 07:04 / 13:04 | success | failure | **3** | `3 failed, 1723 passed, 3753 warnings` — **no errors** |

**68 → 31 → 3.** Run 67 lost **28 of run 65's 31 ids and added none**: all six `test_attendance_cancellation_api.py`
ids, all nine `test_overbooking_api.py` ids and all thirteen `test_report_export_api.py` errors are gone. The
report-export group went from 13 errors to zero errors in the same run, which is the purge-order fix holding.
**G1, G2 and G4 are therefore fixed and observed fixed on GitHub — TESTED and VERIFIED, not merely implemented.**

What is left is G3 and only G3:

```
FAILED tests/test_queue_priority.py::test_a_granted_doctor_may_prioritise_their_own_patient_only  -- assert 404 == 200
FAILED tests/test_queue_priority.py::test_two_concurrent_assignments_leave_a_unique_ordered_queue -- [200]
FAILED tests/test_queue_priority.py::test_the_staff_list_reflects_the_new_order                 -- ['P-001','P-002','P-003'] != ['P-003','P-001','P-002']
```

Three ids, one module, reasons recorded above and no diagnosis yet — **O-MP33-5**. The backend job is still red,
so **MP-33 is still not complete** and nothing here is ACCEPTED.

### 15.8 G3, first read — hypotheses with their measurements, not a diagnosis

Three observations, read from the code; none of them is proven, and each names the measurement that would settle
it.

1. **The 404 on a granted doctor.** `priority.set_priority` calls `_require_reorder` *first* (403 when
   `queue.reorder` is absent), and only then `_locked_entry`, whose last check is
   `auth.can_access_doctor(entry.doctor_id)` for role `doctor`/`assistant`. `can_access_doctor` answers from
   `assigned_doctor_ids`, which `common/auth.py:280-286` loads from `staff_doctor_assignments` **first** and only
   falls back to the legacy `StaffUser.doctor_id` when that table has **no row** for the user. The test writes the
   legacy column (`doctor.doctor_id = DOC`) and grants `queue.reorder`; it never writes an assignment row. So the
   404 means the *effective* scope was empty — either an assignment row for that user already existed, or the
   grant was not visible to the auth read. **Measurement:** read `staff_doctor_assignments` for that staff user
   inside the test, before the call, and print `auth.assigned_doctor_ids` for the same identity.
2. **The concurrency id.** `results.count(200) == 2` failed with `results == [200]` — one entry, not a refused
   second one. A thread that raised before `results.append` produces exactly that, and `_locked_entry` /
   `_active_queue` both take `FOR UPDATE`, which is where a lock timeout or deadlock would surface.
   **Measurement:** catch and record the exception in the thread, then re-run; the message names the cause.
3. **The order that did not change.** After a `200` assignment, `/api/v1/queue?doctor_id&date&branch_id` returned
   the tokens in their old order, while `queuing/main.py:289` orders by `QueueEntry.position`. The sibling test at
   line 177 asserts positions *do* change after the same call, so this is not "priority never moves rows".
   **Measurement:** read `position` for the three rows between the POST and the GET.

**One harness gap this read also found, recorded for the next pass:** `purge_org` deletes `DoctorBranch` and the
capability grants but **never** `staff_doctor_assignments`, so a doctor-scope test can inherit an assignment written
by an earlier test exactly as the policy block did before `21d3513`. That is a candidate cause for (1), and a
candidate defect in its own right.

**End of the second window.**

## 16. Third window — O-MP33-5 diagnosed, the last id fixed twice, and the backend job green

### 16.1 The three reasons were three different kinds of defect

Run 67 left one module and three ids. Each was diagnosed from code and measurement **before** anything was edited,
and each turned out to belong to a different class. None was weakened, skipped or marked xfail.

1. **`-- assert 404 == 200` (`test_a_granted_doctor_may_prioritise_their_own_patient_only`) — a fixture defect.**
   §15.8's hypothesis (1) was close but wrong in its mechanism: the refusal was not an *inherited* assignment but
   the **absence** of one. Since **PO-RBAC-01** `staff_doctor_assignments` is the authoritative doctor scope;
   `common/auth.py` reads the legacy `StaffUser.doctor_id` only when that table has no row for the user, and
   migration `f8a1b2c3d4e5` backfilled the table from the legacy column. The table exists, so the legacy column is
   never read: `_seed` wrote `doctor.doctor_id` alone, `assigned_doctor_ids` came back empty, and the route's
   `can_access_doctor` answered **404 — correctly**, for a doctor with no assignment. Fixed in the fixture: `_seed`
   now writes the assignment row (in `f8a1b2c3d4e5`'s shape) *and* the legacy column, and `_purge` deletes
   assignment rows **before** the staff user and the doctor, so no later module inherits doctor scope — §15.8's
   harness gap, closed for this module. No route changed and no assertion was relaxed. A new regression pins the
   rule: `test_a_granted_doctor_without_an_assignment_still_sees_nothing` grants `queue.reorder`, revokes the
   assignment, and requires **404**, an unchanged level, and exactly one `queue.priority.denied` audit row —
   asserted on `row.target_id`, not only on the action name.
2. **`-- [200]` (`test_two_concurrent_assignments_leave_a_unique_ordered_queue`) — a product defect**, and then a
   second one behind it. §16.2 is the whole of it.
3. **`-- ['P-001','P-002','P-003'] != ['P-003','P-001','P-002']` (`test_the_staff_list_reflects_the_new_order`) —
   a test-isolation defect.** `test_flag_only_records_the_flag_and_moves_nobody` sets the product
   `queue_config.priority_policy` to `flag_only` and nothing restored it, so this test and the one after it ran
   under a policy that answers `200` and moves nobody. The same class as G2, in a different module, and found the
   same way: by asking what the *previous* test left behind. `_reset_priority_policy()` now runs inside `_seed`
   and pops `priority_policy` for both organizations the module uses.

### 16.2 The concurrency id: a deadlock, then a lost update, then a lock on the decision

Three runs were needed, and the middle one is the reason the last one is not accepted on its own.

- **Run 69** failed with `[200]`: one thread never appended a result. Reading `set_priority` showed why —
  `_locked_entry` locked the target row and `_active_queue` then locked the queue, so two callers took the same two
  locks in **opposite** order and PostgreSQL killed one as the deadlock victim.
- **`aaa1961`** replaced both with a lock-free scope read (`_scoped_entry`) followed by **one** `SELECT … FOR UPDATE`
  over that doctor's whole day queue, ordered `position, created_at, id` — the order the contract test in
  `test_queue_priority_contract.py` requires, kept deliberately.
- **Run 71**, the first run to contain `aaa1961` (run 70 was cancelled by the following push), returned exactly
  **one** id: the same test, a different failure — two `200`s and `assert 2 == 3` on the distinct positions. Two
  entries left sharing position 1 is a **lost update**: both decisions read the queue before either wrote it. No
  serialised execution can produce it, so the row lock was not serialising the *decision*.
- **Run 72** went green on the same product code. That is exactly why run 72's green could not close the id: an id
  that fails in 71 and passes in 72 on identical product code is intermittent, and a passing run does not say which
  happened.
- **`5c5790d`** serialises the decision instead of relying on which rows a plan happens to hold:
  `_serialise_queue_decisions()` takes a **transaction-scoped advisory lock** on
  `(organization_id, doctor_id, date)` before anything is read, and PostgreSQL releases it with the transaction, so
  a refusal that commits its denial row releases it too. Nothing else in the service takes that key and no caller
  takes a second one, so it cannot form a cycle with the row locks the rest of `queuing` uses; the ordered row lock
  stays as the second line.
- **The proof is a test, not a green run.**
  `test_a_second_decision_on_the_same_queue_waits_for_the_first` holds the lock in one transaction, asks for it from
  a second, and requires the second call to still be waiting after 0.5 s and not to return before the first rolls
  back. On the pre-`5c5790d` code that assertion fails whatever the scheduler does, which is the property a green
  run of an intermittent id cannot give.

### 16.3 O-MP33-4 — the mechanism is pinned by a test; the divergent window is still unvisited

Two window-only ids survived `1e629b6`, and neither was in a module it touched:

- `test_facility_doctor.py::…::test_walk_in_takes_todays_chamber_and_degrades_without_one` picked its weekday from
  `datetime.now().weekday()` — the **runner's** zone — while the chamber it looked for was keyed to the
  **facility's** day. It now uses `operational_today(session, ORG).weekday()`.
- `test_sequence4.py::…::test_appointment_check_in_allocates_from_the_shared_counter` imports `TODAY` from
  `test_sequence3`, so `1e629b6` had already cured it; it needed no second edit, and saying otherwise would have
  been a claim without a change.

The new `backend/tests/test_facility_clock.py` (13 tests, no database) makes the coupling observable without waiting
for the clock: it freezes `common.timeutil.datetime` and proves the facility date is the UTC date **+1** at 19:30 UTC
— the divergent window — agrees at 06:00 UTC, changes at 17/18/23 UTC, and diverges the other way for a west-of-UTC
facility (`Pacific/Midway`); an AST scan over the six day-coupled fixtures forbids `date.today()` and zone-less
`datetime.now()`, and the module asserts `TZ: UTC` is still pinned in `ci.yml`.

That is a deterministic test of the mechanism, **not** the proof this report has been asking for since §11: what is
still missing is a suite run **begun between 18:00 and 24:00 UTC** with no day id in it. It cannot be manufactured
at 09:00 UTC. The procedure is to dispatch or push on `hackathon-mvp` inside that window; until that exists,
**O-MP33-4 is IMPLEMENTED and TESTED, and end-to-end PENDING.**

### 16.4 The runs

| Run | SHA | Frontend | Backend | Ids | What it measured |
|---:|---|---|---|---:|---|
| 69 | `4bd302e` | success | failure | 3 | G3 as published, plus the deadlock behind `[200]` |
| 70 | `aaa1961` | cancelled | cancelled | — | superseded by `555b14d` before it finished; measures nothing |
| 71 | `555b14d` | success | **failure** | **1** | the first run containing G3's three fixes: 3 → 1, and the survivor failed for a **new** reason (`2 == 3`) |
| 72 | `467ade3` | success | **success** | **0** | green, but on diagnostic-only changes to the product |
| 73 | `5c5790d` | success | **success** | **0** | green with the advisory lock **and** its deterministic test |
| 74 | `251993c` | success | **success** | **0** | documentation only — a genuine third sample of run 73's product code |

Runs 72, 73 and 74 are three consecutive greens, and 73 and 74 exercise the mechanism the 71-failure did not. Run 74
is docs-only, so it measures exactly run 73's product tree: the third sample is what an intermittent id needs more
than one passing run. Documentation commits are not recorded individually — chasing each one would never terminate — so
the last run recorded here is 76; the commit that carries these words is measured by CI like any other, and its own
result is deliberately not part of this record (it is reviewable on GitHub). Exact pytest tails are not quoted for
72–74: the job log needs authentication this session does not have, and the reason channel (§15.3) publishes only on
failure — an invented tail would be worse than an absent one.

### 16.5 The §15.5 table, updated

| ID | Status after this window |
|---|---|
| **O-MP33-1** | **CLOSED for the backend job.** 68 → 31 → 3 → 1 → **0** (runs 64, 65, 67, 71, 73), and green again in 74. The backend job is green |
| **O-MP33-2** | **CLOSED** (unchanged — `67f8b6f` cap, `c3d0a42` reasons) |
| **O-MP33-4** | **Mechanism fixed and pinned**: `1e629b6` + `555b14d` + `test_facility_clock.py`. **End-to-end PENDING** a run begun 18:00–24:00 UTC |
| **O-MP33-5** | **CLOSED.** Three ids, three classes, all diagnosed before editing: fixture (`_seed`/`_purge` + new regression), product (deadlock, then lost update → advisory lock + deterministic test), test isolation (`_reset_priority_policy`) |
| **O-MP33-6** | **NEW, OPEN.** `purge_org` in `tests/amsdp_test_support.py` still does not delete `staff_doctor_assignments`; only this module's own `_purge` does |
| **O-MP33-3**, **O-F5-1**, **O-F5a-5**, **O-F1-1**, **O-F1-2** | OPEN (unchanged) |

### 16.6 What is verified, and what is not

- **VERIFIED on GitHub**: the backend job green in runs 72, 73 and 74 (independent artefact: the workflow run list);
  the frontend job green in all three.
- **VERIFIED by a test that cannot pass by luck**: the advisory lock serialises two decisions on one queue-day.
- **TESTED locally**: `py_compile` on both files, the 46 `test_queue_priority_contract.py` tests (the `ORDER BY`
  contract the lock must satisfy) and the 13 `test_facility_clock.py` tests — **59 passed**.
- **NOT run here**: every database-backed module in this window's diff. There is no authorised test database on
  this workstation (§13.5) and these modules purge fixed organizations, so CI is the instrument — which is why the
  three ids were measured on runs 69–73 rather than claimed from a local run.
- **ACCEPTED**: nothing. **MP-33 is not complete** as defined: three of its conditions hold (backend green,
  frontend green, regression coverage), and two do not — the divergent-window proof (§16.3) and the register and
  index entries that carry this window, which follow in the same commit as this section.

### 16.7 The harness gap this window deliberately left open

`purge_org` in `tests/amsdp_test_support.py` still never deletes `staff_doctor_assignments`. §15.8 found it and this
window fixed the consequence only inside `test_queue_priority.py`'s `_purge`, because the shared helper's contract is
consumed by many modules that cannot be executed here — changing it blind would trade one known defect for an
unknown number of them. It is recorded as **O-MP33-6** with the exact edit it needs.

### 16.8 Governance and skill compliance (`.clinerules` §6)

- **Applicable governance**: §3 (non-negotiables — the 404 stays non-disclosing, denials stay audited, and the new
  regression asserts the audit row), §7 (evidence grades, kept apart in §16.6), §9 (no destructive Git; nothing was
  reset or cleaned), §11/§12 (read the index, then the report and the register; wrote back to `docs/`), §13.5 (no
  destructive run against `amsdp`), §14 (one work package per commit, diff reviewed, `ls-remote` checked).
- **Skills**: none installed in this workspace, as recorded in `.clinerules` §5 — no skill was used and none is
  claimed.
- **Deviations**: the DB-backed modules are unverified locally (§13.5); the divergent-window proof is outstanding;
  `467ade3` was diagnostic-only and its green run is not treated as evidence of product behaviour; run 70 measured
  nothing because it was superseded.

### 16.9 Publication in this window

| Commit | Subject | Files |
|---|---|---|
| `aaa1961` | `MP-33: fix the three remaining priority failures at source (O-MP33-5)` | `queuing/priority.py`, `tests/test_queue_priority.py` |
| `555b14d` | `MP-33/O-MP33-4: fix the last window-only failure and prove the clock from frozen instants` | `tests/test_facility_doctor.py`, `tests/test_facility_clock.py` (new) |
| `467ade3` | `MP-33: make the concurrency failure say what the queue looked like (diagnostic)` | `tests/test_queue_priority.py` |
| `5c5790d` | `fix(queuing): serialise priority decisions on the queue-day, not on row luck` | `queuing/priority.py`, `tests/test_queue_priority.py` |

The documentation commit carrying this section cannot record its own SHA; register §51.9 states the same.

### 16.10 The fourth sample — run 75 failed, and it was not the concurrency id

This subsection was appended after §16.9 was published, and §16.4 is left as it was written. That matters, because
run 75 **refuted the argument §16.4 made**: 72, 73 and 74 were green, and the very next run of the *same* product
tree was red.

| Run | SHA | Begun (UTC) | Frontend | Backend | Ids | pytest tail |
|---:|---|---|---|---|---:|---|
| 75 | `1a35639` | 10:07 | success | **failure** | **1** | `1 failed, 1740 passed, 3752 warnings in 711.74s` |
| 76 | `0200753` | 10:25 | success | **success** | **0** | — (green; the log needs authentication, §16.4) |

The id was **not** the priority concurrency test:

```
FAILED patient/tests/test_patient_facility_day.py::test_operational_today_follows_the_facility_zone_not_the_process_zone
  -- AssertionError: (datetime.date(2026, 12, 2), datetime.date(2026, 11, 30))
```

**The cause, in arithmetic.** That test compares the facility date in `Pacific/Kiritimati` (UTC+14) with
`Pacific/Midway` (UTC−11). They are **25 hours** apart, so the gap between their calendar dates is **one day for 23
hours of the UTC day and two days between 10:00 and 11:00 UTC** — in that hour the eastern zone has crossed midnight
and the western one has not reached it. The module's docstring claimed the dates "differ by exactly one day at every
instant of the year" and the assertion was `(east - west).days == 1`. Run 75 began at **10:07 UTC**, one minute into
the band the assertion excluded. `operational_today()` was answering correctly both times: 00:07 on 2 December in
Kiritimati, 23:07 on 30 November in Midway. **A test defect, of the same family as O-MP33-4** — an assertion that
read the wall clock — and invisible to every run begun outside that hour, which every earlier run of the window was.

**What this did not break.** The priority concurrency id did not reappear in run 75. The advisory lock held in a run
that failed for an unrelated reason, which is the evidence the mechanism needed and a green run could not have given
on its own.

**The fix (`0200753`), and it is stronger than what it replaced.**

- The hour-invariant property is asserted as the property: the eastern facility's date is always **ahead** of the
  western one, and the gap is one or two days. That is what two offsets 25 hours apart actually imply.
- Two **frozen-instant** tests pin the exact dates: 06:00 UTC (gap of one day) and **10:07 UTC — the instant run 75
  began — with a gap of two**. The band that broke it is now covered instead of avoided.
- The docstring states the false premise and why it was false, so the next reader does not restore it.
- `patient/tests/test_patient_facility_day.py` is now in `test_facility_clock.py`'s `DAY_COUPLED_FIXTURES`, so the
  AST guard that fails on a process-clock date read covers this module too.

**Verified**: `py_compile`; 14 passed in the module (12 before, the two frozen tests are new); 28 passed across it and
`test_facility_clock.py`; and **run 76 green in both jobs on GitHub**.

**The standing lesson, restated because run 75 is its second instance.** A green streak is not stability. Runs 72–74
were green and run 75 failed on the identical product tree, so the only evidence that holds is a test that answers
the same way at every hour — which is why O-MP33-4 stays open until a run begun 18:00–24:00 UTC exists, and why the
10:00–11:00 UTC band is now covered by frozen instants rather than by hoping CI starts elsewhere.

**End of the third window.**

## 17. Fourth window — the 18:00–24:00 UTC run exists, and it is green (O-MP33-4 VERIFIED)

**What was awaited.** O-MP33-4's condition, stated three times in this report: a suite run **begun between 18:00 and
24:00 UTC**, because only then does the runner's UTC date disagree with the facility's Asia/Dhaka date, which is the
band that broke run 58 (00:33 against 22:19) and run 75.

**What arrived.** A waiter process started at **13:46:03Z** and re-armed for an 18:02 trigger dispatched the backend
workflow with `workflow_dispatch` at **18:02:10Z (HTTP 204)**. The resulting run:

| Field | Value |
|---|---|
| Run | **#81** |
| URL | https://github.com/shomonrobie/amsdp/actions/runs/46710047870 |
| Event | `workflow_dispatch` |
| Commit | **`4a16577`** — `origin/hackathon-mvp` at the time, i.e. *today's* product tree |
| Started | **2026-12-01T18:02:11Z** = **2026-12-02 00:02 Dhaka** — **inside the 18:00–24:00 UTC window** |
| Conclusion | **success** |
| Backend suite | **1744 passed**, 3752 warnings, 636.05 s (10:36) |

**Why this settles O-MP33-4.** 1744 passed is exactly the green baseline measured in run 79, with **zero** failures, in
the window where the runner's date and the facility's date disagree. The date-coupled ids that failed in run 58 and run
75 had no way to pass by luck here: the divergence was present for the whole run. O-MP33-4 is therefore **VERIFIED** —
TESTED and now confirmed by an independent artefact (a CI run whose start timestamp is in the window).

**What it does not claim.** One in-window sample is evidence, not a theorem. The durable guard remains the
frozen-instant tests added in `0200753` (06:00 UTC and 10:07 UTC, the instant run 75 began) and the AST guard that
fails on a process-clock date read, because a green streak is not stability — runs 72–74 were green and run 75 failed
on the identical product tree. Any *future* date-coupled regression still needs its own in-window run to be called
verified.

**What this run does not cover.** `4a16577` predates two local work packages — O-MP33-6's harness fix
(`ad76da4`, `6b888c6`: `purge_org` deleting `staff_doctor_assignments`, plus the AST contract and the three
PostgreSQL tests) and O-MP33-7 (`fbf0ff5`, `dc7b641`: migration `c9a2f4b8d1e7`, the ORM change, the readers and
the six behavioural tests). None of those files exist at `4a16577`, so **this run says nothing about them**; their
CI half needs a run on a SHA that contains them. Their status is unchanged by this section: IMPLEMENTED, TESTED at
source where applicable, **behaviourally UNEXECUTED**.

**End of the fourth window.**

## 18. Fifth window — the push run verified both packages that run 81 could not see

**Why this section exists.** §17 recorded run 81 as green and said, in the same breath, that `4a16577` contains
**neither** O-MP33-6's files nor O-MP33-7's, so that run said nothing about either. That gap is now closed by the run the
push produced.

**The run.** **#82** — https://github.com/shomonrobie/amsdp/actions/runs/46736377606 — `push` event on **`a569ce2`**,
started **2026-12-01T20:19:20Z = 2026-12-02 02:19 Dhaka**, conclusion **success**:

| Evidence | Value |
|---|---|
| `Apply migrations` | **success** at 20:19:59Z — `alembic upgrade head` applied **`c9a2f4b8d1e7`** (O-MP33-7) to the CI PostgreSQL 16 service |
| Backend job | **1780 passed**, 3,752 warnings, 949.79 s (15:49), **zero failures, zero skips** |
| Frontend job | success |
| Arithmetic | baseline **1744** + **36** new tests = **1780**: 17 contract + 6 PostgreSQL behavioural (O-MP33-7), 10 + 3 (O-MP33-6) |

**What that settles.** O-MP33-6's three `purge_org` integration tests and O-MP33-7's six behavioural tests had never
executed anywhere before this run; with zero skips and an exactly predictable total, they executed and passed. O-MP33-7
additionally read `confdeltype = 'n'` and a nullable column back from the live catalogue of the database the migration
had just been applied to, which is the check its design named as the post-deploy proof.

**Statuses.** O-MP33-1…O-MP33-5 closed (O-MP33-4 in §17). **O-MP33-6** and **O-MP33-7**: IMPLEMENTED · TESTED ·
**VERIFIED** · **NOT ACCEPTED**. **O-MP33-7 is NOT APPLIED** to `amsdp` — approval condition 10 forbade it, and CI's
disposable database proves the migration works without authorising its use anywhere else.

**MP-33 remains OPEN, now on authority rather than evidence:** the Product Owner's acceptance of MP-33, and the separate
decisions to apply `c9a2f4b8d1e7` (and the two earlier pending revisions) to the database of record.

**End of the fifth window.**

---

## 19. Sixth window — acceptance, and the migration applied to the database of record (2 December 2026)

**Why this section exists.** §18 closed with "MP-33 remains OPEN, now on authority rather than evidence". The owner
supplied the authority the same day, in two decisions, and the deployment was executed. This section records both, and
keeps the two facts apart exactly as the owner asked.

**Decision 1 — acceptance.** O-MP33-7 is **ACCEPTED**: IMPLEMENTED · TESTED · VERIFIED · ACCEPTED. `APPLIED` was held as
a separate status.

**Decision 2 — application.** `c9a2f4b8d1e7` was authorised for the Ubuntu-hosted `amsdp` development/demo database under
ten safeguards, with an explicit "do not downgrade" and "stop and report" instruction.

| Safeguard | Evidence on the host |
|---|---|
| Branch/clean/synchronised | `hackathon-mvp`, clean tree, `HEAD = f8672ff = origin/hackathon-mvp` |
| Backup created **and verified** | `amsdp_amsdp_20261202-130556.sql.gz`, 1,708,032 B, `sha256 50a3102e…f16b`, `gzip -t` OK, contains the pre-migration FK and `b8e4c1a7d930` |
| Pre-revision `b8e4c1a7d930` | read before the run, matched exactly |
| Live FK and nullability inspected | `confdeltype = 'a'`, `attnotnull = t`, discovered FK name, 0 rows |
| Only `c9a2f4b8d1e7` applied | `Running upgrade b8e4c1a7d930 -> c9a2f4b8d1e7`; repeat run a no-op |
| New revision + `SET NULL` verified | `alembic_version = c9a2f4b8d1e7`; `confdeltype = 'n'`; `attnotnull = f`; 4 indexes unchanged; siblings still `'a'` |
| Non-destructive smoke tests | 8/8 readiness `200`, frontend `200`, `/openapi.json` `200`, three protected GETs `401`, no error in logs, no container restarted |
| Data preserved | organizations 421, patients 2 963, queue_entries 12, branches 265, appointments 642, staff_users 1 725 — identical |
| Nothing else changed | no reseed/reset/drop; no rebuild, recreation or restart; host Git checkout untouched |

The behavioural half was proven too, inside a rolled-back transaction on the live database: the queue-entry delete now
**succeeds** where `NO ACTION` used to refuse it, and the delivery row survives with `queue_entry_id IS NULL` and
`call_event_id = qce:qe_om33_probe:0`. Rollback left zero probe rows and unchanged live counts.

**What this window also found and did not hide.** The host Git checkout is **41 commits behind** the published head and
carries one uncommitted `slip.py` (byte-equivalent to the already-published fix `2392b20`) plus two untracked deployment
documents. None was repaired: the code reached Alembic as a verified snapshot instead, and the divergence is reported
as an open item with the operational consequence stated — `alembic current` run *from that checkout* cannot resolve the
live revision until it is brought forward.

**Statuses now.**

- **O-MP33-7:** IMPLEMENTED · TESTED · VERIFIED · **ACCEPTED** · **APPLIED** (revision `c9a2f4b8d1e7`) · runtime-VERIFIED.
- **O-MP33-6:** IMPLEMENTED · TESTED · VERIFIED · **NOT ACCEPTED** — waiting on signature only.
- **O-MP33-1…O-MP33-5:** closed.
- **MP-33:** **OPEN, for Product Owner review.** Nothing remains on evidence; only the acceptance decision does.

**No production claim.** `amsdp` is the development/demo database of record and the running images predate `f8672ff`;
this window is not a release, and MP-33 is not called production-ready.

**Where it is recorded:** `docs/deployment/AMSDP_O-MP33-7_Announcement_Delivery_Set_Null_Application_Record_V1.0.md`
(the full record), the O-MP33-7 report **§11**, the decision brief **§16**, register **§57**, Docs Index tenth addendum.

**End of the sixth window.**

**End of the MP-33 CI report.**


