import Foundation

// آزمونِ قاعدهٔ نوار و خواندنِ منبعِ حقیقت (تعریفِ ۲۸ §۵؛ پروپوزال ۵۳، فاز ۳).
// ساخت (کدِ سطحِ بالا فقط در فایلی به نامِ main.swift مجاز است):
//   cp tests/test_menubar.swift /tmp/main.swift
//   swiftc -O Sources/OpenCode.swift Sources/OpenRouter.swift /tmp/main.swift -o /tmp/test_menubar
// اجرا: /tmp/test_menubar
// هیچ‌وقت فایلِ زنده دست نمی‌خورد: پوشهٔ آزمون در tmp ساخته و با CLAUDE_USAGE_DIR داده می‌شود.

func snapOC(left: Int = 99, spent: Double = 8.15) -> OpenCode.Snapshot {
    let model = OpenCode.Model(id: "deepseek-v4.1-flash", name: "DeepSeek",
                               spent: spent, cap: 200, used: Double(100 - left))
    return OpenCode.Snapshot(models: [model], rolling: 4, weekly: 4, monthly: 5,
                             unpriced: 0, unpricedFrom: nil, unpricedTo: nil,
                             chats: [], folders: [], fetchedAt: nil,
                             updated: nil, gatewayError: nil,
                             unknownLabel: "Unattributed (before tracking)",
                             unknownCost: 0, unknownRequests: 0)
}

func snapOR(spend: Double? = 0.16, requests: Int? = 217) -> OpenRouter.Snapshot {
    OpenRouter.Snapshot(todaySpend: spend, todayRequests: requests,
                        spendDate: "2026-11-25", spendSource: "activity",
                        liveSpentToday: 0.0, liveSince: "2026-11-26T02:26:48Z",
                        creditRemaining: 5.88, creditTotal: 198.73,
                        models: [], updated: "")
}

var bad = 0
func check(_ name: String, _ ok: Bool, _ detail: String) {
    print("\(name): \(detail) \(ok ? "✅" : "❌")")
    if !ok { bad += 1 }
}

// پوشهٔ آزمون: فایل‌های ساختگی، تا هیچ آزمونی به فایلِ زنده دست نزند.
let sandbox = URL(fileURLWithPath: NSTemporaryDirectory())
    .appendingPathComponent("claude-usage-test-\(ProcessInfo.processInfo.processIdentifier)")
try? FileManager.default.createDirectory(at: sandbox, withIntermediateDirectories: true)
setenv("CLAUDE_USAGE_DIR", sandbox.path, 1)

let oc = snapOC(), or = snapOR()

// هیچ تیک ⇒ فقط آیکن
let none = OpenCode.Snapshot.menuBarParts(oc: oc, or: or, ocOn: false, orOn: false)
check("۱ هیچ تیک", none.isEmpty, "\(none)")

// فقط OpenCode ⇒ درصدِ مانده
let ocOnly = OpenCode.Snapshot.menuBarParts(oc: oc, or: or, ocOn: true, orOn: false)
check("۲ فقط OpenCode", ocOnly == ["95%"], "\(ocOnly)")

// فقط OpenRouter ⇒ اعتبارِ باقی‌مانده
let orOnly = OpenCode.Snapshot.menuBarParts(oc: oc, or: or, ocOn: false, orOn: true)
check("۳ فقط OpenRouter", orOnly == ["$5.88"], "\(orOnly)")

// هر دو ⇒ حداکثر دو عدد: درصد + اعتبار
let both = OpenCode.Snapshot.menuBarParts(oc: oc, or: or, ocOn: true, orOn: true)
check("۴ هر دو", both == ["95%", "$5.88"] && both.count <= 2, "\(both)")

// تیکِ یکی روی دیگری اثر نگذارد: خروجیِ «فقط OpenRouter» با ocOn=false همان است
// چه oc باشد چه نباشد.
let orOnlyNoOC = OpenCode.Snapshot.menuBarParts(oc: nil, or: or, ocOn: false, orOn: true)
check("۵ استقلالِ تیک", orOnlyNoOC == orOnly, "\(orOnlyNoOC)")

// عددِ نوار از خودِ سرویس (monthly) است، نه از جمعِ خرجِ مدل در دروازه؛
// ۱۰ دسامبر ۲۰۲۶: نوار ۹۱٪ (مدل) می‌گفت ولی سرویس ۶۳٪ مانده بود.
let service = OpenCode.Snapshot(
    models: [OpenCode.Model(id: "deepseek-v4.1-flash", name: "DeepSeek",
                            spent: 17.56, cap: 200, used: 8.78)],
    rolling: 0, weekly: 13, monthly: 37,
    unpriced: 0, unpricedFrom: nil, unpricedTo: nil,
    chats: [], folders: [], fetchedAt: nil,
    updated: nil, gatewayError: nil,
    unknownLabel: "Unattributed", unknownCost: 0, unknownRequests: 0)
let serviceBar = OpenCode.Snapshot.menuBarParts(oc: service, or: nil, ocOn: true, orOn: false)
check("۵ب نوار از سرویس، نه از مدل", serviceBar == ["63%"], "\(serviceBar)")

