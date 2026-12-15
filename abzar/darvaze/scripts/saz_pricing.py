#!/usr/bin/env python3
"""ساختِ pricing.json — یک منبعِ ثابتِ قیمت برای خوانندهٔ فقط‌خواندنیِ مصرفِ DSH.

  • Asari: از بلوکِ [asari.models] در providers.toml (قیمتِ رسمیِ اعلام‌شده).
  • OpenCode Go: از کاتالوگِ native pi-ai داخلِ اپِ DeepSeek Harness
    (`@earendil-works/pi-ai/dist/providers/data/opencode-go.json` در app.asar)؛ اگر
    اپ پیدا نشد، fallback به کشِ `opencode-models.json` دروازه.
خروجی `abzar/darvaze/pricing.json` است تا masraf_jam بدون خواندنِ TOML/merged-models
و بدون تماس با دروازه، قیمتِ ردیف‌های مستقیمِ DSH را حساب کند.
"""
import datetime
import json
import os
import struct
import sys
from pathlib import Path

try:
    import tomllib
except ImportError:  # Python 3.9/3.10
    import tomli as tomllib

ROOT = Path(__file__).resolve().parents[1]          # abzar/darvaze
PROVIDERS = Path(os.environ.get('PRICING_PROVIDERS') or ROOT / 'providers.toml')
OPENCODE = Path(os.environ.get('PRICING_OPENCODE') or ROOT / '.runtime/opencode-go/opencode-models.json')
NATIVE_ASAR = Path(os.environ.get('PRICING_DSH_ASAR') or '/Applications/DeepSeek Harness.app/Contents/Resources/app.asar')
NATIVE_MEMBER = 'dsh/node_modules/@earendil-works/pi-ai/dist/providers/data/opencode-go.json'
OUT = Path(os.environ.get('PRICING_OUT') or ROOT / 'pricing.json')


def native_opencode_rows(asar=NATIVE_ASAR):
    """ردیف‌های OpenCode Go از کاتالوگِ native pi-ai (بدون وابستگی به کشِ دروازه)."""
    try:
        with open(asar, 'rb') as f:
            _, header_size, _, json_len = struct.unpack('<IIII', f.read(16))
            header = json.loads(f.read(json_len).decode('utf-8'))
            node = header
            for part in NATIVE_MEMBER.split('/'):
                node = node['files'][part]
            f.seek(8 + header_size + int(node['offset']))
            data = json.loads(f.read(node['size']).decode('utf-8'))
    except Exception:
        return {}
    rows = {}
    for entries in data.values():
        if not isinstance(entries, dict):
            continue
        for entry in entries.values():
            if not isinstance(entry, dict) or entry.get('type') == 'classifier':
                continue
            mid = entry.get('id')
            cost = entry.get('cost') or {}
            tiers = {'in': cost.get('input'), 'cache': cost.get('cacheRead'), 'out': cost.get('output')}
            if isinstance(mid, str) and mid and all(isinstance(v, (int, float)) for v in tiers.values()):
                rows[mid] = tiers
    return rows


def build(providers=PROVIDERS, opencode=OPENCODE, native=None):
    out = {'generated': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
           'sources': {'asari': 'providers.toml:[asari.models]',
                       'opencode-go': 'native pi-ai catalog'},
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
    native_rows = native_opencode_rows() if native is None else native
    if native_rows:
        out['opencode-go'].update(native_rows)
    else:
        out['sources']['opencode-go'] = f'fallback: {Path(opencode).name}'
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
