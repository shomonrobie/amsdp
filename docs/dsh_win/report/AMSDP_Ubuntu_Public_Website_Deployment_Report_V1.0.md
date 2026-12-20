# AMSDP Public Website: Ubuntu Deployment and Live Verification Record (V1.0)

**Document ID:** `AMSDP-DEPLOY-PUBLIC-WEBSITE-V1.0`  
**Base Directory:** `E:\amsdp\docs\dsh_win`  
**Date:** 2026-12-19 (`Asia/Dhaka`)  
**Status:** **DEPLOYED AND LIVE-VERIFIED ON UBUNTU PC**  
**Live Target URL:** `http://192.168.68.108:3100/`  
**Author:** DeepSeek Harness (DSH) Lead Agent  

---

## 1. Authority, Scope & Environment Baseline

- **Deployment Authorization:** Strictly limited to the public-facing website and frontend service (`frontend`, container `amsdp-frontend-1`).
- **Governing Rules:** `.clinerules` §15 (Standing Ubuntu development deployment authority), `.clinerules` §13 (Environment/Database boundaries), and `docs/implementation/AMSDP_Windows_Ubuntu_Development_and_Deployment_Runbook_V1.0.md` (Amendment A-2).
- **Mandatory Safety Boundaries Observed:**
  - Zero backend source code modified.
  - Zero backend services rebuilt or restarted (all 8 backend containers remained up continuously).
  - Zero database migrations or schema modifications executed.
  - Zero modifications to PostgreSQL data or credentials.
  - No `docker compose down` or full project restarts.

### Environment Verification

| Environmental Fact | Measured Host State | Verification Status |
|---|---|---|
| **Ubuntu Deployment Host** | `shomonrobie@192.168.68.108` | Reached via key-only SSH (`SSH_OK`) |
| **Repository Path on Host** | `/home/shomonrobie/amsdp` | Verified |
| **Docker Compose Project** | `amsdp` | Verified |
| **Host Git Branch** | `hackathon-mvp` | Verified |
| **Host Git Commit** | `8c3ed174757c1fccbc0025d109e208b76deed099` | Verified |
| **PostgreSQL Database Revision** | `a7c4f1e93b58` | Verified unchanged before & after |
| **Target Frontend Service** | `frontend` (`amsdp-frontend-1`) | Rebuilt and recreated cleanly |
| **Published Host Port** | `0.0.0.0:3100 -> 3000/tcp` | Answering HTTP 200 on all public routes |

---

## 2. Pre-Deployment Data Protection & Rollback Target

1. **Pre-Deployment Database Backup (Safeguard C):**
   - Script: `_tools/pg_backup.sh` executed on Ubuntu host.
   - Archive Created: `/home/shomonrobie/amsdp/backups/amsdp_amsdp_20261219-113841.sql.gz`
   - Archive Size: **1,834,630 bytes** (uncompressed 10,149,490 bytes; 81.9% ratio).
   - Integrity Check: `gzip -t` returned **exit code 0 (OK)**.
   - SHA-256: `98f0df18aadcbefe7c7c5d5749899e3a2b9b46e0efbce5d300e1848ce06bfa93`.
   - External Preservation: Copied outside the repository tree to `/home/shomonrobie/amsdp-backups/`.
2. **Rollback Image Tagged (Safeguard F):**
   - Prior Frontend Image ID: `sha256:b8ba11e9ef7a9f2ff2e9e42f6b76787cb681e9036b85131c2807dc509c53eb31`
   - Tagged Rollback Reference: `amsdp-frontend:pre-public-website-8c3ed17`
   - Rollback Procedure (if required):
     ```bash
     ssh shomonrobie@192.168.68.108 "docker tag amsdp-frontend:pre-public-website-8c3ed17 amsdp-frontend:latest && docker compose -p amsdp up -d --no-deps --force-recreate frontend"
     ```

---

## 3. Transferred Files & Targeted Rebuild Execution

### A. Transferred Frontend File Manifest
Transferred from Windows workstation to `/home/shomonrobie/amsdp/` via OpenSSH `scp`:
- `frontend/components/public/PublicLayout.js`
- `frontend/lib/public/config.js`
- `frontend/lib/public/content.js`
- `frontend/pages/index.js`
- `frontend/pages/public/about.js`
- `frontend/pages/public/contact.js`
- `frontend/pages/public/demo.js`
- `frontend/pages/public/faq.js`
- `frontend/pages/public/features.js`
- `frontend/pages/public/index.js`
- `frontend/pages/public/pricing.js`
- `frontend/pages/public/privacy.js`
- `frontend/pages/public/solutions.js`
- `frontend/pages/public/terms.js`
- `frontend/styles/public.css`
- `frontend/public/images/product/` (9 authentic application screenshot files)

### B. Targeted Docker Rebuild Command
Executed on the Ubuntu host:
```bash
docker compose -p amsdp build frontend
docker compose -p amsdp up -d --no-deps frontend
```

Rebuild Result:
- Next.js compiled successfully and prerendered all 30 static pages.
- `amsdp-frontend-1` recreated and reached `Up (healthy)`.
- Backend services were not restarted; their running times remained at `38 hours ago`.

---

## 4. Post-Deployment Verification Matrix

### A. HTTP Status Probes Across Public Routes (`http://192.168.68.108:3100`)