// پوشهٔ آزمون واقعاً جدا از خانه است (وگرنه آزمونِ خرابی فایلِ زنده را می‌شکند)
check("۶ پوشهٔ آزمون جدا", OpenCode.path.path.hasPrefix(sandbox.path), OpenCode.path.path)

// فایلِ نبود ⇒ nil، نه صفر
try? FileManager.default.removeItem(at: OpenCode.path)
check("۷ فایلِ نبود ⇒ nil", OpenRouter.load() == nil, "")
check("۸ OpenCode نبود ⇒ nil", OpenCode.load() == nil, "")

// منبعِ حقیقت با شکلِ واقعیِ masraf-jam ⇒ عددها درست خوانده شوند
let summary: [String: Any] = [
    "updated": "2026-11-26T02:00:00Z",
    "openrouter_cash": [
        "credit_remaining": 5.876249, "credit_total": 198.73,
        "spent_since_midnight_usd": 0.31, "spent_source": "live",
        "activity": ["source": "activity", "last_date": "2026-11-25",
                     "last_day": ["usd": 0.717245, "requests": 329,
                                  "models": ["z-ai/glm-5.2": 0.5, "deepseek/deepseek-v4.1-flash": 0.2]]],
    ],
    "opencode": [
        "source": "gateway", "fetched_at": "2026-11-26T02:00:00Z",
        "usage": ["rolling": ["percent": 1], "weekly": ["percent": 37], "monthly": ["percent": 22]],
        "per_model": ["deepseek-v4.1-flash": ["provider": "opencode", "requests": 10,
                                             "list_cost": 35.4, "monthly_cap": 200.0,
                                             "used_percent": 17.7]],
        "honesty": ["unpriced_requests": 0],
    ],
]
let data = try! JSONSerialization.data(withJSONObject: summary)
try! data.write(to: OpenCode.path)
let chat: [String: Any] = [
    "month": "2026-11", "total": 1.0, "requests": 2,
    "unknown": ["label": "Unattributed (before tracking)", "cost": 0, "requests": 0],
    "sessions": [["session_id": "abc", "title": "چتِ نمونه", "cwd": "/tmp/proj",
                  "cost": 1.0, "requests": 2, "models": ["deepseek-v4.1-flash": 1.0],
                  "first": "2026-11-25T00:00:00Z", "last": "2026-11-25T01:00:00Z"]],
    "folders": [["cwd": "/tmp/proj", "label": "/tmp/proj", "cost": 1.0, "requests": 2, "chats": 1]],
]
try! JSONSerialization.data(withJSONObject: chat).write(to: OpenCode.chatPath)

let loadedOR = OpenRouter.load()
check("۹ اعتبار از منبعِ حقیقت", loadedOR?.creditRemaining == 5.876249,
      String(describing: loadedOR?.creditRemaining))
check("۱۰ هزینه از activity و تاریخ‌دار", loadedOR?.todaySpend == 0.717245
      && loadedOR?.spendDate == "2026-11-25", String(describing: loadedOR?.todaySpend))
check("۱۱ مدل‌ها گران‌ترین اول", loadedOR?.models.first?.name == "z-ai/glm-5.2",
      loadedOR?.models.first?.name ?? "nil")
let loadedOC = OpenCode.load()
check("۱۲ مدل و سقفِ OpenCode", loadedOC?.models.first?.cap == 200
      && loadedOC?.models.first?.left == 82, String(describing: loadedOC?.models.first?.left))
check("۱۳ چت‌ها از فایلِ جدا", loadedOC?.chats.first?.title == "چتِ نمونه"
      && loadedOC?.folderGroups.first?.label == "/tmp/proj", String(describing: loadedOC?.chats.count))

// فایلِ خراب ⇒ nil، نه عددِ صفر
try? "{ این json نیست".data(using: .utf8)?.write(to: OpenCode.path)
check("۱۴ فایلِ خراب ⇒ nil", OpenRouter.load() == nil && OpenCode.load() == nil, "")

// نبودِ هزینه ⇒ «—» نه $0.00
let blank = OpenRouter.Snapshot(todaySpend: nil, todayRequests: nil, spendDate: nil,
                                spendSource: "credit_unavailable", liveSpentToday: nil, liveSince: nil,
                                creditRemaining: 5.88, creditTotal: 198.73,
                                models: [], updated: "")
check("۱۵ هزینهٔ نامعلوم «—» می‌شود", blank.todayText.contains("—")
      && !blank.todayText.contains("$0"), blank.todayText)

// پولِ زیرِ یک سِنت نباید «$0.00» یا «$0.01» جا زده شود (گزارشِ ۲۹ نوامبر)
check("۱۶ پولِ خرد دقیق", OpenCode.money(0.005567) == "$0.0056"
      && OpenCode.money(0.042) == "$0.042" && OpenCode.money(0) == "$0.00"
      && OpenCode.money(5.876249) == "$5.88",
      [OpenCode.money(0.005567), OpenCode.money(0.042), OpenCode.money(0), OpenCode.money(5.876249)].joined(separator: " | "))

