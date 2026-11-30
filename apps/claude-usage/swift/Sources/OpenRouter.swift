import Foundation

/// OpenRouter — از همان منبعِ حقیقتِ واحد (`truth-summary.json`، بخشِ `openrouter_cash`).
/// فایلِ قدیمیِ `ClaudeUsage/source-of-truth.json` دیگر خوانده نمی‌شود: آخرین بار که
/// خوانده شد اعتبارش $۷٫۱۴ بود در حالی که APIِ زنده $۵٫۸۸ می‌گفت (۲۶ نوامبر ۲۰۲۶).
/// فایل نبود یا خراب بود ⇒ nil؛ اپ عددِ قبلی را نگه می‌دارد و صفر نشان نمی‌دهد.
enum OpenRouter {
    /// همان فایلِ منبعِ حقیقت که تبِ OpenCode می‌خواند (پوشه‌اش با `CLAUDE_USAGE_DIR`
    /// برای آزمون جای‌گزین می‌شود تا فایلِ زنده هرگز خراب نشود).
    static var path: URL { OpenCode.path }

    /// هزینهٔ پولِ نقد به تفکیکِ مدل، از `/api/v1/activity` — همان منبعی که ثابت می‌کند
    /// هر دلار به کدام مدل رفته است (حبیب ۲۶ نوامبر: «با چه اپی چه هارنسی و چه مدلی»).
    struct ModelSpend: Identifiable {
        let name: String
        let usd: Double
        let requests: Int
        var id: String { name }
    }

    struct ChatSpend: Identifiable {
        let sessionId: String
        let title: String
        let cost: Double
        let requests: Int
        let first: String?
        var id: String { sessionId }
    }

    struct FolderSpend: Identifiable {
        let label: String
        let cost: Double
        let requests: Int
        let chats: [ChatSpend]
        var id: String { label }
    }

    struct Snapshot {
        /// عددِ امروز؛ نبودِ منبع ⇒ nil و اپ «—» نشان می‌دهد، نه $0.00
        let todaySpend: Double?
        let todayRequests: Int?
        /// تاریخِ دادهٔ هزینه (UTC) — «امروز» جا زده نمی‌شود اگر داده یک روز عقب باشد
        let spendDate: String?
        let spendSource: String
        /// منبعِ فوری: اختلافِ total_usage از نیمه‌شبِ تهران (همهٔ تماس‌ها، حتی بیرونِ دروازه)
        let liveSpentToday: Double?
        /// لحظه‌ای که شمارشِ «از این‌جا به بعد» شروع شده (نویسنده تازه راه افتاده باشد،
        /// عدد از نیمه‌شب نیست) — تا برچسب دروغ نگوید.
        let liveSince: String?
        let creditRemaining: Double?
        let creditTotal: Double?
        let models: [ModelSpend]
        var folders: [FolderSpend] = []
        var perCallPriced: Int = 0
        var perCallOk: Int = 0
        var perCallUsd: Double = 0
        let updated: String

        func ltr(_ s: String) -> String { OpenCode.ltr(s) }

        var spendLabel: String {
            guard let date = spendDate, date.count == 10 else { return "Spend" }
            let iso = ISO8601DateFormatter()
            iso.timeZone = TimeZone(identifier: "UTC")
            let today = iso.string(from: Date()).prefix(10)
            return date == today ? "Today" : "Last day (UTC)"
        }

        var todayText: String {
            guard let spend = todaySpend else { return "Today —" }
            let cash = ltr(OpenCode.money(spend))
            // درخواستِ نامعلوم «—» است، نه صفرِ ساختگی (گزارشِ ۲۹ نوامبر).
            let count = todayRequests.map { ltr("\($0) req") } ?? ltr("— req")
            return "\(spendLabel) \(cash) · \(count)"
        }

        var freshness: (text: String, stale: Bool)? { OpenCode.freshness(updated) }

        var liveText: String? {
            guard let live = liveSpentToday else { return nil }
            let cash = ltr(OpenCode.money(live))
            let since = (liveSince?.count ?? 0 >= 16) ? String(liveSince!.dropFirst(11).prefix(5)) : nil
            return (since.map { "since \($0)Z " } ?? "since midnight ") + cash
        }

        var creditText: String? {
            guard let left = creditRemaining, let total = creditTotal else { return nil }
            let cash = ltr(OpenCode.money(left))
            let cap = ltr(OpenCode.money(total))
            return "Credit left \(cash) of \(cap)"
        }
    }

    static func load() -> Snapshot? {
        guard let data = try? Data(contentsOf: path),
              let all = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any],
              let root = all["openrouter_cash"] as? [String: Any]
        else { return nil }
        let activity = (root["activity"] as? [String: Any]) ?? [:]
        let lastDay = (activity["last_day"] as? [String: Any]) ?? [:]
        var models: [ModelSpend] = []
        for (name, value) in (lastDay["models"] as? [String: Any]) ?? [:] {
            models.append(ModelSpend(name: name,
                                     usd: (value as? NSNumber)?.doubleValue ?? 0,
                                     requests: 0))
        }
        models.sort { $0.usd > $1.usd }
        var folders: [FolderSpend] = []
        for raw in (root["folders"] as? [[String: Any]]) ?? [] {
            guard let label = raw["label"] as? String else { continue }
            var topChats: [ChatSpend] = []
            for ch in (raw["top_chats"] as? [[String: Any]]) ?? [] {
                guard let sid = ch["session_id"] as? String else { continue }
                topChats.append(ChatSpend(
                    sessionId: sid,
                    title: (ch["title"] as? String) ?? "",
                    cost: (ch["cost"] as? NSNumber)?.doubleValue ?? 0,
                    requests: (ch["requests"] as? NSNumber)?.intValue ?? 0,
                    first: ch["first"] as? String))
            }
            folders.append(FolderSpend(
                label: label,
                cost: (raw["cost"] as? NSNumber)?.doubleValue ?? 0,
                requests: (raw["requests"] as? NSNumber)?.intValue ?? 0,
                chats: topChats))
        }
        let pc = (root["per_call_cost"] as? [String: Any]) ?? [:]
        return Snapshot(todaySpend: (lastDay["usd"] as? NSNumber)?.doubleValue,
                        todayRequests: (lastDay["requests"] as? NSNumber)?.intValue,
                        spendDate: activity["last_date"] as? String,
                        spendSource: (activity["source"] as? String) ?? "credit_delta",
                        liveSpentToday: (root["spent_since_midnight_usd"] as? NSNumber)?.doubleValue,
                        liveSince: root["spent_baseline_at"] as? String,
                        creditRemaining: (root["credit_remaining"] as? NSNumber)?.doubleValue,
                        creditTotal: (root["credit_total"] as? NSNumber)?.doubleValue,
                        models: models,
                        folders: folders,
                        perCallPriced: (pc["priced_rows"] as? NSNumber)?.intValue ?? 0,
                        perCallOk: (pc["ok_rows"] as? NSNumber)?.intValue ?? 0,
                        perCallUsd: (pc["total_usd"] as? NSNumber)?.doubleValue ?? 0,
                        updated: all["updated"] as? String ?? "")
    }
}
