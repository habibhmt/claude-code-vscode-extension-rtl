/**
 * dsh-system-prompt — نیمهٔ میزبان
 * =================================
 * کارِ این افزونه دو چیز است:
 *
 * ۱) هر سشن (و هر ساب‌ایجنت) یک بخشِ تازه در پرامپتِ سیستم بگیرد که متنش را
 *    خودِ کاربر در پنل می‌نویسد. ثبتِ بخش با `ctx.systemPrompt.section()` است؛
 *    متنش یک تابع است، پس هر بار که پرامپت ساخته می‌شود از حالتِ جاری خوانده
 *    می‌شود و لازم نیست اپ ری‌استارت شود.
 *
 * ۲) دو مسیرِ HTTP برای پنلِ سایدبار: خواندن (GET) و ذخیره (POST).
 *
 * نکته‌های مهم:
 * - `interpolate: false` واجب است. وگرنه اگر متنِ کاربر سهواً `{{...}}` داشته
 *   باشد، renderPrompt خطا می‌دهد و پرامپتِ همهٔ سشن‌ها می‌شکند.
 * - متنِ خالی رشتهٔ خالی برمی‌گرداند؛ renderPrompt بخش‌های خالی را دور می‌ریزد،
 *   پس با متنِ خالی پرامپت دقیقاً مثلِ قبل می‌ماند.
 * - `order` بعد از persona suffix (۱۰۲۰۰) است تا آخرین تکهٔ پرامپت باشد؛ هم
 *   برای کش بهتر است (تغییر فقط انتهای پیشوند را می‌شکند) و هم دستور دیرتر
 *   خوانده می‌شود.
 * - دادهٔ پایدار در `~/.dsh/system-prompt/state.json` است، مثلِ بقیهٔ
 *   افزونه‌های این پروفایل. نوشتن با قالبِ خالصِ sp-pure انجام می‌شود.
 */
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import {
  MAX_BYTES,
  instructionError,
  normalizeInstruction,
  parseState,
  sectionText,
  serializeState,
  stateView,
} from './sp-pure.js'

/** نامِ بسته؛ باید با package.json یکی باشد. */
export const name = '@local/dsh-system-prompt'

/** سرویسِ پرامپت واجب است: اگر نبود، نصب باید صریح خطا بدهد نه اینکه بی‌صدا هیچ نکند. */
export const inject = ['systemPrompt']

/**
 * پوشهٔ دادهٔ پایدارِ این افزونه. با متغیرِ `DSH_SYSTEM_PROMPT_DIR` می‌شود
 * جای دیگری نشانش داد (برای آزمون و برای کسی که از HOME دیگری استفاده می‌کند).
 */
export const DATA_DIR = process.env.DSH_SYSTEM_PROMPT_DIR
  ? path.resolve(process.env.DSH_SYSTEM_PROMPT_DIR)
  : path.join(os.homedir(), '.dsh', 'system-prompt')

/** فایلِ حالت. */
export const DATA_PATH = path.join(DATA_DIR, 'state.json')

/** نامِ بخشِ پرامپت. با «user:» شروع می‌شود تا مالکش معلوم باشد. */
export const SECTION_NAME = 'user:custom-instruction'

/** جای بخش: بعد از persona suffix (۱۰۲۰۰) و آخرین تکهٔ پرامپت. */
export const SECTION_ORDER = 10_300

/** مسیرِ HTTP که پنل صدا می‌زند. */
export const ROUTE = '/plugins/system-prompt/state'

/** سقفِ بدنهٔ POST: متن + کمی سرریزِ JSON. */
const BODY_LIMIT = MAX_BYTES + 4096

const LOOPBACK = /^(127\.\d+\.\d+\.\d+|localhost|\[::1\])(:\d+)?$/i

/**
 * خواندنِ حالت از دیسک. فایلِ نبود/خراب ⇒ حالتِ خالی.
 * @param {string} file - مسیرِ فایل.
 * @returns {{ text: string, updatedAt: string | null }} حالت.
 */
export function readState(file = DATA_PATH) {
  try {
    return parseState(fs.readFileSync(file, 'utf8'))
  } catch {
    return { text: '', updatedAt: null }
  }
}

/**
 * نوشتنِ حالت روی دیسک (پوشه اگر نبود ساخته می‌شود).
 * @param {{ text: string, updatedAt: string | null }} state - حالت.
 * @param {string} file - مسیرِ فایل.
 * @returns {void}
 */
export function writeState(state, file = DATA_PATH) {
  fs.mkdirSync(path.dirname(file), { recursive: true })
  fs.writeFileSync(file, serializeState(state), 'utf8')
}

