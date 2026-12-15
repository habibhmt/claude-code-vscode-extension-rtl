import Foundation

/// منبعِ حقیقتِ واحد (پروپوزال ۵۳): `truth-summary.json` که تنها نویسنده‌اش
/// `abzar/darvaze/scripts/masraf_jam.py` است (هر ۳۰ ثانیه). اپ و پنلِ شناورِ IDE
/// هر دو همین یک فایل را می‌خوانند؛ فایلِ قدیمیِ `opencode-go.json` دیگر خوانده نمی‌شود
/// (حبیب ۲۶ نوامبر ۲۰۲۶: «این قضیه باید یه منبع حقیقت داشته باشه»).
/// فایل نبود یا خراب بود ⇒ nil؛ هیچ‌جا صفر نشان داده نمی‌شود (شرطِ ناظر-۱۳۶).
enum OpenCode {
    /// پوشهٔ منبعِ حقیقت — با متغیرِ محیط `CLAUDE_USAGE_DIR` هم قابلِ جای‌گزینی است
    /// تا آزمون روی کپیِ جدا اجرا شود و هیچ‌وقت فایلِ زنده را خراب نکند.
    static var dir: URL {
        if let custom = ProcessInfo.processInfo.environment["CLAUDE_USAGE_DIR"], !custom.isEmpty {
            return URL(fileURLWithPath: custom)
        }
        return FileManager.default.homeDirectoryForCurrentUser
            .appendingPathComponent("Library/Application Support/claude-usage")
    }

    static let path: URL = OpenCode.dir.appendingPathComponent("truth-summary.json")

    /// جزئیاتِ هر چت و فولدر (۲۲۸۰ سشن) — فایلِ جدا ولی همان نویسنده (`masraf_jam.py`)،
    /// تا خلاصهٔ ۳۰ثانیه‌ای سبک بماند.
    static let chatPath: URL = OpenCode.dir.appendingPathComponent("chat-detail.json")

    static let names: [String: String] = [
        "deepseek-v4.1-flash": "DeepSeek V4.1 Flash",
        "claude-haiku-5-5": "Claude Haiku 5.5",
        "kimi-k3": "Kimi K3",
    ]

    /// عدد و علامتِ دلار را در یک جزیرهٔ چپ‌به‌راست می‌گذارد. بدونِ این، منوی اپ‌کیت
    /// «$0.79 از $60» را به‌هم‌ریخته نشان می‌دهد (سنجیده: ۲۲ نوامبر ۰۹:۰۳).
    static func ltr(_ s: String) -> String { "\u{2066}" + s + "\u{2069}" }
    /// جملهٔ فارسی در جزیرهٔ راست‌به‌چپ؛ بدونِ این، «از» و «مانده» جابه‌جا
    /// دیده می‌شوند حتی وقتی عدد سالم است (سنجیده: ۲۲ نوامبر ۰۹:۰۴).
    static func rtl(_ s: String) -> String { "\u{2067}" + s + "\u{2069}" }

    /// پول با دقتِ لازم: دو رقمِ اعشار برای دلارِ معمولی، ولی عددِ زیرِ یک سِنت
    /// نباید «$0.00» یا «$0.01» جا زده شود (گزارشِ ۲۹ نوامبر: هزینهٔ امروزِ نقد
    /// $۰٫۰۰۵۶ بود و اپ $۰٫۰۱ نشان می‌داد). صفرِ واقعی همان $0.00 است.
    static func money(_ v: Double) -> String {
        guard v.isFinite else { return "—" }
        let a = abs(v)
        if a == 0 { return "$0.00" }
        if a >= 0.1 { return String(format: "$%.2f", v) }
        var s = String(format: "$%.4f", v)
        if a >= 0.001 {
            while s.hasSuffix("0") && (s.split(separator: ".").last?.count ?? 0) > 3 { s.removeLast() }
        } else {
            s = String(format: "$%.5f", v)
        }
        return s
    }

