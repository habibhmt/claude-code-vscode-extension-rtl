import assert from 'node:assert/strict'
import { test } from 'node:test'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const { pickFolder } = require('../folder-scope.cjs')

test('pickFolder: deepest path wins and matches on a slash boundary', () => {
  const folders = { '/a': 1, '/a/b': 2, '/a/bc': 3 }
  assert.equal(pickFolder(folders, '/a/b/chat'), '/a/b')
  assert.equal(pickFolder(folders, '/a/bc/chat'), '/a/bc')
  assert.equal(pickFolder(folders, '/a'), '/a')
  assert.equal(pickFolder(folders, '/x'), '')
})

test('pickFolder: trailing slash on configured key is ignored for matching', () => {
  assert.equal(pickFolder({ '/a/b/': 1, '/a': 2 }, '/a/b/chat'), '/a/b/')
  assert.equal(pickFolder({}, '/a/b'), '')
})

test('pickFolder: symlinked cwd/keys match the same real folder', () => {
  const fs = require('node:fs')
  const os = require('node:os')
  const path = require('node:path')
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'folder-scope-'))
  try {
    const real = path.join(dir, 'real')
    fs.mkdirSync(path.join(real, 'sub'), { recursive: true })
    const link = path.join(dir, 'link')
    fs.symlinkSync(real, link)
    const folders = { [real]: 1, [dir]: 2 }
    assert.equal(pickFolder(folders, path.join(link, 'sub')), real)
  } finally { fs.rmSync(dir, { recursive: true, force: true }) }
})