/**
 * سدِ کمینه برای مسیرهای این افزونه — همان الگویِ dsh-side-panel.
 * سرورِ وبِ DSH احرازِ هویتِ سراسری ندارد؛ بی این سد هر صفحهٔ وبِ دیگری در
 * مرورگر می‌توانست به این مسیر بنویسد (DNS-rebinding / cross-site).
 * @param {object} req - درخواستِ Node.
 * @returns {string | null} علتِ رد، یا null یعنی مجاز.
 */
export function rejectReason(req) {
  const headers = (req && req.headers) || {}
  const host = typeof headers.host === 'string' ? headers.host.trim() : ''
  if (host !== '' && !LOOPBACK.test(host)) return 'host'
  if (headers['sec-fetch-site'] === 'cross-site') return 'cross-site'
  const origin = typeof headers.origin === 'string' ? headers.origin.trim() : ''
  if (origin !== '' && origin !== 'null') {
    let parsed
    try {
      parsed = new URL(origin)
    } catch {
      return 'origin'
    }
    const sameHost = host !== '' && parsed.host.toLowerCase() === host.toLowerCase()
    if (!sameHost && parsed.protocol !== 'dsh-app:' && parsed.protocol !== 'file:') return 'origin'
  }
  return null
}

/** اگر رد شد، ۴۰۳ می‌نویسد و true برمی‌گرداند. */
function refuse(req, res) {
  const reason = rejectReason(req)
  if (reason === null) return false
  sendJson(res, 403, { error: 'forbidden: ' + reason })
  return true
}

/**
 * خواندنِ بدنهٔ JSON با سقفِ بایت. بدنهٔ بزرگ/خراب ⇒ {}.
 * @param {object} req - درخواستِ Node.
 * @param {number} limit - سقفِ بایت.
 * @returns {Promise<object>} بدنه.
 */
function readJsonBody(req, limit = BODY_LIMIT) {
  return new Promise((resolve) => {
    const chunks = []
    let size = 0
    req.on('data', (chunk) => {
      size += chunk.length
      if (size > limit) {
        resolve({})
        req.destroy()
        return
      }
      chunks.push(chunk)
    })
    req.on('end', () => {
      if (chunks.length === 0) {
        resolve({})
        return
      }
      try {
        const parsed = JSON.parse(Buffer.concat(chunks).toString('utf8'))
        resolve(parsed !== null && typeof parsed === 'object' ? parsed : {})
      } catch {
        resolve({})
      }
    })
    req.on('error', () => resolve({}))
  })
}

/** پاسخِ JSON با هدرهای درست. */
function sendJson(res, status, body) {
  res.statusCode = status
  res.setHeader('content-type', 'application/json; charset=utf-8')
  res.setHeader('cache-control', 'no-store')
  res.end(JSON.stringify(body))
}

/** پیامِ کوتاهِ خطا. */
function messageOf(err) {
  return String(err && err.message ? err.message : err)
}

/**
 * نصبِ افزونه.
 * @param {import('@deepseek-ai/cordis').Context} ctx - کانتکستِ افزونه.
 * @returns {void}
 */
export function apply(ctx) {
  // حالتِ زنده: ثبتِ بخش و مسیرِ HTTP هر دو از همین شیء می‌خوانند.
  let state = readState()

  ctx.effect(() => ctx.systemPrompt.section({
    name: SECTION_NAME,
    order: SECTION_ORDER,
    // واجب: متنِ کاربر نباید متغیرِ پرامپت تفسیر شود.
    interpolate: false,
    text: () => sectionText(state.text),
  }), 'system-prompt: section')

  ctx.inject(['webServer'], (web) => {
    const server = web.webServer
    web.effect(() => server.register({
      kind: 'exact',
      path: ROUTE,
      handler: async (req, res) => {
        if (refuse(req, res)) return

        if (req.method === 'GET' || req.method === 'HEAD') {
          sendJson(res, 200, stateView(state))
          return
        }

        if (req.method !== 'POST') {
          res.setHeader('allow', 'GET, POST')
          sendJson(res, 405, { error: 'method not allowed' })
          return
        }

        if (!/^application\/json\b/i.test(String((req.headers && req.headers['content-type']) || ''))) {
          sendJson(res, 415, { error: 'content-type must be application/json' })
          return
        }

        const body = await readJsonBody(req)
        const error = instructionError(body.text)
        if (error !== null) {
          sendJson(res, 400, { error })
          return
        }

        const next = {
          text: normalizeInstruction(body.text),
          updatedAt: new Date().toISOString(),
        }
        try {
          writeState(next)
        } catch (err) {
          sendJson(res, 500, { error: 'cannot save: ' + messageOf(err) })
          return
        }
        state = next
        sendJson(res, 200, { ok: true, ...stateView(state) })
      },
    }), 'system-prompt: route')
  })
}
