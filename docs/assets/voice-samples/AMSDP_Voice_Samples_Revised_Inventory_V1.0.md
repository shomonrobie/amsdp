# AMSDP — Revised Bilingual Announcement Voice Samples — Inventory V1.0

**Status: SAMPLE GENERATION ONLY. NOT INTEGRATED. NOT ACCEPTED. NOTHING COMMITTED.**
Awaiting Product Owner listening, comparison and approval. Generation window: **2026-11-30**.

This is the inventory for the **revised** sample set (round 2). It records the demo database record
the values came from, the exact text submitted to the synthesiser, the voices, the files, and how
every claim below was measured. The round-1 set and its inventory
(`AMSDP_Voice_Samples_Inventory_V1.0.md`) are **unchanged**; nothing here overwrites it.

---

## 1. The demo record the values came from

All values are read from the running AMSDP development/demo database on the Ubuntu host:
container `amsdp-db-1` (postgres:16-alpine), database `amsdp`, owner `amsdp`. Access was
**`docker exec … psql -f -` with `SELECT` statements only** (§9).

**One underlying queue record** supplies the doctor, the token number and the room, so the Bangla
and the English recordings of all six templates describe the same real demo event:

| Field | Value |
|---|---|
| Queue entry id | `qe-T-DR002-002` |
| Token as stored | `T-DR002-002` |
| **Token number spoken** | **2** (`২`) — the trailing serial, per the product's own `spokenTokenNumber()` rule in `frontend/lib/announcements/content.js`, which speaks the last numeric group and never the internal `T-DR002` fragment |
| Date / position | `2026-11-26` / position `2` |
| Status / entry source | `in_consultation` / `appointment` |
| Organization / branch | `demo-org-001` **Uposhak Hospital** / `demo-br-001` **Main Branch** |
| **Doctor** | `demo-dr-002` **Dr. Kamal Hossain** — General Medicine, `doctors.locale = bn`, status `active` |
| Chamber (room_id → facility_rooms) | `demo-rm-br1-101` **Chamber 101**, code `BR1-101`, type `consultation`, department General Medicine |
| **Room number spoken** | **101** (`১০১`) |
| **Laboratory room (template E only)** | `demo-rm-br1-302` **Pathology Lab**, code `BR1-302`, type `diagnostic`, department Diagnostics, Main Branch |
| **Lab room number spoken** | **302** (`৩০২`) |
| **Counter number (template D)** | **1** (`১`) — **placeholder: no counter entity exists in this database** (§1.3) |

**No patient field was read.** `queue_entries.patient_id` was deliberately excluded from every
`SELECT`; no patient name, mobile number, appointment id or note appears in any query, sample,
filename or document in this window.

### 1.1 Why this record was selected

The demo organization holds exactly **8** queue entries, across **3** doctors. The selection is
documented rather than arbitrary:

1. `demo-dr-002` (Dr. Kamal Hossain) is the only doctor in the demo data with **four** queue entries
   and an entry in `in_consultation` — the state a call announcement actually targets.
2. `T-DR002-002` is the `in_consultation` entry, i.e. the demo event a chamber call would have been
   made for, and its trailing serial (`2`) is a genuine issued token, not a manufactured number.
3. It resolves a **primary chamber** (`doctor_branches.is_primary = true` → `Chamber 101`), so a room
   number exists to announce. (Two demo queue entries — `A-001`, `A-002`, doctor "Dr. Dina" — have
   no branch assignment and therefore no chamber; they were rejected for that reason.)
4. `demo-dr-004` (Anwar Hossain) and `demo-dr-001` (Fatima Begum) were also viable; `demo-dr-002` was
   chosen once, consistently, and not re-picked per template.

### 1.2 The demo token range is the limit on number testing

Every token in the demo organization carries a **single-digit** serial (1–4). Multi-digit reading
behaviour is therefore exercised by the room numbers only (`১০১`, `৩০২`), not by the token slot. This
is a property of the demo dataset, recorded rather than worked around by inventing a token.

