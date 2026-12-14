import Foundation

// آزمونِ تبِ Asari — روی پوشهٔ موقت، نه فایلِ زنده.
// مهم: `CLAUDE_USAGE_DIR` باید پیش از اولین دسترسی به `OpenCode.path` ست شود،
// چون `path` یک `static let` است و فقط یک بار ساخته می‌شود.

let sandbox = FileManager.default.temporaryDirectory
    .appendingPathComponent("asari-test-\(UUID().uuidString)")
try! FileManager.default.createDirectory(at: sandbox, withIntermediateDirectories: true)
setenv("CLAUDE_USAGE_DIR", sandbox.path, 1)

func writeSummary(_ object: [String: Any]) {
    let data = try! JSONSerialization.data(withJSONObject: object, options: [.sortedKeys])
    try! data.write(to: sandbox.appendingPathComponent("truth-summary.json"), options: .atomic)
}

var failures = 0
func check(_ name: String, _ condition: Bool, _ detail: String = "") {
    if condition {
        print("  ✅ \(name)")
    } else {
        failures += 1
        print("  ❌ \(name) \(detail)")
    }
}

let credit: [String: Any] = [
    "credit_total": 100.0,
    "credit_used_gateway": 5.903812,
    "credit_remaining_gateway": 94.096188,
    "today_requests": 591,
    "today_cost_list": 3.910856,
    "month_requests": 1129,
    "month_cost_list": 5.897776,
    "coverage": "gateway+dsh_session",
    "missing_harnesses": ["codex"],
    "unpriced_rows": 6,
    "no_token_rows": 6,
]
writeSummary([
    "updated": "2026-12-10T00:00:00Z",
    "asari_credit": credit,
])

let snap = Asari.load()
check("بخشِ asari_credit خوانده شد", snap != nil)
check("سقف ۱۰۰ دلار", snap?.creditTotal == 100.0, String(describing: snap?.creditTotal))
check("مانده ۹۴٫۰۹۶۱۸۸",
      abs((snap?.creditRemaining ?? 0) - 94.096188) < 1e-9,
      String(describing: snap?.creditRemaining))
check("درصدِ مصرف ۵٫۹۰۳۸۱۲",
      abs((snap?.usedPercent ?? 0) - 5.903812) < 1e-9,
      String(describing: snap?.usedPercent))
check("پوشش gateway+dsh_session", snap?.coverage == "gateway+dsh_session", String(describing: snap?.coverage))
check("هارنس‌های غایب codex", snap?.missing == ["codex"], String(describing: snap?.missing))
check("ردیفِ بی‌توکن ۶", snap?.noTokenRows == 6, String(describing: snap?.noTokenRows))
check("ردیفِ بی‌قیمت ۶", snap?.unpricedRows == 6, String(describing: snap?.unpricedRows))
check("متنِ پوشش no-token دارد",
      snap?.coverageText.contains("no-token: 6") == true,
      snap?.coverageText ?? "nil")
check("متنِ پوشش unpriced دارد",
      snap?.coverageText.contains("unpriced: 6") == true,
      snap?.coverageText ?? "nil")

// بی‌قیمت و بی‌توکن دو عددِ جدا هستند (بی‌توکن زیرمجموعهٔ بی‌قیمت است)؛
// اگر یکی ۳ و دیگری ۱ باشد، هر دو باید در متن بیایند — نه فقط یکی.
writeSummary([
    "updated": "2026-12-10T00:00:00Z",
    "asari_credit": [
        "credit_total": 100.0, "credit_used_gateway": 1.0, "credit_remaining_gateway": 99.0,
        "coverage": "gateway+dsh_session", "missing_harnesses": [String](),
        "unpriced_rows": 3, "no_token_rows": 1,
    ],
])
let twoCounts = Asari.load()?.coverageText ?? "nil"
check("دو شمارندهٔ جدا هر دو می‌آیند",
      twoCounts.contains("unpriced: 3") && twoCounts.contains("no-token: 1"),
      twoCounts)
check("متنِ اعتبار شاملِ ۹۴ و ۱۰۰ است",
      (snap?.creditText.contains("94") ?? false) && (snap?.creditText.contains("100") ?? false),
      snap?.creditText ?? "nil")

// خرابکاریِ عمدی ۲ (۱۰ دسامبر): بی‌سقف (credit_total نیست) باید خرج را نشان
// بدهد، نه «Credit —».
writeSummary([
    "updated": "2026-12-10T00:00:00Z",
    "asari_credit": ["credit_used_gateway": 6.91],
])
let noCap = Asari.load()
check("بی‌سقف ⇒ خرج نمایش داده می‌شود",
      (noCap?.creditText.contains("used") ?? false) && (noCap?.creditText.contains("6.91") ?? false),
      noCap?.creditText ?? "nil")

// خرابکاریِ عمدی: بخشِ asari_credit نباشد ⇒ nil، نه صفرِ ساختگی.
writeSummary(["updated": "2026-12-10T00:00:00Z"])
check("بی‌بخش ⇒ nil", Asari.load() == nil)

try? FileManager.default.removeItem(at: sandbox)
if failures > 0 {
    print("FAILED: \(failures)")
    exit(1)
}
print("asari OK")
