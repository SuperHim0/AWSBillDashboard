from typing import Literal
from pydantic import BaseModel


class SyncRequest(BaseModel):
    scenario: Literal["safe", "risk"] = "safe"


class SyncResponse(BaseModel):
    syncRunId: int
    status: str
    mode: str
    scenario: str
    finishedAt: str


class DashboardSummary(BaseModel):
    accountIdMasked: str
    connectionStatus: Literal["connected", "disconnected", "error"]
    mode: Literal["mock", "aws"]
    safetyLevel: Literal["safe", "warning", "critical"]
    safetyHeadline: str
    safetyNote: str
    estimatedMonthlySpendUsd: float
    previousMonthSpendUsd: float
    targetMonthlySpendUsd: float
    activeEc2Count: int
    potentiallyBillableCount: int
    highestFreeTierPercent: float
    unacknowledgedAlertsCount: int
    securityWarningsCount: int
    lastSyncAt: str
    syncHealthy: bool


class DailyCostPoint(BaseModel):
    date: str
    amountUsd: float


class ServiceCostItem(BaseModel):
    service: str
    amountUsd: float
    percentOfTotal: float


class FreeTierItem(BaseModel):
    service: str
    usageType: str
    actualUsage: float
    limitAmount: float
    unit: str
    percentUsed: float
    forecastedUsage: float


class AwsResource(BaseModel):
    id: str
    name: str
    type: str
    region: str
    state: str
    billableRisk: Literal["LOW", "MEDIUM", "HIGH"]
    estimatedMonthlyCostUsd: float
    whyBillable: str
    details: dict[str, str]


class OptimizationRecommendation(BaseModel):
    id: str
    resourceId: str
    resourceType: str
    region: str
    title: str
    reason: str
    recommendedAction: str
    estimatedMonthlySavingsUsd: float | None
    actionType: str
    canExecuteSafely: bool
    executed: bool = False


class AlertItem(BaseModel):
    id: str
    ruleCode: str
    severity: Literal["INFO", "WARNING", "CRITICAL"]
    title: str
    message: str
    resourceId: str | None = None
    isAcknowledged: bool
    createdAt: str


class ActionExecuteRequest(BaseModel):
    recommendationId: str
    confirmed: bool = False


class ActionExecuteResponse(BaseModel):
    recommendationId: str
    resourceId: str
    actionType: str
    status: str
    message: str
