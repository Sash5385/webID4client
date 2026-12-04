// Перевірка спільних правил слотів (src/shared/slotRules.js — копія з адмінки)
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { blockRangeUpdates, restoreRangeUpdates } from '../src/shared/slotRules.js'

const P = 'timeslots/2026-12-10/'

test('блок + звільнення повертають день як був', () => {
  const day = { slot1000: { available: true, time: '10:00' } }
  const blk = blockRangeUpdates(day, P, 600, 90)
  assert.equal(blk[`${P}slot1000/available`], false)
  assert.equal(blk[`${P}slot1030/phantom`], true) // позиції не було — phantom
  // стан після блокування
  const after = {
    slot1000: { available: false, time: '10:00', bookingStart: true },
    slot1030: { available: false, time: '10:30', phantom: true },
    slot1100: { available: false, time: '11:00', phantom: true },
  }
  const rel = restoreRangeUpdates(after, P, 600, 90)
  assert.equal(rel[`${P}slot1000/available`], true)
  assert.equal(rel[`${P}slot1030`], null)
  assert.equal(rel[`${P}slot1100`], null)
})

test('звільнення не створює відсутніх позицій', () => {
  const rel = restoreRangeUpdates({}, P, 600, 60)
  assert.deepEqual(rel, {})
})
