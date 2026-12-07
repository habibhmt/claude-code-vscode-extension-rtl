/**
 * آزمونِ سیم‌کشیِ نیمهٔ میزبان: بدونِ اپ، با کانتکستِ تقلبی.
 * ثابت می‌کند apply() بخشِ پرامپت را با مشخصاتِ درست ثبت می‌کند و مسیرِ HTTP
 * (خواندن/ذخیره/ردِ درخواستِ بد) واقعاً کار می‌کند.
 */
import { test } from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { EventEmitter } from 'node:events'

// باید پیش از import تنظیم شود: DATA_DIR در زمانِ بار شدنِ ماژول خوانده می‌شود.
const dataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'dsh-sp-wiring-'))
process.env.DSH_SYSTEM_PROMPT_DIR = dataDir

const mod = await import('../index.js')

const ROUTE = mod.ROUTE
const SECTION = {
  name: mod.SECTION_NAME,
  order: mod.SECTION_ORDER,
}

/** کانتکستِ تقلبیِ کوردیس: systemPrompt و effect روی خودِ ctx، webServer با inject. */
function makeHost() {
  const sections = []
  const routes = new Map()
  const disposers = []
  const ctx = {
    systemPrompt: {
      section(section) {
        sections.push(section)
        return () => {}
      },
    },
    effect(fn) {
      const disposer = fn()
      disposers.push(disposer)
      return disposer
    },
    inject(names, callback) {
      const svc = {
        effect(fn) {
          const disposer = fn()
          disposers.push(disposer)
          return disposer
        },
      }
      for (const name of names) {
        if (name === 'webServer') {
          svc.webServer = {
            register(route) {
              routes.set(route.path, route)
              return () => {}
            },
          }
        }
      }
      callback(svc)
    },
  }
  return { ctx, sections, routes, disposers }
}

function fakeRequest(method, { headers = {}, body = '' } = {}) {
  const req = new EventEmitter()
  req.method = method
  req.headers = headers
  req.url = ROUTE
  req.destroy = () => {}
  setImmediate(() => {
    if (body !== '') req.emit('data', Buffer.from(body, 'utf8'))
    req.emit('end')
  })
  return req
}

function fakeResponse() {
  return {
    statusCode: 200,
    headers: {},
    body: '',
    setHeader(name, value) {
      this.headers[name.toLowerCase()] = value
    },
    end(chunk) {
      this.body = chunk === undefined ? '' : String(chunk)
    },
  }
}

/** یک درخواستِ کامل به مسیرِ افزونه. */
async function call(route, method, { headers = {}, body = '' } = {}) {
  const res = fakeResponse()
  await route.handler(fakeRequest(method, { headers, body }), res)
  let json = null
  try {
    json = JSON.parse(res.body)
  } catch {
    json = null
  }
  return { status: res.statusCode, json, raw: res.body, headers: res.headers }
}

const LOOPBACK_HEADERS = { host: '127.0.0.1:61690', 'content-type': 'application/json' }

test('apply: یک بخشِ پرامپت با نام/جا/بی‌متغیر ثبت می‌کند', () => {
  const host = makeHost()
  mod.apply(host.ctx)
  assert.equal(host.sections.length, 1)
  const section = host.sections[0]
  assert.equal(section.name, SECTION.name)
  assert.equal(section.order, SECTION.order)
  assert.equal(section.interpolate, false, 'متنِ کاربر نباید متغیر تفسیر شود')
  assert.equal(typeof section.text, 'function')
  assert.equal(section.text({}), '', 'با فایلِ خالی، بخش خالی است')
  assert.equal(host.routes.has(ROUTE), true, 'مسیرِ HTTP ثبت شد')
})

test('GET: حالتِ خالی و ۲۰۰', async () => {
  const host = makeHost()
  mod.apply(host.ctx)
  const answer = await call(host.routes.get(ROUTE), 'GET', { headers: { host: '127.0.0.1' } })
  assert.equal(answer.status, 200)
  assert.equal(answer.json.text, '')
  assert.equal(answer.json.active, false)
  assert.equal(answer.headers['cache-control'], 'no-store')
})

test('POST: ذخیره روی دیسک و اثرِ فوری روی متنِ بخش', async () => {
  const host = makeHost()
  mod.apply(host.ctx)
  const route = host.routes.get(ROUTE)
  const answer = await call(route, 'POST', {
    headers: LOOPBACK_HEADERS,
    body: JSON.stringify({ text: '\uFEFF\r\n  دستورِ آزمون  \r\n' }),
  })
  assert.equal(answer.status, 200)
  assert.equal(answer.json.ok, true)
  assert.equal(answer.json.text, 'دستورِ آزمون', 'متن یک‌دست شد')
  assert.equal(answer.json.active, true)

  const file = path.join(dataDir, 'state.json')
  assert.equal(fs.existsSync(file), true)
  assert.equal(mod.readState(file).text, 'دستورِ آزمون')

  // همان بخشِ ثبت‌شده، حالا متنِ تازه را می‌دهد (بی ری‌استارت).
  assert.equal(host.sections[0].text({}), 'دستورِ آزمون')

  // و GET هم همان را نشان می‌دهد.
  const after = await call(route, 'GET', { headers: { host: '127.0.0.1' } })
  assert.equal(after.json.text, 'دستورِ آزمون')
})

