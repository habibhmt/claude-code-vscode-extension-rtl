#!/usr/bin/env python3
"""Asari هم باید پرچم‌های رفتاریِ کاتالوگِ قدیمی را بگیرد، مثل OpenCode.

چرا: `saz_model_caps_picker.py` پیش از ۹ دسامبر فقط `provider == 'opencode'`
را می‌شناخت؛ بعد از بازسازی، ردیفِ Asari پرچم‌های رفتار (فکر/حالت) را از دست
می‌داد. این آزمون هم تابعِ تصمیم را می‌سنجد و هم ردیفِ ساخته‌شده را.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'abzar/darvaze/scripts'))

from saz_model_caps_picker import inherits_old_flags  # noqa: E402

failures = []


def check(name, condition, detail=''):
    if condition:
        print(f'  ✅ {name}')
    else:
        failures.append(name)
        print(f'  ❌ {name} {detail}')


def main():
    old = {'supportsAdaptiveThinking': True}
    # مالکیت = ردیفِ همان شناسه در کاتالوگِ قدیمی، نه نامِ پرووایدر (تعریف ۶۱).
    check('Asari پرچم می‌گیرد', inherits_old_flags({'provider': 'asari'}, old))
    check('پرووایدرِ تازه هم بی نامِ هاردکد پرچم می‌گیرد',
          inherits_old_flags({'provider': 'prov-taze'}, old))
    check('ردیفِ بی‌مالک پرچم نمی‌گیرد', not inherits_old_flags({'provider': 'openrouter'}, None))
    check('ردیفِ OpenRouter حتی با کاتالوگِ هم‌نام پرچم نمی‌گیرد',
          not inherits_old_flags({'provider': 'openrouter'}, old))

    caps = json.loads((ROOT / 'abzar/darvaze/claude-api/model-caps-picker.json')
                      .read_text(encoding='utf-8'))
    row = (caps.get('rows') or {}).get('asari/deepseek-v4.1-flash-1017')
    check('ردیفِ Asari در caps هست', row is not None)
    check('supportsEffort دارد', bool(row and row.get('supportsEffort') is True))
    check('سطح‌ها low/high/max است',
          bool(row and row.get('supportedEffortLevels') == ['low', 'high', 'max']),
          str(row))
    check('منبعش gateway است', bool(row and row.get('source') == 'gateway'))
    # ۱۰ دسامبر: تا وقتی جست‌وجوی کاتالوگِ قدیمی با شناسهٔ اسلش‌دار بود، این
    # پرچم‌ها هرگز نمی‌رسیدند و آزمون هم سبز می‌ماند. حالا خودِ خروجی assert می‌شود.
    for field in ('supportsAdaptiveThinking', 'supportsThinkingOff', 'supportsAutoMode'):
        check(f'پرچمِ {field} از کاتالوگِ قدیمی رسید',
              bool(row and row.get(field) is True), str(row))

    print(f'FAILED: {", ".join(failures)}' if failures else 'caps Asari OK')
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
