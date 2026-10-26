import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Card, Goals, Status } from '../types'

// wavebreak8's own mod (owner 2026-10-24, "I want all 5"):
// 1 rule guard, 2 store pane, 3 needs-your-yes band, 4 slash commands, 5 new-order alert.
// Every store reading comes from the repo's mod_status.py, so nothing here holds a fact.

// The store's scripts run from the session's working directory: start the session in the repo.
const PANE = 'wb8-store'
const QUICK_MS = 5 * 60 * 1000
const GOALS_MS = 30 * 60 * 1000
const DASH = /[–—]/g

const status = atom({ plugin: 'wb8', key: 'status' } as const, null, { shape: 'status-1' })
const goals = atom({ plugin: 'wb8', key: 'goals' } as const, null, { shape: 'goals-1' })
const seen = atom({ plugin: 'wb8', key: 'seen' } as const, [])
const error = atom({ plugin: 'wb8', key: 'error' } as const, null)
// When the running reading started (ms), so the pane can say so: a full reading takes 2 to 3
// minutes (153 s on 2026-10-26). Kept in state, so a reload mid-reading could leave it set; one
// older than the reading's own timeout counts as finished.
const busy = atom({ plugin: 'wb8', key: 'busy' } as const, null)
const TIMEOUT_MS = 5 * 60 * 1000
const running = (since: number | null) => since !== null && Date.now() - since < TIMEOUT_MS

const dashes = (s: string) => (s.match(DASH) ?? []).length
const failed = (v: unknown): v is { error: string } =>
  typeof v === 'object' && v !== null && 'error' in v

// ---------- readings ----------
async function refresh($: EngineInterface, withGoals: boolean) {
  if (running(await read($, busy))) return // one reading at a time; a second press does nothing
  await update($, busy, () => Date.now())
  try {
    const r = await $.process.run(['python', 'mod_status.py', ...(withGoals ? ['--goals'] : [])], {
      timeoutMs: TIMEOUT_MS,
    })
    const out = JSON.parse(r.stdout) as Status & Partial<Goals>
    await update($, status, () => ({ at: out.at, browse: out.browse, jobs: out.jobs, cards: out.cards, orders: out.orders }))
    if (withGoals && out.goals) {
      const g = out.goals
      await update($, goals, () => ({ at: out.at, goals: g }))
    }
    await update($, error, () => null)
    await alertOrders($, out)
  } catch (err) {
    await update($, error, () => `the store reading failed: ${String(err).slice(0, 160)}`)
  } finally {
    await update($, busy, () => null)
  }
}

// ---------- 5. the new-order alert ----------
async function alertOrders($: EngineInterface, s: Status) {
  if (failed(s.orders)) return
  const known = await read($, seen)
  const fresh = s.orders.filter(o => !known.includes(o.orderId))
  if (fresh.length === 0) return
  await update($, seen, list => [...list, ...fresh.map(o => o.orderId)].slice(-200))
  for (const o of fresh) {
    const text = `New eBay order from ${o.buyer}: ${o.items.join('; ')}. eBay gives 2 days to ship.`
    $.ui.toast(text)
    void $.ui.notify(text, { title: 'wavebreak8 order' })
  }
}

// ---------- 4. slash commands ----------
async function runText($: EngineInterface, argv: string[], timeoutMs: number) {
  const r = await $.process.run(argv, { timeoutMs })
  const text = (r.stdout + (r.stderr && r.exitCode === 1 ? `\n${r.stderr}` : '')).trim()
  const note = r.exitCode === 1 ? '\n\n(exit 1: a check could not run. Not a clean reading.)' : ''
  return { text: '```\n' + text.slice(-12000) + '\n```' + note }
}

