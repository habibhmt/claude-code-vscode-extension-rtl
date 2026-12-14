import Foundation

/// Asari — سبدِ سومِ پول از همان `truth-summary.json` (بخشِ `asari_credit`).
/// فایل نبود/خراب بود یا بخش نبود ⇒ nil؛ اپ عددِ قبلی را نگه می‌دارد و «—» نشان
/// می‌دهد، نه $۰ ساختگی.
enum Asari {
    static var path: URL { OpenCode.path }

    struct Snapshot {
        let creditTotal: Double?
        let creditUsed: Double?
        let creditRemaining: Double?
        let todayRequests: Int?
        let todayCost: Double?
        let monthRequests: Int?
        let monthCost: Double?
        let coverage: String?
        let missing: [String]
        let unpricedRows: Int?
        let noTokenRows: Int?
        let updated: String?

        /// درصدِ مصرف برای نوار؛ بی سقف/مصرف ⇒ nil (نوار خالی، نه ۰٪ دروغ).
        var usedPercent: Double? {
            guard let total = creditTotal, total > 0, let used = creditUsed else { return nil }
            return min(100, max(0, used / total * 100))
        }

        var freshness: (text: String, stale: Bool)? { OpenCode.freshness(updated) }

        var creditText: String {
            // بی‌سقف (credit_usd برداشته شده) خرجِ واقعی نمایش داده می‌شود، نه «—»
            // (سنجیده ۱۰ دسامبر: کاربر خرجش را هم نمی‌دید).
            guard let total = creditTotal else {
                if let used = creditUsed { return "Credit used " + OpenCode.ltr(OpenCode.money(used)) }
                return "Credit —"
            }
            guard let left = creditRemaining else { return "Credit —" }
            return "Credit left " + OpenCode.ltr(OpenCode.money(left))
                + " of " + OpenCode.ltr(OpenCode.money(total))
        }

        var todayText: String {
            let cash = todayCost.map { OpenCode.ltr(OpenCode.money($0)) } ?? "—"
            let req = todayRequests.map { OpenCode.ltr("\($0) req") } ?? "— req"
            return "Today " + cash + " · " + req
        }

        var monthText: String {
            let cash = monthCost.map { OpenCode.ltr(OpenCode.money($0)) } ?? "—"
            let req = monthRequests.map { OpenCode.ltr("\($0) req") } ?? "— req"
            return "Month " + cash + " · " + req
        }

        /// هر دو شمارندهٔ honesty نمایش داده می‌شوند: `unpriced` ردیفِ سالمِ
        /// بی‌قیمت است (با یا بی‌توکن)، `no-token` زیرمجموعه‌اش. تا ۱۰ دسامبر
        /// فقط `no-token` می‌آمد و ردیفِ «توکن دارد، قیمت ندارد» ساکت می‌ماند
        /// (بازبینیِ مستقل، ۱۰ دسامبر ۲۰۲۶).
        var coverageText: String {
            let name = coverage ?? "—"
            let missingText = missing.isEmpty ? "" : " · missing: " + missing.joined(separator: ", ")
            var counts: [String] = []
            if let unpriced = unpricedRows, unpriced > 0 { counts.append("unpriced: \(unpriced)") }
            if let noToken = noTokenRows, noToken > 0 { counts.append("no-token: \(noToken)") }
            let extra = counts.isEmpty ? "" : " · " + counts.joined(separator: " · ")
            return "Coverage: " + name + missingText + extra
        }
    }

    static func load() -> Snapshot? {
        guard let data = try? Data(contentsOf: path),
              let all = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any],
              let root = all["asari_credit"] as? [String: Any]
        else { return nil }
        return Snapshot(
            creditTotal: (root["credit_total"] as? NSNumber)?.doubleValue,
            creditUsed: (root["credit_used_gateway"] as? NSNumber)?.doubleValue,
            creditRemaining: (root["credit_remaining_gateway"] as? NSNumber)?.doubleValue,
            // «req» یعنی درخواستِ سالم؛ fallback به شمارشِ کل برای فایلِ کهنه.
            todayRequests: (root["today_ok"] as? NSNumber)?.intValue
                ?? (root["today_requests"] as? NSNumber)?.intValue,
            todayCost: (root["today_cost_list"] as? NSNumber)?.doubleValue,
            monthRequests: (root["month_ok"] as? NSNumber)?.intValue
                ?? (root["month_requests"] as? NSNumber)?.intValue,
            monthCost: (root["month_cost_list"] as? NSNumber)?.doubleValue,
            coverage: root["coverage"] as? String,
            missing: (root["missing_harnesses"] as? [String]) ?? [],
            unpricedRows: (root["unpriced_rows"] as? NSNumber)?.intValue,
            noTokenRows: (root["no_token_rows"] as? NSNumber)?.intValue,
            updated: all["updated"] as? String
        )
    }
}
