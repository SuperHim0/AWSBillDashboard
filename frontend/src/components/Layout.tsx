import type { ReactNode } from 'react'
import {
  Bell,
  Cloud,
  DollarSign,
  LayoutDashboard,
  RefreshCw,
  Server,
  ShieldCheck,
  Sparkles,
} from 'lucide-react'
import type { MockScenario } from '../data/mockDashboard'
import type { NavTab } from '../types/monitoring'

interface LayoutProps {
  activeTab: NavTab
  onSelectTab: (tab: NavTab) => void
  unacknowledgedAlertsCount: number
  mode: 'mock' | 'aws'
  backendConnected: boolean
  scenario: MockScenario
  onChangeScenario: (scenario: MockScenario) => void
  onSync: () => void
  syncing: boolean
  children: ReactNode
}

const NAV_ITEMS: Array<{
  id: NavTab
  label: string
  icon: typeof LayoutDashboard
}> = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'resources', label: 'Resources', icon: Server },
  { id: 'billing', label: 'Billing & Free Tier', icon: DollarSign },
  { id: 'optimizations', label: 'Cost Optimization', icon: Sparkles },
  { id: 'alerts', label: 'Alerts', icon: Bell },
]

export function Layout({
  activeTab,
  onSelectTab,
  unacknowledgedAlertsCount,
  mode,
  backendConnected,
  scenario,
  onChangeScenario,
  onSync,
  syncing,
  children,
}: LayoutProps) {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex">
      {/* Sidebar */}
      <aside className="w-64 shrink-0 border-r border-slate-800/80 bg-slate-900/60 hidden lg:flex flex-col">
        <div className="p-5 border-b border-slate-800/80 flex items-center gap-2.5">
          <div className="h-9 w-9 rounded-lg bg-sky-500/15 border border-sky-500/30 flex items-center justify-center text-sky-400">
            <Cloud className="h-5 w-5" />
          </div>
          <div>
            <div className="text-sm font-bold text-white leading-tight">
              AWS Bill Guard
            </div>
            <div className="text-[11px] text-slate-400">
              Free Tier &amp; FinOps Monitor
            </div>
          </div>
        </div>

        <nav className="flex-1 p-3 space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon
            const active = activeTab === item.id
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onSelectTab(item.id)}
                className={`w-full flex items-center justify-between rounded-lg px-3 py-2.5 text-sm font-medium transition cursor-pointer ${
                  active
                    ? 'bg-sky-600/20 text-sky-300 border border-sky-500/30'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60 border border-transparent'
                }`}
              >
                <span className="flex items-center gap-2.5">
                  <Icon className="h-4 w-4" />
                  {item.label}
                </span>
                {item.id === 'alerts' && unacknowledgedAlertsCount > 0 && (
                  <span className="rounded-full bg-rose-500/20 border border-rose-500/40 px-2 py-0.5 text-[11px] font-semibold text-rose-300">
                    {unacknowledgedAlertsCount}
                  </span>
                )}
              </button>
            )
          })}
        </nav>

        <div className="p-4 border-t border-slate-800/80 text-xs text-slate-400 space-y-1.5">
          <div className="flex items-center gap-2 text-emerald-400 font-medium">
            <ShieldCheck className="h-4 w-4" />
            Read-Only Safety Default
          </div>
          <p className="text-[11px] leading-relaxed text-slate-500">
            No AWS credentials required in Mock Mode. Cost Explorer calls are cached.
          </p>
        </div>
      </aside>

      {/* Main content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="border-b border-slate-800/80 bg-slate-900/40 px-6 py-3.5 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <h1 className="text-base font-semibold text-white">
              {NAV_ITEMS.find((n) => n.id === activeTab)?.label ?? 'Dashboard'}
            </h1>
            <span
              className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium border ${
                backendConnected
                  ? 'bg-emerald-500/10 text-emerald-300 border-emerald-500/30'
                  : 'bg-rose-500/10 text-rose-300 border-rose-500/30'
              }`}
            >
              <span
                className={`h-1.5 w-1.5 rounded-full ${
                  backendConnected ? 'bg-emerald-400' : 'bg-rose-400'
                }`}
              />
              API {backendConnected ? 'Connected' : 'Offline'} ({mode.toUpperCase()})
            </span>
          </div>

          <div className="flex items-center gap-2.5">
            {mode === 'mock' && (
              <div className="flex items-center rounded-lg border border-slate-800 bg-slate-900 p-0.5 text-xs">
                <button
                  type="button"
                  onClick={() => onChangeScenario('safe')}
                  className={`px-2.5 py-1 rounded-md font-medium transition cursor-pointer ${
                    scenario === 'safe'
                      ? 'bg-emerald-600/25 text-emerald-300'
                      : 'text-slate-400 hover:text-slate-200'
                  }`}
                >
                  Mock: Safe ($0)
                </button>
                <button
                  type="button"
                  onClick={() => onChangeScenario('risk')}
                  className={`px-2.5 py-1 rounded-md font-medium transition cursor-pointer ${
                    scenario === 'risk'
                      ? 'bg-rose-600/25 text-rose-300'
                      : 'text-slate-400 hover:text-slate-200'
                  }`}
                >
                  Mock: Bill Risk
                </button>
              </div>
            )}

            <button
              type="button"
              onClick={onSync}
              disabled={syncing}
              className="inline-flex items-center gap-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 disabled:opacity-50 px-3 py-1.5 text-xs font-semibold text-white transition cursor-pointer"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${syncing ? 'animate-spin' : ''}`} />
              {syncing ? 'Syncing...' : 'Sync Now'}
            </button>
          </div>
        </header>

        {/* Mobile Nav */}
        <div className="flex lg:hidden gap-1.5 overflow-x-auto border-b border-slate-800 bg-slate-900/40 px-4 py-2">
          {NAV_ITEMS.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => onSelectTab(item.id)}
              className={`shrink-0 rounded-md px-3 py-1.5 text-xs font-medium ${
                activeTab === item.id
                  ? 'bg-sky-600/25 text-sky-300'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>

        <main className="flex-1 p-6 max-w-7xl w-full mx-auto space-y-6">
          {children}
        </main>
      </div>
    </div>
  )
}
