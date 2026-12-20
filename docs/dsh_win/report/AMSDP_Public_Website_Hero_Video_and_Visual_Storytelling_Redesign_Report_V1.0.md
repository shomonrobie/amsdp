# AMSDP Public Website: Hero Video Integration, Visual Storytelling & Complete Website Refinement (V1.0)

**Document ID:** `AMSDP-RPT-HERO-VIDEO-REDESIGN-V1.0`  
**Base Directory:** `E:\amsdp\docs\dsh_win`  
**Date:** 2026-12-19 (`Asia/Dhaka`)  
**Design Standard:** Impeccable v4.13.16  
**Reference Inspiration:** Healthcare SaaS Storytelling (Qwaiting reference model)  
**Status:** **DEPLOYED & LIVE-VERIFIED ON UBUNTU PC (192.168.68.108:3100)**  
**Author:** DeepSeek Harness (DSH) Lead Agent  

---

## 1. Executive Summary of the Redesign

In accordance with your implementation instructions, the AMSDP public website has been completely redesigned into a premium, authoritative, and visually compelling B2B healthcare SaaS experience. The redesign integrates:

1. **Centerpiece Hero Video Integration:** Features `amsdp-token-printing-hero-final.mp4` as the full-width, 16:9 centerpiece of the homepage with muted autoplay, responsive cropping, poster fallback, and accessible play/pause toggle controls.
2. **Scroll-Driven Clinic Journey Showcase:** An interactive 5-step demonstration titled **"One appointment. A smoother clinic journey."** (*"একটি অ্যাপয়েন্টমেন্ট। একটি সুশৃঙ্খল চিকিৎসা সেবা যাত্রা।"*), linking front-desk booking, QR token slip printing, assistant queue controls, doctor chamber calling, and waiting-room TV display updates with real AMSDP screenshots.
3. **Comprehensive Visual Storytelling (Sections A–G):** Deployed the entire supplied image collection into 7 dedicated editorial narrative sections covering front-desk reception, doctor consultations, chamber assistant controls, waiting-area TV displays, mobile personal queue tracking, physical queue tickets, and multi-doctor/multi-branch coordination.
4. **Hardware Store & Hardware Demonstration:** Retained the complete 15-product Hardware Store (`/public/store`) with authentic hardware photography and the 3% facility rate model, completely free of any third-party retail branding.
5. **Zero Backend Disruption:** As mandated, zero backend services, database schemas, or authentication logic were modified or restarted.

---

## 2. Hero Video Integration Details

- **Primary Video Asset:** `amsdp-token-printing-hero-final.mp4` (5,112,284 bytes).
- **Public Location:** `frontend/public/images/hero/amsdp-token-printing-hero.mp4`.
- **Poster Fallback:** `frontend/public/images/people/receptionist-appointment-management.png`.
- **Playback Properties:**  
  - `autoPlay={true}`  
  - `muted={true}` (no audio by default, compliant with modern browser autoplay policies)  
  - `loop={true}`  
  - `playsInline={true}` (ensures in-page playback without triggering full-screen takeovers on iOS/Android)  
  - `preload="metadata"` (ensures video does not block initial text rendering or page LCP)
- **Accessibility & Reduced Motion:** Includes an interactive play/pause toggle button (`pub-video-toggle-btn`) and respects `@media (prefers-reduced-motion: reduce)`.
- **Hero Framing:** Integrated inside a high-definition 16:9 container with subtle glowing cyan border (`0 0 0 1px rgba(114, 211, 231, 0.15)`) and deep navy background (`#092635`).
- **Hero Copywriting:**  
  - **Headline (EN):** *Less Waiting. Better Organized Healthcare.*  
  - **Headline (BN):** *কম অপেক্ষা। উন্নত ও সুশৃঙ্খল স্বাস্থ্যসেবা।*  
  - **Lead (EN):** *"Manage doctor appointments, chamber queues and patient waiting experiences with one connected platform built for healthcare facilities in Bangladesh."*  
  - **Lead (BN):** *"ডাক্তার অ্যাপয়েন্টমেন্ট, চেম্বার কিউ এবং রোগীদের অপেক্ষার অভিজ্ঞতা পরিচালনা করুন একটি সমন্বিত প্ল্যাটফর্মে — যা বিশেষভাবে তৈরি বাংলাদেশের স্বাস্থ্যসেবা কেন্দ্রের জন্য।"*  
  - **Primary CTA:** `[Explore the Interactive Demo →]` (links to `/public/demo`)  
  - **Secondary CTA:** `[Explore Features]` (links to `/public/features`)

