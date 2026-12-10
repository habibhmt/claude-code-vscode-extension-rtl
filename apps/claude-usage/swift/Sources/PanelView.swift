import SwiftUI

/// Panel view in the OLD 186 app's visual language (Habib, 23 Nov 2026 17:56 and 18:26:
/// two screenshots — "this is a sample"), and **English-only text** (Habib 18:28:
/// "کلا فارسی نباشه توش"). Reference: `git show b6b2c52^:swift/Sources/PanelView.swift`.
/// Rules: continuous rows (no card per model) · 9pt dim label · 13pt rounded coloured
/// percent · 3pt hairline bar · thresholds on **used**: ≥90 red, ≥70 amber, else green.
final class UsageStore: ObservableObject {
    @Published var oc: OpenCode.Snapshot?
    @Published var or: OpenRouter.Snapshot?
    @Published var asari: Asari.Snapshot?
    @Published var ocTick: Bool
    @Published var orTick: Bool
    /// فهرستِ کاملِ فولدرها — در store است، نه `@State`: زنجیرهٔ swiftc این پروژه
    /// پلاگینِ ماکروی SwiftUI را ندارد (سنجیده ۲۹ نوامبر: خطای SwiftUIMacros).
    @Published var allFolders = false
    /// فیدِ تبِ Calls — از `calls.json`، نوشتهٔ masraf_jam (فاز ۴ سند ۵۳).
    @Published var calls: Calls.Feed?
    /// فیلترها؛ "*" یعنی همه.
    @Published var fApp = "*"
    @Published var fHarness = "*"
    @Published var fModel = "*"
    @Published var fState = "all"
    var onTickChanged: (() -> Void)?

    init() {
        ocTick = UsagePanelController.tickValue(UsagePanelController.ocTickKey)
        orTick = UsagePanelController.tickValue(UsagePanelController.orTickKey)
    }

    /// `asari` بی‌پیش‌فرض: فراخوانیِ بی‌آن خطای کامپایل است، نه تبِ خالی.
    func set(oc: OpenCode.Snapshot?, or: OpenRouter.Snapshot?, asari: Asari.Snapshot?,
             calls: Calls.Feed? = nil) {
        self.oc = oc
        self.or = or
        self.asari = asari
        if let calls { self.calls = calls }
    }

    func toggleOC() {
        ocTick.toggle()
        UserDefaults.standard.set(ocTick, forKey: UsagePanelController.ocTickKey)
        onTickChanged?()
    }

    func toggleOR() {
        orTick.toggle()
        UserDefaults.standard.set(orTick, forKey: UsagePanelController.orTickKey)
        onTickChanged?()
    }
}

// MARK: - Primitives
private func vazir(_ size: CGFloat, _ weight: Font.Weight = .regular) -> Font {
    if NSFont(name: "Vazirmatn", size: size) != nil {
        return .custom("Vazirmatn", size: size).weight(weight)
    }
    return .system(size: size, weight: weight)
}

private func T(_ s: String, _ size: CGFloat, _ weight: Font.Weight = .regular) -> Text {
    Text(s).font(vazir(size, weight))
}

/// Reference thresholds, on **used percent**: ≥90 red · ≥70 amber · else green.
private func colorForUsed(_ used: Double) -> Color {
    if used >= 90 { return .red }
    if used >= 70 { return .orange }
    return .green
}

/// Reference hairline bar: 3pt tall, width = used percent.
private struct Hairline: View {
    let used: Double
    var body: some View {
        GeometryReader { geo in
            ZStack(alignment: .leading) {
                Capsule().fill(Color.white.opacity(0.10))
                Capsule().fill(colorForUsed(used))
                    .frame(width: max(1.5, geo.size.width * min(1, max(0, used / 100))))
            }
        }
        .frame(height: 3)
    }
}

/// One reference row: label + coloured percent + hairline + detail line.
private struct MetricRow: View {
    let label: String
    /// عددی که نشان داده می‌شود (درصدِ مصرف؛ برای «مانده» درصدِ مانده).
    /// تهی ⇒ «—»، نه ۰٪ ساختگی (گزارشِ ۲۹ نوامبر: پنجرهٔ نامعلوم ۰٪ دیده می‌شد).
    let used: Double?
    /// کسری که نوار پر می‌کند و رنگ از آن می‌آید؛ تهی ⇒ همان `used`.
    /// بدونِ این، ردیفِ «Credit left ۴٪» نوارِ ۹۶٪ می‌گرفت (سنجیده ۲۳ نوامبر ۱۸:۴۷).
    var barUsed: Double? = nil
    var detail: String? = nil

