import { CheckCircle2, Sparkles } from 'lucide-react'
import type { OptimizationRecommendation } from '../types/monitoring'

interface OptimizationsPageProps {
  recommendations: OptimizationRecommendation[]
  executedIds: string[]
  onRequestAction: (rec: OptimizationRecommendation) => void
}

export function OptimizationsPage({
  recommendations,
  executedIds,
  onRequestAction,
}: OptimizationsPageProps) {
  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-base font-semibold text-white">
          Cost Optimization Recommendations
        </h2>
        <p className="text-xs text-slate-400">
          Every action requires your explicit approval. Destructive operations never run automatically.
        </p>
      </div>

      <div className="space-y-3">
        {recommendations.map((rec) => {
          const done = executedIds.includes(rec.id)
          return (
            <div
              key={rec.id}
              className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 flex flex-col md:flex-row md:items-center md:justify-between gap-4"
            >
              <div className="space-y-1.5">
                <div className="flex flex-wrap items-center gap-2">
                  <Sparkles className="h-4 w-4 text-amber-400" />
                  <span className="text-sm font-semibold text-white">
                    {rec.title}
                  </span>
                  <span className="rounded bg-slate-800 px-2 py-0.5 font-mono text-[11px] text-slate-300">
                    {rec.region}
                  </span>
                </div>
                <p className="text-xs text-slate-300">{rec.reason}</p>
                <p className="text-xs text-slate-400">
                  <strong>Recommended:</strong> {rec.recommendedAction}
                </p>
              </div>

              <div className="flex items-center gap-3 shrink-0">
                {rec.estimatedMonthlySavingsUsd !== null && (
                  <div className="text-right">
                    <div className="text-[11px] text-slate-400">Est. Savings</div>
                    <div className="text-sm font-bold text-emerald-400">
                      ${rec.estimatedMonthlySavingsUsd.toFixed(2)}/mo
                    </div>
                  </div>
                )}

                {done ? (
                  <span className="inline-flex items-center gap-1.5 rounded-lg border border-emerald-500/30 bg-emerald-500/15 px-3 py-2 text-xs font-semibold text-emerald-300">
                    <CheckCircle2 className="h-4 w-4" />
                    Approved
                  </span>
                ) : rec.canExecuteSafely ? (
                  <button
                    type="button"
                    onClick={() => onRequestAction(rec)}
                    className="rounded-lg bg-amber-600 hover:bg-amber-500 px-3.5 py-2 text-xs font-semibold text-white transition cursor-pointer"
                  >
                    Review &amp; Approve
                  </button>
                ) : (
                  <span className="rounded-lg border border-slate-700 px-3 py-2 text-xs text-slate-400">
                    Manual Review
                  </span>
                )}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