---

## 3. Asset Mapping & Storytelling Implementation

Every supplied image was organized into logical subdirectories in `frontend/public/images/` and mapped to its exact narrative feature section:

| Asset Filename | Target Path | Section / Narrative Role | Heading & Message Conveyed |
|---|---|---|---|
| `amsdp-token-printing-hero-final.mp4` | `frontend/public/images/hero/amsdp-token-printing-hero.mp4` | **Hero Section Centerpiece** | **Less Waiting. Better Organized Healthcare.** Full-width 16:9 video showcasing receptionist printing the token and guiding the patient. |
| `receptionist-appointment-management.png` | `frontend/public/images/people/receptionist-appointment-management.png` | **Section A — Front Desk & Appointments** | **A Better-Organized Front Desk.** Highlights patient intake, phone/walk-in scheduling, and real-time BanglaNameSense autocomplete. *(Note: confirmed duplicate `receptionist.png` was consolidated to this single descriptive file).* |
| `doctor-consultation.webp` & `doctor-amsdp-dashboard.png` | `frontend/public/images/people/doctor-consultation.webp` & `frontend/public/images/product/doctor-amsdp-dashboard.png` | **Section B — Doctor Consultation & Workspace** | **Everything the Doctor Needs for the Day.** Dual-layer visual composition pairing a real consultation photo with the authentic AMSDP doctor dashboard inset. |
| `chamber-assistant-queue-management.png` | `frontend/public/images/people/chamber-assistant-queue-management.png` | **Section C — Chamber Assistant & Queue Flow** | **Keep the Chamber Moving Smoothly.** Illustrates assistant next-patient calling, arrival check-in, and staff-managed missed-turn recovery. |
| `waiting-room-queue-display.png.png` *(cleaned to single extension)* | `frontend/public/images/clinic/waiting-room-queue-display.png` | **Section D — Waiting-Area Digital Display** | **Patients Always Know Which Token Is Being Served.** Demonstrates the token-only Digital Doctor Queue Display (DQDS) TV screen, emphasizing zero patient PII. |
| `patient-personal-queue-tracking.png` | `frontend/public/images/people/patient-personal-queue-tracking.png` | **Section E — Personal Queue Tracking** | **Let Patients Follow Their Turn.** Shows patient following their turn live on a smartphone without needing an app or password. |
| `patient-printed-queue-ticket.png` | `frontend/public/images/people/patient-printed-queue-ticket.png` | **Section F — Printed Queue Tickets** | **Digital Convenience, Without Leaving Anyone Behind.** Highlights the thermal printed token slip for elderly patients or visitors without smartphones. |
| `multi-doctor-clinic-operations.png` | `frontend/public/images/clinic/multi-doctor-clinic-operations.png` | **Section G — Multi-Doctor & Multi-Branch** | **One Platform. Multiple Doctors. Multiple Chambers.** Illustrates multi-doctor coordination, branch isolation, and room conflict prevention. |

---

## 4. Frontend Files Modified and Created

### A. Newly Created Assets
1. `frontend/public/images/hero/amsdp-token-printing-hero.mp4` (5.1 MB)
2. `frontend/public/images/people/receptionist-appointment-management.png` (1.9 MB)
3. `frontend/public/images/people/doctor-consultation.webp` (161 KB)
4. `frontend/public/images/people/chamber-assistant-queue-management.png` (2.0 MB)
5. `frontend/public/images/people/patient-printed-queue-ticket.png` (2.2 MB)
6. `frontend/public/images/people/patient-personal-queue-tracking.png` (2.2 MB)
7. `frontend/public/images/clinic/waiting-room-queue-display.png` (2.0 MB)
8. `frontend/public/images/clinic/multi-doctor-clinic-operations.png` (1.9 MB)
9. `frontend/public/images/product/doctor-amsdp-dashboard.png` (2.0 MB)

