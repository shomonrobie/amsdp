# AMSDP — Bilingual Announcement Voice Samples — Inventory V1.0

**Status: SAMPLE GENERATION ONLY. NOT INTEGRATED. NOT ACCEPTED. NOTHING COMMITTED.**
Awaiting Product Owner listening, comparison and approval. Generation window: **2026-11-30**.

This document is the inventory required alongside the samples. It records what exists, what
does not exist, why, and how every claim below was measured.

---

## 1. Scope of this window

| Item | Value |
|---|---|
| Announcement templates requested | **6** (A general call · B doctor's name · C next alert · D counter/billing · E laboratory · F recall) |
| Languages requested | Bangla, English |
| Voice policy | **Bangladesh-specific voices only** — no Indian, US, UK or other locale substitution without Product Owner approval |
| Audio engine | Edge TTS **7.4.1** at `/home/shomonrobie/.local/bin/edge-tts` on `192.168.68.108` |
| Output location | **This folder** — inside the Windows AMSDP Git repository |
| Integration | **None.** No app code, config, database row, voice-pack registration or service was touched |

---

## 2. Voice discovery — measured against the live catalogue

Command: `/home/shomonrobie/.local/bin/edge-tts --list-voices` → **318 voices** returned.

| Query | Result |
|---|---|
| `grep '^bn-BD'` | **2 voices** — `bn-BD-NabanitaNeural` (Female), `bn-BD-PradeepNeural` (Male) |
| `grep '^en-BD'` | **0 voices — no Bangladesh-specific English voice exists in the catalogue** |
| `grep 'BD'` (any column) | 2 lines, both `bn-BD` — **no other `-BD` locale exists** |
| `grep -i Multilingual` | **10 voices**, all non-Bangladesh: `en-AU-WilliamMultilingual`, `en-US-Andrew/Ava/Brian/EmmaMultilingual`, `fr-FR-Remy/VivienneMultilingual`, `it-IT-GiuseppeMultilingual`, `ko-KR-HyunsuMultilingual`, `pt-BR-ThalitaMultilingual` |

### 2.1 Eligible voices used (Bangladesh-specific)

| Voice ID | Locale | Gender | Content categories | Voice personalities |
|---|---|---|---|---|
| `bn-BD-NabanitaNeural` | `bn-BD` | Female | General | Friendly, Positive |
| `bn-BD-PradeepNeural` | `bn-BD` | Male | General | Friendly, Positive |

Both available Bangladeshi voice types (male **and** female) are covered. No other `bn-BD`
voice exists, so there is no further male/female variant to include.

### 2.2 English — NOT GENERATED (blocked, decision requested)

**No Bangladesh-specific English voice exists.** The catalogue offers no `en-BD` locale, and none
of the ten `Multilingual` voices is Bangladesh-specific: all are Australia, United States, France,
Italy, Korea or Brazil voices.

`--list-voices` exposes only *Name · Gender · ContentCategories · VoicePersonalities*. It carries
**no language-support metadata**, so a Bangladeshi-English capability cannot be established for any
multilingual voice from the catalogue, and asserting one would be a guess rather than a measurement.

Per the instruction *"Do not silently substitute Indian, US, UK or other non-Bangladeshi voices"*
and *"If no suitable Bangladesh-specific English voice exists, leave that portion ungenerated and
request a decision"*, the English set is **left ungenerated**.

**Decision required from the Product Owner — one of:**

1. Accept a **non-BD English voice** (state which locale/voice: e.g. `en-IN-NeerjaNeural`,
   `en-IN-PrabhatNeural`, or a `Multilingual` voice tested for Bangla-market intelligibility), or
2. Confirm **Bangla-only announcements** for the Bangladesh deployment, or
3. Provide/commission a **Bangladeshi English voice** outside Edge TTS.

Option 1 is a policy exception and will not be applied without that approval.

---

## 3. Synthetic placeholder values used

No real patient, doctor or staff data appears in any sample.

| Placeholder | Bangla value | English value |
|---|---|---|
| token | ১২৩ | 123 |
| room | ০৫ | 05 |
| doctor | ডা. আরিফ হাসান | Dr. Arif Hasan |
| counter | ০২ | 02 |

Bangla samples use Bangla-script numerals; English samples use Western numerals, as instructed.

---

## 4. The six announcement templates — exact sentences used

Text is reproduced verbatim from the instruction with the placeholders substituted. Nothing was
rewritten, re-translated, shortened or punctuated differently. Bangla bytes were printed back from
the generator before synthesis (byte/character counts in the table at `§7`), so the text below is the text
that was spoken.

### A. General call — Doctor Chamber

- **Bangla (spoken):** টোকেন নম্বর ১২৩। অনুগ্রহ করে রুম নম্বর ০৫-এ চলে আসুন।
- **English (NOT generated):** Token number 123, please proceed to room number 05.

### B. Doctor's name announcement

- **Bangla (spoken):** টোকেন নম্বর ১২৩। ডাক্তার ডা. আরিফ হাসান-এর চেম্বার, রুম নম্বর ০৫-এ চলে আসুন।
- **English (NOT generated):** Token number 123, please go to Doctor Dr. Arif Hasan's chamber, room number 05.

### C. Next alert

- **Bangla (spoken):** টোকেন নম্বর ১২৩, অনুগ্রহ করে প্রস্তুত থাকুন। এরপরেই আপনার সিরিয়াল।
- **English (NOT generated):** Token number 123, please be ready. You are next in line.

### D. Counter / Billing

- **Bangla (spoken):** টোকেন নম্বর ১২৩, অনুগ্রহ করে কাউন্টার নম্বর ০২-এ যোগাযোগ করুন।
- **English (NOT generated):** Token number 123, please proceed to counter number 02.

### E. Laboratory / Sample collection

- **Bangla (spoken):** টোকেন নম্বর ১২৩, নমুনা সংগ্রহের জন্য ল্যাব রুম নম্বর ০৫-এ আসুন।
- **English (NOT generated):** Token number 123, please come to lab room number 05 for sample collection.

### F. Recall

- **Bangla (spoken):** টোকেন নম্বর ১২৩, আপনাকে পুনরায় ডাকা হচ্ছে। রুম নম্বর ০৫-এ চলে আসুন।
- **English (NOT generated):** Attention please, token number 123, please proceed to room number 05.

---

## 5. Generated files — Bangla

All files: **MP3, 24 000 Hz, mono, 48 kbps CBR**, Edge TTS defaults, no rate/pitch/volume override,
no music, no background noise, no effects, no concatenation of Bangla and English.

### 5.1 `bn-BD-NabanitaNeural` — Female, Bangla (Bangladesh)

| # | Announcement type | File | Size | Duration | SHA-256 (first 16) | Result |
|---|---|---|---:|---:|---|---|
| A | general-call | `bengali/bn-BD-NabanitaNeural/general-call.mp3` | 36,576 B | 6.096 s | `7a0b83915b8ce5d6` | OK |
| B | doctor-name | `bengali/bn-BD-NabanitaNeural/doctor-name.mp3` | 49,824 B | 8.304 s | `88ab96d65dbd7ddc` | OK |
| C | next-alert | `bengali/bn-BD-NabanitaNeural/next-alert.mp3` | 37,872 B | 6.312 s | `1df20f734d19e214` | OK |
| D | counter-billing | `bengali/bn-BD-NabanitaNeural/counter-billing.mp3` | 33,120 B | 5.520 s | `32a23fac53f432d2` | OK |
| E | laboratory | `bengali/bn-BD-NabanitaNeural/laboratory.mp3` | 33,840 B | 5.640 s | `01a7d5173c671c2e` | OK |
| F | recall | `bengali/bn-BD-NabanitaNeural/recall.mp3` | 41,616 B | 6.936 s | `cfe3828d1b967353` | OK |

Subtotal: **6/6 files, 232,848 B, 38.808 s.**

### 5.2 `bn-BD-PradeepNeural` — Male, Bangla (Bangladesh)

| # | Announcement type | File | Size | Duration | SHA-256 (first 16) | Result |
|---|---|---|---:|---:|---|---|
| A | general-call | `bengali/bn-BD-PradeepNeural/general-call.mp3` | 37,008 B | 6.168 s | `0ce93f4065590cd3` | OK |
| B | doctor-name | `bengali/bn-BD-PradeepNeural/doctor-name.mp3` | 50,544 B | 8.424 s | `a1380c287416ba23` | OK |
| C | next-alert | `bengali/bn-BD-PradeepNeural/next-alert.mp3` | 38,592 B | 6.432 s | `a6e327a8c15dc183` | OK |
| D | counter-billing | `bengali/bn-BD-PradeepNeural/counter-billing.mp3` | 33,840 B | 5.640 s | `d4fb7033bf9a92fe` | OK |
| E | laboratory | `bengali/bn-BD-PradeepNeural/laboratory.mp3` | 34,128 B | 5.688 s | `b452c6eb47bff717` | OK |
| F | recall | `bengali/bn-BD-PradeepNeural/recall.mp3` | 42,336 B | 7.056 s | `29d7c8c615819a07` | OK |

Subtotal: **6/6 files, 236,448 B, 39.408 s.**

### 5.3 English

**0 files — not generated (§2.2).** No `english/` audio exists and none was invented.

---

## 6. Totals

| Language | Voices | Files | Bytes | Duration | Failures |
|---|---:|---:|---:|---:|---:|
| Bangla (`bn-BD`) | 2 (1 female, 1 male) | **12** | 469,296 B | 78.216 s | 0 |
| English (`en-BD`) | 0 available | **0** | — | — | n/a — blocked |
| **Total** | **2** | **12** | **469,296 B** | **78.216 s** | **0** |

---

## 7. Quality verification — what was actually executed

| Check (instruction §9) | Method | Result |
|---|---|---|
| All six announcement types processed | Generator loops the fixed type list; manifest has 6 rows per voice | **PASS** — 6 types × 2 voices |
| All eligible voices used | Voice list derived from `--list-voices \| grep '^bn-BD'` at run time, not from memory | **PASS** — every `bn-BD` voice present in the catalogue |
| No announcement text altered | Exact strings printed back with byte/character counts **before** synthesis; bytes: A=139/53, B=196/76, C=181/67, D=164/62, E=165/63, F=178/68 | **PASS** (caveat §8.1) |
| Bangla and English separate | No English generated at all; no file contains both languages | **PASS** (vacuously for English) |
| Files valid, non-empty audio | `ffprobe` + **full decode** `ffmpeg -v error -i <f> -f null -` on all 12, executed **on the Windows copies** (second machine), not only on the host | **PASS** — no decode error on any of the 12, no zero-byte file |
| Uniform encoding/quality | `ffprobe` codec / sample rate / channels / bitrate on all 12, on Windows | **PASS** — mp3 / 24 000 Hz / mono / 48 000 bps on all 12 |
| Filenames identify voice + type | Folder = voice ID, file = `<type>.mp3` | **PASS** |
| 12 distinct artefacts (no accidental duplicates) | SHA-256 of all 12 | **PASS** — 12 unique digests |
| Files present in the Windows repository | Re-hashed the Windows copies after `scp` | **PASS** — 12/12 digests identical to the Ubuntu originals |
| Non-silent, not clipped | `volumedetect` on **all 12 Windows copies** | **PASS** — mean −19.4 to −22.9 dB, peak −3.8 to −6.5 dB; no silent file, no value at 0 dB (no clipping) |
| Pronunciation / intelligibility | — | **NOT VERIFIED — by design.** Machine verification of pronunciation is not possible here; it is the Product Owner's listening step |

### 7.1 Generation integrity

- Every file was written to a **temporary path** and promoted to its final name only after a
  non-empty file existed *and* decoded cleanly. A final path was never written directly, so a
  transient Edge failure cannot leave a truncated or 0-byte artefact behind.
- **No existing file was overwritten.** The generator skips (and reports) any path that already
  exists; every one of the 12 paths was new.
- **Failures this window: 0.** (A previous Bengali run had one transient `bn-BD-PradeepNeural`
  failure, Edge close code 1006; the retry path above absorbed it. Nothing failed here.)

---

## 8. Issues, caveats and open items

1. **Pronunciation is not machine-verified.** Byte counts prove the *text sent*; they do not prove
   what a listener hears. Specifically worth listening for:
   - the abbreviation **"ডা."** inside template **B** — the instruction's doctor value is
     `ডা. আরিফ হাসান`, rendered after the word `ডাক্তার`, so a human may hear the deliberate
     duplication "ডাক্তার ডা. আরিফ হাসান";
   - **Bangla numerals** (১২৩ / ০৫ / ০২) — confirm each voice reads them as numbers, not
     digit-by-digit;
   - the **hyphenated locative** `-এ` (০৫-এ, ০২-এ) — confirm natural case marking, not a spoken dash;
   - **"সিরিয়াল"** (template C) — a loanword; confirm it sounds natural in both voices.
2. **No English voice exists** — blocked, §2.2. Nothing was substituted.
3. **Format gap for later adoption.** These evaluation samples are **24 kHz / 48 kbps**; the
   repository's production audio masters are **44.1 kHz mono pcm_s16le WAV + 128 kbps MP3**. If a
   voice is selected, the audio must be re-standardised through
   `scripts/que-006-audio/standardise-audio.mjs` and validated with
   `scripts/que-006-audio/validate-audio-assets.mjs` before it could join `frontend/public/audio/`.
   These samples must **not** be copied into `frontend/public/audio/` as they are.
4. **Speaking rate** is Edge's default for every voice (no override), so the comparison is not
   confounded by rate — but no rate tuning was evaluated either.

---

## 9. Playback-ready list (compare in this order)

```
docs/assets/voice-samples/bengali/bn-BD-NabanitaNeural/general-call.mp3
docs/assets/voice-samples/bengali/bn-BD-PradeepNeural/general-call.mp3
docs/assets/voice-samples/bengali/bn-BD-NabanitaNeural/doctor-name.mp3
docs/assets/voice-samples/bengali/bn-BD-PradeepNeural/doctor-name.mp3
docs/assets/voice-samples/bengali/bn-BD-NabanitaNeural/next-alert.mp3
docs/assets/voice-samples/bengali/bn-BD-PradeepNeural/next-alert.mp3
docs/assets/voice-samples/bengali/bn-BD-NabanitaNeural/counter-billing.mp3
docs/assets/voice-samples/bengali/bn-BD-PradeepNeural/counter-billing.mp3
docs/assets/voice-samples/bengali/bn-BD-NabanitaNeural/laboratory.mp3
docs/assets/voice-samples/bengali/bn-BD-PradeepNeural/laboratory.mp3
docs/assets/voice-samples/bengali/bn-BD-NabanitaNeural/recall.mp3
docs/assets/voice-samples/bengali/bn-BD-PradeepNeural/recall.mp3
```

---

## 10. Governance and compliance

| Rule | Application |
|---|---|
| `.clinerules` §4 (queue/workflow → Business Rules Parts V–VII) | Sample generation only; no state machine or service behaviour altered |
| `.clinerules` §3 non-negotiables | No secret, token or credential read, logged or written; no schema change; no tenant data touched; no audit record altered |
| `.clinerules` §9 execution boundaries | Generation confined to the audio tool; no service restarted; no package installed; no model downloaded; no database access |
| This task's §10 restrictions | Existing voice clips preserved; no file overwritten; no voice pack registered; no source/config/DB change; nothing committed or pushed; all pre-existing working-tree changes left untouched |
| `.clinerules` §7 evidence standard | File facts **VERIFIED** (re-hashed on Windows after transfer); pronunciation **NOT VERIFIED** (listening pending); nothing **ACCEPTED** |
| `.clinerules` §11 document placement | Samples and this inventory live in **one** location, `docs/assets/voice-samples/` — the path proposed by the Product Owner in the task. No competing asset tree was created; `frontend/public/audio/` (production) was not touched; the git-ignored scratch area `scripts/que-006-audio/preview/generated/` was **not** used, because files there never appear in `git status` |
| `.clinerules` §12 index upkeep | Registered as a new document in `docs/governance/AMSDP_Docs_Index_V1.0.md` in the same task |
| Skills | **None installed** (`docs/governance/AMSDP_Skill_Routing_Architecture.md` registry is empty). Governance documents were used instead — stated here rather than claiming a skill that does not exist |

---

## 11. What was NOT done

- No application source code, configuration or environment file was modified.
- No database row, migration or schema change; no voice pack registered in AMSDP.
- No Ubuntu service restarted or rebuilt; nothing installed; no Piper model downloaded.
- Nothing committed, staged or pushed. These files are **untracked** in the working tree.
- No file inside `frontend/public/audio/` was created, replaced or deleted.
- No English sample was generated, because no Bangladesh-specific English voice exists.

---

## 12. Method appendix (reproducibility)

```
Host : 192.168.68.108 (Ubuntu), user shomonrobie
Tool : /home/shomonrobie/.local/bin/edge-tts 7.4.1
Call : edge-tts --voice <bn-BD voice> --text "<exact sentence>" --write-media <tmp>.mp3
Gate : tmp non-empty AND ffmpeg -v error -i <tmp> -f null - succeeds -> mv to final path
Retry: up to 4 attempts, 6 s backoff, temp path recreated on every attempt
Stage on host : ~/amsdp-voice-samples-staging/bengali/<voice>/<type>.mp3
Transfer      : scp -r  ->  E:\amsdp\docs\assets\voice-samples\
Verify        : Get-FileHash -Algorithm SHA256 on Windows, compared per file to host digests
```

**Version history:** V1.0 — first issue, 2026-11-30.

