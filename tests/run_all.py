#!/usr/bin/env python3
"""اجراکنندهٔ واحدِ همهٔ تست‌های `136th-day-fix-rtl-claude-minimal`."""
from __future__ import annotations

from pathlib import Path
import subprocess
import sys

TESTS = sorted(Path(__file__).resolve().parent.glob('test_*.py'))
failed = []
for test in TESTS:
    print(f'=== {test.name} ===')
    res = subprocess.run([sys.executable, str(test)])
    if res.returncode != 0:
        failed.append(test.name)

print(f'\nSUMMARY: {len(TESTS) - len(failed)} passed, {len(failed)} failed')
raise SystemExit(1 if failed else 0)