### 1.3 Missing capability: there is no counter in the schema

Template D requires a **counter number**. The schema holds **no** counter entity: an
`information_schema` scan for any table or column matching `%counter%` returns **0 rows**, no
department is a billing/cash desk (the eight demo departments are Cardiology, Diagnostics, General
Medicine, Gynecology & Obstetrics, Orthopedics, Pediatrics), and no room is named or coded as a
counter, cashier or billing point.

The counter slot is therefore filled with the **placeholder `1` (`১`)**, and it is flagged as a
placeholder here, in the index entry and in the task report — **not** presented as demo data. The
alternative — passing a chamber or lab room number off as a counter — would speak a
plausible-but-wrong service point, which is the failure mode the QUE-006 architecture explicitly
refuses.

**Decision required:** model a counter/service point (e.g. a `facility_rooms` row of a dedicated
`room_type`, or a branch-level counter list) before any counter announcement is specified.

---

## 2. Doctor-name handling — the revision

The stored value is **`Dr. Kamal Hossain`**: the honorific is part of the database string. Prefixing
`ডাক্তার` / `Doctor` onto it unchanged is exactly the `Dr. Dr.` duplication the QUE-006 architecture
records as live defect **F1.6**.

| Language | Stored | Spoken name | Full spoken clause |
|---|---|---|---|
| Bangla | `Dr. Kamal Hossain` | **`কামাল হোসেন`** → genitive **`কামাল হোসেনের`** | **`ডাক্তার কামাল হোসেনের চেম্বার`** |
| English | `Dr. Kamal Hossain` | **`Kamal Hossain`** | **`Doctor Kamal Hossain's chamber`** |

**Rules applied, and why each is defensible:**

- **The honorific is stripped once, then re-added once.** This is the repository's own contract
  (`doctorSegment()` in the QUE-006 correction set: strip leading `Dr.` / `Dr` / `Doctor` / `ডা.` /
  `ডাক্তার`, re-add once; architecture §3.1 F1.6, implementation report line 69). The owner's
  instruction not to say `ডাক্তার ডা. …` is the same rule, applied.
- **The name itself is not changed.** `Kamal Hossain` and `কামাল হোসেন` are the same name; the second
  is its Bangla-script form, which is required because a `bn-BD` voice reading Latin letters is
  unintelligible — documented in the same architecture (§5.4) as an unspeakable input. **The database
  stores no Bangla-script doctor name** (0 of 601 doctors contain Bangla script), so the Bangla form
  is a transliteration of the stored record, and is labelled as such rather than passed off as a
  stored value.
- **The Bangla genitive is attached, not hyphenated.** The supplied template writes
  `ডাক্তার {doctor_bn}-এর চেম্বার`; the instruction fixes the *spoken* form as
  `ডাক্তার …নের চেম্বার`. The hyphen there is a slot separator, so it is **not** spoken: the recording
  says `হোসেনের`, with no dash and no `এর` as a separate word.
- **Numeral hyphens are kept.** `রুম নম্বর ১০১-এ` and `কাউন্টার নম্বর ১-এ` keep the supplied hyphen,
  because after a **digit** that hyphen is ordinary Bangla orthography (`১০১-এ`), not a slot marker.
  Only the *name* separator was dropped, and only because the owner fixed the spoken form.
- **Verified absent from all 24 texts**: `ডাক্তার ডা.`, `ডা.`, and `Dr.` — a scripted scan over the
  text table returned `forbidden-substring-scan: CLEAN` before any synthesis ran.

---

## 3. Wording vs. the repository's approved templates — a conflict for the owner

`frontend/lib/announcements/content.js` (product-owner decision **OD-3**) is the approved spoken
wording, and it **deliberately never speaks a doctor's name** — patient and doctor identity are kept
out of the announcement by contract (QUE-006 acceptance criterion 9, ANN-007). Its room sentence is
also different: `কক্ষ {room}-এ আসুন।` / `please proceed to Room {room}`.

