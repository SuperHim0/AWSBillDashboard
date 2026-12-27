import { AlertTriangle, X } from 'lucide-react'
import type { OptimizationRecommendation } from '../types/monitoring'

interface ConfirmActionModalProps {
  recommendation: OptimizationRecommendation | null
  onCancel: () => void
  onConfirm: (recommendation: OptimizationRecommendation) => void
}

export function ConfirmActionModal({
  recommendation,
  onCancel,
  onConfirm,
}: ConfirmActionModalProps) {
  if (!recommendation) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 backdrop-blur-sm p-4">
      <div className="max-w-md w-full rounded-xl border border-slate-700 bg-slate-900 p-6 shadow-2xl space-y-4">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-2.5 text-amber-400">
            <AlertTriangle className="h-5 w-5 shrink-0" />
            <h2 className="text-base font-semibold text-white">
              Confirm AWS Resource Action
            </h2>
          </div>
          <button
            type="button"
            onClick={onCancel}
            className="text-slate-400 hover:text-slate-200 cursor-pointer"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="rounded-lg border border-slate-800 bg-slate-950/70 p-3.5 text-xs space-y-2">
          <div className="font-semibold text-slate-200">{recommendation.title}</div>
          <div className="text-slate-400">
            Resource: <code className="text-sky-300">{recommendation.resourceId}</code> ({recommendation.region})
          </div>
          <div className="text-slate-400">{recommendation.recommendedAction}</div>
          {recommendation.estimatedMonthlySavingsUsd !== null && (
            <div className="text-emerald-400 font-medium">
              Estimated monthly savings: ${recommendation.estimatedMonthlySavingsUsd.toFixed(2)}/mo
            </div>
          )}
        </div>

        <p className="text-xs text-slate-400">
          In <strong>Mock Mode</strong>, this records an approved audit entry locally without touching AWS. In live AWS mode, destructive actions require explicit approval and IAM permissions.
        </p>

        <div className="flex items-center justify-end gap-2.5 pt-1">
          <button
            type="button"
            onClick={onCancel}
            className="rounded-lg border border-slate-700 px-3.5 py-2 text-xs font-medium text-slate-300 hover:bg-slate-800 cursor-pointer"
          >
            Cancel
          </button>
          <button
            type="button"
            onClick={() => onConfirm(recommendation)}
            className="rounded-lg bg-amber-600 hover:bg-amber-500 px-3.5 py-2 text-xs font-semibold text-white cursor-pointer"
          >
            Approve &amp; Execute
          </button>
        </div>
      </div>
    </div>
  )
}
