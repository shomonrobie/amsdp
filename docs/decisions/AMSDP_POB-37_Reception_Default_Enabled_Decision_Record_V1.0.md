# AMSDP — PO Decision `POB-37`: Reception Enabled by Default; an Authorised Organisation Administrator May Disable It

**Status:** `RECORDED · APPROVED BY PRODUCT OWNER (2026-12-15) · IMPLEMENTATION ALREADY PRESENT, VERIFIED BY TEST · NOTHING CHANGED IN THE CODE BY THIS RECORD`
**Decision date:** 2026-12-15
**Recorded:** 2026-12-15
**Authority:** Product Owner instruction `AMSDP-PO-VS05-CLOSURE-01` of 2026-12-15, item 2, given to the standing AI delegation loop. Recorded here in the agent's own words; no sentence is presented as the Product Owner's exact wording.
**Settles:** the `VS-05` report §9 deviation (b) — reception defaulted to enabled while `POB-05` set no default.
**Register position:** immediately after `POB-36` (2026-12-15). No earlier identifier is reused; no historical decision is amended.
**Owner of this document:** the AI delegation loop, as a *recording* of the Product Owner's decision. The decision is the Product Owner's; the verification and the text are the agent's.

---

## 1. The decision

> Reception is enabled by default for an organisation. An authorised organisation administrator may disable it.

## 2. What this settles

1. **The default is `enabled = true`.** `organizations.config` with no `reception` block — or a malformed one —
   resolves to enabled (`common/config.py::get_reception_config`, `DEFAULT_RECEPTION_CONFIG = {"enabled": True}`).
   Every existing tenant keeps its receptionist's authority until an administrator turns reception off.
2. **The authorised administrator is the holder of `org.manage`** — in the shipped matrix the organisation
   administrator (`org_admin`), plus the platform administrator. The setting is organisation-wide, so a branch
   administrator, a receptionist, a floor assistant or a doctor assistant is refused (`403`): `POB-05` optionality
   is an organisation-level decision, not a branch-level one. A foreign organisation is the non-disclosing `404`.
3. **`POB-05` is unchanged.** When reception is disabled, `AuthContext.has_capability` refuses every capability for a
   `receptionist`, the login payload carries `reception_enabled: false`, and the act stays prospective — no staff row,
   assignment or history is touched. Re-enabling restores exactly the role's authority.

## 3. Verification (2026-12-15, `amsdp_test`, `amsdp_test_runner`)

| Check | Result |
|---|---|
| `tests/test_operational_role_surfaces.py::test_pob37_reception_defaults_enabled_and_the_org_admin_can_disable_it` (new) | **passed** — default `enabled: true`; the receptionist, floor assistant and doctor assistant are each refused `403` on `PUT`; the organisation administrator's `PUT {"enabled": false}` returns `200` and a subsequent `GET` reads `false`; restored to `true` |
| `tests/test_operational_role_surfaces.py::test_reception_disabled_refuses_the_receptionist_capability_server_side` | **passed** — disabled → receptionist `403`; another authorised role still `200`; login `reception_enabled: false`; receptionist cannot re-enable |
| `tests/test_operational_role_surfaces.py::test_reception_config_is_default_enabled_and_only_org_admin_may_write` | **passed** — default enabled; branch administrator `403`; foreign tenant `404` |
| `tests/test_operational_role_surfaces.py` (whole module, 11 tests) | **11 passed** (22.02 s) |

## 4. What this record does not authorise

- **No schema, migration, seed, deployment or `.env` change.** `POB-05`'s design is reused unchanged: the setting
  lives in `organizations.config`, with no new table.
- **No branch-level reception setting.** Only the organisation administrator decides; no branch administrator gains
  `org.manage`.
- **No closure of `VS-04-FU-02`, `Q-3`, `Q-5`, `D-PICK-1`, `M-12`/`Q-C` or `GATE-PROTECTED-FE`.**
- **No amendment of the published VS-05 report text**; the report's §11 records this decision.

## 5. Governance and skill compliance (`.clinerules` §2 step 11, §6)

- **Applicable governance (`.clinerules` §4):** authentication/RBAC (business rules §7–8, `common/auth.py`,
  `common/permissions.py`), multi-tenant isolation (§3 non-disclosing `404`), configuration surfaces
  (`organization/reception_config.py`), audit (`reception_config.updated`), documentation (§11, §12).
- **Skills: none installed** (`.clinerules` §5); none claimed.
- **Non-negotiables honoured:** tenant from the token only; non-disclosing `404`; denials recorded; no capability
  claimed that was not measured.
- **Level reached:** `RECORDED` (the decision) · implementation `IMPLEMENTED · TESTED`; **not `VERIFIED`** live.