This window was instructed to produce a **doctor-name announcement**, so the six texts here follow
the owner's instruction, **not** `content.js`. That divergence is recorded rather than silently
reconciled:

| Template | `content.js` (approved, no doctor name) | This sample set (owner instruction) |
|---|---|---|
| A general call | `টোকেন নম্বর {n}, কক্ষ {room}-এ আসুন।` | `টোকেন নম্বর {n}। অনুগ্রহ করে রুম নম্বর {room}-এ চলে আসুন।` |
| B doctor name | *(does not exist — doctor name removed)* | `টোকেন নম্বর {n}। ডাক্তার {doctor}-এর চেম্বার, রুম নম্বর {room}-এ চলে আসুন।` |
| C–F | *(not in `content.js`)* | as supplied, §4 |

**Nothing in `content.js` was modified**, and these samples are **not** wired to it. If template B is
ever intended for production, the privacy decision in ANN-007 has to be re-opened by the owner — a
doctor-name announcement speaks a doctor identity, and that is a product decision, not an audio one.

---

## 4. Exact text submitted to the synthesiser

Values substituted: `{token}` = `2` / `২`; `{room}` = `101` / `১০১`; `{lab room}` = `302` / `৩০২`;
`{counter}` = `1` / `১`; `{doctor}` = `Kamal Hossain` / `কামাল হোসেন(ের)`.
Measured on the text table **before** synthesis (characters / UTF-8 bytes):

| # | Type | Lang | Exact text | Chars | Bytes |
|---|---|---|---|---:|---:|
| A | `general-call` | bn | টোকেন নম্বর ২। অনুগ্রহ করে রুম নম্বর ১০১-এ চলে আসুন। | 52 | 136 |
| B | `doctor-name` | bn | টোকেন নম্বর ২। ডাক্তার কামাল হোসেনের চেম্বার, রুম নম্বর ১০১-এ চলে আসুন। | 71 | 187 |
| C | `next-alert` | bn | টোকেন নম্বর ২, অনুগ্রহ করে প্রস্তুত থাকুন। এরপরেই আপনার সিরিয়াল। | 64 | 172 |
| D | `counter-billing` | bn | টোকেন নম্বর ২, অনুগ্রহ করে কাউন্টার নম্বর ১-এ যোগাযোগ করুন। | 59 | 155 |
| E | `laboratory` | bn | টোকেন নম্বর ২, নমুনা সংগ্রহের জন্য ল্যাব রুম নম্বর ৩০২-এ আসুন। | 62 | 162 |
| F | `recall` | bn | টোকেন নম্বর ২, আপনাকে পুনরায় ডাকা হচ্ছে। রুম নম্বর ১০১-এ চলে আসুন। | 66 | 172 |
| A | `general-call` | en | Token number 2, please proceed to room number 101. | 50 | 50 |
| B | `doctor-name` | en | Token number 2, please go to Doctor Kamal Hossain's chamber, room number 101. | 77 | 77 |
| C | `next-alert` | en | Token number 2, please be ready. You are next in line. | 54 | 54 |
| D | `counter-billing` | en | Token number 2, please proceed to counter number 1. | 51 | 51 |
| E | `laboratory` | en | Token number 2, please come to lab room number 302 for sample collection. | 73 | 73 |
| F | `recall` | en | Attention please, token number 2, please proceed to room number 101. | 68 | 68 |

Rows: **12**; `forbidden-substring-scan: CLEAN`.

**One recorded transcription difference.** The instruction's template C contains a zero-width
non-joiner (U+200C) inside the last word. The authoring pipeline normalised that invisible control
character away, so the text actually synthesised carries `ZWNJ=0` on every row: same word, same
pronunciation, one invisible formatting code point fewer. Disclosed rather than left as a silent
difference between the instruction and the text.

---

## 5. Voices

