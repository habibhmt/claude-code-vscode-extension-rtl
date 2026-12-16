/**
 * آزمونِ دو به‌هم‌ریختگیِ دسامبر ۲۰۲۶ در راست‌به‌چپِ DSH:
 *   ۱) جدولِ مارک‌داون که یک کدِ درون‌خطی داشت با قاعدهٔ قدیمیِ
 *      «table:has(code)» چپ‌به‌راست می‌شد و ستونِ «#» می‌رفت سمتِ چپ.
 *   ۲) عنوانِ انگلیسیِ نوارِ بالا در <nav> بود و englishBlockPass کنارش
 *      می‌گذاشت؛ direction ارث‌بریِ rtl عنوان را از ته می‌برید. حالا هر
 *      عنوان با dir="auto" جهتِ خودش را از محتوایش می‌گیرد.
 *   ۳) dsh-nav عنوانِ چت را دوباره کنار عنوانِ خودِ DSH می‌گذاشت؛ ردیفِ
 *      تکراری باید پنهان شود.
 *
 * لایهٔ ۱ ساختاری است (بی‌مرورگر) و لایهٔ ۲ روی کرومِ واقعی از راهِ
 * playwright اندازه می‌گیرد. نبودِ کروم ⇒ فقط لایهٔ ۲ skip می‌شود.
 */
import test from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const source = readFileSync(new URL('../client.js', import.meta.url), 'utf8')
const navSource = readFileSync(new URL('../../dsh-nav/client.js', import.meta.url), 'utf8')
const NEWLINE_BACKTICK = String.fromCharCode(10, 96)

function pluginCss() {
  const start = source.indexOf('const CSS = `')
  assert.ok(start > 0, 'بلوکِ CSS در client.js هست')
  const end = source.indexOf(NEWLINE_BACKTICK, start)
  assert.ok(end > start, 'بلوکِ CSS بسته می‌شود')
  return source.slice(start + 'const CSS = `'.length, end)
}

