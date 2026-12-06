/* BranchSelect — the branch picker every cross-branch screen uses.
 *
 * Branch choice is a *filter*, never an authorisation decision: the API scopes
 * results to the caller's token, and an out-of-scope id returns 404.  This
 * control only decides what to ask for.
 *
 * Each option is labelled with `branchLabel` (O-DPICK1-4): the branch name, then
 * the code the facility assigned.  Two branches may share a name; only the code
 * tells them apart, and the operator must be able to tell them apart *before*
 * choosing, not after the results come back wrong.
 */
import React from 'react';
import { cn } from '../../lib/utils';
import { branchLabel } from '../../lib/branch/context';

export default function BranchSelect({
  branches = [],
  value,
  onChange,
  label,
  id = 'amsdp-branch',
  allLabel,
  allowAll = false,
  disabled = false,
  className,
}) {
  return (
    <select
      id={id}
      aria-label={label}
      value={value}
      disabled={disabled}
      onChange={(event) => onChange && onChange(event.target.value)}
      className={cn(
        'h-9 rounded border border-input bg-card px-2 pr-6 text-base text-foreground',
        'focus-visible:border-ring',
        className,
      )}
    >
      {allowAll && <option value="">{allLabel || '—'}</option>}
      {branches.map((branch) => (
        <option key={branch.id} value={branch.id} title={branchLabel(branch)}>
          {branchLabel(branch)}
        </option>
      ))}
    </select>
  );
}