Read from the live catalogue (`edge-tts --list-voices`, **318** voices) before synthesis; each of the
four was resolved by exact name and **aborted the run if missing** — none was substituted:

| Voice ID | Locale | Gender | Content categories | Used for |
|---|---|---|---|---|
| `bn-BD-NabanitaNeural` | **`bn-BD`** (Bangladesh) | Female | General | Bangla, 6 files |
| `bn-BD-PradeepNeural` | **`bn-BD`** (Bangladesh) | Male | General | Bangla, 6 files |
| `en-IN-NeerjaNeural` | **`en-IN` (India)** | Female | General | English, 6 files |
| `en-IN-PrabhatNeural` | **`en-IN` (India)** | Male | General | English, 6 files |

**The English voices are not Bangladesh voices.** `en-IN` is the Indian-English locale; the catalogue
contains **no `en-BD` locale at all** (round-1 inventory §2 measured this). These are the candidates the
Product Owner nominated for this round, and they are recorded at their true locale — **Indian English
used as a candidate, not a Bangladesh English voice**. Approving one is a policy exception, and it
does not create a Bangladesh-English capability.

Synthesis ran with edge-tts defaults (no rate, pitch or volume overrides), identical to the round-1
set, so the two rounds are directly comparable by ear. Engine: **edge-tts 7.4.1** at
`/home/shomonrobie/.local/bin/edge-tts`.

### 5.1 Measured level difference between voices

`ffmpeg -af volumedetect`, maximum and mean, measured on the Windows copies:

| Voice | Mean volume (range over its 6 files) | Peak (range) |
|---|---|---|
| `bn-BD-NabanitaNeural` | −19.5 … −20.6 dB | −3.9 … −6.5 dB |
| `bn-BD-PradeepNeural` | −21.2 … −22.9 dB | −5.3 … −6.3 dB |
| `en-IN-NeerjaNeural` | −21.5 … −21.9 dB | −5.2 … −6.8 dB |
| `en-IN-PrabhatNeural` | **−16.8 … −17.5 dB** | **−1.9 … −3.0 dB** |

`en-IN-PrabhatNeural` is roughly **4–5 dB hotter** than the other three and peaks within 2 dB of full
scale. Nothing clips (peak < 0 dBFS on all 24), but if Prabhat is selected, level matching belongs in
the standardisation step, not in the sample set.

---

## 6. Generated files

Location: **inside the Windows AMSDP repository**, `docs/assets/voice-samples/revised/` — a separate
tree from the round-1 set, which is untouched. All 24 files: **MP3, 24,000 Hz, mono, 48,000 bps**
(edge-tts default encoder settings, identical to round 1). Durations are `ffprobe` `format=duration`;
digests are SHA-256 of the Windows copy after transfer.

### 6.1 Bangla — `bn-BD-NabanitaNeural` (Female) and `bn-BD-PradeepNeural` (Male)

