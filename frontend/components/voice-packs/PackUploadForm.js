/* O-P3A6-15 (readiness assessment D-3, plan item P1-3) — the missing upload path.
 *
 * `/voice-packs` could list, audition, validate, submit, approve, publish, retire
 * and roll back a pack. It could not *create* one: `POST /api/v1/voice-packs`
 * had no caller in `frontend/`, so an organisation's only route to a new pack was
 * `curl` with base64 audio — exactly the operator experience MP-04 set out to
 * remove. This panel is that route, and it stops where a tenant's authority stops.
 *
 * Four deliberate properties:
 *
 *  * **It creates a draft and says so.** The entitlement is `org.manage`; the
 *    server answers approve/publish/retire with 403 for anyone but
 *    `platform.admin` (assessment D-5). So there is no publish button here, and
 *    the confirmation names the two steps that follow, both of which already
 *    exist in the library panel above.
 *
 *  * **Clip names are role ids.** The terminal resolves an announcement by asset
 *    id, so a file named `digit-3.mp3` becomes `en.digit.3` and `no-room.wav`
 *    becomes `en.phrase.no-room`. A name that maps to no slot is refused *here*,
 *    before an upload, because the server would accept it and the terminal would
 *    then find `missing_asset` at announcement time (D-4).
 *
 *  * **Nothing is trusted from this form.** `organization_id` comes from the
 *    session, `version` is left to the server, and every rule in
 *    `lib/voice-pack-upload.js` is a courtesy: the server re-sniffs containers,
 *    re-hashes both checksums and re-checks every path (B-10), and its complete
 *    `problems` list is shown verbatim when it refuses.
 *
 *  * **Files are read and hashed once.** The bytes that are hashed are the bytes
 *    that are uploaded, in one pass, so the declared SHA-256 cannot describe a
 *    different clip from the one sent.
 */
import React from 'react';
import Button from '../ui/Button';
import { Field } from '../ui/Field';
import { Input, Select } from '../ui/Input';
import { ErrorAlert, SuccessAlert } from '../ui/Alert';
import { apiFetch, can } from '../../lib/auth';
import { t } from '../../lib/i18n';
import { PACK_LANGUAGES } from '../../lib/voice-pack-admin';
import {
  MAX_ASSET_BYTES, ROLE_KEYS, ROLE_LABELS, UPLOAD_CAPABILITY, UPLOAD_PATH,
  describeFiles, mayUpload, missingDigits, packProblems, problemLabel,
  problemSubject, roleMap, suggestPackId, uploadPayload,
} from '../../lib/voice-pack-upload';

/** A new-draft form starts empty; `en` is a default, not a decision. */
const EMPTY = Object.freeze({
  id: '', language: 'en', voice_name: '', description: '', personality: '',
});

/** Bytes as a human reads them, so a size ceiling is legible before a refusal. */
function formatBytes(value) {
  const size = Number(value || 0);
  if (size >= 1024 * 1024) return (size / (1024 * 1024)).toFixed(1) + ' MB';
  if (size >= 1024) return Math.round(size / 1024) + ' kB';
  return String(size);
}

/** Problems that concern one file (the pack-level ones are listed separately). */
function problemsFor(problems, path) {
  return (problems || []).filter((p) => problemSubject(p) === path);
}