    /// سنِ عدد از `updated` ِ منبعِ حقیقت. نویسنده هر ۳۰ ثانیه می‌نویسد؛ بیش از
    /// ۱۲۰ ثانیه یعنی سه بار پشتِ‌سرهم ننوشته ⇒ عدد کهنه است و باید صدایش دربیاید.
    static let had_faseleh_kohnagi_s: TimeInterval = 120
    static func age(_ iso: String?, now: Date = Date()) -> TimeInterval? {
        guard let iso, !iso.isEmpty else { return nil }
        let f = ISO8601DateFormatter()
        // بعضی نویسنده‌ها ثانیه را با اعشار می‌نویسند (…T12:00:00.123Z)؛ اول با اعشار، بعد بی اعشار
        f.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        if let d = f.date(from: iso) { return now.timeIntervalSince(d) }
        f.formatOptions = [.withInternetDateTime]
        guard let d = f.date(from: iso) else { return nil }
        return now.timeIntervalSince(d)
    }
    static func freshness(_ iso: String?, now: Date = Date()) -> (text: String, stale: Bool)? {
        guard let age = age(iso, now: now) else { return nil }
        let a = max(0, age)
        let n: String = a < 90 ? "\(Int(a))s" : a < 5400 ? "\(Int(a / 60))m" : "\(Int(a / 3600))h"
        let stale = a > had_faseleh_kohnagi_s
        return (stale ? "stale \(n) ago — writer not running" : "updated \(n) ago", stale)
    }

    struct Model {
        let id: String
        let name: String
        let spent: Double
        let cap: Double
        let used: Double
        /// مانده بر حسب درصد، از ۱۰۰ منهای used_percent
        var left: Int { max(0, min(100, Int((100 - used).rounded()))) }
        var tag: String {
            id.hasPrefix("deepseek") ? "DS" : id.hasPrefix("claude-haiku") ? "HA"
                : id.hasPrefix("kimi") ? "K3" : String(id.prefix(2)).uppercased()
        }
        /// نام لاتین بیرون، جملهٔ فارسی داخلِ جزیرهٔ RTL، عدد و دلار داخلِ جزیرهٔ LTR.
        var text: String {
            let cash = OpenCode.ltr(OpenCode.money(spent))
            let capText = OpenCode.ltr(String(format: "$%.0f", cap))
            let percent = OpenCode.ltr("\(left)%")
            return name + "  " + "\(cash) of \(capText) · \(percent) left"
        }
    }

    /// هزینهٔ یک چت (گفتگو) در ماه — از `chat_cost.sessions` (ناظر-۱۳۶، ۲۳ نوامبر ۲۰۲۶).
    struct ChatCost {
        let id: String
        let cwd: String
        /// نامِ چت از داده: نامِ سشن، وگرنه اولین پیامِ آدم، وگرنه تهی (اپ ساعت نشان می‌دهد).
        /// شناسه هیچ‌جا برچسب نیست (حبیب ۲۳ نوامبر ۱۹:۰۹: «شناسه چت رو نوشتی که نمی‌فهممش»).
        let title: String
        let cost: Double
        let requests: Int
        /// شکستِ هزینه در همان چت، مدل‌به‌مدل — همان چیزی که حبیب «به تفکیک» می‌خواهد.
        let models: [(name: String, cost: Double)]
        /// بازهٔ زمانیِ چت (ISO) — برای متمایزکردنِ چت‌های هم‌پوشه.
        let first: String?
        let last: String?
        /// کوتاه‌شدهٔ مسیرِ فولدر برای نمایش؛ تهی ⇒ «نامعلوم»
        var where_: String {
            guard !cwd.isEmpty else { return "" }
            let parts = cwd.split(separator: "/")
            return parts.suffix(2).joined(separator: "/")
        }
        var text: String {
            let cash = OpenCode.ltr(OpenCode.money(cost))
            let count = OpenCode.ltr("\(requests)")
            let place = where_.isEmpty ? "" : " · " + OpenCode.ltr(where_)
            return "\(cash) · \(count) req\(place)"
        }
    }

    /// هزینهٔ یک فولدر = جمعِ چت‌هایش.
    struct FolderCost {
        let label: String
        let cwd: String
        let cost: Double
        let chats: Int
        let requests: Int
        var text: String {
            let cash = OpenCode.ltr(OpenCode.money(cost))
            let count = OpenCode.ltr("\(chats)")
            return "\(cash) · \(count) chats"
        }
    }