| Path under `revised/bengali/` | Bytes | Duration | SHA-256 |
|---|---:|---:|---|
| `bn-BD-NabanitaNeural/general-call.mp3` | 34,128 | 5.688 s | `161e78fe937f96889f1bcb316a92cec3625b3445e4871771e3150c2b03a6000a` |
| `bn-BD-NabanitaNeural/doctor-name.mp3` | 40,032 | 6.672 s | `9cf78f28ca6da08b7e44f371e5ec340c38f409474d14b518d483b749291b8ac3` |
| `bn-BD-NabanitaNeural/next-alert.mp3` | 35,136 | 5.856 s | `d30799ad7666d033ba28427d096ff68dc60b173d216ce7366d7d899ba4622946` |
| `bn-BD-NabanitaNeural/counter-billing.mp3` | 28,656 | 4.776 s | `56bfcd0aac25ece975645bde280d95e1dccf496ca2ee521c6e814b4478a87b4e` |
| `bn-BD-NabanitaNeural/laboratory.mp3` | 30,960 | 5.160 s | `9ec7d1a6ea074c6f193bb993ae551bfdb9b11a2bc82a83777edbb15638cb8d64` |
| `bn-BD-NabanitaNeural/recall.mp3` | 38,880 | 6.480 s | `f5e8ed9a8abede55d09e69e27ac8f0f873b1734298a184fa739336b059e429b5` |
| `bn-BD-PradeepNeural/general-call.mp3` | 34,128 | 5.688 s | `14c3a740bfbe57fdbfb11ab3e32326676179ea6942e0023b788fd4fc38931cd2` |
| `bn-BD-PradeepNeural/doctor-name.mp3` | 39,744 | 6.624 s | `39c25f46708f9611a835659282616da1baa9cde15825c66fa312b47ad9385edf` |
| `bn-BD-PradeepNeural/next-alert.mp3` | 35,856 | 5.976 s | `a9b24d961755e9713330f411c06c31c0e6cc0386986750d8aa1db6c1822f0c5b` |
| `bn-BD-PradeepNeural/counter-billing.mp3` | 28,512 | 4.752 s | `fae78e420199777f4314a18c79394db428387e77f555ec495d7bf59199c4c38f` |
| `bn-BD-PradeepNeural/laboratory.mp3` | 31,392 | 5.232 s | `0b841593d60170ece02eb6a00d2093fede9efb37b295ae7310f5ea5bb57a3ebc` |
| `bn-BD-PradeepNeural/recall.mp3` | 39,600 | 6.600 s | `c9e1e0a023bdf4c178e014756fee115a749f3f6f60907c676ffb5bb94dce9ef4` |

Subtotal: **12 files, 417,024 B, 69.504 s.**

### 6.2 English — `en-IN-NeerjaNeural` (Female) and `en-IN-PrabhatNeural` (Male)

| Path under `revised/english/` | Bytes | Duration | SHA-256 |
|---|---:|---:|---|
| `en-IN-NeerjaNeural/general-call.mp3` | 29,376 | 4.896 s | `1895ffcdf3f6c43ea7eba648d052f70c1835fdbcd359b08aad3deccb183a8717` |
| `en-IN-NeerjaNeural/doctor-name.mp3` | 41,472 | 6.912 s | `d6342bb32fe032d86b8fae493e72535f494fa13fd915c40aa3be0c0d17f15282` |
| `en-IN-NeerjaNeural/next-alert.mp3` | 32,832 | 5.472 s | `e0c6bf4b62a349f157c3eee9027354b2d9adda5f348c3b64b29ab7aa1776b6fb` |
| `en-IN-NeerjaNeural/counter-billing.mp3` | 26,496 | 4.416 s | `04650a57add977022311aa093947f7a2daa3289354f8591e940ac54132192f69` |
| `en-IN-NeerjaNeural/laboratory.mp3` | 37,584 | 6.264 s | `67123bf41f910bd9f907a12672cf03f9f6db7ddea926d1b1a00f3ae95480d9f1` |
| `en-IN-NeerjaNeural/recall.mp3` | 37,008 | 6.168 s | `03c8a554d0732987f437be7bb9bd66a2664e80e78024070ca14323cafe9093dc` |
| `en-IN-PrabhatNeural/general-call.mp3` | 33,120 | 5.520 s | `b306d942299eb8d1c05504936b5260ca876625acf619e1813a46681d20a3949e` |
| `en-IN-PrabhatNeural/doctor-name.mp3` | 42,048 | 7.008 s | `3119967c496a705e89c59efa3b8d2103c40a6b3e6a33029c43f8e8c41a498ecf` |
| `en-IN-PrabhatNeural/next-alert.mp3` | 34,416 | 5.736 s | `27c389b0e655da341b7b1a597ab6d7c9eb3ff02fbd46bfd0b906ad4b775fd7ef` |
| `en-IN-PrabhatNeural/counter-billing.mp3` | 28,512 | 4.752 s | `aace54ab197a3d0f1a8f522823346aa15cb23f203c042cfc9057eba748e647e5` |
| `en-IN-PrabhatNeural/laboratory.mp3` | 39,600 | 6.600 s | `9670537f9c993cc0b160216dd411e12e8c579b5d4034f1a8a484ddf83cd0bb27` |
| `en-IN-PrabhatNeural/recall.mp3` | 40,464 | 6.744 s | `aadba6153ebdbfa18fc94466cc1d59fb09a4be7544700cf3c1c803444d4e847e` |

