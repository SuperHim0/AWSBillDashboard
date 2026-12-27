import { describe, expect, it, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import App from './App'
import { MOCK_SCENARIOS } from './data/mockDashboard'

// Mock ResizeObserver for Recharts in jsdom
globalThis.ResizeObserver = class ResizeObserver {
  observe() {}
  unobserve() {}
  disconnect() {}
}

describe('App Dashboard', () => {
  it('renders Zero Unexpected Bill Safety Mode banner', () => {
    const safe = MOCK_SCENARIOS.safe
    vi.stubGlobal(
      'fetch',
      vi.fn().mockImplementation(async (url: string) => {
        if (url.endsWith('/dashboard/summary')) {
          return { ok: true, json: async () => safe.summary }
        }
        if (url.endsWith('/billing/trends')) {
          return { ok: true, json: async () => safe.dailyCosts }
        }
        if (url.endsWith('/billing/services')) {
          return { ok: true, json: async () => safe.serviceCosts }
        }
        if (url.endsWith('/freetier')) {
          return { ok: true, json: async () => safe.freeTier }
        }
        if (url.endsWith('/resources')) {
          return { ok: true, json: async () => safe.resources }
        }
        if (url.endsWith('/optimizations')) {
          return { ok: true, json: async () => safe.optimizations }
        }
        if (url.endsWith('/alerts')) {
          return { ok: true, json: async () => safe.alerts }
        }
        return { ok: true, json: async () => ({ status: 'ok', mode: 'mock' }) }
      }),
    )

    render(<App />)
    expect(
      screen.getByText(/ZERO UNEXPECTED BILL SAFETY MODE/i),
    ).toBeInTheDocument()
    expect(screen.getByText(/Estimated Monthly Spend/i)).toBeInTheDocument()
  })
})