    /// فولدر + چت‌های زیرش (گران‌ترین اول) — ترتیبِ نمایشِ پنل: اول فولدر، بعد چت‌ها
    /// (حبیب ۲۳ نوامبر ۲۰۲۶ ۱۹:۰۹: «اول فولدر رو مینوشتی بعد به تفکیک … چت به اسم فلان»).
    struct FolderGroup: Identifiable {
        let label: String
        let cost: Double
        let chats: [ChatCost]
        var id: String { label }
    }

    struct Snapshot {
        let models: [Model]
        let rolling: Double?
        let weekly: Double?
        let monthly: Double?
        /// ردیف‌های بی‌مدلِ ماه: شمرده‌شده در دروازه، نه تایپ‌شده در اپ
        let unpriced: Int
        let unpricedFrom: String?
        let unpricedTo: String?
        /// هزینهٔ چت‌ها و فولدرها؛ تهی ⇒ این بخش نشان داده نمی‌شود (نه صفر)
        let chats: [ChatCost]
        let folders: [FolderCost]
        /// لحظهٔ ساختِ فایلِ مصرف از خودِ فایل (نه زمانِ ساختگی) — برای خطِ «last update».
        let fetchedAt: String?
        /// `updated` ِ خودِ منبعِ حقیقت — تازگی از این سنجیده می‌شود، نه از زمانِ اپ.
        let updated: String?
        /// دروازه جواب نداده (خطای خودِ خلاصه) — درصدها کهنه‌اند و باید گفته شود.
        let gatewayError: String?
        let unknownLabel: String
        let unknownCost: Double
        let unknownRequests: Int

        /// درصدِ ماندهٔ مدلِ پیش‌فرض — فقط برای بخشِ Models، نه نوار.
        var dsLeft: Int? { models.first { $0.id.hasPrefix("deepseek") }?.left }

        /// درصدِ ماندهٔ سبدِ ماهانه از **خودِ سرویس** (`usage.monthly.percent`) —
        /// همان عددی که پنلِ سایت نشان می‌دهد. درصدِ مدل از جمعِ خرجِ همین
        /// دروازه ساخته می‌شود و کلِ مصرفِ حساب را نمی‌بیند: ۱۰ دسامبر ۲۰۲۶
        /// نوار «۹۱٪ مانده» می‌گفت ولی سرویس «۳۷٪ مصرف‌شده» (۶۳٪ مانده) بود.
        var monthLeft: Int? {
            monthly.map { max(0, min(100, Int((100 - $0).rounded()))) }
        }

        /// فولدرها با چت‌های زیرشان؛ فولدر و چت‌ها هر دو گران‌ترین‌اول.
        /// چت‌های یک فولدر با `cwd` یکی می‌شوند (همان قاعدهٔ ساختِ فولدر در پایتون).
        var folderGroups: [FolderGroup] {
            folders.map { folder in
                FolderGroup(label: folder.label, cost: folder.cost,
                            chats: chats.filter { $0.cwd == folder.cwd }
                                        .sorted { $0.cost > $1.cost })
            }
            .sorted { $0.cost > $1.cost }
        }
        /// جمعِ هزینهٔ ماه — عددِ دومِ نوار در حالتِ «فقط OpenCode».
        var monthCost: Double { models.reduce(0) { $0 + $1.spent } }

        var freshness: (text: String, stale: Bool)? { OpenCode.freshness(updated) }
        var isStale: Bool { freshness?.stale ?? false }

