# پرومپتِ کاملِ من، لایه به لایه

کلِ پرومپتِ سیستمی: **20,676 کاراکتر** ≈ 5,169 توکن. هر فایل در `laye_ha/` یک لایهٔ مستقل است.

| # | لایه | کاراکتر | منبعِ اصلی | فایلِ متن |
|---:|---|---:|---|---|
| 0 | هویت پایه — SOUL.md | 1,065 | `/Users/habib/.hermes/SOUL.md + agent/prompt_builder.py:160 DEFAULT_AGENT_IDENTITY` | [`laye_ha/00_hoviyat_SOUL.txt`](laye_ha/00_hoviyat_SOUL.txt) |
| 1 | Finishing the job | 771 | `agent/prompt_builder.py:383 TASK_COMPLETION_GUIDANCE` | [`laye_ha/01_payan_kar.txt`](laye_ha/01_payan_kar.txt) |
| 2 | Parallel tool calls | 1,746 | `agent/prompt_builder.py:411 PARALLEL_TOOL_CALL_GUIDANCE` | [`laye_ha/02_darkhast_movazi.txt`](laye_ha/02_darkhast_movazi.txt) |
| 3 | Mid-turn user steering | 773 | `agent/prompt_builder.py:595 STEER_CHANNEL_NOTE` | [`laye_ha/03_hedayat_miane_kar.txt`](laye_ha/03_hedayat_miane_kar.txt) |
| 4 | Tool-use enforcement | 826 | `agent/prompt_builder.py:344 TOOL_USE_ENFORCEMENT_GUIDANCE` | [`laye_ha/04_ijbar_abzar.txt`](laye_ha/04_ijbar_abzar.txt) |
| 5 | Execution discipline | 3,954 | `agent/prompt_builder.py:376 EXECUTION_GUIDANCE_MODELS` | [`laye_ha/05_entezam_ejra.txt`](laye_ha/05_entezam_ejra.txt) |
| 6 | دستورِ عاملِ کدنویس (coding brief) | 2,832 | `agent/coding_context.py:85` | [`laye_ha/06_dastur_coding.txt`](laye_ha/06_dastur_coding.txt) |
| 7 | Project Context (AGENTS/CLAUDE + snapshot گیت) | 2,222 | `agent/prompt_builder.py:110 (context files)` | [`laye_ha/07_zamine_proje.txt`](laye_ha/07_zamine_proje.txt) |
| 8 | فهرست مهارت‌ها (Skills index) | 2,871 | `~/.hermes/skills + optional-skills (رندر هر نشست)` | [`laye_ha/08_fehrset_skill.txt`](laye_ha/08_fehrset_skill.txt) |
| 9 | MEMORY — یادداشت‌های من | 1,330 | `/Users/habib/.hermes/memories/MEMORY.md` | [`laye_ha/09_hafez_man.txt`](laye_ha/09_hafez_man.txt) |
| 10 | USER PROFILE — پروفایل کاربر | 1,438 | `/Users/habib/.hermes/memories/USER.md` | [`laye_ha/10_profile_karbar.txt`](laye_ha/10_profile_karbar.txt) |
| 11 | خطِ پروفایلِ فعال | 323 | `agent/system_prompt.py` | [`laye_ha/11_profile_faal.txt`](laye_ha/11_profile_faal.txt) |
| 12 | Conversation started (زمان/مدل/سرویس‌دهنده) | 144 | `agent/system_prompt.py` | [`laye_ha/12_zaman_shoru.txt`](laye_ha/12_zaman_shoru.txt) |
| 13 | محیطِ اجرا (runtime env) | 381 | `agent/system_prompt.py (env block)` | [`laye_ha/13_mohit_ejra.txt`](laye_ha/13_mohit_ejra.txt) |
