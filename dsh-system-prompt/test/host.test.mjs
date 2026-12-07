import { test } from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import {
  DATA_PATH,
  SECTION_NAME,
  SECTION_ORDER,
  readState,
  rejectReason,
  writeState,
} from '../index.js'

test('rejectReason: loopback مجاز، بقیه رد', () => {
  assert.equal(rejectReason({ headers: { host: '127.0.0.1:61690' } }), null)
  assert.equal(rejectReason({ headers: { host: 'localhost:61690' } }), null)
  assert.equal(rejectReason({ headers: { host: '[::1]:61690' } }), null)
  assert.equal(rejectReason({ headers: {} }), null)
  assert.equal(rejectReason({ headers: { host: 'evil.example.com' } }), 'host')
  assert.equal(rejectReason({ headers: { host: '127.0.0.1', 'sec-fetch-site': 'cross-site' } }), 'cross-site')
  assert.equal(rejectReason({ headers: { host: '127.0.0.1', origin: 'https://evil.example.com' } }), 'origin')
  assert.equal(rejectReason({ headers: { host: '127.0.0.1', origin: 'http://127.0.0.1' } }), null)
  assert.equal(rejectReason({ headers: { host: '127.0.0.1', origin: 'dsh-app://index.html' } }), null)
  assert.equal(rejectReason(null), null)
})

test('readState: فایلِ نبود ⇒ حالتِ خالی', () => {
  const file = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'dsh-sp-')), 'none.json')
  assert.deepEqual(readState(file), { text: '', updatedAt: null })
})

test('writeState/readState: دور زدن روی دیسک', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'dsh-sp-'))
  const file = path.join(dir, 'nested', 'state.json')
  const state = { text: 'دستورِ آزمایشی', updatedAt: '2026-12-04T01:00:00.000Z' }
  writeState(state, file)
  assert.equal(fs.existsSync(file), true)
  assert.deepEqual(readState(file), state)
})

test('نام و جای بخش ثابت است', () => {
  assert.equal(SECTION_NAME, 'user:custom-instruction')
  assert.equal(Number.isFinite(SECTION_ORDER), true)
  // باید بعد از persona suffix (۱۰۲۰۰) باشد تا آخرین تکهٔ پرامپت باشد.
  assert.equal(SECTION_ORDER > 10_200, true)
})

test('DATA_PATH در پوشهٔ ~/.dsh/system-prompt است', () => {
  assert.equal(DATA_PATH, path.join(os.homedir(), '.dsh', 'system-prompt', 'state.json'))
})
