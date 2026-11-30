#!/usr/bin/env python3
"""آزمونِ نگهبانِ متغیرها و برگه (`barge/barge.toml` ↔ `doc/shenasname_motaghayerha.toml`).
شاملِ خرابکاریِ عمدی روی پوشهٔ موقت؛ سازگار با پایتون ۳٫۹ و ۳٫۱۵.
"""
from __future__ import annotations

from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'antigravity'))
import patch_antigravity as pa

REQUIRED_CARD_FIELDS = ('yani', 'meghdar', 'chera', 'noe', 'ozv', 'tarif', 'jaye')


def check_pair(barge_path: Path, shenas_path: Path) -> list[str]:
    errors: list[str] = []
    # ۱. هر کلید در barge.toml باید کامنتِ همان خط داشته باشد
    for lineno, line in enumerate(barge_path.read_text(encoding='utf-8').splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith('#') or stripped.startswith('['):
            continue
        if '=' in stripped:
            no_comment = pa._strip_comment(line)
            if len(no_comment) == len(line) or not line[len(no_comment):].lstrip('#').strip():
                errors.append(f'{barge_path.name}:{lineno} missing inline comment')

    barge = pa.load_barge(barge_path)
    shenas = pa.load_barge(shenas_path)
    barge_keys: dict[str, object] = {}
    for sec_vals in barge.values():
        if isinstance(sec_vals, dict):
            barge_keys.update(sec_vals)

    # ۲. هر کلیدِ barge باید کارتِ کامل در شناسنامه داشته باشد و مقدارش یکی باشد
    for key, val in barge_keys.items():
        if key not in shenas:
            errors.append(f'missing in shenasname: {key}')
            continue
        card = shenas[key]
        for field in REQUIRED_CARD_FIELDS:
            if field not in card or str(card[field]).strip() == '':
                errors.append(f'{key}: empty/missing field {field}')
        if str(card.get('meghdar')) != str(val):
            errors.append(f'{key}: meghdar drift ({card.get("meghdar")!r} != {str(val)!r})')

    # ۳. هیچ کارتِ بی‌صاحبی در شناسنامه نباشد
    for key in shenas:
        if key not in barge_keys:
            errors.append(f'orphan in shenasname: {key}')

    return errors


def run() -> int:
    barge_path = ROOT / 'barge' / 'barge.toml'
    shenas_path = ROOT / 'doc' / 'shenasname_motaghayerha.toml'

    # تستِ اصلی روی فایل‌های مخزن
    errs = check_pair(barge_path, shenas_path)
    assert not errs, f'motaghayer check failed: {errs}'

    # خرابکاریِ عمدی ۱: کلیدِ بی‌شناسنامه و بی‌کامنت ⇒ باید قرمز بدهد
    with tempfile.TemporaryDirectory(prefix='motaghayer-sab-') as td:
        b_copy = Path(td) / 'barge.toml'
        s_copy = Path(td) / 'shenas.toml'
        b_copy.write_text(barge_path.read_text(encoding='utf-8') + '\nkalid_bi_shenas = 42\n', encoding='utf-8')
        s_copy.write_text(shenas_path.read_text(encoding='utf-8'), encoding='utf-8')
        sab1 = check_pair(b_copy, s_copy)
        assert any('missing inline comment' in e for e in sab1), f'sabotage 1 missed comment: {sab1}'
        assert any('missing in shenasname: kalid_bi_shenas' in e for e in sab1), f'sabotage 1 missed card: {sab1}'

        # خرابکاریِ عمدی ۲: دریفتِ مقدار ⇒ باید قرمز بدهد
        b_copy.write_text(barge_path.read_text(encoding='utf-8').replace('.rtl-bak', '.other-bak'), encoding='utf-8')
        sab2 = check_pair(b_copy, s_copy)
        assert any('meghdar drift' in e for e in sab2), f'sabotage 2 missed drift: {sab2}'

    print('PASS: barge.toml <-> shenasname_motaghayerha.toml (6/6 keys + 2 sabotage checks green)')
    return 0


if __name__ == '__main__':
    raise SystemExit(run())
