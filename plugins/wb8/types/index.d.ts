export type Job = { job: string; hours: number | null; allowed: number; overdue: boolean }
export type Card = { id: string; kind: string; key: string; state: string; summary: string; expires: string | null }
export type Order = { orderId: string; buyer: string; age: number | null; items: string[] }
export type Goal = { rank: number | null; name: string; state: string; text: string }
export type Browse = { limit: number; used: number; left: number; reset: string }
export type Failed = { error: string }
export type Status = {
  at: string
  browse: Browse | Failed
  jobs: Job[] | Failed
  cards: Card[] | Failed
  orders: Order[] | Failed
}
export type Goals = { at: string; goals: Goal[] | Failed }

declare module 'claude-code' {
  interface PluginState {
    wb8: {
      status: Shaped<Status | null>
      goals: Shaped<Goals | null>
      seen: string[]
      error: string | null
      busy: number | null
    }
  }
}