| Target Route URL | HTTP Method | Expected Content / Surface | Measured Result |
|---|---|---|---:|
| `http://192.168.68.108:3100/` | `HEAD` | Public Homepage (bilingual root) | **`200 OK`** |
| `http://192.168.68.108:3100/?lang=bn` | `GET` | Rendered Bangla Homepage | **`200 OK`** |
| `http://192.168.68.108:3100/?lang=en` | `GET` | Rendered English Homepage | **`200 OK`** |
| `http://192.168.68.108:3100/login` | `HEAD` | Staff Portal Login (isolated) | **`200 OK`** |
| `http://192.168.68.108:3100/public/features` | `HEAD` | Categorized Feature Catalog | **`200 OK`** |
| `http://192.168.68.108:3100/public/solutions` | `HEAD` | Practice Solutions (Chambers, Clinics, Hospitals) | **`200 OK`** |
| `http://192.168.68.108:3100/public/pricing` | `HEAD` | Subscription Tiers & Custom Quotation | **`200 OK`** |
| `http://192.168.68.108:3100/public/about` | `HEAD` | Mission & Architectural Principles | **`200 OK`** |
| `http://192.168.68.108:3100/public/faq` | `HEAD` | 10 Authoritative Operational FAQs | **`200 OK`** |
| `http://192.168.68.108:3100/public/contact` | `HEAD` | Facility Walkthrough Intake & Office Contacts | **`200 OK`** |
| `http://192.168.68.108:3100/public/privacy` | `HEAD` | Legal Privacy & Data Protection Policy | **`200 OK`** |
| `http://192.168.68.108:3100/public/terms` | `HEAD` | Legal Terms of Service & Disclaimers | **`200 OK`** |
| `http://192.168.68.108:3100/public/demo` | `HEAD` | Interactive Demo Sandbox Status & Roles | **`200 OK`** |

### B. Static Asset Serving Probes

| Static Asset URL | Content Type | Content Length | Measured Result |
|---|---|---:|---:|
| `http://192.168.68.108:3100/images/product/01_org_wide_dashboard.png` | `image/png` | 188,362 bytes | **`200 OK`** |
| `http://192.168.68.108:3100/images/product/08_assistant.png` | `image/png` | 96,649 bytes | **`200 OK`** |

### C. Backend Container Health & Non-Interference Proof

| Container Name | Pre-Deploy State | Post-Deploy State | Restart Count | Confirmation |
|---|---|---|---:|---|
| `amsdp-frontend-1` | `Up 37 hours` | **`Up 9 minutes (healthy)`** | 0 | Rebuilt with new website |
| `amsdp-appointment-1` | `Up 37 hours` | **`Up 38 hours (healthy)`** | 0 | **Untouched** |
| `amsdp-audit-1` | `Up 37 hours` | **`Up 38 hours (healthy)`** | 0 | **Untouched** |
| `amsdp-db-1` | `Up 39 hours` | **`Up 39 hours (healthy)`** | 0 | **Untouched** |
| `amsdp-doctor-1` | `Up 37 hours` | **`Up 38 hours (healthy)`** | 0 | **Untouched** |
| `amsdp-identity-1` | `Up 37 hours` | **`Up 38 hours (healthy)`** | 0 | **Untouched** |
| `amsdp-organization-1` | `Up 37 hours` | **`Up 38 hours (healthy)`** | 0 | **Untouched** |
| `amsdp-patient-1` | `Up 37 hours` | **`Up 38 hours (healthy)`** | 0 | **Untouched** |
| `amsdp-queuing-1` | `Up 37 hours` | **`Up 38 hours (healthy)`** | 0 | **Untouched** |
| `amsdp-scheduling-1` | `Up 37 hours` | **`Up 38 hours (healthy)`** | 0 | **Untouched** |

### D. PostgreSQL Database Revision Confirmation
- Database query: `select version_num from alembic_version;`
- Pre-deployment revision: `a7c4f1e93b58`
- Post-deployment revision: **`a7c4f1e93b58` (100% Unchanged)**

---

## 5. Live Verification Screenshots

Rendered directly on the running Ubuntu deployment host via Google Chrome headless (`1280x1600` and `375x1200`) and preserved in `docs/dsh_win/evidence/`:

1. [deployed_desktop_bn.png](<E:\amsdp\docs\dsh_win\evidence\deployed_desktop_bn.png>) — Live Bangla desktop homepage featuring the real AMSDP Organization Dashboard mockup, live serial queue tokens, and 4 trust anchors.
2. [deployed_desktop_en.png](<E:\amsdp\docs\dsh_win\evidence\deployed_desktop_en.png>) — Live English desktop homepage with full client hydration, Plus Jakarta Sans typography, and dual CTAs.
3. [deployed_mobile_bn.png](<E:\amsdp\docs\dsh_win\evidence\deployed_mobile_bn.png>) — Live mobile responsive rendering at 375px width verifying single-column grid collapse, touch-friendly buttons (min 48px), and Bengali diacritic clearance.

---

## 6. Conclusion & Browser Access

The public-facing AMSDP website is fully live, verified, and accessible for review:

```
Public Website URL: http://192.168.68.108:3100/
Staff Portal Login: http://192.168.68.108:3100/login
```
