#!/usr/bin/env python3
"""آزمونِ خرابکاری برای ویرایشگرِ اتمیکِ پروفایل DSH."""
import os
import stat
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dsh_profile_atomic as m

GOOD = "- id: llm-pi-ai\n  config:\n    providers: {}\n- id: other\n  config: {}\n"


def main():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / 'cordis.patch.yml'
        p.write_text(GOOD)
        os.chmod(p, 0o600)

        # خرابکاری: حذفِ بلوکِ llm-pi-ai باید رد شود و فایل دست‌نخورده بماند
        try:
            m.atomic_edit(p, lambda _: "- id: other\n  config: {}\n")
            raise AssertionError('removal of llm-pi-ai was accepted')
        except ValueError as err:
            assert 'llm-pi-ai' in str(err)
        assert p.read_text() == GOOD, 'file changed after rejected edit'

        # خرابکاری: بلوک llm-pi-ai هست ولی config.providers ندارد
        try:
            m.atomic_edit(p, lambda _: "- id: llm-pi-ai\n  config: {}\n- id: other\n  config: {}\n")
            raise AssertionError('llm-pi-ai without providers was accepted')
        except ValueError as err:
            assert 'providers' in str(err)
        assert p.read_text() == GOOD

        # خرابکاری: YAML بد
        try:
            m.atomic_edit(p, lambda _: GOOD + '  bad: [\n')
            raise AssertionError('invalid YAML was accepted')
        except ValueError:
            pass
        assert p.read_text() == GOOD

        # ویرایش سالم: محتوا عوض شود ولی مجوز 0600 بماند
        changed = m.atomic_edit(p, lambda s: s.replace('providers: {}', 'providers: {a: 1}'))
        assert changed and 'a: 1' in p.read_text()
        assert stat.S_IMODE(p.stat().st_mode) == 0o600, oct(p.stat().st_mode)
        # تغییرِ نکردن ⇒ False
        assert m.atomic_edit(p, lambda s: s) is False

    print('dsh profile atomic OK: rejects broken structure/YAML, keeps 0600')


if __name__ == '__main__':
    main()
