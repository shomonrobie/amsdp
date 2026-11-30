/* QUE-006 — approved announcement content (product owner decision OD-3).
 *
 * This module is the *only* place announcement wording is assembled, so the
 * spoken surface can be reviewed in one file. It is deliberately pure: no DOM,
 * no timers, no React — the tests in `tests/queue-announcement-content.test.mjs`
 * pin the exact Bangla and English strings.
 *
 * Doctor's name — 2026-11-30 supersession of OD-3 / ANN-007.
 *
 * The product owner superseded the earlier "the doctor's name is never spoken"
 * rule with *Include Doctor's Name in Queue Announcements*. The rule is no
 * longer a client decision: the queuing service resolves the platform /
 * organization / branch policy and publishes the outcome on every queue entry
 * (`include_doctor_name`, `doctor_name_policy_source` —
 * `backend/queuing/announcement_policy.py`). This module therefore speaks the
 * name **only** when the entry's own flag asks for it:
 *
 *   `includeDoctorName === true`  → the named sentence is spoken
 *   anything else (absent, false) → the approved name-less sentence (default)
 *
 * The caller must pass the entry's `include_doctor_name` straight through; it
 * must never infer the flag from a role, a setting or a local preference. A
 * name that is missing, an internal identifier, absurdly long or otherwise
 * unspeakable is *omitted*, and the approved name-less sentence is spoken
 * instead — an announcement is never refused and never invented because of a
 * name, and the outcome is reported in `fields.nameSpoken` / `fields.nameReason`
 * so the caller can say why rather than pretending the name was read.
 *
 * Privacy contract (QUE-006 acceptance criterion 9, ANN-007 — patient identity):
 *   - the spoken payload is built from three fields only — the token serial, an
 *     optional room number, and (only when the policy enables it) the doctor's
 *     name;
 *   - patient identity is never read, so it cannot leak into the template;
 *   - the raw token is never spoken, because today's token is
 *     `T-<doctor-id fragment>-<serial>` and the fragment is an internal
 *     identifier. Only the trailing serial is spoken, as a plain number.
 *
 * Approved wording (OD-3, doctor name removed):
 *   bn (with room)  টোকেন নম্বর [সংখ্যা], কক্ষ [কক্ষ নম্বর]-ে আসুন।
 *   bn (no room)    টোকেন নম্বর [সংখ্যা], অনুগ্রহ করে সামনে আসুন।
 *   en (with room)  Token number [number], please proceed to Room [number].
 *   en (no room)    Token number [number], please come to the front.
 *
 * Named wording (2026-11-30 supersession — the same sentences with the name
 * clause inserted, so the token number and the room clause are unchanged):
 *   bn (with room)  টোকেন নম্বর [সংখ্যা], [নাম]-এর জন্য, কক্ষ [কক্ষ নম্বর]-এ আসুন।
 *   bn (no room)    টোকেন নম্বর [সংখ্যা], [নাম]-এর জন্য, অনুগ্রহ করে সামনে আসুন।
 *   en (with room)  Token number [number], for [name], please proceed to Room [number].
 *   en (no room)    Token number [number], for [name], please come to the front.
 *
 * Room wording — D-4, product owner decision 2026-11-22.
 *
 * A room is announced whenever one is *configured* for the queue entry: both
 * announcement paths hand over `entry.room_name`, the appointment's booking-time
 * room snapshot (`backend/queuing/main.py::_entry_to_dict`, F4 option R1), and
 * the approved `withRoom` sentence names it. When the entry carries no room —
 * the ordinary case, because a room is optional on an appointment — the
 * approved `noRoom` sentence is spoken instead of inventing one. There is no
 * facility-level room switch to consult: the announcement configuration stores
 * the language and the voice packs only
 * (`backend/organization/announcement_config.py`), so the payload is the single
 * input and these two sentences are the only possible outcomes.
 * `fields.template` (`'with_room'` / `'no_room'`) and `fields.derived` report
 * which one was used, so a caller never has to parse the sentence to find out.
 */

/** Languages a queue announcement may be spoken in (OD-3). */
export const ANNOUNCEMENT_LANGUAGES = Object.freeze(['bn', 'en']);

/** Approved templates. `{number}` and `{room}` are the only slots. */
export const TEMPLATES = Object.freeze({
  bn: Object.freeze({
    withRoom: 'টোকেন নম্বর {number}, কক্ষ {room}-এ আসুন।',
    noRoom: 'টোকেন নম্বর {number}, অনুগ্রহ করে সামনে আসুন।',
  }),
  en: Object.freeze({
    withRoom: 'Token number {number}, please proceed to Room {room}.',
    noRoom: 'Token number {number}, please come to the front.',
  }),
});