Subtotal: **12 files, 422,928 B, 70.488 s.**

**Total: 24 files, 839,952 B, 139.992 s, 24 distinct digests.** Files per voice: **6** — six
announcement types per voice, one language and one voice per file, Bangla and English never mixed in
one file.

### 6.3 Playback order suggested for the listening pass

1. `bengali/bn-BD-NabanitaNeural/doctor-name.mp3` — the **revised** sentence; the one that changed.
2. `bengali/bn-BD-PradeepNeural/doctor-name.mp3` — same revision, male voice.
3. `bengali/<voice>/general-call.mp3`, `next-alert`, `counter-billing`, `laboratory`, `recall`.
4. `english/en-IN-NeerjaNeural/doctor-name.mp3` then `en-IN-PrabhatNeural/doctor-name.mp3`, then the
   other four types in each English voice.

---

## 7. Verification performed

### 7.1 Safe generation pattern (on the Ubuntu host)

Each file was written to a `/tmp` path, gated on **non-empty** *and* a clean `ffmpeg -f null` decode,
and only then promoted to its final path with `mv`. An existing final path is **skipped, never
overwritten**. Up to **4 attempts** per file at 6-second backoff.

**Transient failures, recorded honestly.** 5 of 29 synthesis attempts failed with
`edge_tts.exceptions.ConnectionClosedBeforeAudio` (WebSocket close code **1006** — a service-side or
rate-limit condition, not a text problem). All five were retried and succeeded inside the budget:

| File | Failed attempts | Outcome |
|---|---:|---|
| `bn-BD-PradeepNeural/doctor-name.mp3` | 2 | succeeded on attempt 3 |
| `bn-BD-PradeepNeural/laboratory.mp3` | 2 | succeeded on attempt 3 |
| `bn-BD-PradeepNeural/recall.mp3` | 1 | succeeded on attempt 2 |

Run summary line, verbatim: `generated=24 skipped=0 failed=0`.

### 7.2 Checks on the Windows copies (independent of the host)

| Check | Method | Result |
|---|---|---|
| Files exist | `Get-ChildItem -Recurse -File` | **24 of 24**, total **839,952 B** |
| Non-empty | per-file `Length` | smallest 26,496 B — none empty, none truncated |
| Container / codec | `ffprobe` on each file | all **`mp3`, 24,000 Hz, 1 channel, 48,000 bps** |
| Decode | `ffmpeg -v error -i … -f null -` on each file | **24/24 `decode-OK`**, no decoder errors |
| Integrity vs. host | `sha256sum` on host vs `Get-FileHash -Algorithm SHA256` on Windows, compared row by row | **host=24, windows=24, differences=0** |
| Distinct recordings | distinct digests | **24 of 24** — no file is a copy of another |
| Not silent | `volumedetect` mean | −16.8 … −22.9 dB — every file carries signal |
| Not clipped | `volumedetect` max | −1.9 … −6.8 dB — no sample at 0 dBFS |
| Round-1 set untouched | per-file `Length` against the round-1 record | **identical** for all 12 (`36,576 / 49,824 / 37,872 / 33,120 / 33,840 / 41,616` Nabanita; `37,008 / 50,544 / 38,592 / 33,840 / 34,128 / 42,336` Pradeep) |
| Forbidden wording | scripted substring scan of the text table | `forbidden-substring-scan: CLEAN` — no `ডাক্তার ডা.`, no `ডা.`, no `Dr.` |
| Same demo values in both languages | text table inspection | token `2`/`২`, room `101`/`১০১`, lab `302`/`৩০২`, counter `1`/`১` — one record, both languages |