// سنِ عدد: ۳۰ ثانیه پیش تازه، ۱۰ دقیقه پیش کهنه
let isoF = ISO8601DateFormatter()
let now = Date()
let fresh5 = OpenCode.freshness(isoF.string(from: now.addingTimeInterval(-5)), now: now)
let old600 = OpenCode.freshness(isoF.string(from: now.addingTimeInterval(-600)), now: now)
check("۱۷ تازگیِ عدد", fresh5?.stale == false && old600?.stale == true,
      "\(fresh5?.text ?? "nil") | \(old600?.text ?? "nil")")
check("۱۸ عددِ بی‌زمان نامعلوم است", OpenCode.freshness(nil) == nil && OpenCode.freshness("x") == nil, "")

// دروازه خوابیده: چت‌ها می‌مانند، درصدهای قبلی هم با برچسبِ خطا می‌مانند
let emptyOC: [String: Any] = [
    "updated": isoF.string(from: now),
    "opencode": ["source": NSNull(), "error": "URLError"],
]
try! JSONSerialization.data(withJSONObject: emptyOC).write(to: OpenCode.path)
let down = OpenCode.load()
check("۱۹ خطای دروازه ⇒ خلاصه تهی نمی‌شود", down != nil && down?.gatewayError == "URLError"
      && down?.models.isEmpty == true, String(describing: down?.gatewayError))
let kept = down?.merged(with: snapOC()) ?? down
check("۲۰ عددِ قبلی با برچسبِ خطا می‌ماند", kept?.models.count == 1 && kept?.gatewayError == "URLError",
      String(describing: kept?.models.count))

// درخواستِ نامعلوم «—» است نه صفر
let noReq = OpenRouter.Snapshot(todaySpend: 0.005567, todayRequests: nil, spendDate: nil,
                                spendSource: "live", liveSpentToday: nil, liveSince: nil,
                                creditRemaining: nil, creditTotal: nil, models: [], updated: "")
check("۲۱ درخواستِ نامعلوم «—»", noReq.todayText.contains("— req")
      && noReq.todayText.contains("$0.0056"), noReq.todayText)

// تبِ Calls: فیدِ نوشتهٔ masraf_jam، فیلترِ خالص، نه حسابِ محلی (فاز ۴ سند ۵۳)
let callsFeed: [String: Any] = [
    "updated": isoF.string(from: now),
    "writer": "masraf-jam", "total_rows": 4321,
    "rows": [
        ["req_id": "src:9", "ts": "2026-11-29T20:00:02Z", "app": "windsurf",
         "harness": "claude-code", "provider": "opencode", "model_sent": "deepseek-v4.1-flash",
         "status": 200, "tokens_in": 1200, "tokens_out": 80, "cost_list": 0.0042,
         "session": "s1", "workspace": "/w/proj"],
        ["req_id": "src:8", "ts": "2026-11-29T20:00:01Z", "app": "vscode",
         "harness": "claude-code", "provider": "openrouter", "model_sent": "z-ai/glm-5.2",
         "status": 429, "tokens_in": 0, "tokens_out": 0, "session": "s2",
         "workspace": "", "error": "rate_limited"],
    ],
]
try! JSONSerialization.data(withJSONObject: callsFeed).write(to: Calls.path)
let feed = Calls.load()
check("۲۲ فیدِ Calls خوانده شد", feed?.rows.count == 2 && feed?.total == 4321
      && feed?.rows.first?.app == "windsurf", String(describing: feed?.rows.count))
var flt = Calls.Filter()
check("۲۳ فیلترِ خالی همه را می‌دهد", Calls.apply(feed?.rows ?? [], flt).count == 2, "")
flt.app = "vscode"
check("۲۴ فیلترِ اپ", Calls.apply(feed?.rows ?? [], flt).map { $0.id } == ["src:8"], "")
flt = Calls.Filter(); flt.failedOnly = true
check("۲۵ فیلترِ شکست", Calls.apply(feed?.rows ?? [], flt).map { $0.id } == ["src:8"], "")
flt = Calls.Filter(); flt.okOnly = true
check("۲۶ فیلترِ سالم", Calls.apply(feed?.rows ?? [], flt).map { $0.id } == ["src:9"], "")
check("۲۷ گزینه‌ها از داده", Calls.options(feed?.rows ?? [], "app") == ["vscode", "windsurf"],
      "\(Calls.options(feed?.rows ?? [], "app"))")
let badFeed: [String: Any] = ["updated": isoF.string(from: now.addingTimeInterval(-900)), "rows": []]
try! JSONSerialization.data(withJSONObject: badFeed).write(to: Calls.path)
check("۲۸ فیدِ کهنه صدا می‌دهد", Calls.load()?.freshness?.stale == true, "")

try? FileManager.default.removeItem(at: sandbox)

print("جمع: " + (bad == 0 ? "سبز" : "\(bad) ❌"))
exit(bad == 0 ? 0 : 1)