    var body: some View {
        let fill = barUsed ?? used ?? 0
        VStack(alignment: .leading, spacing: 3) {
            HStack(alignment: .firstTextBaseline) {
                T(label, 9, .medium).foregroundStyle(.secondary)
                Spacer()
                Text(used.map { String(format: "%.0f%%", $0) } ?? "—")
                    .font(.system(size: 13, weight: .semibold, design: .rounded))
                    .monospacedDigit()
                    .foregroundStyle(used == nil ? Color.secondary : colorForUsed(fill))
            }
            Hairline(used: fill)
            if let detail {
                Text(detail)
                    .font(.system(size: 10, design: .monospaced))
                    .foregroundStyle(.secondary)
            }
        }
        .padding(.vertical, 3)
    }
}

// MARK: - OpenCode tab
private struct OpenCodeTab: View {
    @ObservedObject var store: UsageStore

    private func clock(_ iso: String?) -> String {
        guard let iso, iso.count >= 16 else { return "" }
        return String(iso.dropFirst(11).prefix(5))
    }
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 8) {
                if let oc = store.oc {
                    if let fresh = oc.freshness {
                        HStack(spacing: 6) {
                            if fresh.stale {
                                Image(systemName: "exclamationmark.triangle.fill").foregroundStyle(.orange)
                            }
                            T(fresh.text, 9, fresh.stale ? .medium : .regular)
                                .foregroundStyle(fresh.stale ? AnyShapeStyle(.orange) : AnyShapeStyle(.secondary))
                        }
                    }
                    if let err = oc.gatewayError {
                        T("gateway: " + err + " — limits are last known", 9)
                            .foregroundStyle(.orange)
                    }
                    group("Limits") {
                        MetricRow(label: "Session", used: oc.rolling)
                        MetricRow(label: "Weekly", used: oc.weekly)
                        MetricRow(label: "Monthly", used: oc.monthly)
                    }
                    group("Models") {
                        ForEach(oc.models.filter { $0.cap > 0 || $0.spent > 0 }, id: \.id) { model in
                            MetricRow(label: model.name,
                                      used: model.used,
                                      detail: OpenCode.money(model.spent)
                                              + " of " + OpenCode.money(model.cap))
                        }
                        let idle = oc.models.filter { $0.cap == 0 && $0.spent == 0 }
                        if !idle.isEmpty {
                            T(idle.count == 1 ? "1 idle model hidden"
                                              : "\(idle.count) idle models hidden", 10)
                                .foregroundStyle(.secondary)
                        }
                    }
                    if !oc.folderGroups.isEmpty {
                        group("Folders (month)") {
                            ForEach(folderRows(oc.folderGroups), id: \.label) { folder in
                                folderRow(folder)
                                ForEach(Array(folder.chats.prefix(3).enumerated()), id: \.offset) { _, chat in
                                    chatRow(chat)
                                }
                                if folder.chats.count > 3 {
                                    T("+\(folder.chats.count - 3) more chats", 9)
                                        .foregroundStyle(.tertiary)
                                        .padding(.leading, 10)
                                }
                            }
                            if let more = hiddenFolders(oc.folderGroups) {
                                Button(action: { store.allFolders = true }) {
                                    T(more, 9).padding(.top, 2)
                                }
                                .buttonStyle(.plain)
                                .foregroundStyle(.secondary)
                            }
                        }
                    }
                    if oc.unknownRequests > 0 {
                        VStack(alignment: .leading, spacing: 1) {
                            HStack(spacing: 6) {
                                Image(systemName: "questionmark.circle").foregroundStyle(.orange)
                                T("Unattributed (before tracking)", 10, .medium)
                                Spacer()
                                Text(OpenCode.money(oc.unknownCost))
                                    .font(.system(size: 11, weight: .semibold, design: .monospaced))
                            }
                            HStack {
                                Spacer()
                                Text("\(oc.unknownRequests) req")
                                    .font(.system(size: 9, design: .monospaced))
                                    .foregroundStyle(.secondary)
                            }
                        }
                        .padding(.vertical, 2)
                    }
                    if let honesty = oc.honestyNote {
                        HStack(spacing: 6) {
                            Image(systemName: "info.circle").foregroundStyle(.secondary)
                            T(honesty, 9).foregroundStyle(.secondary)
                        }
                        .padding(.top, 2)
                    }
                } else {
                    T("—", 12).foregroundStyle(.secondary)
                }
            }
            .padding(14)
        }
    }

    /// چهار فولدرِ گران، وگرنه همه — انتخاب یک‌جا تا آزمودنی باشد.
    private func folderRows(_ groups: [OpenCode.FolderGroup]) -> [OpenCode.FolderGroup] {
        store.allFolders ? groups : Array(groups.prefix(4))
    }

    /// خطِ «+N more folders» — تهی یعنی چیزی پنهان نمانده (گزارشِ ۲۹ نوامبر: بی‌نشانه نماند).
    private func hiddenFolders(_ groups: [OpenCode.FolderGroup]) -> String? {
        let hidden = groups.dropFirst(folderRows(groups).count)
        guard !hidden.isEmpty else { return nil }
        let rest = hidden.reduce(0) { $0 + $1.cost }
        return "+\(hidden.count) more folders · " + OpenCode.money(rest)
    }

    /// سرِ فولدر: مسیرِ دو بخشِ آخر + جمعِ فولدر + شمارِ چت‌ها.
    private func folderRow(_ folder: OpenCode.FolderGroup) -> some View {
        HStack(spacing: 6) {
            T(folder.label.split(separator: "/").suffix(2).joined(separator: "/"), 10, .semibold)
                .lineLimit(1)
            Spacer()
            Text(OpenCode.money(folder.cost))
                .font(.system(size: 10, weight: .medium, design: .monospaced))
            Text(folder.chats.count == 1 ? "· 1 chat" : "· \(folder.chats.count) chats")
                .font(.system(size: 9, design: .monospaced))
                .foregroundStyle(.secondary)
        }
        .padding(.top, 4)
    }

    /// یک چت زیرِ فولدرش: اسم (نه شناسه)، جمع، و زیرش شکستِ هزینه مدل‌به‌مدل + شمارِ درخواست.
    private func chatRow(_ chat: OpenCode.ChatCost) -> some View {
        VStack(alignment: .leading, spacing: 1) {
            HStack(spacing: 6) {
                T(chat.title.isEmpty ? "chat " + clock(chat.first) : chat.title, 10, .medium)
                    .lineLimit(1)
                Spacer()
                Text(OpenCode.money(chat.cost))
                    .font(.system(size: 11, weight: .semibold, design: .monospaced))
            }
            HStack(spacing: 6) {
                T(chat.models.prefix(2)
                    .map { "\($0.name) " + OpenCode.money($0.cost) }
                    .joined(separator: " · "), 9)
                    .foregroundStyle(.secondary)
                    .lineLimit(1)
                Spacer()
                Text("\(chat.requests) req")
                    .font(.system(size: 9, design: .monospaced))
                    .foregroundStyle(.secondary)
            }
        }
        .padding(.leading, 10)
        .padding(.vertical, 1)
    }

    private func group<Content: View>(_ title: String, @ViewBuilder content: () -> Content) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            T(title, 9, .semibold).foregroundStyle(.secondary).padding(.top, 6)
            content()
        }
    }
}

