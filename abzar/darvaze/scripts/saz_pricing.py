#!/usr/bin/env python3
"""ساختِ pricing.json — یک منبعِ ثابتِ قیمت برای خوانندهٔ فقط‌خواندنیِ مصرفِ DSH.

  • Asari: از بلوکِ [asari.models] در providers.toml (قیمتِ رسمیِ اعلام‌شده).
  • OpenCode Go: از کشِ فهرستِ بالادست (`opencode-models.json`) که دروازه از
    `/v1/models` خودِ OpenCode گرفته؛ قیمت‌ها همان price_in/price_cache/price_out هستند.
خروجی `abzar/darvaze/pricing.json` است تا masraf_jam بدون خواندنِ TOML/merged-models
و بدون تماس با دروازه، قیمتِ ردیف‌های مستقیمِ DSH را حساب کند.
"""
import datetime
import json
import os
import sys
from pathlib import Path

try:
    import tomllib
except ImportError:  # Python 3.9/3.10
    import tomli as tomllib

ROOT = Path(__file__).resolve().parents[1]          # abzar/darvaze
PROVIDERS = Path(os.environ.get('PRICING_PROVIDERS') or ROOT / 'providers.toml')
OPENCODE = Path(os.environ.get('PRICING_OPENCODE') or ROOT / '.runtime/opencode-go/opencode-models.json')
OUT = Path(os.environ.get('PRICING_OUT') or ROOT / 'pricing.json')


def build(providers=PROVIDERS, opencode=OPENCODE):
    out = {'generated': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
           'sources': {'asari': 'providers.toml:[asari.models]',
                       'opencode-go': str(opencode.name) if Path(opencode).name else 'opencode-models.json'},
           'asari': {}, 'opencode-go': {}}
    try:
        data = tomllib.loads(Path(providers).read_text(encoding='utf-8'))
    except Exception:
        data = {}
    models = ((data.get('asari') or {}).get('models') or {})
    for mid, m in models.items():
        if not isinstance(m, dict):
            continue
        tiers = {k: m.get(src) for k, src in (('in', 'price_in'), ('cache', 'price_cache'), ('out', 'price_out'))}
        if all(isinstance(v, (int, float)) for v in tiers.values()):
            out['asari'][mid] = tiers
    try:
        rows = json.loads(Path(opencode).read_text(encoding='utf-8'))
    except Exception:
        rows = []
    for r in rows if isinstance(rows, list) else []:
        mid = r.get('id') if isinstance(r, dict) else None
        if not isinstance(mid, str) or not mid:
            continue
        tiers = {k: r.get(src) for k, src in (('in', 'price_in'), ('cache', 'price_cache'), ('out', 'price_out'))}
        if all(isinstance(v, (int, float)) for v in tiers.values()):
            out['opencode-go'][mid] = tiers
    return out


def main():
    payload = build()
    tmp = OUT.with_suffix('.tmp')
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    os.replace(tmp, OUT)
    print('pricing:', len(payload['asari']), 'asari ·', len(payload['opencode-go']), 'opencode-go →', OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
