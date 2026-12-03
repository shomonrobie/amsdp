/* One patient's appointment history — the shared panel (DR-WORK-01).
 *
 * Rendered by the dashboard (from the day list) and by the Patients page (from a
 * row), so the two entry points cannot show the same record differently.
 *
 * Two rules the markup obeys because the server does:
 *  - the previous/upcoming split and both orders come from the API, which splits
 *    on the *facility's* today; the browser never computes a date;
 *  - every row is a row the caller may read — an out-of-scope patient is a 404
 *    that this panel reports as "not available", never as "no appointments".
 */
import React from 'react';
import { t } from '../lib/i18n';
import { historyPatient, splitHistory } from '../lib/patients/history';
import { bucketLabelKey, queueStatusKey } from '../lib/worklist/day';

function statusText(row) {
  const key = bucketLabelKey(row.bucket);
  const label = key ? t(key) : row.status;
  const queueKey = queueStatusKey(row.queueStatus);
  return queueKey ? label + ' · ' + t(queueKey) : label;
}

function VisitTable({ rows, emptyKey }) {
  if (!rows.length) return <p className="empty">{t(emptyKey)}</p>;
  return (
    <table>
      <thead>
        <tr>
          <th>{t('date')}</th><th>{t('time')}</th><th>{t('status')}</th>
          <th>{t('doctor')}</th><th>{t('branch')}</th><th>{t('reason')}</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.appointmentId}>
            <td>{row.date}</td><td>{row.time || '-'}</td>
            <td>{statusText(row)}</td>
            <td>{row.doctorName || '-'}</td><td>{row.branchName || '-'}</td>
            <td>{row.reason || '-'}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export default function PatientHistoryPanel({ payload, error, loading, onClose }) {
  if (!payload && !error && !loading) return null;
  const patient = historyPatient(payload);
  const history = splitHistory(payload);
  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}
        role="dialog" aria-label={t('patientHistory')}>
        <h3>{t('patientHistory')}{patient.name ? ' — ' + patient.name : ''}</h3>
        <p style={{ fontSize: '0.85rem', color: '#555' }} role="status">
          {patient.mobile ? patient.mobile + ' · ' : ''}
          {patient.sex || ''}
          {history.facilityToday ? ' · ' + t('today') + ': ' + history.facilityToday : ''}
        </p>
        {loading && <p className="loading">{t('loading')}</p>}
        {error && <p className="error">{error}</p>}
        {payload && (
          <>
            <h4 style={{ fontSize: '0.9rem' }}>{t('upcomingVisits')}</h4>
            <VisitTable rows={history.upcoming} emptyKey="noAppointments" />
            <h4 style={{ fontSize: '0.9rem' }}>{t('previousVisits')}</h4>
            <VisitTable rows={history.previous} emptyKey="noAppointments" />
            {history.truncated && <p className="org-ctx">{t('historyTruncated')}</p>}
          </>
        )}
        <div className="form-actions">
          <button className="btn-outline" onClick={onClose}>{t('close')}</button>
        </div>
      </div>
    </div>
  );
}