/** Fields that must never influence the spoken text. Declared so it is explicit. */
export const PATIENT_FIELDS = Object.freeze([
  'patientName', 'patient_name', 'patient', 'patientId', 'patient_id',
  'mobile', 'phone', 'mobile_number', 'appointment_id', 'notes',
]);

/**
 * Named templates — 2026-11-30 supersession.
 *
 * The name clause is *inserted* into the approved sentence rather than replacing
 * it, so the token number and the room clause read exactly as approved. The
 * doctor's own honourific travels inside the name (`fields.name`), so no
 * template adds one of its own and no honourific is ever said twice.
 */
export const NAME_TEMPLATES = Object.freeze({
  bn: Object.freeze({
    withRoom: 'টোকেন নম্বর {number}, {name}-এর জন্য, কক্ষ {room}-এ আসুন।',
    noRoom: 'টোকেন নম্বর {number}, {name}-এর জন্য, অনুগ্রহ করে সামনে আসুন।',
  }),
  en: Object.freeze({
    withRoom: 'Token number {number}, for {name}, please proceed to Room {room}.',
    noRoom: 'Token number {number}, for {name}, please come to the front.',
  }),
});

/** Honorifics a name may carry; only an exact repeat at the front is collapsed. */
const HONORIFICS = Object.freeze(['Dr.', 'Dr', 'Doctor', 'ডা.', 'ডাক্তার']);
/** A doctor name longer than this is a note, not a name — omit rather than read. */
const MAX_NAME_LENGTH = 60;
/** Characters that could be mistaken for a template slot. */
const BRACE_RE = /[{}]/g;
const DIGITS_ONLY_RE = /^[0-9০-৯]+$/;

const BN_DIGITS = ['০', '১', '২', '৩', '৪', '৫', '৬', '৭', '৮', '৯'];
const BN_DIGIT_RE = /[\u09E6-\u09EF]/g;
const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const HEX32_RE = /^[0-9a-f]{32}$/i;
/** A serial longer than this is not a queue serial — refuse rather than speak it. */
const MAX_SERIAL_DIGITS = 9;

/** ASCII digits → Bangla digits, so a Bangla voice reads `৪` not "four". */
export function toBanglaDigits(value) {
  return String(value == null ? '' : value).replace(/[0-9]/g, (d) => BN_DIGITS[Number(d)]);
}

/** Bangla digits → ASCII digits (tokens are issued in ASCII, but be tolerant). */
function toAsciiDigits(value) {
  return String(value).replace(BN_DIGIT_RE, (d) => String(d.charCodeAt(0) - 0x09e6));
}

