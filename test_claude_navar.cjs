// «نوارِ اطلاعات» (Habib, 16 Nov 2026 · بازنویسیِ ۲۹ Nov 2026): this chat's numbers in a small table left of the
// prompt box, above it; a click opens it big. Two halves:
//  ۱. میزبان (claude-host-hook.js __crtl_navar): توکن/پیام/تماس از رونوشتِ خودِ چت — یک تماس به‌ازای هر شناسهٔ پیام.
//     هیچ قیمتی اینجا حساب نمی‌شود: قانونِ ۴ ِ پروپوزالِ ۵۳.
//  ۲. صفحه (claude-ui-buttons.js): با شناسهٔ همین چت از میزبان می‌پرسد و همان را می‌کشد؛ صفرِ الکی نمی‌سازد.
// دو واحدِ پول جدا می‌آیند و جمع نمی‌شوند: پولِ نقدِ اوپن‌روتر و اشتراکِ اوپن‌کد (حبیب ۲۹ نوامبر ۲۰۲۶).
const fs = require('node:fs'), os = require('node:os'), path = require('node:path'), vm = require('node:vm')
const assert = require('node:assert/strict')
const out = {}

const home = fs.mkdtempSync(path.join(os.tmpdir(), 'navar-'))
const masraf = fs.mkdtempSync(path.join(os.tmpdir(), 'navar-masraf-'))
const sid = '11111111-2222-3333-4444-555555555555'
fs.mkdirSync(path.join(home, 'projects', '-x'), { recursive: true })
const tr = path.join(home, 'projects', '-x', sid + '.jsonl')
const L = (o) => JSON.stringify(o)
const u = (i, o, cr, cw) => ({ input_tokens: i, output_tokens: o, cache_read_input_tokens: cr, cache_creation_input_tokens: cw })
fs.writeFileSync(tr, [
  L({ type: 'user', cwd: '/x', message: { content: 'سلام' } }),
  L({ type: 'user', message: { content: '<command-name>/hads</command-name>' } }),
  L({ type: 'user', isMeta: true, message: { content: 'meta' } }),
  L({ type: 'assistant', message: { id: 'm1', model: 'deepseek/deepseek-v4-flash-vision-exp', usage: u(1000, 100, 0, 0), content: [] } }),
  // the same call written again for its second block: counted once
  L({ type: 'assistant', message: { id: 'm1', model: 'deepseek/deepseek-v4-flash-vision-exp', usage: u(1000, 100, 0, 0), content: [] } }),
  L({ type: 'user', message: { content: [{ type: 'tool_result', content: 'x' }] } }),
  L({ type: 'assistant', message: { id: 'm2', model: 'deepseek/deepseek-v4-flash-vision-exp', usage: u(10, 50, 2000, 0), content: [] } }),
  L({ type: 'user', message: { content: [{ type: 'text', text: 'دوباره' }] } }),
  L({ type: 'assistant', message: { id: 'm3', model: '<synthetic>', usage: u(0, 0, 0, 0), content: [] } }),
  ''].join('\n'))
fs.writeFileSync(path.join(home, 'crtl_tanzimat.json'), L({ chat: { [sid]: { model: { v: 'deepseek/deepseek-v4-flash-vision-exp@preset/mh-deepseek-v4-flash-vision-exp-deepinfra', t: 1 } } } }))

// منبعِ حقیقتِ قلابی — هر عددش با عددهای زنده اشتباه‌شدنی است
const summary = (o) => Object.assign({
  updated: new Date().toISOString(), writer: 'masraf-jam',
  today_sessions: { [sid]: { cost_list: 0.42, requests: 7, providers: ['opencode'] } },
  openrouter_cash: {
    spent_since_midnight_usd: 0.005567, today_requests: 3,
    activity: { last_date: '2026-11-28', last_day: { usd: 0.004943, requests: 5, models: { 'deepseek/deepseek-v4-flash-vision-exp': 0.004943 } } }
  },
  opencode_subscription: { today_cost_list: 2.43982, today_requests: 1763 },
  opencode: { per_model: { 'deepseek-v4.1-flash': { list_cost: 38.845683, requests: 22322 } } }
}, o || {})
const truth = path.join(masraf, 'truth-summary.json')
const life = path.join(masraf, 'chat-lifetime.json')
fs.writeFileSync(truth, L(summary()))
fs.writeFileSync(life, L({ sessions: { [sid]: 3.5 } }))

