import { test } from 'node:test'
import assert from 'node:assert/strict'
import {
  MAX_BYTES,
  STATE_VERSION,
  instructionError,
  normalizeInstruction,
  parseState,
  sectionText,
  serializeState,
  stateView,
} from '../sp-pure.js'

test('normalizeInstruction: BOM، CRLF و فاصلهٔ ته خط‌ها را پاک می‌کند', () => {
  const raw = '\uFEFF\n\nخطِ اول  \r\nخطِ دوم\t\r\n\r\n'
  assert.equal(normalizeInstruction(raw), 'خطِ اول\nخطِ دوم')
})

test('normalizeInstruction: غیر رشته ⇒ رشتهٔ خالی', () => {
  assert.equal(normalizeInstruction(undefined), '')
  assert.equal(normalizeInstruction(null), '')
  assert.equal(normalizeInstruction(42), '')
  assert.equal(normalizeInstruction({ text: 'x' }), '')
})

test('sectionText: متنِ فقط فاصله ⇒ رشتهٔ خالی (بخش دور ریخته شود)', () => {
  assert.equal(sectionText('   \n\t \n'), '')
  assert.equal(sectionText(''), '')
  assert.equal(sectionText('  دستور  '), 'دستور')
})

test('instructionError: متنِ سالم قبول، غیر رشته و متنِ بزرگ رد', () => {
  assert.equal(instructionError('سلام'), null)
  assert.equal(instructionError(''), null)
  assert.notEqual(instructionError(undefined), null)
  assert.notEqual(instructionError(123), null)
  assert.notEqual(instructionError('a'.repeat(MAX_BYTES + 1)), null)
})

test('instructionError: سقفِ بایت است نه نویسه (فارسی هر نویسه ۲ بایت)', () => {
  const persian = 'س'.repeat(MAX_BYTES / 2 + 1)
  assert.notEqual(instructionError(persian), null)
  assert.equal(persian.length < MAX_BYTES, true)
})

test('parseState: فایلِ خراب یا ناقص ⇒ حالتِ خالی', () => {
  assert.deepEqual(parseState('{'), { text: '', updatedAt: null })
  assert.deepEqual(parseState(''), { text: '', updatedAt: null })
  assert.deepEqual(parseState('null'), { text: '', updatedAt: null })
  assert.deepEqual(parseState('[]'), { text: '', updatedAt: null })
  assert.deepEqual(parseState('{"text":5}'), { text: '', updatedAt: null })
  assert.deepEqual(parseState('{"text":"x","updatedAt":"t"}'), { text: 'x', updatedAt: 't' })
})

test('serializeState/parseState: رفت و برگشت و وجودِ نسخه', () => {
  const state = { text: 'یک دستور', updatedAt: '2026-12-04T00:00:00.000Z' }
  const raw = serializeState(state)
  assert.match(raw, /"version": 1/)
  assert.deepEqual(parseState(raw), state)
  assert.deepEqual(parseState(serializeState({})), { text: '', updatedAt: null })
})

test('stateView: فعال/غیرفعال و بایتِ UTF-8', () => {
  const view = stateView({ text: 'سلام', updatedAt: null })
  assert.equal(view.text, 'سلام')
  assert.equal(view.active, true)
  assert.equal(view.bytes, 8)
  assert.equal(view.maxBytes, MAX_BYTES)
  assert.equal(view.updatedAt, null)

  const blank = stateView({ text: '   ' })
  assert.equal(blank.active, false)
  assert.equal(stateView({}).active, false)
})

test('STATE_VERSION عددِ مثبت است', () => {
  assert.equal(typeof STATE_VERSION, 'number')
  assert.equal(STATE_VERSION > 0, true)
})
