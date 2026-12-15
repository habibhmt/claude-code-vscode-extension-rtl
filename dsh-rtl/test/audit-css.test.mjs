/**
 * آزمونِ ابزارِ ممیزیِ CSSِ DSH (audit-dsh-css.mjs): روی نصبِ واقعیِ 0.3.0-rc.2
 * باید هر ۵ نقطهٔ position-anchor را ببیند، هیچ زیررشتهٔ [class*="_…"] را گم
 * نکند و هیچ هشِ CSS-module سخت‌کدشده‌ای در dsh-rtl/dsh-nav نبیند.
 * اگر Electron/نصب روی این دستگاه نبود، skip (نه fail).
 */
import test from 'node:test'
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import path from 'node:path'

const here = path.dirname(fileURLToPath(import.meta.url))
const script = path.resolve(here, '../tools/audit-dsh-css.mjs')

const probe = spawnSync(process.execPath, [script, '--json'], { encoding: 'utf8', maxBuffer: 128 * 1024 * 1024, timeout: 90000 })
if (probe.status === 2) {
  test('نصب DSH برای ممیزی در دسترس نیست ⇒ skip', { skip: true }, () => {})
} else {
  test('ممیزی CSS: position-anchorهای واقعی پیدا می‌شوند و سلکتورهای ما گم نشده‌اند', () => {
    assert.equal(probe.status, 0, 'خروجی ناموفق: ' + probe.stderr)
    const a = JSON.parse(probe.stdout)
    assert.equal(a.version, '0.3.0-rc.2')
    assert.ok(a.cssFiles > 200, 'فایل‌های CSS نصب شمرده شدند: ' + a.cssFiles)
    assert.ok(a.anchors.length >= 5, 'position-anchorها: ' + a.anchors.length)
    const files = a.anchors.map((x) => x.file)
    assert.ok(files.some((f) => f.includes('ModelSelect.module.css')), 'منوی مدل در فهرست است')
    assert.equal(a.missingSuffixes.length, 0, 'زیررشته‌های گم‌شده: ' + a.missingSuffixes.join(', '))
    assert.equal(a.hardcodedHashes, 0, 'هشِ سخت‌کدشده: ' + a.deadHashes.join(', '))
    assert.ok(a.lefts > 0 && a.marginLeftAuto > 0 && a.darwin > 0, 'نقاطِ فیزیکیِ چپ/داروین گزارش شد')
  })

  test('--check وقتی چیزی گم نشده باشد کدِ ۰ می‌دهد', () => {
    const r = spawnSync(process.execPath, [script, '--check'], { encoding: 'utf8', timeout: 90000 })
    assert.equal(r.status, 0, r.stderr || r.stdout.slice(-300))
  })
}
