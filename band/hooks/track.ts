/** Pure: what a command and its output say. Unclear is always `unknown`, so the row never claims a check that may not have passed. */
import type { Check, Fault, Work } from '../types'

export const EMPTY: Work = { session: '', on: false, checks: 0, last: 'none', changed: [], faults: [], sentBack: 0 }
const base = (p: string) => p.replace(/\/+$/, '').split('/').pop() ?? p
const TESTS: Array<[RegExp, string]> = [
  [/^vitest\b/, 'vitest'], [/^jest\b/, 'jest'], [/^playwright\s+test\b/, 'playwright'], [/^node\b.*\s--test\b/, 'node tests'],
  [/^(python3?\s+-m\s+)?pytest\b/, 'pytest'], [/^python3?\s+-m\s+unittest\b/, 'unittest'], [/^cargo\s+(test|nextest)\b/, 'cargo test'], [/^go\s+test\b/, 'go test'],
  [/^(npm|pnpm|yarn|bun)\s+(run\s+)?test\b/, 'test script'], [/^(phpunit|rspec)\b/, 'tests'], [/^(dotnet|mvn|gradle|\.\/gradlew|make|deno|php\s+artisan|claude\s+plugin)\s+test\b/, 'tests'],
  [/^(python3?|node|bun|sh|bash)\s+(\S*\/)?(test[_-][\w.-]*|[\w.-]*([_-]test|\.test|\.spec))\.\w+/, 'test file'],
]
// These say nothing when all is well, so an empty output is a pass.
const QUIET: Array<[RegExp, string]> = [
  [/^tsc\b/, 'type check'], [/^(eslint|biome|ruff|mypy|shellcheck|pyright)\b/, 'code check'], [/^cargo\s+(check|clippy|build)\b/, 'cargo check'], [/^go\s+(vet|build)\b/, 'go check'],
  [/^(npm|pnpm|yarn|bun)\s+run\s+(lint|typecheck|type-check|build|check)\b/, 'build script'], [/^make\s+(check|lint|build)\b/, 'build'], [/^claude\s+plugin\s+validate\b/, 'validate'],
]
// Each tool's own result lines: a command often prints other text beside them, and "error" in a printed source file is not a failed check.
const NODE = { bad: /^\s*(✖|ℹ fail [1-9]|# fail [1-9]|not ok )/m, good: /^\s*(ℹ|#) pass [1-9]/m }
const VITEST = { bad: /^\s*(Tests|Test Files|Test Suites:|Tests:|Errors)\s.*\b[1-9]\d* (failed|errors?)\b|^\s*(FAIL|Failed Tests)\s/m, good: /^\s*(Tests|Tests:)\s.*\b[1-9]\d* passed\b/m }
const ANY = { bad: /^\s*(FAIL|FAILED|not ok)\b|^\W*\b[1-9]\d* (tests? )?(failed|failing|failures?)\b|\b(failures|errors|failed)[:=] ?[1-9]|^Traceback \(|^\w*(AssertionError|Error): /mi, good: /^\W*\b[1-9]\d* (tests? )?(passed|passing)\b|^(ok|PASS|OK)\b/m }
const SAYS: Record<string, { bad: RegExp; good: RegExp }> = {
  vitest: VITEST, jest: VITEST, 'node tests': NODE, playwright: { bad: /^\s*[1-9]\d* failed\b/m, good: /^\s*[1-9]\d* passed\b/m },
  pytest: { bad: /^(FAILED|ERROR) |\b[1-9]\d* (failed|errors?)\b.* in [\d.]+s/m, good: /\b[1-9]\d* passed\b.* in [\d.]+s/m },
  'cargo test': { bad: /^test result: FAILED|^error(\[E\d+\])?: /m, good: /^test result: ok/m }, 'cargo check': { bad: /^error(\[E\d+\])?: /m, good: /^\s*Finished /m },
  'type check': { bad: /\berror TS\d+: /, good: /^\b$/ }, 'code check': { bad: /\b[1-9]\d* errors?\b|^Found [1-9]\d* error/m, good: /All checks passed|no issues found/ },
  validate: { bad: /Validation failed/, good: /Validation passed/ },
}
const DID_NOT_RUN = /command not found|No such file or directory|Cannot find module|MODULE_NOT_FOUND|No module named|\bTerminated\b|timed out|Permission denied|Missing script/i

/** The command as the parts that run, without quoted file bodies and the words that only wrap a command. */
function parts(command: string): Array<{ run: string; masked: boolean }> {
  const bare = command.replace(/<<-?\s*['"]?(\w+)['"]?([^\n]*)\n[\s\S]*?\n\s*\1(?=\n|$)/g, '$2\n').replace(/\\\n/g, ' ')
  // a word in quotes that only looks like a command (grep "a|vitest") is not one
  const bits = bare.replace(/'[^']*[;|&\n][^']*'|"[^"]*[;|&\n][^"]*"/g, '""').split(/(&&|\|\||[;|\n]|(?<!>)&(?!\d|>))/)
  const out: Array<{ run: string; masked: boolean }> = []
  for (let i = 0; i < bits.length; i += 2) {
    let run = (bits[i] ?? '').trim()
    for (let was = ''; was !== run;) { was = run; run = run.replace(/^([({!]\s*|do\s+|then\s+|\w+=("[^"]*"|'[^']*'|\S*)\s+|(env|time|npx|bunx|command|rtk|proxy|sudo)\s+(-\S+\s+)*|timeout\s+(-\S+\s+)*\S+\s+|(pnpm|yarn)\s+(exec|dlx)\s+)/, '') }
    run = run.replace(/^(\S*\/)?(?=(vitest|jest|tsc|pytest|eslint|playwright|phpunit|rspec)\b)/, '')
    // The exit code is this part's own only when nothing but && follows it.
    let masked = false
    for (let k = i + 1; k < bits.length; k += 2) if (bits[k] !== '&&' && bits[k + 1]?.trim()) masked = true
    if (run) out.push({ run, masked })
  }
  return out
}

export type Ran = Check & { masked: boolean }
/** The checks a command runs, or null when it runs none (reading a test file is not running it). */
export function checkIn(command: string): Ran | null {
  const runners = new Set<string>(), files = new Set<string>()
  let masked = false
  for (const p of parts(command)) {
    const test = TESTS.find(([re]) => re.test(p.run)), still = test ? undefined : QUIET.find(([re]) => re.test(p.run)), hit = test ?? still
    if (!hit) continue
    runners.add(hit[1]); if (p.masked) masked = true
    for (const w of p.run.split(/\s+/).slice(1)) if (/(test|spec)[^/]*\.\w+$/i.test(w.replace(/['"]/g, ''))) files.add(base(w.replace(/['"]/g, '')))
  }
  return runners.size ? { runners: [...runners].sort(), files: [...files].sort(), masked } : null
}

export function outcome(c: Ran, raw: string, isError: boolean): 'passed' | 'failed' | 'unknown' {
  const text = raw.replace(/\x1b\[[0-9;]*m/g, ''), says = c.runners.map(r => SAYS[r] ?? ANY)
  if (says.some(x => x.bad.test(text))) return 'failed'
  if (DID_NOT_RUN.test(text)) return 'unknown'
  if (isError) return c.masked ? 'unknown' : 'failed'
  // Hidden behind a pipe, a test must say that it passed; a type check says nothing when all is well.
  return !c.masked || says.every((x, i) => QUIET.some(([, name]) => name === c.runners[i]) || x.good.test(text)) ? 'passed' : 'unknown'
}

const WORDS = /\.(md|mdx|txt|rst|csv|log|png|jpe?g|svg|gif|webp|pdf)$/i
const TEMP = /^(\/tmp\/|\/dev\/|\/var\/tmp\/)/
export const counts = (path: string) => path !== '' && !WORDS.test(path) && !TEMP.test(path)
/** Files a command writes. A script that writes inside itself cannot be read here, so it is one unnamed change. */
export function writesIn(command: string): string[] {
  const heads = command.replace(/<<-?\s*['"]?(\w+)['"]?([^\n]*)\n[\s\S]*?\n\s*\1(?=\n|$)/g, '$2\n'), out = new Set<string>()
  for (const m of heads.matchAll(/(?<![0-9&=<>-])>{1,2}\s*["']?([^\s"'&|;<>()$]+\.\w+)/g)) out.add(m[1]!)
  for (const m of heads.matchAll(/\bsed\s+(?:-\w+\s+)*-i\S*\s+([^|;&\n]+)/g)) { const f = m[1]!.trim().split(/\s+/).pop()!.replace(/["']/g, ''); if (/\.\w+$/.test(f)) out.add(f) }
  if (/\bpython3?\b[^\n]*<</.test(command) && /open\([^)]*,\s*['"][wa]|write_text\(/.test(command)) out.add('a script\'s changes')
  return [...out].filter(counts).map(base)
}

export const changedBy = (w: Work, files: string[]): Work => files.length
  ? { ...w, changed: [...new Set([...w.changed, ...files])].slice(-200), faults: w.faults.map(f => f.fixed ? f : { ...f, changed: [...new Set([...f.changed, ...files])].slice(-20) }) } : w

const covers = (pass: Check, f: Check) => f.runners.every(r => pass.runners.includes(r)) && (pass.files.length === 0 || (f.files.length > 0 && f.files.every(x => pass.files.includes(x))))
/** A fault is one failed check. It counts as fixed when files were changed and the same check, or a wider one, then passed. */
export function checked(w: Work, c: Ran, how: 'passed' | 'failed' | 'unknown'): { work: Work; fixed: number } {
  if (how === 'unknown') return { work: w, fixed: 0 }
  const next = { ...w, checks: w.checks + 1, last: how }
  if (how === 'failed') {
    const known = w.faults.some(f => !f.fixed && (covers(c, f) || covers(f, c)))
    return { work: known ? next : { ...next, faults: [...w.faults, { runners: c.runners, files: c.files, changed: [], fixed: false }].slice(-60) }, fixed: 0 }
  }
  // passed with nothing changed in between: it was the surroundings, not a fault that was fixed
  const done = w.faults.filter(f => !f.fixed && covers(c, f))
  return { fixed: done.filter(f => f.changed.length).length, work: { ...next, changed: [], faults: w.faults.filter(f => !done.includes(f) || f.changed.length).map((f): Fault => done.includes(f) ? { ...f, fixed: true } : f) } }
}
