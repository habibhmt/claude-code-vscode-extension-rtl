import Foundation

/// تبِ «Calls» (فاز ۴ سند ۵۳): آخرین تماس‌ها با اپ و هارنس و پوشه و مدل و وضعیت.
/// خواننده است، نه حساب‌کننده: `calls.json` را همان `masraf_jam.py` می‌نویسد و
/// هیچ عددی اینجا ساخته نمی‌شود (قانونِ ۴ سند ۵۳).
enum Calls {
    struct Call: Identifiable {
        let id: String
        let ts: String
        let app: String?
        let harness: String?
        let provider: String?
        let model: String?
        let status: Int
        let tokensIn: Int
        let tokensOut: Int
        let cost: Double?
        let session: String
        let workspace: String
        let error: String?

        var ok: Bool { status == 200 }
        var clock: String { ts.count >= 19 ? String(ts.dropFirst(11).prefix(8)) : ts }
        /// اپ و هارنس با هم، تا معلوم شود «کجا و با چه»؛ هیچ‌کدام نبود ⇒ «—».
        var client: String {
            let parts = [app, harness].compactMap { $0 }.filter { !$0.isEmpty }
            return parts.isEmpty ? "—" : parts.joined(separator: " / ")
        }
        var folder: String {
            guard !workspace.isEmpty else { return "" }
            return workspace.split(separator: "/").suffix(2).joined(separator: "/")
        }
        var tokens: String { "\(tokensIn)▸\(tokensOut)" }
    }

    struct Feed {
        let rows: [Call]
        let updated: String?
        let total: Int
        /// تازگی از `updated`؛ کهنه یعنی نویسنده نمی‌نویسد (نه اینکه تماسی نبوده).
        var freshness: (text: String, stale: Bool)? { OpenCode.freshness(updated) }
    }

    struct Filter {
        var app: String? = nil
        var harness: String? = nil
        var model: String? = nil
        var okOnly: Bool = false
        var failedOnly: Bool = false
    }

    static var path: URL { OpenCode.dir.appendingPathComponent("calls.json") }

    static func load() -> Feed? {
        guard let data = try? Data(contentsOf: path),
              let root = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any],
              let raw = root["rows"] as? [[String: Any]]
        else { return nil }
        let rows: [Call] = raw.enumerated().compactMap { index, row in
            guard let ts = row["ts"] as? String else { return nil }
            return Call(id: (row["req_id"] as? String) ?? "row-\(index)",
                        ts: ts,
                        app: row["app"] as? String,
                        harness: row["harness"] as? String,
                        provider: row["provider"] as? String,
                        model: (row["model_sent"] as? String) ?? (row["model_req"] as? String),
                        status: (row["status"] as? NSNumber)?.intValue ?? 0,
                        tokensIn: (row["tokens_in"] as? NSNumber)?.intValue ?? 0,
                        tokensOut: (row["tokens_out"] as? NSNumber)?.intValue ?? 0,
                        cost: (row["cost_list"] as? NSNumber)?.doubleValue,
                        session: (row["session"] as? String) ?? "",
                        workspace: (row["workspace"] as? String) ?? "",
                        error: row["error"] as? String)
        }
        return Feed(rows: rows, updated: root["updated"] as? String,
                    total: (root["total_rows"] as? NSNumber)?.intValue ?? rows.count)
    }

    /// فیلترِ خالص — جدا از نمایش، تا آزمون‌پذیر باشد (فاز ۴: «فیلتر را بشکن ⇒ قرمز»).
    static func apply(_ rows: [Call], _ filter: Filter) -> [Call] {
        rows.filter { row in
            if let app = filter.app, row.app != app { return false }
            if let harness = filter.harness, row.harness != harness { return false }
            if let model = filter.model, row.model != model { return false }
            if filter.okOnly && !row.ok { return false }
            if filter.failedOnly && row.ok { return false }
            return true
        }
    }

    /// گزینه‌های هر فیلتر از دادهٔ خودش — فهرستِ دستیِ اپ‌ها جایی نوشته نمی‌شود.
    static func options(_ rows: [Call], _ key: String) -> [String] {
        var seen = Set<String>()
        for row in rows {
            let value: String?
            switch key {
            case "app": value = row.app
            case "harness": value = row.harness
            case "model": value = row.model
            default: value = nil
            }
            if let value, !value.isEmpty { seen.insert(value) }
        }
        return seen.sorted()
    }
}
