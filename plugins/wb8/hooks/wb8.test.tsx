import { expect, test } from 'claude-code/testing'

const STATUS = {
  at: '2026-10-24T20:13:55Z',
  browse: { limit: 5000, used: 5200, left: 0, reset: '2026-10-25T07:00:00.000Z' },
  jobs: [{ job: 'carousels (daily, 10:41 UTC)', hours: 33.4, allowed: 26, overdue: true }],
  cards: [
    { id: 'b4c47c09', kind: 'PROMO', key: 'pro-dive-kit', state: 'proposed', summary: '', expires: null },
    { id: '7bd19c07', kind: 'VOLUME_JOIN', key: 'heatless-curling-headband-gray', state: 'approved', summary: '', expires: '2026-10-26' },
  ],
  orders: { error: 'RuntimeError: eBay did not answer' },
}

function seed(on: any) {
  on('state.get', (_: unknown, e: { key: string }) =>
    e.key === 'status' ? { value: { value: { shape: 'status-1', value: STATUS }, version: 1 } } : { value: { version: 0 } },
  )
}

test('an edit that adds an em dash is refused; one that adds none runs', async ($, on) => {
  on('tool.call', () => ({ result: {} }))
  const bad = await $.tool.call({ tool: 'Edit', file_path: '/x.md', old_string: 'a', new_string: 'a — b' })
  expect(bad.deny).toContain('no em or en dashes')
  const good = await $.tool.call({ tool: 'Edit', file_path: '/x.md', old_string: 'a — b', new_string: 'a — c' })
  expect(good.deny).toBe(undefined)
})

test('a chat-session reminder is refused', async ($, on) => {
  on('tool.call', () => ({ result: {} }))
  const r = await $.tool.call({ tool: 'mcp__claude-code-remote__send_later', message: 'x', delay_minutes: 5 } as any)
  expect(r.deny).toContain('calendar.json')
})

test('a shell command carrying an en dash is refused, a grep for one is not', async ($, on) => {
  on('tool.call', () => ({ result: {} }))
  expect((await $.tool.call({ tool: 'Bash', command: 'git commit -m "a – b"' })).deny).toContain('dash')
  expect((await $.tool.call({ tool: 'Bash', command: 'grep -n "–" docs/x.md' })).deny).toBe(undefined)
})

test('the band offers a Yes for a proposed card only, and it sends the owner reply', async ($, on) => {
  seed(on)
  const sent: string[] = []
  on('prompt.submit', (_: unknown, e: { text: string }) => {
    sent.push(e.text)
    return { text: e.text }
  })
  const ui = await $.ui.mount({ plugin: 'wb8', component: 'AbovePrompt', requestId: 'band', surface: 'desktop', props: { hasSurvey: false, bodyColumns: 80, view: {} } } as any)
  expect((await ui.find({ type: 'Text', text: /Needs your yes: PROMO pro-dive-kit/ }))?.text).toContain('pro-dive-kit')
  expect(await ui.find({ type: 'Button', key: 'yes-7bd19c07' })).toBe(undefined)
  await ui.press({ key: 'yes-b4c47c09' })
  expect(sent).toEqual(['yes b4c47c09'])
  await ui.unmount()
})

test('the pane shows an unreadable part as could not read, never as none', async ($, on) => {
  seed(on)
  for (const surface of ['desktop', 'mobile', 'terminal'] as const) {
    const ui = await $.ui.mount({ plugin: 'wb8', component: 'Pane', requestId: 'wb8-store', surface, props: { title: 'wavebreak8', isFocused: false, bodyColumns: 60, placement: 'dock', scroll: { offset: 0, bodyRows: 40 }, view: {} } } as any)
    expect((await ui.find({ type: 'Text', text: /0 of 5000 left/ }))?.text).toContain('resets 07:00 UTC')
    expect((await ui.find({ type: 'Text', text: /OVERDUE carousels/ }))?.text).toContain('33h ago')
    expect((await ui.find({ type: 'Text', text: /could not read: RuntimeError/ }))?.text).toContain('eBay did not answer')
    await ui.unmount()
  }
})

test('/store where no surface places panes prints the reading in the chat', async ($, on) => {
  on('state.get', (_: unknown, e: { key: string }) =>
    e.key === 'status'
      ? { value: { value: { shape: 'status-1', value: STATUS }, version: 1 } }
      : e.key === 'goals'
        ? { value: { value: { shape: 'goals-1', value: { at: STATUS.at, goals: [{ rank: 3, name: '20 sales by 2026-12-07', state: 'behind', text: '' }] } }, version: 1 } }
        : { value: { version: 0 } },
  )
  on('ui.open', () => ({ value: { isPlaced: false, reason: 'no attached surface places panes' } }))
  const r = await $.command.run({ command: 'store' })
  expect(r.text).toContain('behind: 3. 20 sales by 2026-12-07')
  expect(r.text).toContain('0 of 5000 left')
  expect(r.text).toContain('NEEDS YOUR YES: b4c47c09 PROMO pro-dive-kit')
  expect(r.text).toContain('could not read: RuntimeError')
  expect(r.text).toContain('no attached surface places panes')
})

test('while a reading runs the pane says so and offers no Refresh; a stale mark offers it again', async ($, on) => {
  let since = Date.now()
  on('state.get', (_: unknown, e: { key: string }) =>
    e.key === 'status'
      ? { value: { value: { shape: 'status-1', value: STATUS }, version: 1 } }
      : e.key === 'busy'
        ? { value: { value: since, version: 1 } }
        : { value: { version: 0 } },
  )
  for (const surface of ['desktop', 'terminal'] as const) {
    since = Date.now()
    let ui = await $.ui.mount({ plugin: 'wb8', component: 'Pane', requestId: 'wb8-store', surface, props: { title: 'wavebreak8', isFocused: false, bodyColumns: 60, placement: 'dock', scroll: { offset: 0, bodyRows: 40 }, view: {} } } as any)
    expect((await ui.find({ type: 'Text', text: /Reading the store, 2 to 3 minutes/ }))?.text).toBeTruthy()
    expect(await ui.find({ type: 'Button', key: 'refresh' } as any)).toBeFalsy()
    await ui.unmount()
    since = Date.now() - 6 * 60 * 1000
    ui = await $.ui.mount({ plugin: 'wb8', component: 'Pane', requestId: 'wb8-store', surface, props: { title: 'wavebreak8', isFocused: false, bodyColumns: 60, placement: 'dock', scroll: { offset: 0, bodyRows: 40 }, view: {} } } as any)
    expect(await ui.find({ type: 'Button', key: 'refresh' } as any)).toBeTruthy()
    await ui.unmount()
  }
})