### 7.3 Evidence grade

- **VERIFIED**: existence, container/format, full decode, distinct digests, digest equality across
  two machines, level envelope, round-1 preservation, absence of the forbidden honorific.
- **IMPLEMENTED but unverified**: nothing — no application code, config or asset pipeline was changed.
- **NOT VERIFIED**: **pronunciation and intelligibility**. Machine checks cannot hear. That is the
  Product Owner's listening step, and this document does not claim it.
- **NOT ACCEPTED**: nothing in this window is accepted.

---

## 8. Pronunciation limitations — what to listen for

Not machine-verifiable; listed so the listening pass has criteria rather than impressions.

1. **Revised doctor clause.** Should be heard as *ডাক্তার — কামাল — হোসেনের — চেম্বার*: no dash, no
   audible `এর`, no `ডা.`, and **no doubling**. A doubled honorific is a defect, not a preference.
2. **Token `২`.** Should be spoken as the word *দুই*, not as the digit name *two* and not as an
   ordinal. The demo data has single-digit serials only, so **11–19 (`এগারো`…`ঊনিশ`) and the
   `একশো` boundary are untested by this set** — the only multi-digit evidence is the room number.
3. **Room `১০১`.** Should be *একশো এক* (one hundred one), not *one-oh-one*. A `১০১-এ` locative ending
   read as the word "dash" instead of a case suffix would be a defect.
4. **Lab room `৩০২`.** Should be *তিনশো দুই*.
5. **Counter `১`.** *এক* — and remember the number itself is a **placeholder** (§1.3), so judge the
   wording and the voice, not the value.
6. **Name transliteration.** `কামাল হোসেন` is a script conversion of the stored `Kamal Hossain`. Whether
   a Bangladeshi listener hears *Kamal Hossain* (stress on *হোসেন*, not *হোসেইন*) is the owner's call —
   and if a different Bangla rendering is preferred, that is a text change, not a voice change.
7. **English `Kamal Hossain's`.** The possessive `'s` after a name ending in `n` is straightforward, but
   Indian-English stress on `Kamal` (first syllable, short `a`) differs from Bangladeshi usage. Judge
   both English voices on that, not only on clarity.
8. **English `en-IN` accent.** Neerja and Prabhat are Indian-English voices. They will not sound
   Bangladeshi; that is the limitation the Product Owner accepted as a candidate, not a defect to be
   reported as a surprise.
9. **Template C wording.** `এরপরেই আপনার সিরিয়াল` — the ZWNJ difference (§4) is invisible and should be
   inaudible; if it *is* audible, that would be worth reporting.
10. **Overall level.** Prabhat is ~4–5 dB hotter than the other three (§5.1). Compare voices at equal
    playback volume, or the louder one will simply sound better.

---

## 9. Governance and compliance

**What was allowed and what was done.**

| Constraint | How it was met |
|---|---|
| Database access read-only | Only `SELECT` statements plus psql client meta-commands (`\pset pager off`, `\echo`). **No** `INSERT` / `UPDATE` / `DELETE` / `TRUNCATE` / DDL. All four query files are on disk for review. |
| No migration, reseed or reset | None run. No Alembic command was issued. |
| No service changes | No container restarted, rebuilt, stopped or reconfigured; all 10 `amsdp-*` services stayed up. |
| No application source or config change | The only files this window wrote are **this document, the 24 audio samples and one docs-index revision**. No `.py`, `.js`, `.mjs`, config, Docker or migration file was touched; the pre-existing modifications in the tree (including `.clinerules`) were left exactly as found. |
| No voice-pack registration or activation | `backend/organization/voice_packs.py` and the announcement config were **read only for context, never written**; `AMSDP_VOICE_PACK_ROOT` untouched. |
| No production audio change | `frontend/public/audio/**` untouched; nothing was written under `frontend/`. |
| Round-1 samples preserved | All 12 files byte-identical (§7.2). |
| Nothing staged, committed or pushed | `git status --porcelain` unchanged in character; `HEAD` is still **`32ae59a`**; nothing added to the index. |
| No secrets in output | No credential, token or password was read, printed or written. The database was reached through `docker exec` inside the container, so no password was ever supplied on a command line. |
| Patient data not exposed | No patient field was selected; only synthetic staff, room and token data appear. |