// MARK: - OpenRouter tab
private struct OpenRouterTab: View {
    @ObservedObject var store: UsageStore

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 6) {
                if let or = store.or {
                    if let fresh = or.freshness {
                        HStack(spacing: 6) {
                            if fresh.stale {
                                Image(systemName: "exclamationmark.triangle.fill").foregroundStyle(.orange)
                            }
                            T(fresh.text, 9, fresh.stale ? .medium : .regular)
                                .foregroundStyle(fresh.stale ? AnyShapeStyle(.orange) : AnyShapeStyle(.secondary))
                        }
                    }
                    HStack(alignment: .firstTextBaseline) {
                        T(or.spendLabel, 9, .medium).foregroundStyle(.secondary)
                        Spacer()
                        // عددِ نبود ⇒ «—»؛ هرگز $0.00 ساختگی (۲۶ نوامبر ۲۰۲۶).
                        Text(or.todaySpend.map(OpenCode.money) ?? "—")
                            .font(.system(size: 20, weight: .semibold, design: .rounded))
                        Text(or.todayRequests.map { "\($0) req" } ?? "— req")
                            .font(.system(size: 10, design: .monospaced))
                            .foregroundStyle(.secondary)
                    }
                    if let when = or.spendDate {
                        T("spend date " + when + " (UTC)", 9).foregroundStyle(.secondary)
                    }
                    if let live = or.liveText {
                        T(live, 9).foregroundStyle(.secondary)
                    }
                    if let left = or.creditRemaining, let total = or.creditTotal, total > 0 {
                        MetricRow(label: "Credit left",
                                  used: 100 * left / total,
                                  barUsed: 100 * (total - left) / total,
                                  detail: OpenCode.money(left) + " of " + OpenCode.money(total))
                    }
                    if !or.models.isEmpty {
                        T("By model", 9, .semibold).foregroundStyle(.secondary).padding(.top, 6)
                        ForEach(Array(or.models.prefix(10))) { model in
                            HStack {
                                T(model.name, 10).lineLimit(1)
                                Spacer()
                                Text(OpenCode.money(model.usd))
                                    .font(.system(size: 10, design: .monospaced))
                            }
                            .padding(.top, 4)
                        }
                    }
                    if or.perCallPriced > 0 {
                        T("Per-call priced: \(or.perCallPriced)/\(or.perCallOk) ok · " + OpenCode.money(or.perCallUsd), 9)
                            .foregroundStyle(.secondary)
                            .padding(.top, 6)
                    }
                    if !or.folders.isEmpty {
                        T("Folders (month)", 9, .semibold).foregroundStyle(.secondary).padding(.top, 6)
                        ForEach(Array(or.folders.prefix(8))) { folder in
                            HStack(spacing: 6) {
                                T(folder.label.split(separator: "/").suffix(2).joined(separator: "/"), 10, .semibold)
                                    .lineLimit(1)
                                Spacer()
                                Text(OpenCode.money(folder.cost))
                                    .font(.system(size: 10, weight: .medium, design: .monospaced))
                                Text("· \(folder.requests) req")
                                    .font(.system(size: 9, design: .monospaced))
                                    .foregroundStyle(.secondary)
                            }
                            .padding(.top, 3)
                            ForEach(Array(folder.chats.prefix(3))) { chat in
                                HStack(spacing: 6) {
                                    T(chat.title.isEmpty ? String(chat.sessionId.prefix(8)) : chat.title, 9)
                                        .foregroundStyle(.secondary)
                                        .lineLimit(1)
                                    Spacer()
                                    Text(OpenCode.money(chat.cost))
                                        .font(.system(size: 9, design: .monospaced))
                                        .foregroundStyle(.secondary)
                                }
                                .padding(.leading, 10)
                            }
                        }
                    }
                } else {
                    T("—", 12).foregroundStyle(.secondary)
                }
            }
            .padding(14)
        }
    }
}

