#!/usr/bin/env python3
"""برگه باید خطِ سومِ دروازه (Asari) را هم نشان بدهد، نه فقط هفت هارنسِ قبل.

منبعِ مقدار `abzar/darvaze/providers.toml` است؛ این آزمون خودِ `barge.toml`
ساخته‌شده را می‌خواند تا اگر سازنده بخش را انداخت، قرمز شود.
"""
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
failures = []


def check(name, condition, detail=''):
    if condition:
        print(f'  ✅ {name}')
    else:
        failures.append(name)
        print(f'  ❌ {name} {detail}')


def main():
    with (ROOT / 'barge/barge.toml').open('rb') as handle:
        data = tomllib.load(handle)
    asari = data.get('asari') or {}
    check('بخشِ [asari] هست', bool(asari))
    check('پروتکل anthropic است', asari.get('noe_asari') == 'anthropic', str(asari))
    check('آدرس api.asari.ai است',
          'api.asari.ai' in str(asari.get('base_asari') or ''), str(asari))
    check('اعتبار ۱۰۰ دلار است', asari.get('credit_asari') == 100.0, str(asari))
    print(f'FAILED: {", ".join(failures)}' if failures else 'barge Asari OK')
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
