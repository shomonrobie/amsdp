# AMSDP — QR and Token-Slip Phone-Camera Verification Checklist V1.0

> **Task ID:** `AMSDP-WAVE3-W3.2-W3.3-CHECKLIST-2026-11-28`
> **Applies to:** **W3.2 / MP-12** (staff token slip) and **W3.3** (QR workflow).
> **Location:** `docs/operations/` (`.clinerules` §11).
> **Purpose:** the steps that **cannot** be automated on this host. Automated tests prove the payload, the token
> identity, the privacy rule and the encoder input; they cannot prove that a thermal printer renders the sheet,
> that a phone camera reads the code, or that the demo hostname resolves from a phone.
>
> **Nothing in this document is evidence until it has been executed and the result written in §7.** "Camera
> verified" may not be recorded from a desktop QR reader.

---

## 1. Preconditions

| # | Precondition | How to confirm |
|---|---|---|
| P1 | A running AMSDP stack reachable from the phone's network, with `AMSDP_PUBLIC_BASE_URL` set to an address the phone can resolve (not `localhost`) | open `$AMSDP_PUBLIC_BASE_URL/track/` from the phone; a 404 page is fine, a DNS or connection error is not |
| P2 | A staff login that may check a patient in **and** issue a tracking link (`appointment.modify` — typically the front desk) | the queue screen shows the `Slip` action and the slip page offers "Print slip" |
| P3 | A patient booked for today with an appointment, and (optionally) a walk-in | both cases are checked in §2 |
| P4 | A thermal printer (58 mm or 80 mm roll) **or** an A4 printer; a phone with a camera | — |
| P5 | The day's queue is already correct | `/queue` lists today's entries |

---

## 2. Staff slip — screen and print

| Step | Action | Pass looks like | Result |
|---|---|---|---|
| 2.1 | Check a booked patient in from `/queue` | a "slip ready" banner appears, linking to the slip with the same token | ☐ |
| 2.2 | Open the slip | the token is the **largest** element; doctor, department, room, branch, date and start time are shown; **no patient name and no mobile number appear** | ☐ |
| 2.3 | Read the privacy line | it states that the slip carries the token and no patient details | ☐ |
| 2.4 | Choose **Thermal** and print | one page; nothing clipped at the edges; the token is readable from ~1 m; the QR square and its quiet zone are intact | ☐ |
| 2.5 | Choose **A4** and print the same slip | a single sheet; nothing spills to a second page; the layout reads as a receipt stub | ☐ |
| 2.6 | Look at the paper for anything a printer should not have printed | no buttons, no selectors, no app navigation, no patient identity | ☐ |
| 2.7 | Repeat 2.1–2.4 with a **walk-in** patient | the slip prints the token, doctor, branch and date; there is **no empty "Room:" line**; the slip states that a walk-in has no tracking QR | ☐ |


---

## 3. QR scan with a real phone camera

| Step | Action | Pass looks like | Result |
|---|---|---|---|
| 3.1 | Open the phone's **own** camera app (not a third-party scanner), point it at the printed QR | the camera offers a link/notification to open | ☐ |
| 3.2 | Open the link | the browser loads `$AMSDP_PUBLIC_BASE_URL/track/<long token>`; the address bar contains a long random token and **no name, phone number or patient id** | ☐ |
| 3.3 | Read the page | the token on screen **equals the token on the paper**; doctor, branch, date, time and status are shown; "now serving", "patients ahead" and the estimate (with its `≈` marker) are present | ☐ |
| 3.4 | Search the page for patient identity | no name, no mobile number, no record id, no diagnosis | ☐ |
| 3.5 | Wait for the refresh interval (15 s) while the queue moves | the figures update without a reload | ☐ |
| 3.6 | Rotate and zoom the phone | the page stays readable; no horizontal scrolling | ☐ |
| 3.7 | Try a slip whose QR the server refused (a reprint of an entry that already has an active token) | the slip says a card is already with the patient; **no QR is printed** | ☐ |

Record: phone model, OS version, camera app, and whether the link opened directly or needed a tap.

---

## 4. Consistency across the three surfaces

