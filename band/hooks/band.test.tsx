import { expect, test } from 'claude-code/testing'
import { checked, checkIn, counts, changedBy, EMPTY, outcome, writesIn } from './track'

const how = (command: string, text: string, isError = false) => { const c = checkIn(command); return c ? outcome(c, text, isError) : 'none' }

test('what is a check, and what only looks like one', async () => {
  for (const c of ['npx vitest run a.test.ts', 'cd x && timeout 40 npx tsc --noEmit | head', 'for i in 1 2; do timeout 9 node --test --x y.test.ts; done', 'FOO=1 pytest -q', 'python3 test_look.py', './node_modules/.bin/vitest run', 'cargo test', 'npm run lint', 'sh tests/test_install.sh', '(cd a && npm test)'])
    expect([c, checkIn(c) !== null]).toEqual([c, true])
  for (const c of ['cat a.test.ts', 'grep "x|vitest run" a.ts', "grep -E 'a;npm test' b", 'git commit -m "npm test"', 'ls tests', 'echo done', "cat > a.sh <<'E'\nnpm test\nE\n", 'npm install vitest'])
    expect([c, checkIn(c)]).toEqual([c, null])
})

test('passed, failed, or not clear: never a pass that may not be one', async () => {
  expect(how('npx vitest run', 'Tests  2 failed | 5 passed (7)', true)).toBe('failed')
  expect(how('npx vitest run', 'Tests  7 passed (7)')).toBe('passed')
  expect(how('node --test a.test.ts 2>&1 | grep pass', 'ℹ pass 10\nℹ fail 0')).toBe('passed')
  expect(how('node --test a.test.ts 2>&1 | grep pass', 'ℹ pass 7\nℹ fail 3')).toBe('failed')
  expect(how('npx tsc --noEmit | head', '')).toBe('passed')
  expect(how('npx tsc --noEmit | head', "a.ts(1,2): error TS2322: no")).toBe('failed')
  expect(how('npx tsc --noEmit | grep error', '', true)).toBe('unknown')
  expect(how('npm test | tail -1', 'see the log')).toBe('unknown')
  expect(how('npm test; echo end', 'end')).toBe('unknown')
  expect(how('npm test && echo end', 'end')).toBe('passed')
  expect(how('npx tsc --noEmit | head; cat a.ts', "res.json({ error: 'x' }) // 3 errors, build failed")).toBe('passed')
  expect(how('npx vitest run | tail -5', ' Test Files  1 failed | 2 passed (3)\n      Tests  4 passed (4)')).toBe('failed')
  expect(how('npx vitest run', 'info opened {"failed":0} Error: expected in a log\n Tests  9 passed (9)')).toBe('passed')
  expect(how('pytest', 'bash: pytest: command not found', true)).toBe('unknown')
  expect(how('python3 test_x.py', 'boom', true)).toBe('failed')
})

test('what changes a file', async () => {
  expect(writesIn("cat > src/a.ts <<'E'\nx > y.ts\nE")).toEqual(['a.ts'])
  expect(writesIn('npm test > /tmp/out.txt 2>&1')).toEqual([])
  expect(writesIn("sed -i 's/a/b/' src/b.ts")).toEqual(['b.ts'])
  expect(writesIn("python3 - <<'E'\nopen('x.ts','w').write('')\nE")).toEqual(["a script's changes"])
  expect(writesIn('node x.js | grep "=> y"')).toEqual([])
  expect([counts('README.md'), counts('/tmp/a.ts'), counts('src/a.ts')]).toEqual([false, false, true])
})

test('fixed only when something changed and the same or a wider check then passed', async () => {
  const a = checkIn('npx vitest run a.test.ts')!, b = checkIn('npx vitest run b.test.ts')!, all = checkIn('npx vitest run')!
  let r = checked(EMPTY, a, 'failed')
  r = checked(r.work, a, 'failed')
  expect(r.work.faults.length).toBe(1)
  expect(checked(r.work, a, 'passed')).toMatchObject({ fixed: 0, work: { faults: [] } })
  const edited = changedBy(r.work, ['a.ts'])
  expect(checked(edited, b, 'passed').fixed).toBe(0)
  expect(checked(edited, a, 'passed').fixed).toBe(1)
  const wide = checked(edited, all, 'passed')
  expect([wide.fixed, wide.work.changed.length, checked(wide.work, all, 'passed').fixed]).toEqual([1, 0, 0])
})

const BAND = { plugin: '200-iq-band', component: 'AbovePrompt', requestId: 'above-prompt', props: { hasSurvey: false, isCollapsed: false, isWorking: false, maxRows: 20 } } as const

test('the row, from nothing to a fixed fault, on every surface; hidden without the skill', async ($, on) => {
  let settings = '{"enabledPlugins":{"200-iq@200-iq":false}}', result: { text: string; isError?: true } = { text: '' }, stored: unknown
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('session.id', () => ({ value: 's1' }))
  on('env.get', () => ({ value: '/home/x' }))
  on('fs.read', (_, e) => { if (!String(e.path).endsWith('settings.json')) throw new Error('none'); return { value: settings } })
  on('store.get', () => ({ value: stored, version: 1 }) as never)
  on('store.set', (_, e) => { stored = e.value; return { value: { isSet: true, version: 2 }, isSet: true, version: 2 } as never })
  on('tool.call', () => ({ result: {}, ...result }) as never)
  on('ui.render', ($, e) => { const { Text } = $.ui.resolve(e); return <Text>engine</Text> })
  const start = () => $.session.start({ cwd: '/p', surface: 'desktop', isInteractive: true })
  const words = async (surface: 'terminal' | 'desktop' | 'vscode' | 'mobile', press = false) => {
    const ui = await $.ui.mount({ ...BAND, surface } as never)
    if (press) await ui.press({ key: 'details' })
    const all = (await ui.findAll({ type: 'Text' })).map(t => t.text).join(' | ')
    await ui.unmount()
    return all
  }
  await start()
  expect(await words('desktop')).toBe('engine')
  settings = '{"enabledPlugins":{"200-iq@200-iq":true}}'
  await start()
  expect(await words('desktop')).toMatch(/On\. Nothing changed or checked yet\./)

  await $.tool.call({ tool: 'Edit', file_path: '/p/a.ts', old_string: 'a', new_string: 'b' } as never)
  expect(await words('desktop')).toMatch(/1 file changed, not checked yet/)
  result = { text: '      Tests  1 failed (1)', isError: true }
  await $.tool.call({ tool: 'Bash', command: 'npx vitest run a.test.ts' } as never)
  expect(await words('desktop')).toMatch(/1 check failing/)
  result = { text: '      Tests  1 passed (1)' }
  await $.tool.call({ tool: 'Edit', file_path: '/p/a.ts', old_string: 'b', new_string: 'c' } as never)
  await $.tool.call({ tool: 'Bash', command: 'npx vitest run a.test.ts' } as never)
  for (const surface of ['terminal', 'desktop', 'vscode', 'mobile'] as const) expect(await words(surface)).toMatch(/1 fault caught and fixed.*2 checks run.*Checked after the last change/)
  const open = await words('desktop', true)
  expect(open).toMatch(/Fixed: a\.test\.ts failed, passes since the change to a\.ts/)
  expect(open).toMatch(/All sessions: 1 fault caught and fixed/)
})
