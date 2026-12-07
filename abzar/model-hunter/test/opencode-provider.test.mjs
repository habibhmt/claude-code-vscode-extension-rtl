/**
 * آزمونِ سازندهٔ بلوکِ `opencode` در پیکربندیِ دیپ‌سیک (`saz_opencode_yaml.py`).
 * باگ‌هایی که می‌پوشاند:
 *   ۱) بلوک ساخته نشود یا مدلی جا بیفتد (۳۷ مدلِ دروازه باید بیایند)
 *   ۲) مدلِ اوپن‌روترِ فایلِ دروازه قاطیِ بلوکِ اوپن کد شود
 *   ۳) اجرای دوباره بلوکِ دوتایی بسازد (پیکربندیِ خراب ⇒ دیپ‌سیک بالا نمی‌آید)
 *   ۴) لنگرِ `openrouter:` جابه‌جا یا حذف شود
 * اجرا: node --test abzar/model-hunter/test/opencode-provider.test.mjs
 */
import test from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdtempSync, writeFileSync, readFileSync, existsSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const PY = process.env.PY || '/opt/homebrew/bin/python3'
const SCRIPT = new URL('../saz_opencode_yaml.py', import.meta.url).pathname

const CONFIG = `- id: llm-pi-ai
  name: "@deepseek-ai/dsh-llm-pi-ai"
  config:
    providers:
      darvaze:
        apiKeyEnv: HABIB_OPENCODE_KEY
        api: openai-completions
        baseURL: http://127.0.0.1:50990/v1
        models:
          - id: deepseek-v4.1-flash
            name: DeepSeek V4.1 Flash
      openrouter:
        apiKeyEnv: OPENROUTER_API_KEY
        api: openai-completions
        baseURL: https://openrouter.ai/api/v1
        models:
          - id: x/y
            name: X Y
`

const GATEWAY = [
  { id: 'claude-haiku-5-5', provider: 'opencode', name: 'Claude Haiku 5.5', context: 1000000, max_out: 128000, tools: true, modality: 'text/image/application->text', effort: ['low', 'high', 'none'], description: 'in $0.1/M · out $0.5/M · ctx 1M' },
  { id: 'deepseek-v4-pro', provider: 'opencode', name: 'DeepSeek V4 Pro', context: 1048576, max_out: 64000, tools: true, modality: 'text->text', effort: [], description: 'in $0.3/M · out $1.2/M · ctx 1.05M' },
  { id: 'someone/else', provider: 'openrouter', name: 'Else', context: 1, description: 'must not come' },
]

function bench() {
  const dir = mkdtempSync(join(tmpdir(), 'mh-oc-'))
  const file = join(dir, 'cordis.patch.yml')
  const gateway = join(dir, 'merged-models.json')
  writeFileSync(file, CONFIG)
  writeFileSync(gateway, JSON.stringify(GATEWAY))
  return { dir, file, gateway }
}

const run = (file, gateway) => execFileSync(PY, [SCRIPT, '--file', file, '--gateway', gateway], { encoding: 'utf8' })

test('بلوکِ opencode با مدل‌های دروازه ساخته می‌شود، بی‌مدلِ اوپن‌روتر', () => {
  const { file, gateway } = bench()
  run(file, gateway)
  const text = readFileSync(file, 'utf8')
  assert.match(text, /^      opencode:$/m, 'بلوکِ opencode ساخته نشد')
  // فقط داخلِ بلوکِ opencode بشمار — بلوکِ darvaze هم `- id:` دارد.
  const mine = text.slice(text.indexOf('      opencode:'), text.indexOf('      darvaze:'))
  assert.equal((mine.match(/^          - id: /gm) || []).length, 2, 'تعدادِ مدل‌های بلوک ۲ نیست')
  assert.match(text, /- id: claude-haiku-5-5/)
  assert.match(text, /name: Claude Haiku 5\.5 · OpenCode Go/)
  assert.match(text, /contextWindow: 1048576/)
  assert.doesNotMatch(text, /someone\/else/, 'مدلِ اوپن‌روتر قاطیِ بلوکِ اوپن کد شد')
  assert.match(text, /^      openrouter:$/m, 'لنگرِ openrouter از دست رفت')
  assert.ok(text.indexOf('opencode:') < text.indexOf('openrouter:'), 'بلوک جای درست نیست')
})

test('اجرای دوباره بلوکِ دوتایی نمی‌سازد', () => {
  const { file, gateway } = bench()
  run(file, gateway)
  const once = readFileSync(file, 'utf8')
  run(file, gateway)
  const twice = readFileSync(file, 'utf8')
  assert.equal(twice, once, 'اجرای دوم فایل را عوض کرد')
  assert.equal((twice.match(/^      opencode:$/gm) || []).length, 1, 'بلوکِ تکراری')
})

test('دروازهٔ نبود ⇒ هیچ نوشتنی نمی‌شود', () => {
  const { dir, file } = bench()
  const missing = join(dir, 'nope.json')
  let failed = false
  try { run(file, missing) } catch { failed = true }
  assert.ok(failed, 'با دروازهٔ نبود خطا نداد')
  assert.equal(readFileSync(file, 'utf8'), CONFIG, 'فایل عوض شد')
})
