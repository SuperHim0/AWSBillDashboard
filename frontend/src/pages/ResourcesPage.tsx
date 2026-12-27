import { useMemo, useState } from 'react'
import { Info } from 'lucide-react'
import type { AwsResource, BillableRisk, ResourceType } from '../types/monitoring'

interface ResourcesPageProps {
  resources: AwsResource[]
}

const RISK_BADGE: Record<BillableRisk, string> = {
  LOW: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
  MEDIUM: 'bg-amber-500/15 text-amber-300 border-amber-500/30',
  HIGH: 'bg-rose-500/15 text-rose-300 border-rose-500/30',
}

export function ResourcesPage({ resources }: ResourcesPageProps) {
  const [regionFilter, setRegionFilter] = useState<string>('ALL')
  const [typeFilter, setTypeFilter] = useState<ResourceType | 'ALL'>('ALL')

  const regions = useMemo(
    () => ['ALL', ...Array.from(new Set(resources.map((r) => r.region)))],
    [resources],
  )

  const filtered = useMemo(
    () =>
      resources.filter(
        (r) =>
          (regionFilter === 'ALL' || r.region === regionFilter) &&
          (typeFilter === 'ALL' || r.type === typeFilter),
      ),
    [resources, regionFilter, typeFilter],
  )

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-base font-semibold text-white">
            Multi-Region AWS Resource Inventory
          </h2>
          <p className="text-xs text-slate-400">
            Scans EC2, EBS, Elastic IPs, RDS, Load Balancers, and NAT Gateways across enabled regions.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          <select
            aria-label="Filter by region"
            value={regionFilter}
            onChange={(e) => setRegionFilter(e.target.value)}
            className="rounded-lg border border-slate-800 bg-slate-900 px-3 py-1.5 text-slate-200"
          >
            {regions.map((reg) => (
              <option key={reg} value={reg}>
                Region: {reg}
              </option>
            ))}
          </select>

          <select
            aria-label="Filter by resource type"
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value as ResourceType | 'ALL')}
            className="rounded-lg border border-slate-800 bg-slate-900 px-3 py-1.5 text-slate-200"
          >
            <option value="ALL">Type: ALL</option>
            <option value="EC2">EC2</option>
            <option value="EBS">EBS</option>
            <option value="EIP">Elastic IP</option>
            <option value="RDS">RDS</option>
            <option value="LOAD_BALANCER">Load Balancer</option>
            <option value="NAT_GATEWAY">NAT Gateway</option>
          </select>
        </div>
      </div>

      <div className="rounded-xl border border-slate-800 bg-slate-900/70 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 bg-slate-950/60 text-slate-400 uppercase tracking-wider">
              <tr>
                <th className="px-4 py-3">Resource</th>
                <th className="px-4 py-3">Type</th>
                <th className="px-4 py-3">Region</th>
                <th className="px-4 py-3">State</th>
                <th className="px-4 py-3">Risk</th>
                <th className="px-4 py-3">Est. Monthly</th>
                <th className="px-4 py-3">Why It May Charge</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {filtered.map((res) => (
                <tr key={res.id} className="hover:bg-slate-800/30">
                  <td className="px-4 py-3">
                    <div className="font-semibold text-white">{res.name}</div>
                    <div className="font-mono text-[11px] text-slate-400">
                      {res.id}
                    </div>
                  </td>
                  <td className="px-4 py-3 text-slate-300">{res.type}</td>
                  <td className="px-4 py-3 font-mono text-slate-300">
                    {res.region}
                  </td>
                  <td className="px-4 py-3">
                    <span className="rounded-md bg-slate-800 px-2 py-0.5 text-slate-200">
                      {res.state}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <span
                      className={`inline-flex rounded-full border px-2 py-0.5 text-[11px] font-semibold ${RISK_BADGE[res.billableRisk]}`}
                    >
                      {res.billableRisk}
                    </span>
                  </td>
                  <td className="px-4 py-3 font-mono text-white">
                    ${res.estimatedMonthlyCostUsd.toFixed(2)}
                  </td>
                  <td className="px-4 py-3 text-slate-300 max-w-md">
                    <div className="flex items-start gap-1.5">
                      <Info className="h-3.5 w-3.5 text-sky-400 mt-0.5 shrink-0" />
                      <span>{res.whyBillable}</span>
                    </div>
                  </td>
                </tr>
              ))}
              {filtered.length === 0 && (
                <tr>
                  <td
                    colSpan={7}
                    className="px-4 py-8 text-center text-slate-400"
                  >
                    No resources match the selected filters.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
