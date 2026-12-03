/* Branch overview — DR-WORK-03.
 *
 * The optional, clearly labelled **read-only** aggregate the Product Owner
 * approved (2026-12-03, item 4): one row per branch the signed-in principal may
 * work in, with today's figures and the pending 7/30/90-day windows.
 *
 * What this screen is not, by design:
 *
 *  - not a working surface: it offers no control that calls, moves, cancels or
 *    re-orders anything.  Each branch keeps its **own** queue (item 5) — the
 *    figures are summed for reading, never turned into one merged board;
 *  - not a client-side filter: every row comes from
 *    `GET /api/v1/worklist/branches`, which decides the branches from the token
 *    and the principal's assignments.  There is no `branch_id` parameter to send;
 *  - not a place where patient data is aggregated: the payload carries counts
 *    only, so no patient name crosses a branch boundary here.
 *
 * Changing the branch you are *working* in happens in the header picker, which
 * re-issues the session token through the audited endpoint; this page only reports.
 */
import React from 'react';
import AppShell from '../components/AppShell';
import {
  RequireLogin, PermissionDenied, ErrorAlert, LoadingState, EmptyState,
} from '../components/ui/Alert';
import { getUser, apiFetch, can } from '../lib/auth';
import { t } from '../lib/i18n';
import {
  BRANCH_OVERVIEW_PATH, isReadOnly, overviewRows, overviewTotals,
} from '../lib/branch/context';

export default function BranchOverview() {
  const user = getUser();
  const mayView = can('appointment.read');
  const [payload, setPayload] = React.useState(null);
  const [loading, setLoading] = React.useState(true);
  const [err, setErr] = React.useState('');

  React.useEffect(() => {
    if (!mayView || !user.id) { setLoading(false); return; }
    setLoading(true);
    setErr('');
    apiFetch(BRANCH_OVERVIEW_PATH)
      .then((data) => setPayload(data))
      .catch((e) => { setErr(String((e && (e.body || e.message)) || e) || t('error')); setPayload(null); })
      .finally(() => setLoading(false));
  }, [mayView, user.id]);

  if (!user.id) return null;

  const rows = overviewRows(payload);
  const totals = overviewTotals(payload);
  const readOnly = isReadOnly(payload);

  return (
    <AppShell active="/branch-overview" breadcrumbs={[{ label: t('branchOverview') }]}>
      <RequireLogin>
        {!mayView
          ? <PermissionDenied msg={t('permissionDenied')} />
          : (
            <div className="flex flex-col gap-4">
              <div>
                <h1 className="text-xl font-bold text-foreground" data-testid="branch-overview-heading">
                  {t('branchOverview')}
                </h1>
                <p className="text-sm text-muted-foreground">{t('branchOverviewHint')}</p>
              </div>

              {readOnly && (
                <p className="text-sm text-muted-foreground" data-testid="branch-overview-readonly">
                  {t('branchReadOnly')}
                </p>
              )}
              {err ? <ErrorAlert>{err}</ErrorAlert> : null}

              {loading
                ? <LoadingState msg={t('loading')} />
                : (rows.length === 0
                  ? (
                    <div data-testid="branch-overview-empty">
                      <EmptyState msg={t('branchNone')} />
                      <p className="text-sm text-muted-foreground">{t('branchNoneHint')}</p>
                    </div>
                  )
                  : (
                    <div className="flex flex-col gap-2">
                      <table className="w-full text-sm" data-testid="branch-overview-table">
                        <thead>
                          <tr className="text-left text-xs uppercase text-muted-foreground">
                            <th scope="col">{t('branch')}</th>
                            <th scope="col">{t('today')}</th>
                            <th scope="col">{t('booked')}</th>
                            <th scope="col">{t('checkedIn')}</th>
                            <th scope="col">{t('waiting')}</th>
                            <th scope="col">{t('nextDays')} 7</th>
                            <th scope="col">{t('nextDays')} 30</th>
                            <th scope="col">{t('nextDays')} 90</th>
                            <th scope="col">{t('branchNext')}</th>
                          </tr>
                        </thead>
                        <tbody>
                          {rows.map((row) => (
                            <tr key={row.branchId} data-testid={'branch-row-' + row.branchId}>
                              <td className="font-medium">
                                {row.name}
                                {row.isActive
                                  ? <span className="text-xs text-muted-foreground"> ({t('branchActive')})</span>
                                  : null}
                              </td>
                              <td>{row.todayTotal}</td>
                              <td>{row.booked}</td>
                              <td>{row.checkedIn}</td>
                              <td>{row.queueWaiting}</td>
                              <td>{row.pending7}</td>
                              <td>{row.pending30}</td>
                              <td>{row.pending90}</td>
                              <td>{row.nextDate || '—'}</td>
                            </tr>
                          ))}
                        </tbody>
                        <tfoot>
                          <tr className="font-medium" data-testid="branch-overview-totals">
                            <td>{t('total')}</td>
                            <td>{totals.todayTotal}</td>
                            <td>{totals.booked}</td>
                            <td>{totals.checkedIn}</td>
                            <td>{totals.queueWaiting}</td>
                            <td>{totals.pending7}</td>
                            <td>{totals.pending30}</td>
                            <td>{totals.pending90}</td>
                            <td />
                          </tr>
                        </tfoot>
                      </table>
                    </div>
                  ))}
            </div>
          )}
      </RequireLogin>
    </AppShell>
  );
}
