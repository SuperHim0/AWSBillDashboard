import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type {
  DailyCostPoint,
  FreeTierItem,
  ServiceCostItem,
} from '../types/monitoring'

interface BillingPageProps {
  dailyCosts: DailyCostPoint[]
  serviceCosts: ServiceCostItem[]
  freeTier: FreeTierItem[]
  estimatedMonthlySpendUsd: number
  previousMonthSpendUsd: number
}

export function BillingPage({
  dailyCosts,
  serviceCosts,
  freeTier,
  estimatedMonthlySpendUsd,
  previousMonthSpendUsd,
}: BillingPageProps) {
  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-sm font-semibold text-white">
              Daily Spend Trend (Cost Explorer)
            </h2>
            <p className="text-xs text-slate-400">
              Current MTD: ${estimatedMonthlySpendUsd.toFixed(2)} · Previous Month: $
              {previousMonthSpendUsd.toFixed(2)} (Cached to avoid $0.01/request API fees)
            </p>
          </div>
        </div>
        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={dailyCosts}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="date" stroke="#94a3b8" fontSize={12} />
              <YAxis
                stroke="#94a3b8"
                fontSize={12}
                tickFormatter={(v: number) => `$${v}`}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#0f172a',
                  borderColor: '#334155',
                  borderRadius: '8px',
                  fontSize: '12px',
                }}
                formatter={(value: unknown) => [
                  `$${Number(value ?? 0).toFixed(2)}`,
                  'Daily Cost',
                ]}
              />
              <Area
                type="monotone"
                dataKey="amountUsd"
                stroke="#38bdf8"
                fill="#0284c7"
                fillOpacity={0.25}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 space-y-3">
          <h2 className="text-sm font-semibold text-white">
            Service-Wise Breakdown
          </h2>
          <div className="divide-y divide-slate-800 text-xs">
            {serviceCosts.map((s) => (
              <div
                key={s.service}
                className="py-2.5 flex items-center justify-between"
              >
                <span className="text-slate-200">{s.service}</span>
                <span className="font-mono text-white">
                  ${s.amountUsd.toFixed(2)} ({s.percentOfTotal.toFixed(1)}%)
                </span>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 space-y-4">
          <h2 className="text-sm font-semibold text-white">
            Free Tier Usage &amp; Forecast
          </h2>
          <div className="space-y-3">
            {freeTier.map((ft) => (
              <div
                key={ft.service}
                className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 space-y-1.5"
              >
                <div className="flex items-center justify-between text-xs">
                  <span className="font-semibold text-white">{ft.service}</span>
                  <span className="font-mono text-slate-300">
                    {ft.percentUsed.toFixed(1)}%
                  </span>
                </div>
                <div className="text-[11px] text-slate-400">
                  {ft.usageType} · Actual: {ft.actualUsage} {ft.unit} · Forecast:{' '}
                  {ft.forecastedUsage} / {ft.limitAmount} {ft.unit}
                </div>
                <div className="h-2 rounded-full bg-slate-800 overflow-hidden">
                  <div
                    className={`h-full rounded-full ${
                      ft.percentUsed >= 95
                        ? 'bg-rose-500'
                        : ft.percentUsed >= 80
                          ? 'bg-amber-500'
                          : 'bg-emerald-500'
                    }`}
                    style={{ width: `${Math.min(100, ft.percentUsed)}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