| Step | Action | Pass looks like | Result |
|---|---|---|---|
| 4.1 | Put the token from the paper beside `/queue` and the waiting-room board | **the same string** in all three places | ☐ |
| 4.2 | Call the patient from `/queue` | the board shows that token as currently serving | ☐ |
| 4.3 | Start the consultation, then re-open the patient's page | the page shows the same token; the status reflects the appointment state; the board shows the patient in consultation | ☐ |
| 4.4 | Complete the consultation, then re-open the tracking link | the page no longer serves that appointment's live queue data (the entry is closed) and never shows another patient's details | ☐ |
| 4.5 | With one patient *called* and a second *in consultation*, compare the board and the patient page | both name the **in-consultation** patient as "now serving" (**F-W3-01**'s rule) | ☐ |

---

## 5. Negative cases (must not disclose anything)

| Step | Action | Pass looks like | Result |
|---|---|---|---|
| 5.1 | Open `/track/` + a short made-up token | `404` / "not found"; no hint that a token might exist | ☐ |
| 5.2 | Open `/track/` + a 43-character made-up token | the same `404` page, indistinguishable from 5.1 | ☐ |
| 5.3 | Revoke the patient's token from the staff side, then re-open the link | the same `404` page | ☐ |
| 5.4 | Request the QR image for a revoked token | `404`, not an image | ☐ |
| 5.5 | Reload the public page more than 10 times in a minute | `429` with `Retry-After`; the page tells the patient to wait rather than showing a blank error | ☐ |
| 5.6 | Print the same slip twice, then scan the **first** paper | it still opens the page (a reprint must never invalidate an issued card) | ☐ |

---

## 6. What to do when a step fails

1. Stop; do not adjust the *other* surfaces to match a wrong one.
2. Capture the failing token's **prefix only** (the first 8 characters) — never the whole token, and never a
   patient's details — plus the exact URL path, the status code and the time.
3. Report against **W3.2** (printing/layout) or **W3.3** (QR/token) in
   `docs/implementation/AMSDP_Wave3_Token_Slip_and_QR_Implementation_Report_V1.0.md`'s finding list, as a new
   `F-W3-0x`.
4. If the failure is a *camera* failure with a correct URL (e.g. the code is too dense for a 58 mm roll), record
   it as a layout defect, not a security defect — and never weaken token entropy to shrink the code.

---

## 7. Execution record

| Field | Value |
|---|---|
| Executed by | *(name / role)* |
| Date and time (local, with zone) | |
| Environment / base URL | |
| Printer(s) and roll width | |
| Phone model / OS / camera app | |
| Steps passed | |
| Steps failed (with finding ids) | |
| Verdict | ☐ pass · ☐ pass with defects · ☐ fail |

**Until this table is filled in, W3.2's print layouts and W3.3's camera scan are TESTED (in code) but not
VERIFIED.** The implementation report's §8 states the same limit from the code side.

Record: printer model, roll width, browser and version, and whether margins needed adjusting.

---

## 7.1 First partial execution — 30 November 2026 (owner-supplied, step 3 only)

| Field | Value |
|---|---|
| Executed by | **Product Owner** (not an agent run) |
| Date and time (local, with zone) | 30 November 2026; exact time not reported. Bracketed by the A-6b print at **13:52 UTC** and the recording of this evidence |
| Environment / base URL | `http://192.168.68.108:3100` — confirmed **on the phone**, so the QR carried the LAN host, not `localhost` |
| Printer(s) and roll width | **not stated** — the scan medium (paper or on-screen QR) was not reported, so §2 and the 58 mm density check stay unexercised |
| Phone model / OS / camera app | **not reported** |
| Steps passed | **3.2** (page loaded at the LAN base URL) and **3.3** (queue token `T-DEMO-D-001`, doctor Dr. Rezaul Karim, Main Branch, 2026-11-30 10:30, status `Waiting (কিউতে)`, 0 ahead, `≈ 0 minutes`) |
| Steps not exercised | 1.x (preconditions), 2.x (slip print), **3.1** (which medium was scanned), **3.4** (no patient identity), **3.5** (15 s refresh), **3.6** (rotate/zoom), **3.7** (refused reprint), all of §4 and §5 |
| Evidence | phone screenshot held by the Product Owner; **binary not in this workspace**, redacted copy awaited at `docs/images/f5-tracking-scan/` (**O-F5-1**) |
| Verdict | ☐ pass · **☒ pass with gaps** · ☐ fail |

**3.4 must not be read as passed.** "No patient name or number anywhere" was not part of the reported
description. The code-level rule and the Wave 3 tests still say the page carries no identity, but this
checklist is about what a real phone showed, and it was not reported — so it is open. Full record:
§20 of `docs/deployment/AMSDP_F5a_Public_Tracking_Base_URL_Preparation_V1.0.md`; register §49.

**Print half deferred (30 November 2026).** No thermal printer is available, so the Product Owner recorded
§2 and step 3.1 (the print/scan medium) as **DEFERRED** rather than pending. The verdict for this partial run
stays **pass with gaps**: the printer model and roll width remain unreported, and **3.4–3.7, §4 and §5 remain
unexercised**. Deferring the print does not close this checklist. F-5a §21; register §50.