test('POST: متنِ فقط فاصله ⇒ بخش خالی می‌شود', async () => {
  const host = makeHost()
  mod.apply(host.ctx)
  const route = host.routes.get(ROUTE)
  await call(route, 'POST', { headers: LOOPBACK_HEADERS, body: JSON.stringify({ text: '   \n\t\n' }) })
  assert.equal(host.sections[0].text({}), '')
})

test('سدِ امنیتی: هاستِ غیرِ loopback و cross-site رد می‌شوند', async () => {
  const host = makeHost()
  mod.apply(host.ctx)
  const route = host.routes.get(ROUTE)

  const badHost = await call(route, 'POST', {
    headers: { host: 'evil.example.com', 'content-type': 'application/json' },
    body: JSON.stringify({ text: 'x' }),
  })
  assert.equal(badHost.status, 403)

  const crossSite = await call(route, 'GET', { headers: { host: '127.0.0.1', 'sec-fetch-site': 'cross-site' } })
  assert.equal(crossSite.status, 403)

  const foreignOrigin = await call(route, 'GET', { headers: { host: '127.0.0.1', origin: 'https://evil.example.com' } })
  assert.equal(foreignOrigin.status, 403)

  // هیچ کدام نباید چیزی روی دیسک نوشته باشند.
  assert.equal(host.sections[0].text({}), '')
})

test('پروتکل: متدِ دیگر ۴۰۵، بدنهٔ غیر JSON ۴۱۵، بدنهٔ بد ۴۰۰', async () => {
  const host = makeHost()
  mod.apply(host.ctx)
  const route = host.routes.get(ROUTE)

  const put = await call(route, 'PUT', { headers: { host: '127.0.0.1' }, body: JSON.stringify({ text: 'x' }) })
  assert.equal(put.status, 405)
  assert.equal(put.headers.allow, 'GET, POST')

  const textPlain = await call(route, 'POST', {
    headers: { host: '127.0.0.1', 'content-type': 'application/x-www-form-urlencoded' },
    body: 'text=x',
  })
  assert.equal(textPlain.status, 415)

  const noText = await call(route, 'POST', { headers: LOOPBACK_HEADERS, body: JSON.stringify({ nope: 1 }) })
  assert.equal(noText.status, 400)
  assert.match(noText.json.error, /string/)
})

test('POST: متنِ بزرگ‌تر از سقف ۴۰۰ می‌گیرد', async () => {
  const host = makeHost()
  mod.apply(host.ctx)
  const route = host.routes.get(ROUTE)
  const big = 'a'.repeat(64 * 1024 + 1)
  const answer = await call(route, 'POST', { headers: LOOPBACK_HEADERS, body: JSON.stringify({ text: big }) })
  assert.equal(answer.status, 400)
  assert.match(answer.json.error, /larger than/)
})

// ——— قراردادِ ثبتِ کلاینت ———
// درسِ واقعی: یک ثبتِ ترکیبیِ [panellist, main] با try مشترک باعث شد
// هیچ‌کدام ثبت نشوند و آیکن در سایدبار دیده نشود.
test('کلاینت: آیکن و صفحه در دو ثبتِ جدا، با id/key یکی و برچسبِ فارسی', async () => {
  const fs2 = await import('node:fs')
  const here = new URL('.', import.meta.url).pathname
  const source = fs2.readFileSync(path.join(here, '..', 'client.js'), 'utf8')

  const iconAt = source.indexOf("ctx.slots.inject('sidebar.panellist'")
  const mainAt = source.indexOf("ctx.slots.inject('main'")
  assert.ok(iconAt > 0, 'ثبتِ آیکن با injectِ تک‌کلیدیِ sidebar.panellist')
  assert.ok(mainAt > iconAt, 'ثبتِ صفحه بعد از آیکن، جدا')
  assert.equal(source.includes("ctx.slots.inject(['sidebar.panellist', 'main']"), false,
    'ثبتِ ترکیبی (منشأِ نبودِ آیکن) برنگشته')

  const iconBlock = source.slice(iconAt, mainAt)
  assert.match(iconBlock, /id: PANEL_ID/, 'آیکن id خودش را دارد')
  assert.match(iconBlock, /label: SIDEBAR_LABEL/, 'برچسب کنارِ آیکن است')
  assert.match(source, /const SIDEBAR_LABEL = 'پرامپت سیستم'/, 'برچسبِ فارسی خوانا')

  const mainBlock = source.slice(mainAt)
  assert.match(mainBlock, /key: PANEL_ID/, 'کلیدِ صفحه با id آیکن یکی است')
})
