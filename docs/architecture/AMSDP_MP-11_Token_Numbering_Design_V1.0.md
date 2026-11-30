# AMSDP — MP-11 Token Numbering: Design and Implementation Record V1.0

> **Task ID:** `AMSDP-WAVE2-W3.4-MP11-2026-11-28` · **Date:** 28 November 2026
> **Programme item:** **MP-11** (Master Implementation Plan V1.1) — *"Token numbering **modes** (daily /
> continuous) and **scope** (doctor / room)"*, W3.4 in the Master Implementation Programme.
> **Findings this settles or records:** **F-W1-01** (prefix collision) and **F-W1-03** (no UNIQUE constraint on
> `queue_entries.token`), both raised by the Wave 1 report.
> **Status:** the numbering **surface and validation** are IMPLEMENTED + TESTED (database-free and SQLite scratch).
> *Continuous* mode, *room* scope, the settings screen and the UNIQUE constraint are **DESIGNED, NOT
> IMPLEMENTED** — each with its own reason, none of them silently skipped.
> **Location:** `docs/architecture/` (`.clinerules` §11). Implementation evidence:
> `docs/implementation/AMSDP_Wave2_and_W3.4_Token_Numbering_Implementation_Report_V1.0.md`.

---

## 1. What the approved rules require

| Source | Requirement |
|---|---|
| BR §24–§31 | A queue token identifies one patient for one doctor on one day and must be issued exactly once |
| BR §31 / §52 | Numbering supports a **daily** and a **continuous** mode; a reset must preserve history |
| BR §32 / §53 (MP-12) | The printed token equals the assigned token |
| MP-11 acceptance | Concurrency test at a fixed day boundary; no second allocator; no `COUNT(*) + 1` |
| DQD-002 / D-08 / PO-13 | **Room** is not on the queue entry; room-scoped numbering stays **deferred** |
| Owner instruction (28 Nov 2026) | Preserve the canonical atomic allocator; do not change the deployed demo seed's token format (F-W1-02) |

---

## 2. What the product does today (facts, not intentions)

* **One authority.** `common/queue_tokens.allocate_daily_token` is the only place a serial number is produced.
  It runs one `INSERT … ON CONFLICT (doctor_id, date) DO UPDATE … RETURNING last_value` against
  `queue_sequences`, inside the caller's transaction. A rolled-back enqueue burns no serial.
* **One formatter.** `token_for(doctor_id, serial)` → `T-<doctor_id[:6].upper()>-<serial:03d>`.
* **The guarantee** is per `(doctor, date)`: `queue_sequences` has that composite primary key, so two patients of
  the same doctor on the same day can never share a serial.
* **The defect (F-W1-01).** The prefix is derived from the *first six characters* of the doctor id. Between
  unrelated id schemes this is usually distinct; within one scheme it is not. The synthetic dataset makes it
  explicit: `scn-dr-111` … `scn-dr-314` share `SCN-DR`, so fourteen doctors each publish `T-SCN-DR-001` on the
  same day. Per-(doctor, day) uniqueness still holds, but **two printed slips can read identically** and a board
  showing “T-SCN-DR-001” cannot tell which doctor is being called.
* **The second defect (F-W1-03).** `queue_entries.token` carries **no** UNIQUE constraint. The database therefore
  does not stop a duplicate token; the counter plus application discipline does.

---

## 3. Decisions

### D1 — The default stays byte-identical (no issued token changes)

BR §31 makes configuration prospective. Every token already printed, displayed, stored in
`appointments.token_number` or scanned from a slip must keep resolving to the same patient. Therefore
`token_for(doctor_id, serial)` keeps producing exactly what it produced before; the new parameters are optional and
default to the old behaviour.

### D2 — A prefix is configuration, not a derivation

Because the derivation is what fails, the fix is a **configured** prefix. Two levels, and the order matters:

| Level | Field | Effect |
|---|---|---|
| Doctor | `doctor_prefixes: {doctor_id: prefix}` | the only level that can remove a collision |
| Organization | `prefix` | a house style (e.g. `SSG`); **cannot** separate two doctors of the same organization |

`numbering_prefix(settings, doctor_id)` applies doctor → organization → historic derivation.
`resolve_numbering` **refuses** a `doctor_prefixes` map that gives two doctors the same prefix — saving a
configuration that still collides would recreate the defect it exists to remove.

### D3 — Validation is loud, never a silent fallback

A wrong configuration raises `NumberingError` naming the field. A silent fallback would be indistinguishable from
the setting having worked, which is how a facility ends up believing it configured something it did not.

### D4 — Modes

