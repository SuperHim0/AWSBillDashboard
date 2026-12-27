import {
  AlertCircle,
  Bell,
  DollarSign,
  Gauge,
  Server,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { MockDashboardSnapshot, NavTab } from '../types/monitoring'

interface OverviewPageProps {
  data: MockDashboardSnapshot
  onNavigate: (tab: NavTab) => void
}

export function OverviewPage({ data, onNavigate }: OverviewPageProps) {
  const { summary, dailyCosts, serviceCosts, freeTier, alerts } = data
  const activeAlerts = alerts.filter((a) => !a.isAcknowledged)

  return (
    <div className="space-y-6">
      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 space-y-2">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Estimated Monthly Spend</span>
            <DollarSign className="h-4 w-4 text-sky-400" />
          </div>
          <div className="text-2xl font-bold text-white">
            ${summary.estimatedMonthlySpendUsd.toFixed(2)}
          </div>
          <div className="text-xs text-slate-400">
            Prev month: ${summary.previousMonthSpendUsd.toFixed(2)} · Target: $
            {summary.targetMonthlySpendUsd.toFixed(2)}
          </div>
        </div>

        <button
          type="button"
          onClick={() => onNavigate('resources')}
          className="text-left rounded-xl border border-slate-800 bg-slate-900/70 hover:border-slate-700 p-4 space-y-2 transition cursor-pointer"
        >
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Active EC2 / Billable Risks</span>
            <Server className="h-4 w-4 text-amber-400" />
          </div>
          <div className="text-2xl font-bold text-white">
            {summary.activeEc2Count}{' '}
            <span className="text-sm font-normal text-slate-400">
              running · {summary.potentiallyBillableCount} flagged
            </span>
          </div>
          <div className="text-xs text-sky-400">View multi-region inventory →</div>
        </button>

        <button
          type="button"
          onClick={() => onNavigate('billing')}
          className="text-left rounded-xl border border-slate-800 bg-slate-900/70 hover:border-slate-700 p-4 space-y-2 transition cursor-pointer"
        >
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Highest Free Tier Usage</span>
            <Gauge className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-bold text-white">
            {summary.highestFreeTierPercent.toFixed(1)}%
          </div>
          <div className="text-xs text-slate-400">
            Account: {summary.accountIdMasked}
          </div>
        </button>

        <button
          type="button"
          onClick={() => onNavigate('alerts')}
          className="text-left rounded-xl border border-slate-800 bg-slate-900/70 hover:border-slate-700 p-4 space-y-2 transition cursor-pointer"
        >
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span>Unacknowledged Alerts</span>
            <Bell className="h-4 w-4 text-rose-400" />
          </div>
          <div className="text-2xl font-bold text-white">
            {activeAlerts.length}
          </div>
          <div className="text-xs text-slate-400">
            Security warnings: {summary.securityWarningsCount}
          </div>
        </button>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 rounded-xl border border-slate-800 bg-slate-900/70 p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold text-white">
                Daily Billing Trend (Last 7 Days)
              </h2>
              <p className="text-xs text-slate-400">
                Any bar above $0.00 triggers Zero Unexpected Bill Safety alerts
              </p>
            </div>
          </div>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={dailyCosts}>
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
                    'Daily Spend',
                  ]}
                />
                <Bar dataKey="amountUsd" fill="#38bdf8" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 space-y-4">
          <h2 className="text-sm font-semibold text-white">
            Billing by AWS Service
          </h2>
          <div className="space-y-3">
            {serviceCosts.map((item) => (
              <div key={item.service} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-slate-300 truncate pr-2">
                    {item.service}
                  </span>
                  <span className="font-mono text-white">
                    ${item.amountUsd.toFixed(2)}
                  </span>
                </div>
                <div className="h-2 rounded-full bg-slate-800 overflow-hidden">
                  <div
                    className="h-full bg-sky-500 rounded-full"
                    style={{ width: `${Math.min(100, item.percentOfTotal)}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Free Tier & Recent Alerts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-white">
              AWS Free Tier Allowances
            </h2>
            <button
              type="button"
              onClick={() => onNavigate('billing')}
              className="text-xs text-sky-400 hover:underline cursor-pointer"
            >
              Details
            </button>
          </div>
          <div className="space-y-3">
            {freeTier.map((ft) => {
              const barColor =
                ft.percentUsed >= 95
                  ? 'bg-rose-500'
                  : ft.percentUsed >= 80
                    ? 'bg-amber-500'
                    : 'bg-emerald-500'
              return (
                <div key={ft.service} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-slate-200 font-medium">
                      {ft.service}
                    </span>
                    <span className="text-slate-400">
                      {ft.actualUsage} / {ft.limitAmount} {ft.unit} (
                      {ft.percentUsed.toFixed(1)}%)
                    </span>
                  </div>
                  <div className="h-2 rounded-full bg-slate-800 overflow-hidden">
                    <div
                      className={`h-full rounded-full ${barColor}`}
                      style={{ width: `${Math.min(100, ft.percentUsed)}%` }}
                    />
                  </div>
                </div>
              )
            })}
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-white">Recent Alerts</h2>
            <button
              type="button"
              onClick={() => onNavigate('alerts')}
              className="text-xs text-sky-400 hover:underline cursor-pointer"
            >
              Manage all
            </button>
          </div>
          {alerts.length === 0 ? (
            <p className="text-xs text-slate-400">No active alerts.</p>
          ) : (
            <div className="space-y-2.5">
              {alerts.slice(0, 3).map((alert) => (
                <div
                  key={alert.id}
                  className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 flex items-start gap-2.5"
                >
                  <AlertCircle
                    className={`h-4 w-4 mt-0.5 shrink-0 ${
                      alert.severity === 'CRITICAL'
                        ? 'text-rose-400'
                        : alert.severity === 'WARNING'
                          ? 'text-amber-400'
                          : 'text-sky-400'
                    }`}
                  />
                  <div className="min-w-0">
                    <div className="text-xs font-semibold text-white">
                      {alert.title}
                    </div>
                    <div className="text-xs text-slate-400 mt-0.5">
                      {alert.message}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
