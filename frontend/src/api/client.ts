import type {
  AlertItem,
  AwsResource,
  DailyCostPoint,
  DashboardSummary,
  FreeTierItem,
  MockDashboardSnapshot,
  OptimizationRecommendation,
  ServiceCostItem,
} from '../types/monitoring'
import type { MockScenario } from '../data/mockDashboard'

const API_BASE =
  import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000/api/v1'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!res.ok) {
    throw new Error(`API ${path} failed with HTTP ${res.status}`)
  }
  return (await res.json()) as T
}

export async function fetchFullSnapshot(): Promise<MockDashboardSnapshot> {
  const [
    summary,
    dailyCosts,
    serviceCosts,
    freeTier,
    resources,
    optimizations,
    alerts,
  ] = await Promise.all([
    request<DashboardSummary>('/dashboard/summary'),
    request<DailyCostPoint[]>('/billing/trends'),
    request<ServiceCostItem[]>('/billing/services'),
    request<FreeTierItem[]>('/freetier'),
    request<AwsResource[]>('/resources'),
    request<OptimizationRecommendation[]>('/optimizations'),
    request<AlertItem[]>('/alerts'),
  ])

  return {
    summary,
    dailyCosts,
    serviceCosts,
    freeTier,
    resources,
    optimizations,
    alerts,
  }
}

export async function triggerSync(scenario: MockScenario): Promise<void> {
  await request('/sync', {
    method: 'POST',
    body: JSON.stringify({ scenario }),
  })
}

export async function acknowledgeAlert(alertId: string): Promise<void> {
  await request(`/alerts/${encodeURIComponent(alertId)}/ack`, {
    method: 'POST',
  })
}

export async function executeApprovedAction(
  recommendationId: string,
): Promise<void> {
  await request('/actions/execute', {
    method: 'POST',
    body: JSON.stringify({ recommendationId, confirmed: true }),
  })
}