**Governance documents consulted in this window** (§12 retrieval policy — paths actually opened):

- `docs/governance/AMSDP_Docs_Index_V1.0.md` — the navigation index and the shape of the Revision 84
  record this document is registered alongside.
- `docs/architecture/AMSDP_QUE-006_Local_Audio_Announcement_Architecture_and_Implementation_Plan_V1.0.md`
  — §3.1 **F1.6** (`Dr. Dr.` duplication, strip the honorific once) and §5.4 (a Bangla voice given
  Latin letters is unintelligible). Used as the authority for the name handling in §2.
- `docs/implementation/AMSDP_QUE-006_F1_F4_Announcement_Corrections_Implementation_Report_V1.0.md` —
  `doctorSegment()` / `roomNumberForSpeech()` behaviour, i.e. how the product already treats an
  honorific and a room number.
- `frontend/lib/announcements/content.js` — the approved **OD-3** templates and the `spokenTokenNumber()`
  rule (trailing serial, never the internal `T-DR002` fragment).
- `backend/common/models.py` — `Doctor`, `DoctorBranch`, `FacilityRoom`, `QueueEntry` column semantics.

**Skills.** Per the workspace registry there are **no installed skill packages** (no `.clinerules/skills/`,
no repo `skills/`); this task was routed to the AMSDP governance documents above, as the routing table
prescribes. No skill is claimed to have been used.

**Deviations, all deliberate and disclosed:**

1. **Counter number is a placeholder** (§1.3) — the database has no counter entity.
2. **Bangla doctor name is a transliteration** (§2) — the database stores no Bangla-script name, and a
   `bn-BD` voice cannot read Latin letters.
3. **The genitive hyphen is not spoken** (§2) — per the owner's fixed spoken form.
4. **A zero-width non-joiner was normalised out of template C** (§4) — invisible, inaudible.
5. **These texts differ from the approved `content.js` wording**, which has no doctor-name announcement
   at all (§3) — a product question for the owner, not an audio one.
6. **English voices are `en-IN`, not Bangladesh voices** (§5) — used as instructed, recorded at their
   true locale, and not described as Bangladeshi.

---

## 10. Open items — the next decisions belong to the Product Owner

1. **Listen and choose a voice** per language. Nothing further should be standardised or integrated
   before that verdict.
2. **English voice policy.** `en-IN` is a policy exception: confirm it, confirm Bangla-only, or supply a
   Bangladeshi English voice. No `en-BD` voice exists in Edge TTS (318 voices measured).
3. **Counter modelling.** A counter/service point does not exist in the schema; template D cannot be
   sourced from demo data until it does.
4. **ANN-007 conflict.** A doctor-name announcement speaks a doctor identity, which the approved
   announcement contract deliberately excludes. Re-open that decision before production wording.
5. **Format gap for integration** (unchanged from round 1): these samples are **24 kHz / 48 kbps MP3**;
   the repository's audio contract is **44.1 kHz mono `pcm_s16le` WAV masters plus 128 kbps MP3**. Any
   adoption must be re-rendered through `scripts/que-006-audio/standardise-audio.mjs` and validated with
   `validate-audio-assets.mjs`.
6. **Integration path undecided** — a voice pack under `AMSDP_VOICE_PACK_ROOT` or a TTS catalogue entry.
   Either is a config/DB change requiring explicit approval, and neither was attempted.

**STOP.** No standardisation, no integration, no staging, no commit, no push. The samples exist for
listening only.