        /// وقتی دروازه خطا داد، عددهای قبلی را نگه می‌داریم ولی برچسبِ «کهنه» می‌خورد
        /// (گزارشِ ۲۹ نوامبر: یک URLError گذرا همهٔ پنل را خالی می‌کرد).
        func merged(with old: OpenCode.Snapshot?) -> OpenCode.Snapshot {
            guard models.isEmpty, let old, !old.models.isEmpty else { return self }
            return OpenCode.Snapshot(models: old.models, rolling: old.rolling, weekly: old.weekly,
                                     monthly: old.monthly, unpriced: unpriced,
                                     unpricedFrom: unpricedFrom, unpricedTo: unpricedTo,
                                     chats: chats, folders: folders, fetchedAt: self.fetchedAt ?? old.fetchedAt,
                                     // تازگی از خودِ همین فایل خوانده می‌شود؛ نگه‌داشتنِ updatedِ قبلی با خطای گذرای دروازه
                                     // بعد از ۱۲۰ ثانیه برچسبِ دروغِ «writer not running» می‌زد (بازبینی Gemini)
                                     updated: self.updated ?? old.updated,
                                     gatewayError: gatewayError ?? old.gatewayError,
                                     unknownLabel: unknownLabel, unknownCost: unknownCost,
                                     unknownRequests: unknownRequests)
        }

        /// قاعدهٔ نوار (تعریفِ ۲۸ §۵؛ حبیب ۲۳ نوامبر ۲۰۲۶ ۱۷:۲۱: «فقط چند عدد — درصدها و
        /// اعتبارِ باقی‌مانده») — تنها جای این تصمیم، تا آزمون‌پذیر باشد:
        /// هر تیک یک عدد: OpenCode ⇒ درصدِ مانده · OpenRouter ⇒ اعتبارِ باقی‌مانده.
        /// هیچ تیک ⇒ [] · هر دو ⇒ حداکثر دو عدد.
        static func menuBarParts(oc: OpenCode.Snapshot?, or: OpenRouter.Snapshot?,
                                 ocOn: Bool, orOn: Bool) -> [String] {
            var parts: [String] = []
            if ocOn, let oc, let left = oc.monthLeft ?? oc.dsLeft {
                parts.append("\(left)%")
            }
            if orOn, let or, let credit = or.creditRemaining {
                parts.append(OpenCode.money(credit))
            }
            return parts
        }

        private static func clock(_ iso: String) -> String {
            // 2026-11-22T03:58:07Z → 03:58Z
            iso.count >= 16 ? String(iso.dropFirst(11).prefix(5)) + "Z" : iso
        }

        var honestyNote: String? {
            guard unpriced > 0 else { return nil }
            let span = [unpricedFrom, unpricedTo].compactMap { $0 }.map(Snapshot.clock)
            let times = span.count == 2 ? OpenCode.ltr(span[0] + "–" + span[1]) : ""
            return "\(unpriced) unpriced requests \(times) not counted in spend"
        }
    }

    /// وضعیتِ قرمزِ دروازه — فایلِ جدا (`status.json`)، نوشتهٔ اتمیکِ خودِ دروازه.
    /// بود ⇒ یعنی یک سرویس خطا داده و دروازه به سرویسِ دیگر برنگشته (حبیب: «بایست و خبر بده»).
    struct Symptom {
        let state: String
        let provider: String
        let code: Int
        let message: String
        let at: String
        var text: String {
            let codeText = OpenCode.ltr(String(code))
            return "⚠︎ \(provider) error \(codeText) — \(message) (\(at.dropFirst(11).prefix(5)))"
        }
    }

    static let statusPath: URL = {
        if let custom = ProcessInfo.processInfo.environment["CLAUDE_USAGE_DIR"], !custom.isEmpty {
            return URL(fileURLWithPath: custom).appendingPathComponent("status.json")
        }
        return FileManager.default.homeDirectoryForCurrentUser
            .appendingPathComponent("1-MY-WORK/136th-day-fix-rtl-claude/abzar/darvaze/.runtime/opencode-go/status.json")
    }()