// ---------- the store reading as chat text, where no pane can be drawn ----------
function storeText(s: Status | null, g: Goals | null, err: string | null, why: string) {
  const out = [`**wavebreak8 store**${s ? ` (read ${s.at.slice(11, 16)} UTC)` : ''}`]
  if (err) out.push(`Could not read the store: ${err}`)
  out.push('', '**Goals**')
  if (!g) out.push('- not read yet')
  else if (failed(g.goals)) out.push(`- could not read: ${g.goals.error}`)
  else for (const x of g.goals) out.push(`- ${x.state}: ${x.rank}. ${x.name}`)
  if (s) {
    out.push('', '**eBay reads today**')
    out.push(failed(s.browse) ? `- could not read: ${s.browse.error}` : `- ${s.browse.left} of ${s.browse.limit} left, resets ${s.browse.reset.slice(11, 16)} UTC`)
    out.push('', '**Scheduled jobs**')
    if (failed(s.jobs)) out.push(`- could not read: ${s.jobs.error}`)
    else for (const j of s.jobs) out.push(`- ${j.overdue ? 'OVERDUE' : 'ok'}: ${j.job}${j.hours === null ? ', no mark found' : `, ${Math.round(j.hours)}h ago`}`)
    out.push('', '**Cards**')
    if (failed(s.cards)) out.push(`- could not read: ${s.cards.error}`)
    else if (s.cards.length === 0) out.push('- none open')
    else for (const c of s.cards) out.push(`- ${c.state === 'proposed' ? 'NEEDS YOUR YES' : 'approved'}: ${c.id} ${c.kind} ${c.key}`)
    out.push('', '**Unshipped orders**')
    if (failed(s.orders)) out.push(`- could not read: ${s.orders.error}`)
    else if (s.orders.length === 0) out.push('- none')
    else for (const o of s.orders) out.push(`- ${o.orderId} ${o.buyer}, ${o.age ?? '?'}d old: ${o.items.join('; ')}`)
  }
  out.push('', `_The side pane cannot show here (${why}), so this is the same reading as text._`)
  return out.join('\n')
}