export default function PackUploadForm({ user, packs, onCreated }) {
  /* Two gates, neither of them the authority: the capability the route checks and
     the role the policy lists as a pack manager. `can(perm, user)` takes the user
     explicitly so this decision is the same one the page makes. */
  const allowed = mayUpload(user) && can(UPLOAD_CAPABILITY, user);
  const [draft, setDraft] = React.useState(EMPTY);
  const [files, setFiles] = React.useState([]);
  const [reading, setReading] = React.useState(false);
  const [busy, setBusy] = React.useState(false);
  const [err, setErr] = React.useState('');
  const [notice, setNotice] = React.useState('');
  const [refused, setRefused] = React.useState([]);
  const inputRef = React.useRef(null);

  const set = (key, value) => setDraft((cur) => Object.assign({}, cur, { [key]: value }));
  const paths = files.map((file) => file.path);

  /* The same function the tests exercise: the browser's opinion of the draft,
     not a gate. Its codes are the server's own wherever the server has one. */
  const local = packProblems(draft, files);
  const shown = refused.length ? refused : local;
  const chosenPaths = {};
  files.forEach((file) => { chosenPaths[file.path] = true; });
  /* A problem belongs to a chosen file only when its subject *is* one of them. A
     missing required asset (`asset en.digit.3:missing_required_asset`) has a
     subject but no file to attach it to, so it is listed at pack level — where an
     operator can act on it — rather than silently dropped. */
  const packLevel = shown.filter((problem) => {
    const subject = problemSubject(problem);
    return !subject || !chosenPaths[subject];
  });
  const missingNums = missingDigits(draft.language, paths);
  const roles = roleMap(draft.language, paths);

  if (!allowed) {
    return (
      <p className="text-sm text-muted-foreground" data-testid="vpu-denied">
        {t('vpuNotAllowed')}
      </p>
    );
  }

  const suggestId = () => {
    set('id', suggestPackId(packs, draft.language, draft.voice_name));
  };

  const addFiles = async (fileList) => {
    const chosen = Array.from(fileList || []);
    if (!chosen.length) return;
    setReading(true);
    setErr('');
    setNotice('');
    setRefused([]);
    try {
      const described = await describeFiles(chosen);
      setFiles((cur) => cur.concat(described));
    } catch (e) {
      setErr(t('vpuUnreadable'));
    } finally {
      setReading(false);
    }
  };

  const removeFile = (path) => {
    setFiles((cur) => cur.filter((file) => file.path !== path));
  };

  const reset = () => {
    setDraft(EMPTY);
    setFiles([]);
    setErr('');
    setNotice('');
    setRefused([]);
    if (inputRef.current) inputRef.current.value = '';
  };

  /* One request, one draft. `packProblems` runs again here even though the button
     is disabled while it is non-empty: a stale render must not be able to send a
     body the operator never saw. */
  const submit = async () => {
    const found = packProblems(draft, files);
    if (found.length) {
      setRefused(found);
      setErr(t('vpuFixFirst'));
      return;
    }
    setBusy(true);
    setErr('');
    setNotice('');
    setRefused([]);
    try {
      const created = await apiFetch(UPLOAD_PATH, {
        method: 'POST',
        body: JSON.stringify(uploadPayload(user, draft, files)),
      });
      setNotice(t('vpuCreated') + ' · ' + ((created && created.id) || draft.id));
      setDraft(EMPTY);
      setFiles([]);
      if (inputRef.current) inputRef.current.value = '';
      if (onCreated) await onCreated();
    } catch (e) {
      const reported = (e && e.body && e.body.problems) || [];
      setRefused(reported);
      setErr(reported.length ? t('vpuServerRefused') : t('vpuUploadFailed'));
    } finally {
      setBusy(false);
    }
  };

  const ready = Boolean(draft.id && draft.voice_name && draft.description
    && draft.personality && files.length) && local.length === 0;

  return (
    <div className="flex flex-col gap-3 rounded border border-input bg-card p-3"
      data-testid="vpu-form">
      <div>
        <h2 className="text-sm font-semibold text-foreground">{t('vpuTitle')}</h2>
        <p className="text-xs text-muted-foreground">{t('vpuHint')}</p>
      </div>

      {err ? <ErrorAlert>{err}</ErrorAlert> : null}
      {notice
        ? (
          <div className="flex flex-col gap-1">
            <SuccessAlert>{notice}</SuccessAlert>
            <span className="text-xs text-muted-foreground">{t('vpuCreatedNext')}</span>
          </div>
        )
        : null}

      <div className="flex flex-wrap items-end gap-2">
        <Field label={t('vpLanguage')}>
          <Select value={draft.language} data-testid="vpu-language"
            onChange={(e) => set('language', e.target.value)}>
            {PACK_LANGUAGES.map((l) => (
              <option key={l} value={l}>{l === 'bn' ? 'বাংলা' : 'English'}</option>
            ))}
          </Select>
        </Field>
        <Field label={t('vpuVoiceName')} required hint={t('vpuVoiceNameHint')}>
          <Input value={draft.voice_name} data-testid="vpu-voice-name"
            onChange={(e) => set('voice_name', e.target.value)} />
        </Field>
        <Field label={t('vpuPackId')} required hint={t('vpuPackIdHint')}>
          <Input value={draft.id} data-testid="vpu-pack-id"
            onChange={(e) => set('id', e.target.value)} />
        </Field>
        <Button variant="ghost" size="sm" data-testid="vpu-suggest"
          onClick={suggestId}>
          {t('vpuSuggest')}
        </Button>
      </div>

      <div className="flex flex-wrap items-start gap-2">
        <Field label={t('vpuDescription')} required className="min-w-[16rem] flex-1">
          <Input value={draft.description} data-testid="vpu-description"
            onChange={(e) => set('description', e.target.value)} />
        </Field>
        <Field label={t('vpuPersonality')} required className="min-w-[16rem] flex-1"
          hint={t('vpuPersonalityHint')}>
          <Input value={draft.personality} data-testid="vpu-personality"
            onChange={(e) => set('personality', e.target.value)} />
        </Field>
      </div>

      <div className="flex flex-col gap-1">
        <label htmlFor="vpu-file-input"
          className="text-left text-sm font-semibold text-foreground">
          {t('vpuFiles')}
          <span aria-hidden="true" className="text-destructive"> *</span>
        </label>
        <input id="vpu-file-input" ref={inputRef} type="file" multiple
          accept=".wav,.mp3,.m4a,.mp4" data-testid="vpu-files" className="text-sm"
          onChange={(e) => addFiles(e.target.files)} />
        <span className="text-xs text-muted-foreground">
          {t('vpuFilesHint')}{' · '}{t('vpuMaxAsset')} {formatBytes(MAX_ASSET_BYTES)}
        </span>
        {reading ? <span className="text-xs">{t('vpuReading')}</span> : null}
      </div>

      {files.length ? (
        <ul className="flex flex-col gap-1 text-xs" data-testid="vpu-file-list">
          {files.map((file) => {
            const own = problemsFor(shown, file.path);
            return (
              <li key={file.path} className="flex flex-wrap items-center gap-2">
                <code>{file.path}</code>
                <span className="text-muted-foreground">{formatBytes(file.bytes)}</span>
                <span className="text-muted-foreground">
                  {t('vpuChecksum')}: {String(file.checksum).slice(0, 12)}…
                </span>
                {own.length
                  ? (
                    <span className="text-destructive">
                      {own.map((p) => t(problemLabel(p))).join('; ')}
                    </span>
                  )
                  : <span className="text-muted-foreground">{t('vpuFileOk')}</span>}
                <Button variant="link" size="sm"
                  data-testid={'vpu-remove-' + file.path}
                  onClick={() => removeFile(file.path)}>
                  {t('vpuRemove')}
                </Button>
              </li>
            );
          })}
        </ul>
      ) : <p className="text-xs text-muted-foreground">{t('vpuNoFiles')}</p>}

      {/* The four phrase slots, filled or not. This is the check the server does
          not make (D-4): it verifies structure, not that a pack can announce. */}
      <div className="flex flex-col gap-1" data-testid="vpu-roles">
        <span className="text-sm">{t('vpuRolesTitle')}</span>
        <span className="text-xs text-muted-foreground">{t('vpuRolesHint')}</span>
        <ul className="flex flex-wrap gap-x-4 gap-y-1 text-xs">
          {ROLE_KEYS.map((role) => (
            <li key={role} data-testid={'vpu-role-' + role}>
              {t(ROLE_LABELS[role])}{': '}
              {roles[role]
                ? <code>{roles[role]}</code>
                : <span className="text-destructive">{t('vpuMissing')}</span>}
            </li>
          ))}
          <li data-testid="vpu-role-digits">
            {t('vpuDigits')}{': '}
            {missingNums.length
              ? <span className="text-destructive">{missingNums.join(', ')}</span>
              : <span className="text-muted-foreground">{t('vpuComplete')}</span>}
          </li>
        </ul>
      </div>

      {packLevel.length ? (
        <div className="flex flex-col gap-1" data-testid="vpu-problems">
          <span className="text-sm">{t('vpuProblemsTitle')}</span>
          <ul className="list-disc pl-5 text-xs text-destructive">
            {packLevel.map((p) => (
              <li key={p}>{t(problemLabel(p))} <code>{p}</code></li>
            ))}
          </ul>
        </div>
      ) : null}

      <div className="flex flex-wrap items-center gap-2">
        <Button data-testid="vpu-submit" disabled={!ready || busy || reading}
          onClick={submit}>
          {busy ? t('vpuSubmitting') : t('vpuSubmit')}
        </Button>
        <Button variant="ghost" size="sm" data-testid="vpu-reset"
          disabled={busy} onClick={reset}>
          {t('vpuReset')}
        </Button>
        <span className="text-xs text-muted-foreground">{t('vpuDraftOnly')}</span>
      </div>
    </div>
  );
}