    static func loadStatus() -> Symptom? {
        guard let data = try? Data(contentsOf: statusPath),
              let root = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any],
              let state = root["state"] as? String
        else { return nil }
        return Symptom(state: state,
                       provider: (root["provider"] as? String) ?? "?",
                       code: (root["code"] as? NSNumber)?.intValue ?? 0,
                       message: (root["message"] as? String) ?? "",
                       at: (root["at"] as? String) ?? "")
    }

    static func loadChatDetail() -> [String: Any] {
        guard let data = try? Data(contentsOf: chatPath),
              let root = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any]
        else { return [:] }
        return root
    }

    static func load() -> Snapshot? {
        guard let data = try? Data(contentsOf: path),
              let all = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any],
              let root = all["opencode"] as? [String: Any]
        else { return nil }
        var models: [Model] = []
        for (id, raw) in (root["per_model"] as? [String: Any]) ?? [:] {
            guard let row = raw as? [String: Any] else { continue }
            // فقط سهمیهٔ اوپن‌کد سقف دارد؛ مدل‌های OpenRouter پولشان جای دیگری
            // شمرده می‌شود و نباید «$0 از $0» نشان داده شوند (۲۲ نوامبر ۲۰:۲۲).
            if let provider = row["provider"] as? String, provider != "opencode" { continue }
            func num(_ key: String) -> Double { (row[key] as? NSNumber)?.doubleValue ?? 0 }
            models.append(Model(id: id, name: names[id] ?? id,
                                spent: num("list_cost"), cap: num("monthly_cap"),
                                used: num("used_percent")))
        }
        models.sort { $0.used > $1.used }
        let usage = (root["usage"] as? [String: Any]) ?? [:]
        func pct(_ key: String) -> Double? {
            ((usage[key] as? [String: Any])?["percent"] as? NSNumber)?.doubleValue
        }
        let honesty = (root["honesty"] as? [String: Any]) ?? [:]
        // هزینهٔ هر چت و فولدر — اگر بخش نبود، فهرست‌ها تهی می‌مانند و اپ چیزی نمی‌سازد.
        let cost = loadChatDetail()
        var chats: [ChatCost] = []
        for raw in (cost["sessions"] as? [[String: Any]]) ?? [] {
            guard let id = raw["session_id"] as? String else { continue }
            var perModel: [(name: String, cost: Double)] = []
            for (name, value) in (raw["models"] as? [String: Any]) ?? [:] {
                perModel.append((names[name] ?? name, (value as? NSNumber)?.doubleValue ?? 0))
            }
            perModel.sort { $0.cost > $1.cost }
            chats.append(ChatCost(id: id, cwd: raw["cwd"] as? String ?? "",
                                  title: raw["title"] as? String ?? "",
                                  cost: (raw["cost"] as? NSNumber)?.doubleValue ?? 0,
                                  requests: (raw["requests"] as? NSNumber)?.intValue ?? 0,
                                  models: perModel,
                                  first: raw["first"] as? String,
                                  last: raw["last"] as? String))
        }
        var folders: [FolderCost] = []
        for raw in (cost["folders"] as? [[String: Any]]) ?? [] {
            folders.append(FolderCost(label: raw["label"] as? String ?? "",
                                      cwd: raw["cwd"] as? String ?? "",
                                      cost: (raw["cost"] as? NSNumber)?.doubleValue ?? 0,
                                      chats: (raw["chats"] as? NSNumber)?.intValue ?? 0,
                                      requests: (raw["requests"] as? NSNumber)?.intValue ?? 0))
        }
        let unknown = (cost["unknown"] as? [String: Any]) ?? [:]
        // دروازه خوابیده ⇒ per_model نیست؛ ولی چت‌ها و فولدرها معتبرند. خلاصه را
        // nil نمی‌کنیم (گزارشِ ۲۹ نوامبر: «با یک خطای گذرا همه‌چیز صفر می‌شد»).
        let gatewayError = (root["source"] as? String) == "gateway"
            ? nil : (root["error"] as? String ?? "gateway_down")
        return Snapshot(models: models, rolling: pct("rolling"),
                        weekly: pct("weekly"), monthly: pct("monthly"),
                        unpriced: (honesty["unpriced_requests"] as? NSNumber)?.intValue ?? 0,
                        unpricedFrom: honesty["from"] as? String,
                        unpricedTo: honesty["to"] as? String,
                        chats: chats, folders: folders,
                        fetchedAt: root["fetched_at"] as? String,
                        updated: all["updated"] as? String,
                        gatewayError: gatewayError,
                        unknownLabel: unknown["label"] as? String ?? "Unattributed",
                        unknownCost: (unknown["cost"] as? NSNumber)?.doubleValue ?? 0,
                        unknownRequests: (unknown["requests"] as? NSNumber)?.intValue ?? 0)
    }
}
