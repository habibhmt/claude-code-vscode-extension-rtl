/**
 * dsh-system-prompt — نیمهٔ کلاینت (مرورگر)
 * ==========================================
 * دو چیز در رابطِ کاربری اضافه می‌کند:
 *
 * ۱) یک آیکن در ردیفِ آیکن‌های سایدبار (`sidebar.panellist`) با id «system-prompt».
 *    خودِ سایدبار می‌گوید «هر id در این فهرست به همان صفحه در main وصل است»،
 *    پس کلیکِ آیکن صفحه‌ای را در ستونِ وسط باز می‌کند.
 *
 * ۲) همان صفحه در `main` با کلیدِ «system-prompt»: یک کادرِ متن که متنِ دستور
 *    را نشان می‌دهد و دکمهٔ ذخیره آن را به نیمهٔ میزبان می‌فرستد.
 *
 * همهٔ متنِ رابط از سرویسِ locale می‌آید (fa/en)؛ اگر سرویس نبود، انگلیسی.
 * ارسال به مسیرِ /plugins/system-prompt/state با same-origin است؛ هیچ کلیدی
 * به مرورگر نمی‌رود.
 */
window.__ModuleLoader__.load({
  id: '@local/dsh-system-prompt',
  factory(require) {
    const React = require('react')
    const h = React.createElement

    const NS = 'system-prompt'
    const PANEL_ID = 'system-prompt'
    const ENDPOINT = '/plugins/system-prompt/state'
    const FALLBACK_MAX_BYTES = 64 * 1024

    const EN = {
      title: 'System prompt',
      subtitle: 'This text is added to the system prompt of every session, including subagents. It takes effect from the next model turn.',
      placeholder: 'Write the instruction you want every session to follow…',
      save: 'Save',
      saving: 'Saving…',
      saved: 'Saved',
      back: 'Back to chat',
      loading: 'Loading…',
      dirty: 'Unsaved changes',
      empty: 'Empty — no instruction is added.',
      active: 'Active',
      inactive: 'Inactive',
      size: 'Size',
      updated: 'Last saved',
      loadFailed: 'Could not load the saved text',
      saveFailed: 'Could not save',
      tooBig: 'The text is larger than the limit',
      retry: 'Retry',
      emptyHint: 'With an empty text, the system prompt stays exactly as it was.',
      shortcut: 'Ctrl/Cmd + Enter saves',
      panel: 'System prompt',
    }

    const FA = {
      title: 'پرامپت سیستم',
      subtitle: 'این متن به پرامپت سیستم همه سشنها اضافه میشود، از جمله سابایجنتها. از نوبت بعدی مدل اثر میکند.',
      placeholder: 'دستوری که میخواهی همه سشنها رعایت کنند را اینجا بنویس…',
      save: 'ذخیره',
      saving: 'در حال ذخیره…',
      saved: 'ذخیره شد',
      back: 'بازگشت به چت',
      loading: 'در حال خواندن…',
      dirty: 'تغییر ذخیرهنشده',
      empty: 'خالی — هیچ دستوری اضافه نمیشود.',
      active: 'فعال',
      inactive: 'غیرفعال',
      size: 'حجم',
      updated: 'آخرین ذخیره',
      loadFailed: 'متنِ ذخیرهشده خوانده نشد',
      saveFailed: 'ذخیره نشد',
      tooBig: 'متن از سقف بزرگتر است',
      retry: 'تلاش دوباره',
      emptyHint: 'با متن خالی، پرامپت سیستم دقیقاً مثل قبل میماند.',
      shortcut: 'Ctrl/Cmd + Enter ذخیره میکند',
      panel: 'پرامپت سیستم',
    }

    const DICTS = { en: EN, fa: FA }

    const CSS = `
.sp-page{display:flex;flex-direction:column;width:100%;height:100%;min-height:100%;box-sizing:border-box;background:var(--dsw-alias-bg-base);color:var(--dsw-alias-label-primary);direction:rtl;text-align:right}
.sp-head{display:flex;align-items:flex-start;gap:12px;padding:20px 24px 14px;border-bottom:1px solid var(--dsw-alias-border-l1);flex:none}
.sp-heading{flex:1;min-width:0}
.sp-title{font-size:16px;font-weight:600;margin:0;line-height:1.5}
.sp-sub{margin:6px 0 0;font-size:12px;line-height:1.8;color:var(--dsw-alias-label-secondary)}
.sp-body{flex:1;min-height:0;display:flex;flex-direction:column;gap:10px;padding:16px 24px 22px;overflow:auto}
.sp-editor{width:100%;flex:1;min-height:280px;box-sizing:border-box;padding:12px 14px;border-radius:10px;border:1px solid var(--dsw-alias-border-l2);background:var(--dsw-alias-bg-layer-1);color:var(--dsw-alias-label-primary);font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:13px;line-height:1.9;resize:vertical;outline:none}
.sp-editor:focus{border-color:var(--dsw-alias-brand-primary)}
.sp-editor::placeholder{color:var(--dsw-alias-label-secondary)}
.sp-foot{display:flex;align-items:center;gap:10px;flex-wrap:wrap;flex:none}
.sp-meta{font-size:12px;line-height:1.6;color:var(--dsw-alias-label-secondary)}
.sp-badge{display:inline-flex;align-items:center;gap:5px;padding:2px 8px;border-radius:999px;border:1px solid var(--dsw-alias-border-l1);font-size:11px;line-height:1.8;color:var(--dsw-alias-label-secondary)}
.sp-dot{width:6px;height:6px;border-radius:50%;background:var(--dsw-alias-state-idle-primary);display:inline-block}
.sp-dot-on{background:var(--dsw-alias-state-success-primary)}
.sp-grow{flex:1}
.sp-btn{appearance:none;border:1px solid var(--dsw-alias-border-l2);background:var(--dsw-alias-bg-layer-1);color:var(--dsw-alias-label-primary);border-radius:8px;padding:7px 14px;font-size:13px;line-height:1.4;cursor:pointer;font-family:inherit}
.sp-btn:hover:not(:disabled){border-color:var(--dsw-alias-brand-primary)}
.sp-btn:disabled{opacity:.55;cursor:default}
.sp-btn-primary{background:var(--dsw-alias-brand-primary);border-color:var(--dsw-alias-brand-primary);color:var(--dsw-alias-bg-base);font-weight:600}
.sp-note{font-size:12px;line-height:1.7;color:var(--dsw-alias-label-secondary);margin:0}
.sp-err{color:var(--dsw-alias-state-error-primary)}
.sp-ok{color:var(--dsw-alias-state-success-primary)}
`

    /** سرویسِ locale اگر بود. */
    function localeOf(ctx) {
      try {
        if (ctx && typeof ctx.get === 'function') return ctx.get('locale')
        return ctx ? ctx.locale : undefined
      } catch {
        return undefined
      }
    }

    /** مترجمِ کلیدها؛ اگر سرویسِ locale نبود، انگلیسی. */
    function translator(locale) {
      if (locale && typeof locale.bind === 'function') {
        try {
          return locale.bind(NS)
        } catch {
          /* بدنهٔ locale خراب ⇒ انگلیسی */
        }
      }
      return (key) => (Object.hasOwn(EN, key) ? EN[key] : key)
    }

    /** با هر تغییرِ زبان یک بار دوباره رندر کن. */
    function useLocaleTick(locale) {
      const [, setTick] = React.useState(0)
      React.useEffect(() => {
        if (!locale || typeof locale.subscribe !== 'function') return undefined
        return locale.subscribe(() => setTick((value) => value + 1))
      }, [locale])
    }

    /** حجمِ بایتِ UTF-8؛ همان معیارِ نیمهٔ میزبان. */
    function byteSize(text) {
      try {
        return new TextEncoder().encode(String(text)).length
      } catch {
        return String(text).length
      }
    }

    /** «۱۲٬۳۴۵» با جداکنندهٔ هزارگانِ فارسی. */
    function groupNumber(value) {
      try {
        return new Intl.NumberFormat('fa-IR').format(value)
      } catch {
        return String(value)
      }
    }

    /** «۱۴:۰۵» از ISO. */
    function clockOf(iso, locale) {
      if (typeof iso !== 'string' || iso === '') return ''
      try {
        const date = new Date(iso)
        if (Number.isNaN(date.getTime())) return ''
        return new Intl.DateTimeFormat(locale === 'fa' ? 'fa-IR' : undefined, {
          hour: '2-digit', minute: '2-digit',
        }).format(date)
      } catch {
        return ''
      }
    }

    async function readState() {
      const res = await fetch(ENDPOINT, { credentials: 'same-origin', cache: 'no-store' })
      const body = await res.json().catch(() => ({}))
      if (!res.ok) throw new Error(body && body.error ? body.error : 'HTTP ' + res.status)
      return body
    }

    async function writeState(text) {
      const res = await fetch(ENDPOINT, {
        method: 'POST',
        credentials: 'same-origin',
        cache: 'no-store',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ text }),
      })
      const body = await res.json().catch(() => ({}))
      if (!res.ok) throw new Error(body && body.error ? body.error : 'HTTP ' + res.status)
      return body
    }

    /** آیکنِ ردیفِ سایدبار. props: { size, active }. */
    function PanelIcon(props) {
      const size = props && typeof props.size === 'number' ? props.size : 16
      return h('svg', {
        viewBox: '0 0 24 24',
        width: size,
        height: size,
        fill: 'none',
        stroke: 'currentColor',
        strokeWidth: 1.7,
        strokeLinecap: 'round',
        strokeLinejoin: 'round',
        'aria-hidden': 'true',
        style: { display: 'block', opacity: props && props.active ? 1 : 0.75 },
      },
      h('rect', { x: 3, y: 4, width: 18, height: 16, rx: 3 }),
      h('polyline', { points: '7.5 9.5 10.5 12 7.5 14.5' }),
      h('line', { x1: 13, y1: 14.5, x2: 17, y2: 14.5 }))
    }

    /** صفحهٔ اصلیِ پنل. */
    function PanelPage(props) {
      const ctx = props.ctx
      const locale = localeOf(ctx)
      useLocaleTick(locale)
      const t = translator(locale)
      const activeLocale = (function () {
        try {
          const snapshot = locale && typeof locale.getLocale === 'function' ? locale.getLocale() : null
          return snapshot && typeof snapshot.active === 'string' ? snapshot.active : 'en'
        } catch {
          return 'en'
        }
      })()

      const [status, setStatus] = React.useState('loading') // loading | ready | error
      const [text, setText] = React.useState('')
      const [saved, setSaved] = React.useState('')
      const [maxBytes, setMaxBytes] = React.useState(FALLBACK_MAX_BYTES)
      const [updatedAt, setUpdatedAt] = React.useState(null)
      const [busy, setBusy] = React.useState(false)
      const [message, setMessage] = React.useState(null) // { kind: 'ok' | 'err', text }
      const editorRef = React.useRef(null)

      const dirty = text !== saved
      const bytes = byteSize(text)
      const tooBig = bytes > maxBytes
      const isActive = saved.trim().length > 0

      const load = React.useCallback(async () => {
        setStatus('loading')
        setMessage(null)
        try {
          const state = await readState()
          const serverText = typeof state.text === 'string' ? state.text : ''
          setText(serverText)
          setSaved(serverText)
          setUpdatedAt(typeof state.updatedAt === 'string' ? state.updatedAt : null)
          if (typeof state.maxBytes === 'number' && state.maxBytes > 0) setMaxBytes(state.maxBytes)
          setStatus('ready')
        } catch (err) {
          setStatus('error')
          setMessage({ kind: 'err', text: t('loadFailed') + ': ' + String(err && err.message ? err.message : err) })
        }
      }, [t])

      React.useEffect(() => {
        load()
        // فقط یک بار در mount؛ اگر t عوض شود لازم نیست دوباره بخوانیم.
        // eslint-disable-next-line react-hooks/exhaustive-deps
      }, [])

      const save = React.useCallback(async () => {
        if (busy || tooBig) return
        setBusy(true)
        setMessage(null)
        try {
          const state = await writeState(text)
          const serverText = typeof state.text === 'string' ? state.text : text
          setText(serverText)
          setSaved(serverText)
          setUpdatedAt(typeof state.updatedAt === 'string' ? state.updatedAt : new Date().toISOString())
          if (typeof state.maxBytes === 'number' && state.maxBytes > 0) setMaxBytes(state.maxBytes)
          setStatus('ready')
          setMessage({ kind: 'ok', text: t('saved') })
        } catch (err) {
          setMessage({ kind: 'err', text: t('saveFailed') + ': ' + String(err && err.message ? err.message : err) })
        } finally {
          setBusy(false)
        }
      }, [busy, tooBig, text, t])

      const back = React.useCallback(() => {
        try {
          if (ctx && ctx.layout && typeof ctx.layout.selectPanel === 'function') ctx.layout.selectPanel(null)
        } catch (err) {
          console.warn('system-prompt: back to chat', err)
        }
      }, [ctx])

      const onKeyDown = (event) => {
        if ((event.metaKey || event.ctrlKey) && event.key === 'Enter') {
          event.preventDefault()
          save()
        }
      }

      const clampedBytes = Math.min(bytes, maxBytes)
      const percent = maxBytes > 0 ? Math.round((clampedBytes / maxBytes) * 100) : 0
      const meta = []
      if (status === 'ready') {
        meta.push(isActive ? t('active') : t('inactive'))
      }
      meta.push(t('size') + ': ' + groupNumber(bytes) + ' / ' + groupNumber(maxBytes) + ' (' + percent + '%)')
      if (updatedAt) meta.push(t('updated') + ': ' + clockOf(updatedAt, activeLocale))

      return h(React.Fragment, null,
        h('style', { dangerouslySetInnerHTML: { __html: CSS } }),
        h('div', { className: 'sp-page', 'data-system-prompt': 'page' },
          h('div', { className: 'sp-head' },
            h('div', { className: 'sp-heading' },
              h('h2', { className: 'sp-title' }, t('title')),
              h('p', { className: 'sp-sub' }, t('subtitle'))),
            h('button', {
              type: 'button',
              className: 'sp-btn',
              onClick: back,
              title: t('back'),
            }, t('back'))),
          h('div', { className: 'sp-body' },
            status === 'loading' && h('p', { className: 'sp-note' }, t('loading')),
            status === 'error' && h('p', { className: 'sp-note sp-err' },
              message ? message.text : t('loadFailed') + ' ',
              h('button', { type: 'button', className: 'sp-btn', style: { marginInlineStart: 8 }, onClick: load }, t('retry'))),
            status === 'ready' && h('textarea', {
              ref: editorRef,
              className: 'sp-editor',
              value: text,
              dir: 'auto',
              spellCheck: false,
              placeholder: t('placeholder'),
              'aria-label': t('title'),
              onChange: (event) => setText(event.target.value),
              onKeyDown,
            }),
            h('div', { className: 'sp-foot' },
              h('span', { className: 'sp-badge', 'data-system-prompt': 'status' },
                h('span', { className: 'sp-dot' + (isActive ? ' sp-dot-on' : '') }),
                h('span', null, meta.join(' · '))),
              dirty && status === 'ready' && h('span', { className: 'sp-badge' }, t('dirty')),
              h('span', { className: 'sp-grow' }),
              message && h('span', {
                className: 'sp-note ' + (message.kind === 'ok' ? 'sp-ok' : 'sp-err'),
                role: 'status',
              }, message.text),
              h('button', {
                type: 'button',
                className: 'sp-btn sp-btn-primary',
                disabled: busy || !dirty || tooBig || status !== 'ready',
                onClick: save,
              }, busy ? t('saving') : t('save'))),
            tooBig && h('p', { className: 'sp-note sp-err' }, t('tooBig')),
            h('p', { className: 'sp-note' },
              (saved.trim().length === 0 ? t('empty') + ' ' : '') + t('emptyHint') + ' · ' + t('shortcut')))))
    }

    return {
      name: '@local/dsh-system-prompt',
      // بی inject، cordis سرویس‌ها را به apply نمی‌دهد ⇒ ctx.slots تعریف‌نشده.
      inject: ['slots', 'layout'],
      apply(ctx) {
        const warn = (what, err) => console.warn('system-prompt: ' + what, err)

        // هر ثبت در try خودش: یک ثبتِ ترکیبی با try مشترک باعث می‌شد وقتی یکی
        // خطا بدهد هر دو ثبت نشوند و آیکن اصلاً در سایدبار نیاید.
        const SIDEBAR_LABEL = 'پرامپت سیستم'

        try {
          // ردیفِ سایدبار: id + برچسب + آیکن. id باید عیناً با key در `main`
          // یکی باشد تا کلیک آیکن همان صفحه را باز کند.
          ctx.slots.inject('sidebar.panellist', () => ctx.slots.register({
            name: 'sidebar.panellist',
            id: PANEL_ID,
            order: 32,
            label: SIDEBAR_LABEL,
          }, PanelIcon))
        } catch (err) {
          warn('sidebar icon', err)
        }

        try {
          ctx.slots.inject('main', () => ctx.slots.register({
            name: 'main',
            key: PANEL_ID,
          }, (props) => h(PanelPage, { ...props, ctx })))
        } catch (err) {
          warn('main panel', err)
        }
      },
    }
  },
})