export const register: Register = on => {
  // ---------- 1. the rule guard ----------
  on('tool.call', { tool: 'Write' }, async ($, e, next) => {
    let before = 0
    try {
      before = dashes(String(await $.fs.read(e.file_path)))
    } catch {
      before = 0 // a new file
    }
    return dashes(e.content) > before
      ? { deny: 'wb8: no em or en dashes in anything written (CLAUDE.md). Use periods, commas or parentheses.' }
      : next(e)
  }).catch(($, e, next) => (next.called ? next(e) : { deny: 'wb8: the dash guard failed, so the write was held.' }))

  on('tool.call', { tool: 'Edit' }, ($, e, next) =>
    dashes(e.new_string) > dashes(e.old_string)
      ? { deny: 'wb8: no em or en dashes in anything written (CLAUDE.md). Use periods, commas or parentheses.' }
      : next(e),
  ).catch(($, e, next) => (next.called ? next(e) : { deny: 'wb8: the dash guard failed, so the edit was held.' }))

  on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
    const cmd = e.command
    if (dashes(cmd) > 0 && !/^\s*(grep|rg|git (log|diff|show))\b/.test(cmd)) {
      return { deny: 'wb8: this command carries an em or en dash, and nothing written may (CLAUDE.md).' }
    }
    if (cmd.includes('--commit')) {
      const r = await $.process.run(['python', 'mod_status.py', '--guard'], { stdin: cmd, timeoutMs: 60000 })
      const verdict = JSON.parse(r.stdout || '{"deny":"the wb8 guard gave no answer"}') as { deny: string | null }
      if (verdict.deny) return { deny: `wb8: ${verdict.deny}` }
    }
    return next(e)
  }).catch(($, e, next) => (next.called ? next(e) : { deny: 'wb8: the live-write guard could not judge this command, so it was held.' }))

  on('tool.call', ($, e, next) =>
    String(e.tool).endsWith('__send_later')
      ? { deny: 'wb8: no chat-session reminders (9 of 9 died with their session). Put the follow-up in product data/autonomy/calendar.json.' }
      : next(e),
  ).catch(($, e, next) => (next.called ? next(e) : { deny: 'wb8: the reminder guard failed.' }))

  on('session.start', async ($, e, next) => {
    // /status is the app's own command (refused 2026-10-24), so these carry the store's prefix.
    // One refused name must not stop the rest, nor the timers below.
    for (const [name, description] of [
      ['store', 'Open the wavebreak8 store pane'],
      ['store-daily', "The owner's daily reading (inbox.py --owner)"],
      ['store-cards', 'Approval cards not yet finished (tickets.py list)'],
      ['store-verify', 'Store records against live eBay (verify.py)'],
    ] as const) {
      try {
        await $.command.register({ name, description })
      } catch (err) {
        $.ui.toast(`wb8: /${name} was not registered: ${String(err).slice(0, 120)}`)
      }
    }
    void refresh($, true)
    $.clock.every(QUICK_MS, () => refresh($, false))
    $.clock.every(GOALS_MS, () => refresh($, true))
    return next(e)
  })

  on('command.run', { command: 'store' }, async $ => {
    const opened = await $.ui.open({ id: PANE, title: 'wavebreak8' })
    if (opened.isPlaced) {
      void refresh($, true)
      return { text: 'Store pane opened.' }
    }
    // Some surfaces place no panes (2026-10-24: the owner's app showed nothing), so the same
    // reading goes into the chat instead.
    if (!(await read($, status)) || !(await read($, goals))) await refresh($, true)
    return { text: storeText(await read($, status), await read($, goals), await read($, error), opened.reason) }
  })
  on('command.run', { command: 'store-daily' }, $ => runText($, ['python', 'inbox.py', '--owner'], 5 * 60 * 1000))
  on('command.run', { command: 'store-cards' }, $ => runText($, ['python', 'tickets.py', 'list'], 60 * 1000))
  on('command.run', { command: 'store-verify' }, $ => runText($, ['python', 'verify.py'], 8 * 60 * 1000))

  // ---------- 2. the store pane ----------
  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Button } = $.ui.resolve(e)
    const s = await read($, status)
    const g = await read($, goals)
    const err = await read($, error)
    const reading = running(await read($, busy))
    const tone = (state: string) => (state === 'ok' ? 'success' : state === 'behind' ? 'warning' : 'error')

    return (
      <Box flexDirection="column">
        <Box>
          <Text dimColor>{s ? `Read ${s.at.slice(11, 16)} UTC ` : ''}</Text>
          {reading
            ? <Text color="warning">Reading the store, 2 to 3 minutes...</Text>
            : <Button key="refresh" label="Refresh" onPress={() => refresh($, true)} />}
        </Box>
        {err && <Text color="error">{err}</Text>}

        <Text bold>Goals</Text>
        {!g && <Text dimColor>reading (2 to 3 minutes)</Text>}
        {g && failed(g.goals) && <Text color="error">could not read: {g.goals.error}</Text>}
        {g && !failed(g.goals) &&
          g.goals.map(goal => (
            <Text>
              <Text color={tone(goal.state)}>{goal.state.padEnd(7)}</Text> {goal.rank}. {goal.name}
            </Text>
          ))}

        <Text bold>eBay reads today</Text>
        {s && failed(s.browse) && <Text color="error">could not read: {s.browse.error}</Text>}
        {s && !failed(s.browse) && (
          <Text color={s.browse.left === 0 ? 'error' : undefined}>
            {s.browse.left} of {s.browse.limit} left, resets {s.browse.reset.slice(11, 16)} UTC
          </Text>
        )}

        <Text bold>Scheduled jobs</Text>
        {s && failed(s.jobs) && <Text color="error">could not read: {s.jobs.error}</Text>}
        {s && !failed(s.jobs) &&
          s.jobs.map(j => (
            <Text color={j.overdue ? 'error' : undefined}>
              {j.overdue ? 'OVERDUE' : 'ok     '} {j.job}
              {j.hours === null ? ', no mark found' : `, ${Math.round(j.hours)}h ago`}
            </Text>
          ))}

        <Text bold>Cards</Text>
        {s && failed(s.cards) && <Text color="error">could not read: {s.cards.error}</Text>}
        {s && !failed(s.cards) && s.cards.length === 0 && <Text dimColor>none open</Text>}
        {s && !failed(s.cards) &&
          s.cards.map(c => (
            <Text>
              {c.state === 'proposed' ? 'NEEDS YES' : 'approved '} {c.id} {c.kind} {c.key}
            </Text>
          ))}

        <Text bold>Unshipped orders</Text>
        {s && failed(s.orders) && <Text color="error">could not read: {s.orders.error}</Text>}
        {s && !failed(s.orders) && s.orders.length === 0 && <Text dimColor>none</Text>}
        {s && !failed(s.orders) &&
          s.orders.map(o => (
            <Text color={(o.age ?? 0) >= 2 ? 'error' : 'warning'}>
              {o.orderId} {o.buyer}, {o.age ?? '?'}d old: {o.items.join('; ')}
            </Text>
          ))}
      </Box>
    )
  })

  // ---------- 3. the needs-your-yes band ----------
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const s = await read($, status)
    if (e.props.hasSurvey || !s) return next(e)
    const waiting: Card[] = failed(s.cards) ? [] : s.cards.filter(c => c.state === 'proposed')
    const orders = failed(s.orders) ? 0 : s.orders.length
    if (waiting.length === 0 && orders === 0) return next(e)
    const { Box, Text, Button } = $.ui.resolve(e)

    return (
      <Box flexDirection="column">
        {orders > 0 && <Text color="warning">{orders} unshipped eBay order(s): see /store</Text>}
        {waiting.map(c => (
          <Box>
            <Text>
              Needs your yes: {c.kind} {c.key}{' '}
            </Text>
            <Button
              key={`yes-${c.id}`}
              label={`Yes ${c.id}`}
              variant="primary"
              onPress={() => $.prompt.submit({ text: `yes ${c.id}`, asUser: true })}
            />
          </Box>
        ))}
      </Box>
    )
  })
}