process.env.CRTL_NAVAR_HOME = home
process.env.CLAUDE_USAGE_DIR = masraf
delete process.env.CRTL_TANZIMAT
const g = { require, process, console, Buffer, setTimeout }
g.globalThis = g
vm.runInNewContext(fs.readFileSync(process.env.HOST_HOOK_JS || path.join(__dirname, 'claude-host-hook.js'), 'utf8'), g)
const N = g.__crtl_navar

function javab(kelid) { return new Promise((res) => { let r = null; N.javab(sid, kelid, (x) => { r = x }); setTimeout(() => res(r), 300) }) }
;(async () => {
  const r1 = await javab('')
  const d = r1.d
  out.host = JSON.parse(JSON.stringify({
    payam: d.payam, tamas: d.tamas, tokens: d.tokens_kol, models: d.models, ctx: d.ctx,
    usd: d.usd, emrooz: d.emrooz, kol: d.emrooz_kol
  }))
  // ۲ پیامِ آدم؛ ۲ تماس (m1 یک بار، synthetic انداخته شد) · هیچ دلاری از رونوشت حساب نمی‌شود
  assert.equal(out.host.payam, 2)
  assert.equal(out.host.tamas, 2)
  assert.equal(out.host.tokens, 3160)
  assert.deepEqual(out.host.models, [{ model: 'deepseek/deepseek-v4-flash-vision-exp', tamas: 2 }])
  assert.deepEqual(out.host.ctx, { used: 2060, max: null })
  assert.equal(out.host.usd, undefined)
  assert.equal(N.gereftan_gheymat, undefined, 'the host must not price anything any more')
  // همین چت: امروز از today_sessions، عمر از chat-lifetime
  assert.deepEqual(out.host.emrooz, { usd: 0.42, omr: 3.5, taghribi: false, tamas: 7 })
  // دو واحدِ جدا: نقد از spent_since_midnight_usd (امروز)، اشتراک از today_cost_list — نه last_day (دیروز)
  assert.equal(out.host.kol.naghdi, 0.005567, 'today’s cash must not be yesterday’s activity number')
  assert.equal(out.host.kol.ashtrak, 2.43982)
  assert.equal(out.host.kol.naghdi_tarix, '2026-11-28')
  assert.deepEqual(out.host.kol.models_naghdi, [{ model: 'deepseek/deepseek-v4-flash-vision-exp', usd: 0.004943 }])
  assert.deepEqual(out.host.kol.models_ashtrak, [{ model: 'deepseek-v4.1-flash', usd: 38.845683, tamas: 22322 }])
  assert.equal(out.host.kol.manba, 'masraf-jam')
  // nothing changed ⇒ no answer
  out.same = await javab(r1.kelid)
  assert.equal(out.same, null)
  // a new line ⇒ only the new bytes are read, and the numbers move
  fs.appendFileSync(tr, L({ type: 'assistant', message: { id: 'm4', model: 'deepseek/deepseek-v4-flash-vision-exp', usage: u(5, 5, 100, 0), content: [] } }) + '\n')
  const r2 = JSON.parse(JSON.stringify(await javab(r1.kelid)))
  out.append = { tamas: r2.d.tamas, ctx: r2.d.ctx.used }
  assert.deepEqual(out.append, { tamas: 3, ctx: 110 })

  // عددِ «کلِ امروز» که عوض شود باید نوار را به‌روز کند (باگ: در کلید نبود)
  fs.writeFileSync(truth, L(summary({ openrouter_cash: Object.assign(summary().openrouter_cash, { spent_since_midnight_usd: 0.9 }) })))
  const r3 = JSON.parse(JSON.stringify(await javab(r2.kelid)))
  out.kol_avaz = r3 && r3.d ? r3.d.emrooz_kol.naghdi : null
  assert.equal(out.kol_avaz, 0.9, 'a new cash number must reach the panel even when the chat file did not change')

  // تلهٔ ۳۰ ثانیه‌ای: با از دست رفتنِ omr، هر بازنویسیِ خلاصه فایلِ ۷۸ کیلوییِ عمرِ چت را دوباره از دیسک می‌خواند
  out.amr_pish = N.amr_chat()
  fs.writeFileSync(truth, L(summary({ updated: new Date(Date.now() + 1000).toISOString() })))
  const r4 = JSON.parse(JSON.stringify(await javab(r3.kelid)))
  out.omr_gardani = r4 && r4.d && r4.d.emrooz ? r4.d.emrooz.omr : null
  out.amr_pas = N.amr_chat()
  assert.equal(out.omr_gardani, 3.5)
  assert.deepEqual([out.amr_pish, out.amr_pas], [1, 1], 'a summary rewrite must not re-read chat-lifetime.json')

  /* ---------------- 2. page ---------------- */
  const { chromium } = require('playwright')
  const script = fs.readFileSync(process.env.BUTTONS_JS || path.join(__dirname, 'claude-ui-buttons.js'), 'utf8')
  const page = `<!doctype html><html dir="rtl"><head><meta charset="utf-8"></head><body style="margin:0;width:900px;height:600px">
<div aria-label="Message input" contenteditable="true" style="position:fixed;bottom:10px;left:200px;width:600px;height:60px"></div>
<script>window.__sent=[];window.acquireVsCodeApi=function(){return{postMessage:function(m){window.__sent.push(m)},getState:function(){return{sessionID:'${sid}'}},setState:function(){}}}</script></body></html>`
  const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true })
  try {
    const p = await (await browser.newContext({ viewport: { width: 900, height: 600 } })).newPage()
    await p.route('http://t.local/', (r) => r.fulfill({ contentType: 'text/html', body: page }))
    await p.goto('http://t.local/')
    await p.addScriptTag({ content: script })
    await p.evaluate(() => window.acquireVsCodeApi()) // the app takes the handle
    await p.waitForFunction(() => window.__sent.some((m) => m.type === 'crtl-navar'), null, { timeout: 6000 })
    out.asked = await p.evaluate(() => window.__sent.filter((m) => m.type === 'crtl-navar')[0])
    assert.deepEqual(out.asked, { type: 'crtl-navar', sid, kelid: '' })
    // before an answer: «reading», not zeros
    out.wait = await p.evaluate(() => document.getElementById('crtl-navar').textContent)
    assert.equal(out.wait, 'در حالِ خواندن…')
    await p.evaluate((r) => window.postMessage(r, '*'), r2)
    await p.waitForTimeout(300)
    out.small = await p.evaluate(() => { const b = document.getElementById('crtl-navar'), r = b.getBoundingClientRect()
      return { heads: [...b.querySelectorAll('th')].map((x) => x.textContent).join(' '), vals: [...b.querySelectorAll('td')].map((x) => x.textContent).join(' | '),
        clear: r.right < document.querySelector('[aria-label="Message input"]').getBoundingClientRect().left || r.bottom < document.querySelector('[aria-label="Message input"]').getBoundingClientRect().top,
        left: r.left < 20, lines: getComputedStyle(b.querySelector('td')).borderTopStyle, zero: /\$۰٫۰۰(?![۰-۹])/.test(b.textContent) } })
    assert.equal(out.small.heads, 'هزینهٔ این چت هزینهٔ امروزِ این چت پولِ نقدِ اوپن‌روتر اشتراکِ اوپن‌کد توکن پیام کانتکست')
    // ≈$۳٫۵۰ (عمرِ چت) · ≈$۰٫۴۲۰ (امروزِ این چت) · ≈$۰٫۰۰۵۶ (نقد، نه صفر) · ≈$۲٫۴۴ (اشتراک) · ۳٫۳k · ۲ · ۱۱۰
    assert.match(out.small.vals, /^≈\$۳٫۵۰ \| ≈\$۰٫۴۲۰ \| ≈\$۰٫۰۰۵۶ \| ≈\$۲٫۴۴ \| ۳٫۳k \| ۲ \| ۱۱۰$/)
    assert.deepEqual({ clear: out.small.clear, left: out.small.left, lines: out.small.lines, zero: out.small.zero }, { clear: true, left: true, lines: 'solid', zero: false })
    // a narrow panel: the prompt box starts at the left edge ⇒ the table goes above it, never over it
    await p.evaluate(() => { document.querySelector('[aria-label="Message input"]').style.left = '30px'; window.__crtl_navar_keshidan() })
    out.narrow = await p.evaluate(() => document.getElementById('crtl-navar').getBoundingClientRect().bottom <= document.querySelector('[aria-label="Message input"]').getBoundingClientRect().top)
    assert.equal(out.narrow, true)
    await p.evaluate(() => { document.querySelector('[aria-label="Message input"]').style.left = '200px'; window.__crtl_navar_keshidan() })
    // a click opens it big: both units by model, the source, and how fresh the number is
    const box = await p.evaluate(() => { const r = document.getElementById('crtl-navar').getBoundingClientRect(); return [r.left + 5, r.top + 5] })
    await p.mouse.click(box[0], box[1]); await p.waitForTimeout(300)
    out.big = await p.evaluate(() => { const b = document.getElementById('crtl-navar'); return { big: b.classList.contains('crtl-amar-bozorg'), manba: b.textContent.includes('masraf-jam'), payam: b.textContent.includes('پیامِ تو'), taze: /ثانیه پیش|دقیقه پیش/.test(b.textContent), naghdi: b.textContent.includes('پولِ نقدِ اوپن‌روتر — 2026-11-28'), ashtrak: b.textContent.includes('اشتراکِ اوپن‌کد — این ماه'), inside: b.getBoundingClientRect().bottom <= innerHeight } })
    assert.deepEqual(out.big, { big: true, manba: true, payam: true, taze: true, naghdi: true, ashtrak: true, inside: true })
    await p.mouse.click(850, 50); await p.waitForTimeout(300)
    out.back = await p.evaluate(() => !document.getElementById('crtl-navar').classList.contains('crtl-amar-bozorg'))
    assert.equal(out.back, true)
    // another chat's answer is ignored
    await p.evaluate((r) => window.postMessage(Object.assign({}, r, { sid: '99999999-2222-3333-4444-555555555555', d: Object.assign({}, r.d, { payam: 77 }) }), '*'), r2)
    await p.waitForTimeout(300)
    out.other = await p.evaluate(() => document.getElementById('crtl-navar').textContent.includes('۷۷'))
    assert.equal(out.other, false)
    // a question window open ⇒ hidden, like the «تماس‌ها» table
    await p.evaluate(() => { const q = document.createElement('div'); q.className = 'questionsContainer_x'; document.body.appendChild(q) })
    out.question = await p.evaluate(() => getComputedStyle(document.getElementById('crtl-navar')).display)
    assert.equal(out.question, 'none')
  } finally { await browser.close() }
  fs.rmSync(home, { recursive: true, force: true })
  fs.rmSync(masraf, { recursive: true, force: true })
  console.log(JSON.stringify(out, null, 1))
  console.log('navar: all green')
})().catch((e) => { console.error(e); process.exit(1) })