/** Collapse whitespace and drop control characters from free text. */
function cleanText(value) {
  return String(value == null ? '' : value)
    .replace(/[\u0000-\u001f\u007f]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

/**
 * The number an announcement may speak for a queue token.
 *
 * `T-3F2A9C-001` → `'1'`   (the trailing serial, without leading zeros)
 * `004`         → `'4'`
 * a UUID        → `null`   (an internal identifier is never spoken)
 *
 * @param {unknown} token
 * @returns {string|null}
 */
export function spokenTokenNumber(token) {
  const raw = cleanText(token);
  if (!raw) return null;
  if (UUID_RE.test(raw) || HEX32_RE.test(raw)) return null;
  const groups = toAsciiDigits(raw).match(/[0-9]+/g);
  if (!groups || !groups.length) return null;
  const serial = groups[groups.length - 1];
  if (serial.length > MAX_SERIAL_DIGITS) return null;
  const asNumber = Number(serial);
  if (!Number.isFinite(asNumber)) return null;
  return String(asNumber);
}

/**
 * The doctor name an announcement may speak, or `null` when it must be omitted.
 *
 * The name is the *only* piece of doctor identity that can reach the spoken
 * text, and only when the entry's server-published policy asks for it. The
 * rules are the ones a queue screen needs to stay honest:
 *
 *   - an empty name is omitted (no announcement is ever blocked by a name);
 *   - an internal identifier — a UUID or a 32-hex string — is omitted, because
 *     the entry may carry a doctor id where a name belongs;
 *   - a digits-only value is omitted (it is a code, not a name);
 *   - a name longer than `MAX_NAME_LENGTH` is omitted rather than read aloud;
 *   - braces are stripped so a name can never be mistaken for a template slot;
 *   - an honourific repeated at the front (`Dr. Dr. Kamal`) is collapsed to one.
 *
 * @param {unknown} value
 * @returns {string|null}
 */
export function spokenDoctorName(value) {
  let name = cleanText(value).replace(BRACE_RE, ' ').replace(/\s+/g, ' ').trim();
  if (!name) return null;
  if (name.length > MAX_NAME_LENGTH) return null;
  if (UUID_RE.test(name) || HEX32_RE.test(name)) return null;
  if (DIGITS_ONLY_RE.test(name)) return null;

  const parts = name.split(' ');
  const first = parts[0];
  if (HONORIFICS.includes(first) && parts.length > 1 && parts[1] === first) {
    parts.shift();
    name = parts.join(' ');
  }
  // `Dr`/`Dr.` at the front is followed by the name; a name that is only an
  // honourific carries no information and is omitted.
  if (parts.length < 2 && HONORIFICS.includes(parts[0])) return null;
  return name;
}

/**
 * Build the spoken text for one queue announcement.
 *
 * `token`, `room`, `doctorName` and `includeDoctorName` are the only keys read
 * from `input`; everything else — `patientName`, `patient_id`, `mobile`,
 * `notes` — is ignored, which is what keeps patient identity out of the spoken
 * payload.
 *
 * `includeDoctorName` is the entry's server-resolved policy
 * (`include_doctor_name`). Only a literal `true` speaks a name: an absent or
 * false flag uses the approved name-less sentence, so a client that forgets the
 * field, or an installation that never changed the policy, stays silent. A
 * requested name that cannot be spoken is omitted and reported, never guessed.
 *
 * @param {{token?: unknown, room?: unknown, doctorName?: unknown,
 *          includeDoctorName?: unknown}} input
 * @param {string} language `'bn'` or `'en'` (OD-3; no silent fallback)
 * @returns {{ok: true, language: string, text: string, fields: object}
 *          | {ok: false, reason: string}}
 */
export function buildAnnouncement(input, language) {
  const lang = ANNOUNCEMENT_LANGUAGES.includes(language) ? language : null;
  if (!lang) return { ok: false, reason: 'unsupported_language' };

  const source = input && typeof input === 'object' ? input : {};

  const number = spokenTokenNumber(source.token);
  if (!number) return { ok: false, reason: 'unspeakable_token' };

  const requested = source.includeDoctorName === true;
  const name = requested ? spokenDoctorName(source.doctorName) : null;
  const nameReason = !requested ? 'not_requested'
    : (name ? 'spoken' : 'unspeakable_name');

  const room = cleanText(source.room);
  const spokenNumber = lang === 'bn' ? toBanglaDigits(number) : number;
  // The room is spoken in the language's own digits: the approved Bangla
  // sentence is `কক্ষ ৩০৫-এ আসুন।`, and the queue payload carries the room name
  // as ASCII (`room_name: '305'`). `fields.room` keeps the payload's own value,
  // so segment resolution (`segments.js`) and every caller are unaffected.
  const spokenRoom = lang === 'bn' ? toBanglaDigits(room) : room;
  const templates = name ? NAME_TEMPLATES[lang] : TEMPLATES[lang];
  const template = room ? templates.withRoom : templates.noRoom;

  // The name is substituted *last*: the placeholders are gone by then, and
  // `spokenDoctorName` has already stripped any brace, so a name can never
  // introduce a slot of its own.
  let text = template
    .replace('{number}', spokenNumber)
    .replace('{room}', spokenRoom);
  if (name) text = text.replace('{name}', name);

  return {
    ok: true,
    language: lang,
    text,
    fields: {
      tokenNumber: spokenNumber,
      room: room || null,
      hasRoom: !!room,
      template: room ? 'with_room' : 'no_room',
      /** `true` when the approved template had to lose its room clause. */
      derived: !room,
      /** `true` only when the entry's policy asked for the name. */
      nameRequested: requested,
      /** The name actually spoken, or `null`. */
      name: name || null,
      /** `true` when the spoken text contains the name clause. */
      named: !!name,
      nameSpoken: !!name,
      /** `'not_requested'` | `'spoken'` | `'unspeakable_name'`. */
      nameReason,
    },
  };
}

/**
 * Stable identity for one announcement event, used for duplicate suppression.
 *
 * An explicit event id wins; otherwise the queue entry, action and revision
 * form the key. A missing entry id yields `null` (no suppression possible).
 *
 * @param {{eventId?: unknown, queueEntryId?: unknown, action?: unknown, revision?: unknown}} input
 * @returns {string|null}
 */
export function announcementEventKey(input = {}) {
  const source = input && typeof input === 'object' ? input : {};
  const eventId = cleanText(source.eventId);
  if (eventId) return 'event:' + eventId;

  const entryId = cleanText(source.queueEntryId);
  if (!entryId) return null;

  const action = cleanText(source.action) || 'announce';
  const revision = Number(source.revision);
  const safeRevision = Number.isFinite(revision) && revision >= 0 ? Math.trunc(revision) : 0;
  return 'entry:' + entryId + ':' + action + ':' + safeRevision;
}