| Mode | State | Why |
|---|---|---|
| `daily` | **IMPLEMENTED** (today's behaviour) | `queue_sequences (doctor_id, date)` already provides it |
| `continuous` | **DESIGNED, NOT IMPLEMENTED** | needs a serial that outlives the day: a new counter (e.g. `doctor_token_sequences (doctor_id, last_value)`) plus a backfill seeded from the maximum issued serial per doctor. That is a migration, and this host has no PostgreSQL to prove it |

`resolve_numbering` accepts `continuous` as a *known* value, and `allocate_daily_token` **refuses** it with a
message naming the missing migration. It does not quietly issue a daily token and let the caller believe the mode
took effect.

### D5 — Scope

`doctor` is implemented. `room` is **deferred**, not unknown: `queue_entries` has no `room_id` (DQD-002 / D-08), so
there is nothing to scope a serial to. `resolve_numbering` accepts it as a known value and the allocator refuses it
by name.

### D6 — Serial width

`serial_width` is configurable from 1 to 6 (default 3). It is a **display** property only: the stored serial is an
integer and the counter is untouched by it.

### D7 — The UNIQUE constraint (F-W1-03) — planned, not applied

MP-11 forbids adding it blindly, so the order is:

1. **Pre-check (implemented today).** `duplicate_tokens(session)` returns every `(doctor, date, token)` held by
   more than one entry. Read-only, safe on a live database.
2. **Backfill plan (designed).** For each reported group, keep the lowest `position` and re-issue the rest from the
   canonical allocator *inside the same transaction*, recording an audit event per re-issued entry. No row is
   deleted; no token is edited in place without a trail.
3. **Migration (designed).** Forward-only, idempotent:
   `CREATE UNIQUE INDEX uq_queue_entry_token ON queue_entries (doctor_id, date, token) WHERE token IS NOT NULL`.
   A partial index, because the guarantee is per doctor and day — a global `UNIQUE(token)` would forbid two
   doctors' independent sequences.
4. **Rollout gate.** Run step 1 against the target, prove it empty, *then* apply step 3. Applying it first turns a
   data defect into a failed deployment.

**None of steps 2–4 were run, or written as a migration, in this window**: without PostgreSQL the constraint
cannot be proven, and an unverified schema change is worse than a documented plan.

### D8 — Settings surface and audit (designed, not built)

* `GET`/`PUT /api/v1/orgs/{id}/token-numbering` — read for `queue.view`, write for `org.manage`, audited
  `organization.token_numbering.update` with before/after, following the pattern already used by
  `walk-in-config` and `doctor-mobile-policy`.
* The write path must call `prefix_collisions(doctor_ids, proposed_settings)` against the organization's own
  doctors and refuse a proposal that still collides (422, naming the colliding doctors).
* The screen is Wave 4 work; no screen exists today, and hiding a control is not authorization (§3).

---

## 4. What is implemented, exactly

| Surface | Behaviour |
|---|---|
| `token_for(doctor_id, serial, prefix=None, serial_width=3)` | byte-identical to the original when the new arguments are omitted |
| `prefix_for(doctor_id, prefix=None)` | configured prefix, else `doctor_id[:6].upper()` |
| `resolve_numbering(config=None)` | validates mode / scope / prefix / doctor_prefixes / serial_width; `None` returns today's defaults |
| `numbering_prefix(settings, doctor_id)` | doctor override → organization prefix → derivation |
| `prefix_collisions(doctor_ids, settings=None)` | the F-W1-01 detector; usable against a *proposed* configuration |
| `allocate_daily_token(..., numbering=None)` | unchanged SQL; the token is formatted with the resolved prefix and width; refuses `continuous` and `room` by name |
| `duplicate_tokens(session)` | the F-W1-03 pre-check; read-only |

**Not implemented, by design:** continuous mode, room scope, the settings endpoint and screen, the UNIQUE index.

---

## 5. Open items for the product owner

| ID | Question | Effect of leaving it open |
|---|---|---|
| **Q-A** | Should a facility be *required* to resolve a prefix collision, or may it accept one? | Today a collision is reported, never enforced; the synthetic dataset deliberately shows the bad case |
| **Q-B** | Continuous mode: reset yearly, never, or on demand? BR §52 says "reset preserves history" but not the trigger | Blocks the continuous migration's design |
| **Q-C** | Room scope depends on DQD-002 / D-08 (a `room_id` on the queue entry) | Nothing to implement until that decision is taken |
| **Q-D** | Should the UNIQUE index be per `(doctor, date, token)` or per `(organization, date, token)`? | The first matches today's guarantee; the second would additionally forbid two doctors in one tenant sharing a string — the F-W1-01 symptom, now addressable by configuration |

---

## 6. Evidence

`backend/tests/test_token_numbering.py` — **20 tests, all passing**, of which the load-bearing ones are:

* the legacy format is byte-identical (`T-DEMO-D-007`);
* all 14 synthetic doctors collide on `SCN-DR` (**F-W1-01 demonstrated with the dataset's own ids**);
* a per-doctor prefix map removes the collision (14 distinct tokens), while an organization-wide prefix alone
  does not;
* every malformed configuration is refused with the field named;
* `continuous` and `room` are refused **by the allocator**, not silently downgraded;
* the allocator still issues `(1, T-SCN-DR-001)` and `(2, T-SCN-DR-002)` per doctor and per day, and a configured
  prefix changes only the label — `queue_sequences.last_value` is unaffected;
* the duplicate pre-check is empty on a clean sequence, finds a planted duplicate, and does **not** flag the same
  string under two different doctors.

The full runnable set for this window: **`170 passed in 32.73 s`** (implementation report §4).