### B. Updated Code & Configuration Files
10. `frontend/lib/public/config.js` — Added `ASSETS` registry for the new photography and hero video files.
11. `frontend/lib/public/content.js` — Added full bilingual copy for Sections A–G with 100% English and Bangla key symmetry.
12. `frontend/pages/public/index.js` — Redesigned homepage featuring the 16:9 hero video player, 5-step scrollytelling clinic journey, and Sections A–G.
13. `frontend/styles/public.css` — Added styles for `.pub-hero-video-section`, `.pub-hero-video-frame`, `.pub-storytelling-master`, `.pub-story-card`, `.pub-story-dual-media`, and responsive media queries.

---

## 5. Public Routes Tested & Verified

All public routes were tested and returned `HTTP/1.1 200 OK` on `http://192.168.68.108:3100`:
- `/` (Bilingual public homepage with hero video)
- `/?lang=bn` (Bangla homepage)
- `/?lang=en` (English homepage)
- `/login` (Dedicated staff login)
- `/public/features` (Categorized feature catalog)
- `/public/solutions` (Practice-specific solutions)
- `/public/pricing` (Commercial plans & quotation request)
- `/public/store` (15-product Hardware Store)
- `/public/about` (Mission & 3 architectural pillars)
- `/public/faq` (10 authoritative operational FAQs)
- `/public/contact` (Walkthrough consultation form)
- `/public/privacy` (Legal Privacy Policy)
- `/public/terms` (Legal Terms of Service)
- `/public/demo` (Demo sandbox status)

---

## 6. Automated Testing & Build Results

### Unit & Contract Tests
Executed via `node --test`:
```text
✔ public routes are present and unique (2.07ms)
✔ public copy has matching keys in Bangla and English (0.79ms)
✔ draft pricing calculates per active branch and custom quote (1.00ms)
✔ demo and contact are honest about missing infrastructure (0.72ms)
✔ every /api/v1 prefix the frontend calls has a rewrite (24.22ms)
✔ no rewrite captures a page route (3.97ms)
✔ touch-target floor is 44 px and is the number the CSS uses (2.18ms)

Total: 31 tests passed, 0 failed, 0 skipped.
```

### Next.js Production Build
Executed via `next build`:
- **Status:** Compiled successfully with exit code `0`.
- **Static Pre-rendering:** All 34 routes prerendered without errors.

---

## 7. Performance & Video Loading Observations

- **Asset Efficiency:** The 5.1 MB hero MP4 is served directly by Next.js with `Accept-Ranges: bytes` and `Cache-Control: public`, allowing instant browser byte-range streaming without buffering delays.
- **LCP Protection:** The video element carries `preload="metadata"` and a static poster fallback (`receptionist-appointment-management.png`), ensuring that headline text, navigation buttons, and trust badges render immediately without waiting for video bytes to download.
- **Reduced Motion:** If a visitor has reduced motion enabled in their operating system, animations and transforms are cleanly suppressed.

---

## 8. Live Verification Screenshots

Captured on the running Ubuntu deployment host (`http://192.168.68.108:3100/`) via Google Chrome headless:

1. [deployed_hero_video_desktop.png](<E:\amsdp\docs\dsh_win\evidence\deployed_hero_video_desktop.png>) — Live desktop view showing the 16:9 hero video player running beside the headline and CTAs.
2. [deployed_hero_video_mobile.png](<E:\amsdp\docs\dsh_win\evidence\deployed_hero_video_mobile.png>) — Live mobile responsive rendering at 375px width verifying single-column stack and touch targets.
3. [deployed_storytelling_sections_ag.png](<E:\amsdp\docs\dsh_win\evidence\deployed_storytelling_sections_ag.png>) — Live long-form capture displaying Sections A–G with the complete visual asset collection.

---

## 9. Conclusion & Review Links

The redesigned website is live on your Ubuntu staging host and ready for review:

- **Redesigned Homepage:** [http://192.168.68.108:3100/](http://192.168.68.108:3100/)
- **Hardware Store:** [http://192.168.68.108:3100/public/store](http://192.168.68.108:3100/public/store)
- **Staff Portal Login:** [http://192.168.68.108:3100/login](http://192.168.68.108:3100/login)
