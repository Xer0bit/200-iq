import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Fault, Work } from '../types'
import { logo, type Look } from './logo'
import { changedBy, checked, checkIn, counts, EMPTY, outcome, writesIn } from './track'

const work = atom({ plugin: '200-iq-band', key: 'work' } as const, EMPTY, { shape: 'work-1' })
const total = atom({ plugin: '200-iq-band', key: 'total' } as const, 0)
const isOpen = atom({ plugin: '200-iq-band', key: 'isOpen' } as const, false)
const n = (count: number, one: string, many = `${one}s`) => `${count} ${count === 1 ? one : many}`

/** The skill is installed for every session, or stands in the instruction file of this project. */
async function skillOn($: EngineInterface, cwd: string): Promise<boolean> {
  const text = (path: string) => $.fs.read(path).catch(() => '')
  const home = (await $.env.get('CLAUDE_CONFIG_DIR')) ?? `${await $.env.get('HOME')}/.claude`
  if (/"200-iq@[^"]+"\s*:\s*true/.test(await text(`${home}/settings.json`))) return true
  for (const file of [`${cwd}/AGENTS.md`, `${cwd}/CLAUDE.md`, `${home}/CLAUDE.md`]) if ((await text(file)).includes('<!-- 200-iq:start -->')) return true
  return false
}

/** Fixed faults over all sessions; two sessions at once both count. */
async function addTotal($: EngineInterface, more: number): Promise<void> {
  for (let i = 0; i < 5; i++) {
    const held = await $.store.get('fixed', { isVersioned: true }), next = Number(held.value ?? 0) + more
    if (more === 0 || (await $.store.set('fixed', next, { ifVersion: held.version })).isSet) { await update($, total, () => next); return }
  }
}

const name = (f: Fault) => f.files.length ? f.files.slice(0, 2).join(', ') + (f.files.length > 2 ? ` and ${f.files.length - 2} more` : '') : f.runners.join(' and ')
const list = (files: string[]) => files.slice(0, 3).join(', ') + (files.length > 3 ? ` and ${files.length - 3} more` : '')

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const begun = await next(e)
    const session = await $.session.id(), here = await skillOn($, e.cwd)
    await update($, work, w => ({ ...(w.session === session ? w : EMPTY), session, on: here }))
    await addTotal($, 0).catch(() => undefined)
    return begun
  })

  on('tool.call', async ($, e, next) => {
    const ran = await next(e)
    if (ran.deny !== undefined) return ran
    const input = e as unknown as Record<string, unknown>
    const path = [input.file_path, input.notebook_path].find((p): p is string => typeof p === 'string') ?? ''
    if (e.tool === 'Edit' || e.tool === 'Write' || e.tool === 'NotebookEdit') {
      if (!ran.isError && counts(path)) await update($, work, w => changedBy(w, [path.split('/').pop() ?? path]))
      return ran
    }
    // A command left running has no result yet, so it says nothing.
    if (e.tool !== 'Bash' || typeof input.command !== 'string' || input.run_in_background === true) return ran
    const files = writesIn(input.command), check = checkIn(input.command)
    if (!files.length && !check) return ran
    let fixed = 0
    await update($, work, w => {
      const after = changedBy(w, files)
      if (!check) return after
      const r = checked(after, check, outcome(check, ran.text ?? '', ran.isError === true))
      fixed = r.fixed
      return r.work
    })
    if (fixed) await addTotal($, fixed).catch(() => undefined)
    return ran
  })

  // 200 IQ's own last look sends an answer back when it hands over a danger instead of a guard.
  on('classic.Stop', async ($, e, next) => {
    const answer = await next(e)
    if ((JSON.stringify(answer) ?? '').includes('Your answer leaves these with the user')) await update($, work, w => ({ ...w, sentBack: w.sentBack + 1 }))
    return answer
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const w: Work = await read($, work)
    if (e.props.hasSurvey || !w.on) return next(e)
    const open = await read($, isOpen), all = await read($, total)
    const fixed = w.faults.filter(f => f.fixed), failing = w.faults.filter(f => !f.fixed)
    const state = failing.length ? { text: `${n(failing.length, 'check')} failing`, color: 'error' }
      : w.changed.length ? { text: `${n(w.changed.length, 'file')} changed, not checked yet`, color: 'warning' }
      : w.last === 'passed' ? { text: 'Checked after the last change', color: 'success' } : null
    const look: Look = e.props.isWorking ? 'work' : failing.length || w.changed.length ? 'alert' : 'calm'
    const idle = !w.checks && !w.changed.length && !w.sentBack
    const Logo = e.surface === 'terminal'
      ? (() => { const { Text } = $.ui.resolve(e); return <Text bold color="#17A05E">200 IQ</Text> })()
      : (() => { const { Svg } = $.ui.resolve(e); return <Svg source={logo(look)} alt="200 IQ" height={18} width={38} /> })()
    const { Box, Button, Text } = $.ui.resolve(e)

    return (
      <Box flexDirection="column" gap={open ? 'sm' : undefined}>
        <Box flexWrap="wrap" alignItems="center" columnGap="md">
          {Logo}
          {idle ? <Text dimColor>On. Nothing changed or checked yet.</Text> : <Text weight="medium">{`${n(fixed.length, 'fault')} caught and fixed`}</Text>}
          {!idle && <Text dimColor>{`${n(w.checks, 'check')} run`}</Text>}
          {w.sentBack > 0 && <Text dimColor>{`${n(w.sentBack, 'answer')} sent back`}</Text>}
          {state && <Text color={state.color}>{state.text}</Text>}
          <Box flexGrow={1} />
          <Button key="details" plain label={open ? 'Hide' : 'Details'} onPress={() => update($, isOpen, was => !was)} />
        </Box>
        {open && (
          <Box flexDirection="column">
            {failing.slice(-3).map(f => <Text color="error">{`Failing: ${name(f)}`}</Text>)}
            {w.changed.length > 0 && <Text color="warning">{`Not checked yet: ${list(w.changed)}`}</Text>}
            {fixed.slice(-5).reverse().map(f => <Text>{`Fixed: ${name(f)} failed, passes since the change to ${list(f.changed)}`}</Text>)}
            {!fixed.length && !failing.length && !w.changed.length && <Text dimColor>A fault shows here when a check fails, something is changed, and the same check then passes.</Text>}
            <Text dimColor>{`All sessions: ${n(all, 'fault')} caught and fixed`}</Text>
          </Box>
        )}
      </Box>
    )
  })
}
