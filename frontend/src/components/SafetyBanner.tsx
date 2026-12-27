import { AlertTriangle, ShieldAlert, ShieldCheck } from 'lucide-react'
import type { SafetyLevel } from '../types/monitoring'

interface SafetyBannerProps {
  level: SafetyLevel
  headline: string
  note: string
  lastSyncAt: string
  syncHealthy: boolean
}

const STYLE_BY_LEVEL: Record<
  SafetyLevel,
  {
    wrapper: string
    badge: string
    iconColor: string
    label: string
  }
> = {
  safe: {
    wrapper: 'border-emerald-800/60 bg-emerald-950/35',
    badge: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
    iconColor: 'text-emerald-400',
    label: 'SAFE ($0.00 TARGET)',
  },
  warning: {
    wrapper: 'border-amber-700/60 bg-amber-950/35',
    badge: 'bg-amber-500/15 text-amber-300 border-amber-500/30',
    iconColor: 'text-amber-400',
    label: 'CAUTION',
  },
  critical: {
    wrapper: 'border-rose-700/70 bg-rose-950/40',
    badge: 'bg-rose-500/15 text-rose-300 border-rose-500/30',
    iconColor: 'text-rose-400',
    label: 'BILLING ALERT',
  },
}

export function SafetyBanner({
  level,
  headline,
  note,
  lastSyncAt,
  syncHealthy,
}: SafetyBannerProps) {
  const styles = STYLE_BY_LEVEL[level]
  const Icon =
    level === 'safe'
      ? ShieldCheck
      : level === 'warning'
        ? AlertTriangle
        : ShieldAlert

  return (
    <div
      className={`rounded-xl border px-4 py-3.5 flex flex-col gap-2 md:flex-row md:items-center md:justify-between ${styles.wrapper}`}
    >
      <div className="flex items-start gap-3">
        <Icon className={`h-5 w-5 mt-0.5 shrink-0 ${styles.iconColor}`} />
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span
              className={`inline-flex items-center rounded-full border px-2 py-0.5 text-[11px] font-semibold tracking-wide ${styles.badge}`}
            >
              ZERO UNEXPECTED BILL SAFETY MODE · {styles.label}
            </span>
            {!syncHealthy && (
              <span className="inline-flex items-center rounded-full border border-rose-500/40 bg-rose-500/20 px-2 py-0.5 text-[11px] font-semibold text-rose-200">
                SYNC STALE
              </span>
            )}
          </div>
          <p className="text-sm font-semibold text-white mt-1">{headline}</p>
          <p className="text-xs text-slate-400 mt-0.5">{note}</p>
        </div>
      </div>

      <div className="text-xs text-slate-400 shrink-0 md:text-right">
        <div>Last sync</div>
        <div className="font-mono text-slate-300">
          {new Date(lastSyncAt).toLocaleString()}
        </div>
      </div>
    </div>
  )
}
