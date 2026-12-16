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
    from saz_model_caps_picker import MERGED, OLD, slim, levels
    gateway = json.loads(MERGED.read_text(encoding='utf-8'))
    live = [r for r in gateway if isinstance(r, dict) and r.get('provider') == 'asari']
    live_ids = [r['id'] for r in live if isinstance(r.get('id'), str)]
    rows = caps.get('rows') or {}
    # ۱۶ دسامبر ۲۰۲۶: سرویس زنده ۱۰۱۷ را برداشت ⇒ آزمون باید از فهرست زنده پیروی کند، نه شناسهٔ ثابت.
    gid = next((i for i in live_ids if rows.get(i)), None)
    row = rows.get(gid) if gid else None
    check('ردیف زندهٔ Asari در caps هست', row is not None, str(live_ids))
    check('supportsEffort دارد', bool(row and row.get('supportsEffort') is True))
    raw_effort = next((r.get('effort') for r in live if r.get('id') == gid), None)
    expected_levels = levels(raw_effort)
    check('سطح‌ها با فهرست زنده یکی است',
          bool(row and expected_levels and row.get('supportedEffortLevels') == expected_levels),
          f"{row.get('supportedEffortLevels') if row else None} در برابر {expected_levels}")
    check('منبعش gateway است', bool(row and row.get('source') == 'gateway'))
    # پرچم‌های رفتاری فقط از کاتالوگ قدیمی می‌آیند و فقط اگر همان شناسه آن‌جا باشد
    # (الان هیچ ردیف زندهٔ Asari در کاتالوگ قدیمی نیست؛ اگر برگشت، خودکار سنجیده می‌شود).
    old_list = json.loads(OLD.read_text(encoding='utf-8'))
    old_by = {}
    for old in old_list:
        keys = {slim(old.get('value'))}
        if old.get('openRouterModel'):
            keys.add(slim(old['openRouterModel']))
        for key in keys:
            old_by.setdefault(key, old)
    old = old_by.get(gid) if gid else None
    if old:
        for field in ('supportsAdaptiveThinking', 'supportsThinkingOff', 'supportsAutoMode'):
            if field in old:
                check(f'پرچمِ {field} از کاتالوگِ قدیمی رسید',
                      bool(row and row.get(field) == old[field]), str(row.get(field) if row else None))
    else:
        print('  ℹ️  ردیف زندهٔ Asari در کاتالوگ قدیمی نیست؛ پرچم رفتاری برایش منبعی نیست')

    print(f'FAILED: {", ".join(failures)}' if failures else 'caps Asari OK')
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