// MARK: - Calls tab
/// فاز ۴ سند ۵۳: ساعت · اپ · هارنس · مدل · پرووایدر · توکن · دلار · چت، با فیلتر.
/// تازه‌ترین اول؛ ردیفِ شکست رنگِ جدا دارد و علتش نوشته می‌شود.
private struct CallsTab: View {
    @ObservedObject var store: UsageStore

    private func picker(_ title: String, _ key: String, _ current: String,
                        _ options: [String]) -> some View {
        Picker(title, selection: Binding(
            get: { current },
            set: { value in
                switch key {
                case "app": store.fApp = value
                case "harness": store.fHarness = value
                default: store.fModel = value
                }
            })) {
            Text("All").tag("*")
            ForEach(options, id: \.self) { Text($0).tag($0) }
        }
        .labelsHidden()
        .frame(maxWidth: 120)
    }

    private func filtered(_ feed: Calls.Feed) -> [Calls.Call] {
        var filter = Calls.Filter()
        filter.app = store.fApp == "*" ? nil : store.fApp
        filter.harness = store.fHarness == "*" ? nil : store.fHarness
        filter.model = store.fModel == "*" ? nil : store.fModel
        filter.okOnly = store.fState == "ok"
        filter.failedOnly = store.fState == "failed"
        return Calls.apply(feed.rows, filter)
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 6) {
                if let feed = store.calls {
                    if let fresh = feed.freshness {
                        HStack(spacing: 6) {
                            if fresh.stale {
                                Image(systemName: "exclamationmark.triangle.fill").foregroundStyle(.orange)
                            }
                            T(fresh.text, 9, fresh.stale ? .medium : .regular)
                                .foregroundStyle(fresh.stale ? AnyShapeStyle(.orange) : AnyShapeStyle(.secondary))
                        }
                    }
                    HStack(spacing: 6) {
                        picker("App", "app", store.fApp, Calls.options(feed.rows, "app"))
                        picker("Harness", "harness", store.fHarness, Calls.options(feed.rows, "harness"))
                        picker("Model", "model", store.fModel, Calls.options(feed.rows, "model"))
                        Picker("Status", selection: $store.fState) {
                            Text("All").tag("all")
                            Text("OK").tag("ok")
                            Text("Failed").tag("failed")
                        }
                        .labelsHidden()
                        .frame(maxWidth: 90)
                    }
                    let rows = filtered(feed)
                    T("\(rows.count) of \(feed.rows.count) recent · \(feed.total) all time", 9)
                        .foregroundStyle(.secondary)
                    ForEach(rows) { call in
                        HStack(alignment: .firstTextBaseline, spacing: 6) {
                            Text(call.clock)
                                .font(.system(size: 9, design: .monospaced))
                                .foregroundStyle(.secondary)
                            T(call.client, 9).lineLimit(1)
                            T(call.model ?? "—", 9).lineLimit(1)
                            Spacer()
                            Text(call.ok ? call.tokens : "✕ \(call.status)")
                                .font(.system(size: 9, design: .monospaced))
                                .foregroundStyle(call.ok ? Color.secondary : Color.red)
                            Text(call.cost.map(OpenCode.money) ?? "—")
                                .font(.system(size: 9, design: .monospaced))
                        }
                        if let error = call.error, !error.isEmpty {
                            T(error, 9).foregroundStyle(.red).lineLimit(1).padding(.leading, 10)
                        }
                    }
                } else {
                    T("—", 12).foregroundStyle(.secondary)
                }
            }
            .padding(14)
        }
    }
}

