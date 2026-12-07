/**
 * sp-pure — منطقِ خالصِ افزونهٔ «پرامپتِ سیستم».
 * ------------------------------------------------
 * این فایل هیچ I/O ندارد: نه فایل می‌خواند، نه شبکه. فقط متن را یک‌دست می‌کند،
 * سقفِ حجم را می‌سنجد و قالبِ فایلِ حالت را می‌سازد/می‌خواند. برای همین جدا
 * آزمون‌پذیر است (test/sp-pure.test.mjs).
 */

/** سقفِ سختِ متنِ دستور، بر حسبِ بایتِ UTF-8. */
export const MAX_BYTES = 64 * 1024

/** نسخهٔ قالبِ فایلِ حالت؛ اگر قالب عوض شود یکی بالا می‌رود. */
export const STATE_VERSION = 1

/**
 * متن را برای ذخیره و برای پرامپت یک‌دست می‌کند:
 * BOM برداشته می‌شود، پایانِ خط‌ها \\n می‌شود، فاصلهٔ ته هر خط و ته کلِ متن می‌رود،
 * و خط‌های خالیِ اولِ متن حذف می‌شوند.
 * @param {unknown} input - هر چیزی؛ غیر رشته ⇒ رشتهٔ خالی.
 * @returns {string} متنِ یک‌دست‌شده (ممکن است خالی باشد).
 */
export function normalizeInstruction(input) {
  if (typeof input !== 'string') return ''
  let text = input
  if (text.charCodeAt(0) === 0xfeff) text = text.slice(1)
  text = text.replace(/\r\n?/g, '\n')
  text = text.replace(/[ \t]+$/gm, '')
  text = text.replace(/^\n+/, '')
  text = text.replace(/^[ \t]+/, '')
  text = text.replace(/\s+$/, '')
  return text
}

/**
 * سنجشِ ورودیِ ذخیره. null یعنی سالم.
 * @param {unknown} input - متنِ آمده از پنل.
 * @returns {string | null} دلیلِ رد، یا null.
 */
export function instructionError(input) {
  if (typeof input !== 'string') return 'instruction must be a string'
  if (Buffer.byteLength(input, 'utf8') > MAX_BYTES) {
    return 'instruction is larger than ' + MAX_BYTES + ' bytes'
  }
  return null
}

/**
 * متنی که به پرامپتِ سیستم می‌رود. متنِ خالی/فقط‌فاصله باید رشتهٔ خالی بدهد،
 * چون renderPrompt بخش‌های خالی را دور می‌ریزد و پرامپت دست‌نخورده می‌ماند.
 * @param {unknown} input - متنِ ذخیره‌شده.
 * @returns {string} متنِ بخش، یا رشتهٔ خالی.
 */
export function sectionText(input) {
  const text = normalizeInstruction(input)
  return text.trim().length === 0 ? '' : text
}

/**
 * خواندنِ فایلِ حالت از رشتهٔ خام. فایلِ خراب یا نبودِ فیلد ⇒ حالتِ خالی
 * (این افزونه هیچ‌وقت به‌خاطرِ یک فایلِ بد نباید اپ را بخواباند).
 * @param {unknown} raw - محتوای خامِ فایل.
 * @returns {{ text: string, updatedAt: string | null }} حالت.
 */
export function parseState(raw) {
  let data
  try {
    data = JSON.parse(String(raw ?? ''))
  } catch {
    return { text: '', updatedAt: null }
  }
  if (data === null || typeof data !== 'object') return { text: '', updatedAt: null }
  const text = typeof data.text === 'string' ? data.text : ''
  const updatedAt = typeof data.updatedAt === 'string' ? data.updatedAt : null
  return { text, updatedAt }
}

/**
 * ساختنِ متنِ فایلِ حالت (JSONِ مرتب و پایان‌خط‌دار).
 * @param {{ text?: unknown, updatedAt?: unknown }} state - حالت.
 * @returns {string} متنِ فایل.
 */
export function serializeState(state) {
  const text = typeof state?.text === 'string' ? state.text : ''
  const updatedAt = typeof state?.updatedAt === 'string' ? state.updatedAt : null
  return JSON.stringify({ version: STATE_VERSION, text, updatedAt }, null, 2) + '\n'
}

/**
 * شکلی که پنل می‌بیند.
 * @param {{ text?: unknown, updatedAt?: unknown }} state - حالت.
 * @returns {{ text: string, active: boolean, bytes: number, maxBytes: number, updatedAt: string | null }} نمای حالت.
 */
export function stateView(state) {
  const text = typeof state?.text === 'string' ? state.text : ''
  const updatedAt = typeof state?.updatedAt === 'string' ? state.updatedAt : null
  return {
    text,
    active: sectionText(text).length > 0,
    bytes: Buffer.byteLength(text, 'utf8'),
    maxBytes: MAX_BYTES,
    updatedAt,
  }
}
