export type SafetyLevel = 'safe' | 'warning' | 'critical'

export type ResourceType =
  | 'EC2'
  | 'EBS'
  | 'EIP'
  | 'RDS'
  | 'LOAD_BALANCER'
  | 'NAT_GATEWAY'

export type BillableRisk = 'LOW' | 'MEDIUM' | 'HIGH'

export type AlertSeverity = 'INFO' | 'WARNING' | 'CRITICAL'

export type NavTab =
  | 'overview'
  | 'resources'
  | 'billing'
  | 'optimizations'
  | 'alerts'

export interface DashboardSummary {
  accountIdMasked: string
  connectionStatus: 'connected' | 'disconnected' | 'error'
  mode: 'mock' | 'aws'
  safetyLevel: SafetyLevel
  safetyHeadline: string
  safetyNote: string
  estimatedMonthlySpendUsd: number
  previousMonthSpendUsd: number
  targetMonthlySpendUsd: number
  activeEc2Count: number
  potentiallyBillableCount: number
  highestFreeTierPercent: number
  unacknowledgedAlertsCount: number
  securityWarningsCount: number
  lastSyncAt: string
  syncHealthy: boolean
}

export interface DailyCostPoint {
  date: string
  amountUsd: number
}

export interface ServiceCostItem {
  service: string
  amountUsd: number
  percentOfTotal: number
}

export interface FreeTierItem {
  service: string
  usageType: string
  actualUsage: number
  limitAmount: number
  unit: string
  percentUsed: number
  forecastedUsage: number
}

export interface AwsResource {
  id: string
  name: string
  type: ResourceType
  region: string
  state: string
  billableRisk: BillableRisk
  estimatedMonthlyCostUsd: number
  whyBillable: string
  details: Record<string, string>
}

export interface OptimizationRecommendation {
  id: string
  resourceId: string
  resourceType: ResourceType
  region: string
  title: string
  reason: string
  recommendedAction: string
  estimatedMonthlySavingsUsd: number | null
  actionType: 'STOP_EC2' | 'RELEASE_EIP' | 'DELETE_VOLUME' | 'REVIEW_MANUAL'
  canExecuteSafely: boolean
}

export interface AlertItem {
  id: string
  ruleCode: string
  severity: AlertSeverity
  title: string
  message: string
  resourceId?: string
  isAcknowledged: boolean
  createdAt: string
}

export interface MockDashboardSnapshot {
  summary: DashboardSummary
  dailyCosts: DailyCostPoint[]
  serviceCosts: ServiceCostItem[]
  freeTier: FreeTierItem[]
  resources: AwsResource[]
  optimizations: OptimizationRecommendation[]
  alerts: AlertItem[]
}