// MARK: - Asari tab
private struct AsariTab: View {
    @ObservedObject var store: UsageStore

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 8) {
                if let a = store.asari {
                    MetricRow(label: "Asari credit used", used: a.usedPercent,
                              barUsed: a.usedPercent, detail: a.creditText)
                    T(a.todayText, 11).foregroundStyle(.secondary)
                    T(a.monthText, 11).foregroundStyle(.secondary)
                    T(a.coverageText, 10).foregroundStyle(.secondary)
                    if let fresh = a.freshness {
                        T(fresh.text, 9)
                            .foregroundStyle(fresh.stale ? Color.orange : Color.secondary)
                    }
                } else {
                    T("No Asari credit data — truth-summary.json has no asari_credit", 11)
                        .foregroundStyle(.secondary)
                }
                Spacer()
            }
            .padding(14)
        }
    }
}

// MARK: - Root
struct UsageRootView: View {
    @ObservedObject var store: UsageStore
    var onRefresh: () -> Void = {}
    var onClose: () -> Void = {}

    var body: some View {
        TabView {
            OpenCodeTab(store: store).tabItem { Text("OpenCode") }
            OpenRouterTab(store: store).tabItem { Text("OpenRouter") }
            AsariTab(store: store).tabItem { Text("Asari") }
            CallsTab(store: store).tabItem { Text("Calls") }
        }
        .padding(.top, 8)
        .safeAreaInset(edge: .bottom) {
            HStack(spacing: 12) {
                Toggle("OpenCode in menu bar", isOn: Binding(get: { store.ocTick }, set: { _ in store.toggleOC() }))
                    .toggleStyle(.checkbox)
                Toggle("OpenRouter in menu bar", isOn: Binding(get: { store.orTick }, set: { _ in store.toggleOR() }))
                    .toggleStyle(.checkbox)
                Spacer()
                Button("Refresh", action: onRefresh)
                Button("Close", action: onClose)
            }
            .font(vazir(10))
            .padding(.horizontal, 14)
            .padding(.vertical, 6)
        }
    }
}
