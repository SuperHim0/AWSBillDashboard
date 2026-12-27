import { useCallback, useEffect, useState } from 'react'
import {
  acknowledgeAlert,
  executeApprovedAction,
  fetchFullSnapshot,
  triggerSync,
} from './api/client'
import { ConfirmActionModal } from './components/ConfirmActionModal'
import { Layout } from './components/Layout'
import { SafetyBanner } from './components/SafetyBanner'
import { MOCK_SCENARIOS, type MockScenario } from './data/mockDashboard'
import { AlertsPage } from './pages/AlertsPage'
import { BillingPage } from './pages/BillingPage'
import { OptimizationsPage } from './pages/OptimizationsPage'
import { OverviewPage } from './pages/OverviewPage'
import { ResourcesPage } from './pages/ResourcesPage'
import type {
  MockDashboardSnapshot,
  NavTab,
  OptimizationRecommendation,
} from './types/monitoring'

export function App() {
  const [activeTab, setActiveTab] = useState<NavTab>('overview')
  const [scenario, setScenario] = useState<MockScenario>('safe')
  const [data, setData] = useState<MockDashboardSnapshot>(MOCK_SCENARIOS.safe)
  const [backendConnected, setBackendConnected] = useState<boolean>(false)
  const [syncing, setSyncing] = useState<boolean>(false)
  const [pendingAction, setPendingAction] =
    useState<OptimizationRecommendation | null>(null)

  const loadFromApi = useCallback(async () => {
    try {
      const snapshot = await fetchFullSnapshot()
      setData(snapshot)
      setBackendConnected(true)
    } catch {
      setBackendConnected(false)
    }
  }, [])

  useEffect(() => {
    void loadFromApi()
  }, [loadFromApi])

  const handleSync = async (nextScenario: MockScenario = scenario) => {
    setSyncing(true)
    try {
      await triggerSync(nextScenario)
      await loadFromApi()
    } catch {
      setBackendConnected(false)
    } finally {
      setSyncing(false)
    }
  }

  const handleAcknowledge = async (id: string) => {
    try {
      await acknowledgeAlert(id)
      await loadFromApi()
    } catch {
      setBackendConnected(false)
    }
  }

  const handleConfirmAction = async (rec: OptimizationRecommendation) => {
    try {
      await executeApprovedAction(rec.id)
      setPendingAction(null)
      await loadFromApi()
    } catch {
      setBackendConnected(false)
    }
  }

  const executedIds = data.optimizations
    .filter((o) => (o as OptimizationRecommendation & { executed?: boolean }).executed)
    .map((o) => o.id)

  const unacknowledgedAlertsCount = data.alerts.filter(
    (a) => !a.isAcknowledged,
  ).length

  return (
    <Layout
      activeTab={activeTab}
      onSelectTab={setActiveTab}
      unacknowledgedAlertsCount={unacknowledgedAlertsCount}
      mode={data.summary.mode}
      backendConnected={backendConnected}
      scenario={scenario}
      onChangeScenario={(next) => {
        setScenario(next)
        void handleSync(next)
      }}
      onSync={() => void handleSync(scenario)}
      syncing={syncing}
    >
      <SafetyBanner
        level={data.summary.safetyLevel}
        headline={data.summary.safetyHeadline}
        note={data.summary.safetyNote}
        lastSyncAt={data.summary.lastSyncAt}
        syncHealthy={data.summary.syncHealthy}
      />

      {activeTab === 'overview' && (
        <OverviewPage data={data} onNavigate={setActiveTab} />
      )}
      {activeTab === 'resources' && (
        <ResourcesPage resources={data.resources} />
      )}
      {activeTab === 'billing' && (
        <BillingPage
          dailyCosts={data.dailyCosts}
          serviceCosts={data.serviceCosts}
          freeTier={data.freeTier}
          estimatedMonthlySpendUsd={data.summary.estimatedMonthlySpendUsd}
          previousMonthSpendUsd={data.summary.previousMonthSpendUsd}
        />
      )}
      {activeTab === 'optimizations' && (
        <OptimizationsPage
          recommendations={data.optimizations}
          executedIds={executedIds}
          onRequestAction={setPendingAction}
        />
      )}
      {activeTab === 'alerts' && (
        <AlertsPage
          alerts={data.alerts}
          onAcknowledge={(id) => void handleAcknowledge(id)}
        />
      )}

      <ConfirmActionModal
        recommendation={pendingAction}
        onCancel={() => setPendingAction(null)}
        onConfirm={(rec) => void handleConfirmAction(rec)}
      />
    </Layout>
  )
}

export default App
