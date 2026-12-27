import { useState } from 'react'
import { AlertCircle, Check } from 'lucide-react'
import type { AlertItem, AlertSeverity } from '../types/monitoring'

interface AlertsPageProps {
  alerts: AlertItem[]
  onAcknowledge: (id: string) => void
}

const SEVERITY_STYLES: Record<AlertSeverity, string> = {
  INFO: 'bg-sky-500/15 text-sky-300 border-sky-500/30',
  WARNING: 'bg-amber-500/15 text-amber-300 border-amber-500/30',
  CRITICAL: 'bg-rose-500/15 text-rose-300 border-rose-500/30',
}

export function AlertsPage({ alerts, onAcknowledge }: AlertsPageProps) {
  const [severityFilter, setSeverityFilter] = useState<AlertSeverity | 'ALL'>(
    'ALL',
  )

  const filtered = alerts.filter(
    (a) => severityFilter === 'ALL' || a.severity === severityFilter,
  )

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-base font-semibold text-white">
            Billing &amp; Resource Alert Center
          </h2>
          <p className="text-xs text-slate-400">
            Tracks unexpected EC2 instances, spend &gt; $0.00, Free Tier limits, and sync health.
          </p>
        </div>

        <select
          aria-label="Filter alerts by severity"
          value={severityFilter}
          onChange={(e) =>
            setSeverityFilter(e.target.value as AlertSeverity | 'ALL')
          }
          className="rounded-lg border border-slate-800 bg-slate-900 px-3 py-1.5 text-xs text-slate-200"
        >
          <option value="ALL">Severity: ALL</option>
          <option value="CRITICAL">CRITICAL</option>
          <option value="WARNING">WARNING</option>
          <option value="INFO">INFO</option>
        </select>
      </div>

      <div className="space-y-3">
        {filtered.map((alert) => (
          <div
            key={alert.id}
            className={`rounded-xl border p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 ${
              alert.isAcknowledged
                ? 'border-slate-800/60 bg-slate-900/30 opacity-65'
                : 'border-slate-800 bg-slate-900/80'
            }`}
          >
            <div className="flex items-start gap-3">
              <AlertCircle
                className={`h-4 w-4 mt-0.5 shrink-0 ${
                  alert.severity === 'CRITICAL'
                    ? 'text-rose-400'
                    : alert.severity === 'WARNING'
                      ? 'text-amber-400'
                      : 'text-sky-400'
                }`}
              />
              <div className="space-y-1">
                <div className="flex flex-wrap items-center gap-2">
                  <span
                    className={`rounded-full border px-2 py-0.5 text-[10px] font-semibold ${SEVERITY_STYLES[alert.severity]}`}
                  >
                    {alert.severity}
                  </span>
                  <span className="text-sm font-semibold text-white">
                    {alert.title}
                  </span>
                </div>
                <p className="text-xs text-slate-300">{alert.message}</p>
                <div className="text-[11px] font-mono text-slate-500">
                  Rule: {alert.ruleCode} ·{' '}
                  {new Date(alert.createdAt).toLocaleString()}
                </div>
              </div>
            </div>

            {!alert.isAcknowledged ? (
              <button
                type="button"
                onClick={() => onAcknowledge(alert.id)}
                className="shrink-0 inline-flex items-center gap-1.5 rounded-lg border border-slate-700 hover:bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-200 cursor-pointer"
              >
                <Check className="h-3.5 w-3.5" />
                Acknowledge
              </button>
            ) : (
              <span className="shrink-0 text-xs text-slate-500">
                Acknowledged
              </span>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
