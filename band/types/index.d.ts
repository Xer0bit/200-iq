export type Check = { runners: string[]; files: string[] }
export type Fault = Check & { changed: string[]; fixed: boolean }
export type Work = {
  /** The conversation these figures belong to: /clear starts them over. */
  session: string
  /** The skill is in front of the agent here. */
  on: boolean
  checks: number
  last: 'none' | 'passed' | 'failed'
  /** Files changed since a check last passed. */
  changed: string[]
  faults: Fault[]
  /** Answers sent back because they warned about a danger that could be removed. */
  sentBack: number
}

declare module 'claude-code' {
  interface PluginState {
    '200-iq-band': { work: Shaped<Work>; total: number; isOpen: boolean }
  }
}