function stripComments(css) {
  return css.replace(/\/\*[\s\S]*?\*\//g, '')
}

/** رشتهٔ STYLE و STYLE_COMPAT را از خودِ dsh-nav/client.js می‌خواند. */
function navStyles() {
  const line = navSource.split('\n').find(l => l.trim().startsWith('const STYLE = '))
  assert.ok(line, 'STYLE در dsh-nav هست')
  const style = new Function('return ' + line.trim().slice('const STYLE = '.length))()
  const a = navSource.indexOf('const STYLE_COMPAT = [')
  const b = navSource.indexOf(".join('\\n')", a)
  assert.ok(a > 0 && b > a, 'STYLE_COMPAT در dsh-nav هست')
  const compat = new Function('return ' + navSource.slice(a + 'const STYLE_COMPAT = '.length, b + ".join('\\n')".length))()
  return { style, compat }
}

test('CSS: قاعدهٔ پهنِ table:has(code) رفته و بلوکِ کدِ واقعی چپ‌به‌راست می‌ماند', () => {
  const css = stripComments(pluginCss())
  assert.doesNotMatch(css, /table\s*:\s*has\(\s*code\s*\)/i, 'هیچ قاعده‌ای نباید جدولِ دارای کدِ درون‌خطی را عوض کند')
  assert.doesNotMatch(css, /table[^{}]*direction\s*:\s*ltr/i, 'هیچ جدولی نباید چپ‌به‌راست شود')
  assert.match(css, /\.md-code-block\b/, 'بلوکِ کدِ فعلیِ DSH (کلاسِ .md-code-block) هدف گرفته می‌شود')
  assert.match(css, /html\[data-dsh-rtl-plaintext="on"\] table\s*\{[^}]*direction:\s*rtl/s, 'جدول‌ها در جهتِ صفحه می‌مانند')
  assert.doesNotMatch(css, /class\*="code" i|class\*="highlight" i/, 'انتخابگرِ پهنِ کلاس‌های code/highlight حذف شده')
  const plusPure = readFileSync(new URL('../plus-pure.js', import.meta.url), 'utf8')
  assert.doesNotMatch(plusPure, /table:not\(:has\(code\)\)\s*\{display/, 'قاعدهٔ قدیمیِ table:not(:has(code)) در plus-pure رفته')
  assert.match(plusPure, /' table\{display:block;max-width:100%;overflow-x:auto\}'/, 'حالا هر جدولی اسکرول افقی می‌گیرد')
  assert.match(source, /\+ ' table\{display:block;max-width:100%;overflow-x:auto\}'/, 'client.js با plus-pure هم‌خوان است')
})

test('کد: پاسِ جهتِ عنوان‌های نوارِ بالا به alignPass وصل است و پاک هم می‌شود', () => {
  assert.match(source, /const HEADER_TITLE = '\[class\*="_crumb"\]:not\(\[class\*="_crumbs"\]\):not\(\[class\*="_crumbSeg"\]\):not\(\[class\*="_crumbSep"\]\), \.dsh-nav-title'/, 'عنوان‌های نوارِ بالا با مرزِ کلاس هدف‌اند و ظرف‌ها کنار گذاشته شده‌اند')
  assert.match(source.slice(source.indexOf('function headerDirPass()'), source.indexOf('function ltrPass()')),
    /setAttribute\('dir', 'auto'\)/, 'جهت از خودِ متن گرفته می‌شود')
  const align = source.slice(source.indexOf('function alignPass()'), source.indexOf('function ltrPass()'))
  assert.ok(align.includes('headerDirPass();'), 'alignPass جهتِ عنوان‌ها را می‌سنجد')
  assert.ok(align.indexOf('headerDirPass();') < align.indexOf('if (!prefs.plaintext) return;'), 'پاس عنوان‌ها پیش از شرط plaintext است')
  const ltr = source.slice(source.indexOf('function ltrPass()'), source.indexOf('function clearAlignPass()'))
  assert.doesNotMatch(ltr, /headerDirPass\(\)/, 'ltrPass دیگر جهتِ عنوان‌ها را صدا نمی‌زند')
  const clear = source.slice(source.indexOf('function clearAlignPass()'), source.indexOf('const ROWS = ['))
  assert.match(clear, /\[data-dsh-rtl-auto\]/, 'خاموش‌کردنِ راست‌به‌چپ نشانه‌های auto را پاک می‌کند')
})

test('CSS: منوهای portal مشترک در RTL با anchor راست/چپ آینه می‌شوند', () => {
  assert.match(source, /\[data-anchor-side="bottom"\]\[data-anchor-align="start"\][^{]*\{[^}]*right:\s*max\(12px,\s*anchor\(right\)\)/s, 'align=start در RTL به لبهٔ راست دکمه می‌چسبد')
  assert.match(source, /\[data-anchor-align="end"\]\[data-anchor-side="bottom"\][^{]*\{[^}]*left:\s*max\(12px,\s*anchor\(left\)\)/s, 'align=end فقط برای منوی عمودی به لبهٔ چپ دکمه می‌چسبد')
  assert.match(source, /\[data-anchor-align="end"\]\[data-anchor-side="top"\][^{]*\{[^}]*left:\s*max\(12px,\s*anchor\(left\)\)/s, 'align=end در حالتِ بالا هم اعمال می‌شود')
  assert.match(source, /\[data-anchor-side="right"\][^{]*\{[^}]*right:\s*max\(12px,\s*calc\(anchor\(left\) \+ 4px\)\)/s, 'زیرمنوی right در RTL با ۴px فاصله به سمت چپ باز می‌شود')
  assert.match(source, /\[data-anchor-side="left"\][^{]*\{[^}]*left:\s*max\(12px,\s*calc\(anchor\(right\) \+ 4px\)\)/s, 'زیرمنوی left قرینه است')
  assert.match(source, /\[data-read\] \[class\*="_gutter"\]/, 'شمارهٔ خطِ ReadBlock هم چپ‌به‌راست می‌شود')
  assert.match(source, /\.shiki,/, 'بلوکِ شیکی هم پوشش دارد')
  assert.match(source, /\[class\*="_list"\]\[class\*="_surface"\]:not\(\[data-anchor-side\]\)\s*\{[^}]*right:\s*0/s, 'منوی غیرportal پیش‌فرض به لبهٔ راست دکمه می‌چسبد')
  assert.match(source, /\[class\*="_list"\]\[class\*="_surface"\]\[class\*="_alignEnd"\]\s*\{[^}]*left:\s*0/s, 'منوی غیرportal alignEnd در RTL به لبهٔ چپ دکمه می‌چسبد')
  // نباید !important بگذاریم وگرنه @position-tryهای خود DSH نمی‌توانند منو را داخل صفحه نگه دارند
  const block = source.slice(source.indexOf('[data-anchor-side="bottom"][data-anchor-align="start"]'), source.indexOf('/* --- ۵) صفحهٔ تنظیمات'))
  assert.doesNotMatch(block, /!important/, 'قواعد منوی مشترک بدون !important هستند')
})

/** کدِ تابعِ هندسی darwinTrafficPass را از client.js برمی‌دارد و در صفحه اجرا می‌کند. */
const TRAFFIC_CODE = source.slice(source.indexOf('const TRAFFIC_SEL'), source.indexOf('    function ltrPass()'))
async function runTrafficPass(page) {
  await page.evaluate((code) => {
    const prefs = { rtl: true }
    new Function('prefs', code + '\ndarwinTrafficPass();')(prefs)
  }, TRAFFIC_CODE)
}

if (!existsSync('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')) {
  test('کروم نیست ⇒ آزمونِ رفتاری رد شد', { skip: true }, () => {})
} else {
  const { chromium } = require('playwright')

  test('کروم: جدولِ دارای کدِ درون‌خطی راست‌به‌راست می‌ماند و ستونِ # در راست است', async () => {
    const browser = await chromium.launch({ channel: 'chrome', headless: true })
    try {
      const page = await browser.newPage({ viewport: { width: 1000, height: 500 } })
      await page.setContent('<!doctype html><html lang="fa" dir="rtl" data-dsh-rtl="on" data-dsh-rtl-code="on" data-dsh-rtl-plaintext="on">' +
        '<body><table id="t"><thead><tr><th id="h1">#</th><th id="h2">اشکال</th><th id="h3">مدرک</th></tr></thead>' +
        '<tbody><tr><td>۱</td><td>قیمتِ مدل <code>opencode-go</code> نیست</td><td><code>priced=0</code></td></tr></tbody></table>' +
        '<div id="block" class="md-code-block"><pre><code>const x = 1</code></pre></div></body></html>')
      await page.addStyleTag({ content: pluginCss() })
      const info = await page.evaluate(() => {
        const cs = s => getComputedStyle(document.querySelector(s))
        return {
          table: cs('#t').direction, tableText: cs('#t').textAlign,
          codeInTable: cs('#t code').direction,
          block: cs('#block').direction, blockCode: cs('#block code').direction,
          h1: document.getElementById('h1').getBoundingClientRect().left,
          h3: document.getElementById('h3').getBoundingClientRect().left,
        }
      })
      assert.equal(info.table, 'rtl', 'جهتِ جدول باید از صفحه (راست‌به‌چپ) بیاید')
      assert.ok(['start', 'right'].includes(info.tableText), 'ترازِ جدول راست است: ' + info.tableText)
      assert.equal(info.codeInTable, 'ltr', 'کدِ درون‌خطی هنوز چپ‌به‌راست است')
      assert.equal(info.block, 'ltr', 'بلوکِ کد چپ‌به‌راست می‌ماند')
      assert.equal(info.blockCode, 'ltr')
      assert.ok(info.h1 > info.h3, 'ستونِ اول (#) در جدولِ راست‌به‌چپ سمتِ راست است')
    } finally {
      await browser.close()
    }
  })

  test('کروم: dir=auto عنوانِ انگلیسی را ltr و فارسی را rtl می‌کند', async () => {
    const browser = await chromium.launch({ channel: 'chrome', headless: true })
    try {
      const page = await browser.newPage({ viewport: { width: 1000, height: 500 } })
      await page.setContent('<!doctype html><html dir="rtl" data-dsh-rtl="on"><body><nav class="kiGsTW_crumbs">' +
        '<span class="kiGsTW_crumbSeg"><span id="en" class="kiGsTW_crumb kiGsTW_crumbCurrent" dir="auto">Remove gateway and fix model and pricing issues</span></span>' +
        '<span class="kiGsTW_crumbSeg"><span id="fa" class="dsh-nav-title" dir="auto">راست‌چین کردن دیپ سیک</span></span>' +
        '</nav></body></html>')
      const got = await page.evaluate(() => ({
        en: getComputedStyle(document.getElementById('en')).direction,
        fa: getComputedStyle(document.getElementById('fa')).direction,
      }))
      assert.equal(got.en, 'ltr', 'عنوانِ انگلیسی نباید از ته بریده شود')
      assert.equal(got.fa, 'rtl', 'عنوانِ فارسی باید راست‌به‌چپ بماند')
    } finally {
      await browser.close()
    }
  })

  test('کروم: عنوانِ تکراریِ خودِ DSH وقتی dsh-nav کنارش است پنهان می‌شود', async () => {
    const { style, compat } = navStyles()
    const browser = await chromium.launch({ channel: 'chrome', headless: true })
    try {
      const page = await browser.newPage({ viewport: { width: 1000, height: 500 } })
      await page.setContent('<div dir="rtl">' +
        '<span class="kiGsTW_crumbSeg" id="withNav"><span id="dup" class="kiGsTW_crumb kiGsTW_crumbCurrent">راست‌چین کردن دیپ سیک</span>' +
        '<div data-slot="conversation.session.header.lineage" style="display:contents"><span class="dsh-nav-root"><span id="navTitle" class="dsh-nav-title">راست‌چین کردن دیپ سیک</span></span></div></span>' +
        '<span class="kiGsTW_crumbSeg" id="alone"><span id="solo" class="kiGsTW_crumb kiGsTW_crumbCurrent">عنوانِ تنها</span></span></div>')
      await page.addStyleTag({ content: style + '\n' + compat })
      const got = await page.evaluate(() => ({
        dup: getComputedStyle(document.getElementById('dup')).display,
        navTitle: getComputedStyle(document.getElementById('navTitle')).display,
        solo: getComputedStyle(document.getElementById('solo')).display,
      }))
      assert.equal(got.dup, 'none', 'عنوانِ تکراریِ خودِ اپ پنهان است')
      assert.notEqual(got.navTitle, 'none', 'عنوانِ ردیفِ dsh-nav پیدا است')
      assert.notEqual(got.solo, 'none', 'بدونِ dsh-nav عنوانِ خودِ اپ دست‌نخورده می‌ماند')
    } finally {
      await browser.close()
    }
  })

  test('کروم: منوی انتخاب مدل در راست‌به‌چپ از لبهٔ چپِ صفحه بیرون نمی‌زند و به دکمه‌اش anchored است', async () => {
    const browser = await chromium.launch({ channel: 'chrome', headless: true })
    try {
      const page = await browser.newPage({ viewport: { width: 985, height: 739 } })
      // همان هندسهٔ منوی واقعیِ DSH 0.3.0 (ModelSelect.module.css): لبهٔ راست
      // به دکمهٔ مدل anchor است و left:12px هم دارد؛ محتوا ۴۲۰px عرض می‌خواهد.
      await page.setContent('<!doctype html><html dir="rtl" data-dsh-rtl="on"><head><style>' +
        ':root{--dsh-frame-overlay-top:12px}' +
        'body{margin:0;width:985px;height:739px;position:relative}' +
        '#trigger{position:absolute;left:180px;bottom:92px;width:230px;height:28px;anchor-name:--dsh-model-test;display:flex;align-items:center}' +
        '#menu{box-sizing:border-box;position:fixed;position-anchor:--dsh-model-test;top:max(12px,var(--dsh-frame-overlay-top,12px));left:12px;right:anchor(right);bottom:calc(anchor(top) + 8px);align-self:safe end;justify-self:safe end;margin:0;display:flex;flex-direction:column;width:fit-content;height:fit-content;min-width:min(240px,calc(100vw - 24px));max-width:min(420px,calc(100vw - 24px));max-height:min(360px,calc(100dvh - 96px));overflow:hidden;padding:4px;background:#222;color:#fff}' +
        '#long{width:420px;white-space:nowrap}' +
        '</style></head><body><button id="trigger">DeepSeek V4.1 Flash 1214 · Asari High</button>' +
        '<div id="menu" data-model-menu=""><div id="long">DeepSeek: DeepSeek V4.1 Flash 1214 · Featherless</div></div></body></html>')
      await page.addStyleTag({ content: pluginCss() })
      let got = await page.evaluate(() => {
        const r = document.getElementById('menu').getBoundingClientRect()
        const t = document.getElementById('trigger').getBoundingClientRect()
        return { left: r.left, right: r.right, width: r.width, triggerLeft: t.left, dir: getComputedStyle(document.getElementById('menu')).direction }
      })
      assert.ok(got.left >= 12 - 0.5, 'لبهٔ چپِ منو داخل صفحه است: ' + got.left)
      assert.ok(got.right <= 985 - 12, 'لبهٔ راست هم داخل صفحه است: ' + got.right)
      assert.ok(Math.abs(got.left - got.triggerLeft) <= 1, 'منو به لبهٔ چپِ دکمهٔ مدل anchored است: ' + got.left + ' در برابر ' + got.triggerLeft)
      assert.equal(got.dir, 'rtl', 'چیدمانِ داخلِ منو راست‌به‌چپ مانده')
      // پنجرهٔ پهن: دکمه در وسط؛ منو نباید به لبهٔ چپِ صفحه بچسبد
      await page.setViewportSize({ width: 2730, height: 900 })
      await page.evaluate(() => { document.body.style.width = '2730px'; document.body.style.height = '900px'; document.getElementById('trigger').style.left = '980px' })
      got = await page.evaluate(() => {
        const r = document.getElementById('menu').getBoundingClientRect()
        const t = document.getElementById('trigger').getBoundingClientRect()
        return { left: r.left, right: r.right, triggerLeft: t.left }
      })
      assert.ok(Math.abs(got.left - got.triggerLeft) <= 1, 'در پنجرهٔ پهن منو بالای دکمه‌اش می‌ماند: ' + got.left + ' در برابر ' + got.triggerLeft)
      assert.ok(got.right <= 2730 - 12, 'و از لبهٔ راستِ صفحه بیرون نمی‌زند: ' + got.right)
    } finally {
      await browser.close()
    }
  })

  test('کروم: کادرِ سؤال و جوابِ ثبت‌شده بعد از پاسخ، به لبهٔ راست می‌چسبد نه وسط صفحه', async () => {
    const browser = await chromium.launch({ channel: 'chrome', headless: true })
    try {
      const page = await browser.newPage({ viewport: { width: 985, height: 739 } })
      // هندسهٔ واقعیِ QuestionReplyView.module.css در DSH 0.3.0: ردیف flex column
      // با align-items: flex-end است (در rtl یعنی چپ) و chat-fit سقفِ ۸۲٪ به ردیف می‌دهد.
      await page.setContent('<!doctype html><html dir="rtl" data-dsh-rtl="on" data-dsh-rtl-chatfit="on"><head><style>' +
        'body{margin:0;width:985px;font:14px system-ui}' +
        '#content{box-sizing:border-box;width:937px;margin:0 24px}' +
        '[data-question-reply]{display:flex;flex-direction:column;align-items:flex-end;gap:6px}' +
        '.bubbleWidth{max-width:min(calc(var(--dsh-chat-content-width,748px)*0.702),82%);min-width:0}' +
        '.bubble{text-align:left;overflow-wrap:anywhere;background:#333;border-radius:16px;padding:12px 16px}' +
        '.actions{height:28px}' +
        '</style></head><body><div id="content" data-conversation-content><div id="qrow" class="X1_row" data-question-reply="call-1">' +
        '<div id="bubbleWidth" class="X1_bubbleWidth"><div id="bubble" class="X1_bubble">' +
        '<dl><dt>منظورت کدام «وسط صفحه» بودن است؟</dt><dd>افقی وسط صفحه است</dd></dl></div></div>' +
        '<div id="actions" class="X1_actions"><span>00:02</span></div></div></div></body></html>')
      await page.addStyleTag({ content: pluginCss() })
      const got = await page.evaluate(() => {
        const r = s => document.querySelector(s).getBoundingClientRect()
        const content = r('#content'), bubble = r('#bubble'), row = r('#qrow')
        return { contentRight: content.right, bubbleRight: bubble.right, bubbleLeft: bubble.left, rowRight: row.right, rowLeft: row.left, rowAlign: getComputedStyle(document.getElementById('qrow')).alignItems, textAlign: getComputedStyle(document.getElementById('bubble')).textAlign }
      })
      assert.ok(Math.abs(got.bubbleRight - got.contentRight) <= 1, 'کادرِ سؤال و جواب باید به لبهٔ راست چسبیده باشد: ' + got.bubbleRight + ' از ' + got.contentRight)
      assert.equal(got.textAlign, 'start', 'متنِ داخلِ حباب هم start است')
      assert.ok(['flex-start', 'flow-start'].includes(got.rowAlign), 'ردیف در راست‌به‌چپ به سمتِ راست تراز شده: ' + got.rowAlign)
      assert.ok(got.bubbleLeft > got.rowLeft + 50, 'کادر وسطِ صفحه نمانده: ' + got.bubbleLeft + '…' + got.bubbleRight)
    } finally {
      await browser.close()
    }
  })

  test('کروم: داروین‌پس هندسی فقط عنصر چسبیده به بالا-چپ را از چراغ‌ها فاصله می‌دهد', async () => {
    const browser = await chromium.launch({ channel: 'chrome', headless: true })
    try {
      const page = await browser.newPage({ viewport: { width: 985, height: 500 } })
      await page.setContent('<!doctype html><html dir="rtl" data-dsh-rtl="on" data-platform="darwin"><head><style>' +
        'body{margin:0;width:985px}header{box-sizing:border-box;width:100%;padding:10px 28px 0 20px;display:block}</style></head>' +
        '<body><header id="h" data-window-drag><span>سرصفحه</span></header></body></html>')
      await page.addStyleTag({ content: pluginCss() })
      const read = () => page.evaluate(() => getComputedStyle(document.getElementById('h')).paddingLeft)
      await runTrafficPass(page)
      assert.equal(await read(), '84px', 'سرصفحه چسبیده به چپ باید جای چراغ‌ها را خالی کند')
      await page.evaluate(() => document.documentElement.style.setProperty('--dsh-frame-leading-clearance', '160px'))
      await runTrafficPass(page)
      assert.equal(await read(), '160px', 'اگر DSH جای بیشتری بخواهد همان برنده است')
      await page.evaluate(() => { document.documentElement.style.removeProperty('--dsh-frame-leading-clearance'); document.documentElement.setAttribute('data-fullscreen', '') })
      await runTrafficPass(page)
      assert.equal(await read(), '12px', 'در تمام‌صفحه بدون چراغ‌ها فقط ۱۲px')
      // عنصری که چسبیده به لبهٔ چپ نیست، هیچ padding اضافه‌ای نمی‌گیرد
      await page.evaluate(() => { document.documentElement.removeAttribute('data-fullscreen'); document.getElementById('h').style.marginLeft = '340px'; document.getElementById('h').style.width = '600px' })
      await runTrafficPass(page)
      assert.equal(await read(), '20px', 'سرصفحهٔ وسطِ صفحه نباید فاصلهٔ الکی بگیرد')
    } finally {
      await browser.close()
    }
  })

  test('کروم: وقتی پنل کناری چپ است فقط همان پنل فاصله می‌گیرد و عنوان padding راست اضافه ندارد', async () => {
    const browser = await chromium.launch({ channel: 'chrome', headless: true })
    try {
      const page = await browser.newPage({ viewport: { width: 1325, height: 500 } })
      await page.setContent('<!doctype html><html dir="rtl" data-dsh-rtl="on" data-platform="darwin"><head><style>' +
        'body{margin:0;width:1325px}header{position:absolute;left:340px;top:0;width:900px;box-sizing:border-box;padding:10px 28px 0 20px;display:block}' +
        '.x_titleRow{padding-inline-start:160px}#col{position:absolute;left:0;top:0;width:340px}#rb{padding-left:8px}</style></head><body>' +
        '<header id="h" data-window-drag><div class="x_titleRow" id="tr">عنوان</div></header>' +
        '<div data-rightbar-col id="col"><div id="rb" data-window-drag>Timeline</div></div></body></html>')
      await page.addStyleTag({ content: pluginCss() })
      const read = () => page.evaluate(() => ({
        headerLeft: getComputedStyle(document.getElementById('h')).paddingLeft,
        titleRowRight: getComputedStyle(document.getElementById('tr')).paddingRight,
        rightbarLeft: getComputedStyle(document.getElementById('rb')).paddingLeft,
      }))
      await runTrafficPass(page)
      let r = await read()
      assert.equal(r.rightbarLeft, '84px', 'پنل کناری که چسبیده به چپ است فاصله می‌گیرد')
      assert.equal(r.headerLeft, '20px', 'سرصفحهٔ وسط صفحه فاصلهٔ اضافه نمی‌گیرد')
      assert.equal(r.titleRowRight, '0px', 'titleRow دیگر padding راست اضافه ندارد')
      // اگر پنل کناری برود و سرصفحه به لبهٔ چپ بچسبد، آن‌وقت باید فاصله بگیرد
      await page.evaluate(() => { document.getElementById('col').style.display = 'none'; document.getElementById('h').style.left = '0px'; document.getElementById('h').style.width = '1325px' })
      await runTrafficPass(page)
      r = await read()
      assert.equal(r.headerLeft, '84px', 'حالا سرصفحه چسبیده به چپ فاصله می‌گیرد و پنل پنهان دیده نمی‌شود')
      // در حالت sidebar جمع‌شده از DSH مقدار 160 می‌آید
      await page.evaluate(() => { document.documentElement.style.setProperty('--dsh-frame-leading-clearance', '160px') })
      await runTrafficPass(page)
      r = await read()
      assert.equal(r.headerLeft, '160px', 'clearance=160 در حالت جمع‌شده اعمال می‌شود')
    } finally {
      await browser.close()
    }
  })

  test('کروم: جدول ۵ ستونی در عرض کم RTL همه ستون‌ها را نشان می‌دهد و دندانه‌ها آینه‌اند', async () => {
    const browser = await chromium.launch({ channel: 'chrome', headless: true })
    try {
      const page = await browser.newPage({ viewport: { width: 900, height: 700 } })
      const rows = [
        ['۱', 'جهش بایننس، ۱۹:۰۷:۵۴ ← ۱۹:۰۲:۵۴', '← ۵,۵۴۹,۵۶,۳۶۵', '+۱.۵۷٪', '+۰.۰۸۷$ برای ده هزار واحد'],
        ['۲', 'تریگر (بیدارکننده)', '۴ bps', '۰.۰۴٪', '—'],
        ['۳', 'بیدارشدن / کوت / خطا / سالم', '۱۴ / ۹ / ۵', '—', '—'],
        ['۴', 'کوت خام ← قیمت واقعی (یا اسلیپیج)', '← ۵,۶۰۳,۵۶,۱۱۴', '+۰.۱۵٪', '+۰.۰۸۴$ برای ده هزار واحد'],
        ['۵', 'یک bps (یک صدم درصد)', '1 bps', '۰.۰۱٪', '—'],
      ]
      const table = '<div class="tableScroll _tableScroll_x"><table><thead><tr>' +
        ['#', 'مورد', 'عدد', 'درصد', 'معادل دلاری'].map(h => `<th>${h}</th>`).join('') +
        '</tr></thead><tbody>' + rows.map(r => '<tr>' + r.map(c => `<td>${c}</td>`).join('') + '</tr>').join('') +
        '</tbody></table></div>'
      await page.setContent('<!doctype html><html dir="rtl" data-dsh-rtl="on" data-dsh-rtl-plaintext="on"><head><style>' +
        'body{margin:0;background:#222;color:#eee}#col{width:600px;padding:24px;box-sizing:border-box;margin-left:100px}' +
        '.tableScroll{max-width:100%;overflow-x:auto}.tableScroll table{border-collapse:collapse;width:max-content;max-width:max-content}' +
        '.tableScroll th,.tableScroll td{padding:10px 16px;min-width:100px;max-width:320px}' +
        '.tableScroll th:first-child,.tableScroll td:first-child{padding-left:0}' +
        '.tableScroll td:last-child{padding-right:0}</style></head><body>' +
        '<div id="col" data-conversation-scroll><div class="markdown">' + table + '</div></div></body></html>')
      await page.addStyleTag({ content: pluginCss() })
      // همین قاعده‌ای که plus-pure بعد از CSS افزونه تزریق می‌کند
      await page.addStyleTag({ content: '[data-conversation-scroll] table{display:block;max-width:100%;overflow-x:auto}' })
      const r = await page.evaluate(() => {
        const wrap = document.querySelector('.tableScroll').getBoundingClientRect()
        const t = document.querySelector('.tableScroll table')
        const tr = t.getBoundingClientRect()
        const cells = [...t.querySelectorAll('tbody tr:first-child td')]
        const first = getComputedStyle(cells[0]), last = getComputedStyle(cells[cells.length - 1])
        const lastRect = cells[cells.length - 1].getBoundingClientRect()
        return {
          wrapLeft: Math.round(wrap.left), wrapRight: Math.round(wrap.right),
          tableLeft: Math.round(tr.left), tableRight: Math.round(tr.right), tableWidth: Math.round(tr.width),
          tableDisplay: getComputedStyle(t).display,
          lastLeft: Math.round(lastRect.left), lastRight: Math.round(lastRect.right),
          firstPadRight: first.paddingRight, firstPadLeft: first.paddingLeft,
          lastPadLeft: last.paddingLeft, lastPadRight: last.paddingRight,
          whiteSpace: getComputedStyle(cells[0]).whiteSpace,
          firstVert: getComputedStyle(cells[0]).borderLeftWidth,
          lastVert: getComputedStyle(cells[cells.length - 1]).borderLeftWidth,
          firstOuterRight: getComputedStyle(cells[0]).borderRightWidth,
          lastOuterLeft: getComputedStyle(cells[cells.length - 1]).borderLeftWidth,
        }
      })
      assert.equal(r.tableDisplay, 'table', 'جدول display:table واقعی می‌ماند تا ستون‌ها درست بچینند')
      assert.ok(r.tableWidth <= 552 && r.tableLeft >= r.wrapLeft && r.tableRight <= r.wrapRight,
        'جدول باید داخل عرض ۵۵۲px جا شود: ' + JSON.stringify(r))
      assert.ok(r.lastLeft >= r.wrapLeft, 'آخرین ستون (معادل دلاری) نباید از لبهٔ چپ بریده شود: ' + JSON.stringify(r))
      assert.ok(r.lastRight <= r.wrapRight, 'آخرین ستون از لبهٔ راست بیرون نزند')
      assert.equal(r.firstPadRight, '0px', 'اولین ستون (#) در RTL padding بیرونیِ راست ندارد')
      assert.equal(r.lastPadLeft, '0px', 'آخرین ستون در RTL padding بیرونیِ چپ ندارد')
      assert.equal(r.whiteSpace, 'normal', 'متن خانه‌ها می‌تواند بشکند تا ستون‌ها جا شوند')
      assert.notEqual(r.firstVert, '0px', 'بین ستون‌های جدول خط عمودی رسم می‌شود')
      assert.notEqual(r.lastVert, '0px', 'ستون آخر هم لبهٔ عمودیِ چپ را دارد')
      assert.notEqual(r.firstOuterRight, '0px', 'سمتِ راستِ ستون اول (لبهٔ اول جدول در RTL) خط عمودی دارد')
      assert.notEqual(r.lastOuterLeft, '0px', 'سمتِ چپِ ستون آخر (لبهٔ آخر جدول در RTL) خط عمودی دارد')
    } finally {
      await browser.close()
    }
  })

}
