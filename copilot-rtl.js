/* پچِ راست‌چین و دکمه‌های نوار برای پنلِ چتِ کپایلوت در وی‌اس‌کد.
   فهرستِ دکمه‌ها از dokme_ha.json (نسخهٔ ۲) است؛ دکمهٔ بی‌متن (focus، منوی خودِ کلود) نیست.
   کلیک متن را در خطِ تازهٔ کادر می‌گذارد و نمی‌فرستد — فرستادن در کپایلوت یعنی شروعِ کارِ ایجنت. */
(function () {
  var DOKME_HA_COPILOT = [
    {
      "label": "reme",
      "text": "/remember:remember"
    },
    {
      "label": "comp",
      "text": "/compact"
    },
    {
      "label": "use",
      "text": "/usage"
    },
    {
      "label": "cont",
      "text": "/context"
    },
    {
      "label": "btw",
      "text": "/btw "
    },
    {
      "label": "rc",
      "text": "/remote-control"
    },
    {
      "label": "fast",
      "text": "/fast"
    },
    {
      "label": "ناظر",
      "text": "کارایی که میکنی باید با هماهنگی ناظر باشه ها"
    },
    {
      "label": "اسک",
      "text": "سوالاتو گزارش هات رو با اسک یوزر کوسشن بگو"
    },
    {
      "label": "داستان",
      "text": "الان از اول بگو داستان اصلی چی بود چیکارا کردین و کل داستان رفت و برگشت ها رو به زبون ساده بگو و توی جدول"
    },
    {
      "label": "اعتماد",
      "text": "به هیچ عنوان به حرف مجری اعتماد نکن و همه مواردی که میگه رو خودت توی ترمینال و توی کد چک بخون تا مطمئنش"
    },
    {
      "label": "قانون",
      "text": "تو کلود ام دی سراسری رو خوندی ؟ طبق قوانینش و مخصوصا قسمت ناظر مجری عمل کن"
    },
    {
      "label": "ایجنت",
      "text": "--------------------------------\nاین متن نظر یه ایجنت دیگه در مورد کار تو هست ، چک کن ببین درست میگه یا نه چون مسیولیت کار با تو هست نه اون ،اون فقط نظرشو گفت ؟ تو هم فعلا نظرتو بگو فقط ، به زبون ساده همه حرفات باید به زبان ساده با متغیر های من با مثال عددی قیمتی باشه توی جدول تا بفهمم من بگو تا بهت بگم ...."
    },
    {
      "label": "فایده",
      "text": "به چه دردی میخوره دقیقا و کجا میاد و مفهومش چیه به زبون ساده"
    },
    {
      "label": "سؤال",
      "text": "برای اینکه مطمین بشی اون چیزی که فهمیدی با اون چیزی که من از تو میخوام دقیقا یکی هست شروع کن یکی یکی سوال پرسیدن از من سوالایی که جوابشون بله و خیر هست و هر\n  سوالی که میپرسی بر اساس جواب قبلی من باشه و این سیستم رو تا جایی ادامه میدی که مطمین شی اون چیزی که من میخوامم با اون چیزی که تو فهمیدی یکی هست"
    },
    {
      "label": "ساده",
      "text": "نمیفهمم اینو به زبون ساده بگو"
    },
    {
      "label": "واژه",
      "text": "این واژگان مال من نیست با واژه گان من با من حرف بزن"
    },
    {
      "label": "جدول",
      "text": "توی جدول با مثال عددی ساده توضیح بده همه چی رو \nاصطلاحات تخصصی توضیح به زبان ساده داخل پرانتز\nدرصدهای قیمتی عدد $ هم نوشته شود"
    },
    {
      "label": "حدس",
      "text": "مثل اون قابلیتی هست که llm ها دارن حدس میزنه با توجه به درخواست های تا الانم چیا ممکنه بخوام اونارو لیست کن"
    },
    {
      "label": "ادامه",
      "text": "ادامه بده"
    },
    {
      "label": "بزن",
      "text": "بزن"
    },
    {
      "label": "h-on",
      "text": "/hads on"
    },
    {
      "label": "h-off",
      "text": "/hads off"
    },
    {
      "label": "همراه",
      "text": "قدم‌به‌قدم با من جلو برو: هر فرمانی که می‌زنی، بعدش به من بگو «این را سنجیدم، نتیجه اش این شد، حالا می‌خواهم این را بسنجم». و بعد فرمانِ بعدی را بزن.\n\n"
    }
  ];
  var NAM_RADIF_COPILOT = 'crtl-copilot-top';
  var NAM_GHALEB_CHAT = '.chat-widget';

  function matn_feli(widget, el) {
    var view = widget.querySelector('.interactive-input-editor .view-lines');
    if (view) {
      var t = (view.textContent || '').replace(/\u00a0/g, ' ');
      if (t.trim()) return t;
    }
    if (el.isContentEditable) return el.textContent || '';
    return el.value || '';
  }

  function peyda_kadr(widget) {
    return widget.querySelector('.interactive-input-editor textarea.inputarea')
      || widget.querySelector('textarea.inputarea')
      || widget.querySelector('[aria-label="Message input"]');
  }

  function gozashtan_khat(widget, el, text) {
    el.focus();
    var d = matn_feli(widget, el);
    var extra = (!String(d).trim() || /\n$/.test(d)) ? text : ('\n' + text);
    if (!el.closest('.monaco-editor') && typeof el.setSelectionRange === 'function') {
      var v = el.value || '';
      el.setSelectionRange(v.length, v.length);
    }
    var ok = false;
    try { ok = document.execCommand('insertText', false, extra); } catch (e) { ok = false; }
    if (ok) return;
    if (el.isContentEditable) return;
    var proto = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value');
    proto.set.call(el, (el.value || '') + extra);
    el.dispatchEvent(new Event('input', { bubbles: true }));
  }

  function nasb_yeki(widget) {
    if (widget.querySelector('.' + NAM_RADIF_COPILOT)) return;
    var ja = widget.querySelector('.interactive-input-part') || widget;
    var row = document.createElement('div');
    row.className = NAM_RADIF_COPILOT;
    row.setAttribute('dir', 'rtl');
    DOKME_HA_COPILOT.forEach(function (c) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'crtl-btn';
      b.textContent = c.label;
      b.title = c.text;
      b.addEventListener('mousedown', function (e) { e.preventDefault(); });
      b.addEventListener('click', function (e) {
        e.preventDefault();
        e.stopPropagation();
        var el = peyda_kadr(widget);
        if (!el) return;
        gozashtan_khat(widget, el, c.text);
      });
      row.appendChild(b);
    });
    ja.insertBefore(row, ja.firstChild);
  }

  function nasb_hame() {
    document.querySelectorAll(NAM_GHALEB_CHAT).forEach(nasb_yeki);
  }

  function nasb_baad() {
    if (nasb_baad.raf) return;
    nasb_baad.raf = requestAnimationFrame(function () {
      nasb_baad.raf = 0;
      nasb_hame();
    });
  }

  function shoru() {
    nasb_hame();
    var obs = new MutationObserver(nasb_baad);
    obs.observe(document.body, { childList: true, subtree: true });
  }

  if (document.body) shoru();
  else document.addEventListener('DOMContentLoaded', shoru);
})();
