export type Look = 'calm' | 'work' | 'alert'
const AT: Record<Look, [number, number]> = { calm: [0, 0], work: [3.5, 5], alert: [5, 0] }
/** The mark of assets/logo.svg; the eyes look down at the work while the agent works, and at the words when something is open. */
export function logo(look: Look): string {
  const [x, y] = AT[look]
  const eye = (cx: number) => `<ellipse cx="${cx}" cy="32" rx="16" ry="23" fill="#fff" stroke="#17A05E" stroke-width="9"/><circle cx="${cx + x}" cy="${32 + y}" r="6.5" fill="#10231A"/>`
  return `<svg xmlns="http://www.w3.org/2000/svg" width="136" height="64" viewBox="0 0 136 64"><path d="M8 23C8 7 36 6 36 22C36 34 10 41 9 54H38" fill="none" stroke="#17A05E" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>${eye(68)}${eye(111)}</svg>`
}
