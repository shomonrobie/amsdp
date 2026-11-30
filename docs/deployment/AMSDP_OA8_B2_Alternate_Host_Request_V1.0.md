# AMSDP — OA-8 / B-2 Alternate Host Request

**Version:** 1.0 · **Date:** 2026-11-28 · **Author:** engineering agent (Cline)
**Purpose:** request a host with a supported container runtime so that OA-8/B-2 (browser verification of the
visual requirements) can be executed.
**State:** **BLOCKED — no host approved, nothing installed, nothing started.**

---

## 1. Why this request exists

On 2026-11-28 the Product Owner instructed: do **not** install Docker Desktop on this Windows host, do **not**
use WSL, and **prepare a request for an available host that already has a supported container runtime**.

Measured state of this host (2026-11-27, re-checked 2026-11-28):

| Check | Result |
|---|---|
| `docker` on `PATH` | absent |
| Docker Desktop binaries (`C:\Program Files\Docker`) | absent |
| `podman` | absent |
| `wsl` | present, but **O-1 puts WSL out of scope** |
| Ports 3100 / 5433 / 8116 | free |
| `.env` in the repository root | absent |

So no `compose up`, no image pull, no container and no browser session occurred. **No visual requirement is
claimed as VERIFIED**, and API-only checks were explicitly not substituted for browser verification.

---

## 2. What is being requested

A host (physical, VM, or a developer workstation) that:

1. already has a **supported container runtime** — Docker Engine/Desktop with Compose v2, or Podman with
   `podman compose`/`podman-compose`;
2. has a **graphical browser** the verifier can drive (or a browser reachable through an SSH tunnel);
3. can run `docker compose` from a checkout of this repository;
4. is **not** any host holding live or shared AMSDP data.

The request is for access to that host and for the owner to name it. Nothing below is executed until it is
named and approved.

---

## 3. Services and ports (from `docker-compose.yml`, unmodified)

| Service | Host port → container | Notes |
|---|---|---|
| `db` | `5433 → 5432` | `postgres:16-alpine`, `POSTGRES_DB=amsdp`, named volume `amsdp_pg_data` |
| `identity` | `8110 → 8000` | |
| `organization` | `8111 → 8001` | |
| `patient` | `8112 → 8002` | |
| `doctor` | `8113 → 8003` | |
| `scheduling` | `8114 → 8004` | |
| `appointment` | `8115 → 8005` | |
| `queuing` | `8116 → 8006` | queue board / DQDS routes used by the visual checks |
| `audit` | `8117 → 8007` | |
| `frontend` | `3100 → 3000` | Next.js; the surface the browser session drives |

No service, port, image tag or volume name is changed for this exercise. If any of these ports is occupied on
the approved host, that is reported rather than reassigned silently.

---

## 4. Database isolation

- The run gets its **own** Compose project name and therefore its own `amsdp_pg_data` volume; the volume is
  created fresh by this exercise and removed by the cleanup in §7.
- The container database is created and migrated **inside the container** (`alembic upgrade head`). It is
  never pointed at `127.0.0.1:55432`, never at `amsdp`, never at `amsdp_verify_1129`, and never at either T-10
  database.
- `AMSDP_DATABASE_URL` is set by Compose to the `db` service only.
- No database is created, dropped, reset or migrated under the earlier OA-3 permission, which covers
  `amsdp_t10_a_1127` and `amsdp_t10_b_1127` only.
- Demo data, if needed, is written by `backend/seed/seed_demo.py` into **this** container database only.

---

## 5. Credentials handling

- `POSTGRES_PASSWORD` is **required** by Compose (`${POSTGRES_PASSWORD:?missing}`); a throwaway value is
  generated **on the approved host**, written to a local `.env` that is never committed, never pasted into a
  report, chat message, commit or ticket, and is destroyed in §7.
- `AMSDP_JWT_SECRET` stays the repository's synthetic development default **only** because this stack is a
  throwaway verification environment with no real data and no inbound exposure. If the owner prefers, a
  second throwaway secret can be generated locally instead.
- No production, staging or shared credential is used, copied or requested.
- Per `.clinerules` §3 / §12: no secret value may appear in any artefact this exercise produces. Evidence is
  screenshots, HTTP status lines and row counts only.

---

## 6. Network access

- **Outbound (during setup only):** registry access to pull `postgres:16-alpine`, the Python base image and
  the Node base image.
- **Inbound:** none from the internet. Ports bind to the host loopback, or are reached through an SSH tunnel
  the verifier opens. No public DNS, no TLS terminator, no proxy change.
- **Browser traffic:** the verifier's browser reaches `http://localhost:3100` (frontend), which calls
  `http://localhost:8116` (queuing) and the other service ports.

---

## 7. Verification steps and cleanup

**Verification (browser-driven, per OA-8/B-2):**

1. Bring the stack up, migrate to head inside the container, seed demo data.
2. Drive the pages the visual requirements name — the queue display and the display-configuration surface
   among them — in a real browser, at the widths and languages their acceptance criteria specify.
3. Capture, for each criterion: the screenshot, the request/response status line, and the identifier of the
   build under test (commit SHA).
4. Record anything that does not match as a defect, not as a pass.

**Not acceptable:** API calls alone; `curl` output presented as visual evidence; a page that "should" render.

**Cleanup:**

1. `docker compose down -v` (removes the volume created by this exercise).
2. Delete the throwaway `.env` and the generated `POSTGRES_PASSWORD`.
3. Confirm no container, volume or network from this exercise remains (`docker compose ps -a`, `docker
   volume ls`).
4. Record the cleanup in the OA-8/B-2 report, with the host name and the commit SHA that was verified.

---

## 8. Decisions requested

| # | Decision | Options |
|---|---|---|
| D-7 | **Which host** provides the runtime | owner names it, or declines and OA-8/B-2 stays blocked |
| D-8 | **How access is granted** | interactive session by the owner · SSH with a throwaway key · owner runs the steps and returns evidence |
| D-9 | **Who drives the browser** | owner, with the agent writing the script · agent via remote session · owner alone, following a written script |

---

## 9. What this request does not authorise

- No installation of Docker Desktop or any runtime on this host.
- No use of WSL (O-1).
- No push, deploy, or roadmap work.
- No change to MP-04's PARTIAL or to any TESTED/VERIFIED status: those move only when the browser evidence
  exists.

---

## 10. Governance and Skill Compliance

Governance: `.clinerules` §3 (secrets; UI is never the safety boundary), §4 (deployment / Docker row), §6, §7
(evidence standard — only a second independent artefact verifies), §9 (execution boundaries), §11/§12;
`docker-compose.yml` read as the authoritative port/image source; the register's OA-8/B-2 and MP-04 rows.
**Skills: none installed** — no skill was used or claimed.

Estimated effort once a host is approved: ~1–2 hours, dominated by image pulls and the browser session.

<!-- End of request -->

