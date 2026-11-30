/* Include Doctor's Name in Queue Announcements — 2026-11-30 supersession.
 *
 * The product owner replaced the "the doctor's name is never spoken" rule
 * (OD-3 / ANN-007) with an announcement policy: platform default, an
 * organization-wide value, and a per-branch inherit/enabled/disabled setting.
 * The *server* resolves it and publishes the outcome on every queue entry
 * (`include_doctor_name`, `doctor_name_policy_source` —
 * `backend/queuing/announcement_policy.py`), and the announcement composes from
 * the entry.
 *
 * What this file protects:
 *   - the default stays silent: no flag (or any non-`true` flag) means the
 *     approved name-less sentence, unchanged;
 *   - when the entry's flag is `true`, the name is inserted into the approved
 *     sentence — the token number and the room clause survive verbatim;
 *   - an unspeakable name (identifier, digits, over-long, honourific only) is
 *     omitted, never read aloud, and the omission is reported;
 *   - the recorded transport never claims to speak a name it has no clips for;
 *   - both announcement paths pass the *server's* flag straight through.
 *
 * Run: cd frontend && npm test
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

import {
  buildAnnouncement,
  spokenDoctorName,
  TEMPLATES,
} from '../lib/announcements/content.js';
import { resolveSegments } from '../lib/announcements/segments.js';

const HERE = dirname(fileURLToPath(import.meta.url));
const FE = join(HERE, '..');
const read = (rel) => readFileSync(join(FE, rel), 'utf8');
const MANIFEST = JSON.parse(readFileSync(join(FE, 'public', 'audio', 'manifest.json'), 'utf8'));

function builtin(language) {
  return { id: 'platform.' + language + '.draft.v1', language, version: 1,
    basePath: '/audio', manifest: MANIFEST };
}

const NAME_EN = 'Dr. Kamal Hossain';
const NAME_BN = 'ডা. রহিম উদ্দিন';
const TOKEN = 'T-3F2A9C-004';

test('the default is silence: only a literal true flag speaks a name', () => {
  const payload = { token: TOKEN, room: '305', doctorName: NAME_EN };
  const approved = TEMPLATES.en.withRoom.replace('{number}', '4').replace('{room}', '305');

  [undefined, null, false, 0, '', 'true', 1, {}].forEach((flag) => {
    const result = buildAnnouncement({ ...payload, includeDoctorName: flag }, 'en');
    assert.equal(result.ok, true);
    assert.equal(result.text, approved, 'flag ' + String(flag) + ' must not speak a name');
    assert.equal(result.fields.nameRequested, false);
    assert.equal(result.fields.nameSpoken, false);
    assert.equal(result.fields.nameReason, 'not_requested');
  });

  const on = buildAnnouncement({ ...payload, includeDoctorName: true }, 'en');
  assert.equal(on.fields.nameRequested, true);
  assert.equal(on.fields.nameSpoken, true);
  assert.equal(on.fields.nameReason, 'spoken');
});

test('the named English sentences keep the token number and the room', () => {
  const withRoom = buildAnnouncement(
    { token: TOKEN, room: '305', doctorName: NAME_EN, includeDoctorName: true }, 'en');
  assert.equal(withRoom.text,
    'Token number 4, for Dr. Kamal Hossain, please proceed to Room 305.');
  assert.equal(withRoom.fields.template, 'with_room');
  assert.equal(withRoom.fields.tokenNumber, '4');
  assert.equal(withRoom.fields.room, '305');

  const noRoom = buildAnnouncement(
    { token: TOKEN, doctorName: NAME_EN, includeDoctorName: true }, 'en');
  assert.equal(noRoom.text,
    'Token number 4, for Dr. Kamal Hossain, please come to the front.');
  assert.equal(noRoom.fields.template, 'no_room');
  assert.equal(noRoom.fields.derived, true);
});

test('the named Bangla sentences keep Bangla digits and the room', () => {
  const withRoom = buildAnnouncement(
    { token: TOKEN, room: '305', doctorName: NAME_BN, includeDoctorName: true }, 'bn');
  assert.equal(withRoom.text,
    'টোকেন নম্বর ৪, ডা. রহিম উদ্দিন-এর জন্য, কক্ষ ৩০৫-এ আসুন।');

  const noRoom = buildAnnouncement(
    { token: TOKEN, doctorName: NAME_BN, includeDoctorName: true }, 'bn');
  assert.equal(noRoom.text,
    'টোকেন নম্বর ৪, ডা. রহিম উদ্দিন-এর জন্য, অনুগ্রহ করে সামনে আসুন।');
});

test('the name clause is the only difference from the approved sentence', () => {
  ['en', 'bn'].forEach((language) => {
    const base = { token: TOKEN, room: '305' };
    const plain = buildAnnouncement(base, language).text;
    const name = language === 'bn' ? NAME_BN : NAME_EN;
    const named = buildAnnouncement(
      { ...base, doctorName: name, includeDoctorName: true }, language).text;
    const clause = language === 'bn' ? ', ' + name + '-এর জন্য' : ', for ' + name;
    assert.ok(named.includes(clause), named);
    // Strip exactly that clause and the approved sentence is what is left: the
    // token number and the room clause are untouched.
    assert.equal(named.replace(clause, ''), plain);
  });
});

test('an unspeakable name is omitted, never read, and never blocks the call', () => {
  const cases = [
    '',
    '   ',
    null,
    'aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee',
    '3f2a9c11222243338444555566667777',
    '01712345678',
    '১২৩৪৫',
    'Dr.',
    'ডাক্তার',
    'x'.repeat(61),
  ];
  cases.forEach((doctorName) => {
    assert.equal(spokenDoctorName(doctorName), null, 'must be omitted: ' + String(doctorName));
    const result = buildAnnouncement(
      { token: TOKEN, room: '305', doctorName, includeDoctorName: true }, 'en');
    assert.equal(result.ok, true, 'the announcement is still built');
    assert.equal(result.text, 'Token number 4, please proceed to Room 305.');
    assert.equal(result.fields.nameSpoken, false);
    assert.equal(result.fields.nameReason, 'unspeakable_name');
  });
});

test('a repeated honourific is said once and braces cannot become a slot', () => {
  assert.equal(spokenDoctorName('Dr. Dr. Kamal Hossain'), 'Dr. Kamal Hossain');
  assert.equal(spokenDoctorName('ডা. ডা. রহিম উদ্দিন'), 'ডা. রহিম উদ্দিন');
  assert.equal(spokenDoctorName('  Dr.   Kamal   Hossain  '), 'Dr. Kamal Hossain');
  assert.equal(spokenDoctorName('Dr {number} Kamal'), 'Dr number Kamal');
  const result = buildAnnouncement(
    { token: TOKEN, room: '305', doctorName: 'Dr {room} Kamal', includeDoctorName: true },
    'en');
  assert.ok(!result.text.includes('{'), 'no unresolved slot survives');
  assert.ok(!result.text.includes('}'), 'no unresolved slot survives');
  assert.equal(result.fields.room, '305', 'the room is still the payload room');
});

test('patient identity still cannot reach a named announcement', () => {
  const result = buildAnnouncement({
    token: TOKEN,
    room: '305',
    doctorName: NAME_EN,
    includeDoctorName: true,
    patientName: 'Karim Mia',
    patient_id: 'aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee',
    mobile: '01712345678',
    notes: 'fever, 3 days',
  }, 'en');
  ['Karim', '01712345678', 'fever', 'aaaaaaaa'].forEach((leak) => {
    assert.ok(!result.text.includes(leak), 'leaked: ' + leak);
  });
});

test('recorded playback keeps the approved sentence and reports the omission', () => {
  ['en', 'bn'].forEach((language) => {
    const base = { token: TOKEN, room: '305' };
    const plain = resolveSegments(base, builtin(language));
    const asked = resolveSegments(
      { ...base, doctorName: language === 'bn' ? NAME_BN : NAME_EN, includeDoctorName: true },
      builtin(language));

    assert.equal(asked.ok, true, 'a name request must not break playback');
    // Identical clips: the catalogue has no name clips, so nothing changes.
    assert.deepEqual(asked.segments.map((s) => s.assetId),
      plain.segments.map((s) => s.assetId));
    assert.equal(asked.approvedText, plain.approvedText);
    assert.equal(asked.nameRequested, true);
    assert.equal(asked.nameSpoken, false);
    assert.equal(asked.nameSkipped, 'no_recorded_name');
    assert.equal(asked.fields.nameReason, 'no_recorded_name');
  });

  const quiet = resolveSegments({ token: TOKEN, room: '305' }, builtin('en'));
  assert.equal(quiet.nameRequested, false);
  assert.equal(quiet.nameSkipped, null);
  assert.equal(quiet.fields.nameReason, 'not_requested');
});

test('both announcement paths pass the server flag through unchanged', () => {
  const page = read('pages/queue.js');
  const announcer = read('lib/announcements/call-announcer.js');
  [page, announcer].forEach((src) => {
    assert.match(src, /includeDoctorName: entry\.include_doctor_name === true/,
      'the entry flag is the only source of the decision');
    assert.match(src, /doctorName: entry\.doctor_name/,
      'the name comes from the entry payload');
    assert.ok(!/include_doctor_name: true/.test(src),
      'no path may hard-code the policy on');
  });
});

