import AppKit
import ApplicationServices
import Security

enum Client: String {
    case chatgpt, claude

    var bundle: String {
        self == .chatgpt ? "com.openai.codex" : "com.anthropic.claudefordesktop"
    }
    var team: String { self == .chatgpt ? "2DC432GLL2" : "Q6L2SF6YDW" }
    var work: String { self == .chatgpt ? "work" : "cowork" }

    var views: [String] { self == .chatgpt ? ["chatgpt", "codex"] : ["claude", "code"] }

    func authentic(_ pid: pid_t) -> Bool {
        var code: SecCode?
        var requirement: SecRequirement?
        let rule = "anchor apple generic and identifier \"\(bundle)\" and certificate leaf[subject.OU] = \"\(team)\""
        let attributes = [kSecGuestAttributePid as String: NSNumber(value: pid)] as CFDictionary
        guard SecCodeCopyGuestWithAttributes(nil, attributes, [], &code) == errSecSuccess,
              let code,
              SecRequirementCreateWithString(rule as CFString, [], &requirement) == errSecSuccess,
              let requirement else { return false }
        return SecCodeCheckValidity(code, [], requirement) == errSecSuccess
    }
}

struct Report: Codable {
    let status: String
    var active: String?
    var observed: [String] = []
    var pressed: Bool = false
    var metrics: [String: Int]?
}

struct Tab<Node> {
    let node: Node
    let name: String
    let selected: Bool?
    let enabled: Bool
}

struct Scan<Node> {
    var status: String?
    var groups: [[Tab<Node>]] = []
    var observed = Set<String>()
    var metrics = [String: Int]()
    var picker = Picker<Node>()

    func pair(_ client: Client) -> [Tab<Node>]? {
        let pairs = groups.filter { group in
            let names = group.map(\.name)
            return (names.contains("chat") && names.contains(client.work)) ||
                (client == .claude && Set(names) == Set(client.views))
        }
        guard status == nil, pairs.count == 1, let tabs = pairs.first,
              Set(tabs.map(\.name)).count == tabs.count,
              tabs.allSatisfy({ $0.selected != nil && $0.enabled }),
              tabs.filter({ $0.selected == true }).count == 1 else { return nil }
        return tabs
    }

    func result(_ client: Client) -> Report {
        let active = status == nil ? pair(client)?.first { $0.selected == true }?.name ?? picker.current : nil
        return Report(status: status ?? (active == nil ? "no_verified_switch" : "detected"),
                      active: active, observed: observed.sorted(), metrics: metrics)
    }
}

// Nothing here has a prompt, clipboard, keyboard or message-content API.
func select<Node>(_ client: Client, _ mode: String, scan: () -> Scan<Node>,
                  press: (Node) -> Bool, pause: () -> Void) -> Report {
    guard (["inspect", "chat", client.work] + client.views).contains(mode) else { return Report(status: "invalid_mode") }
    let initial = scan()
    let report = initial.result(client)
    guard mode != "inspect", let current = report.active else { return report }
    if mode == current { return Report(status: "already_selected", active: current) }
    guard let tab = initial.pair(client)?.first(where: { $0.name == mode }) else { return Report(status: "mode_unavailable", observed: report.observed) }
    // One action only. Even a failed AX call can have reached the app.
    guard press(tab.node) else { return Report(status: "press_unconfirmed", pressed: true) }
    var confirmed = false
    for _ in 0..<10 {
        pause()
        let reading = scan().result(client)
        if reading.status == "no_verified_switch" && !confirmed { continue }
        guard let selected = reading.active, selected == current || selected == mode else { break }
        if selected == mode {
            if confirmed { return Report(status: "selected", active: mode, pressed: true) }
            confirmed = true
        } else if confirmed { break }
    }
    return Report(status: "selection_unconfirmed", pressed: true)
}

extension AXUIElement {
    func read(_ key: String) -> AnyObject? {
        var value: CFTypeRef?
        guard AXUIElementCopyAttributeValue(self, key as CFString, &value) == .success else { return nil }
        return value
    }
    var children: [AXUIElement] { read("AXChildren") as? [AXUIElement] ?? [] }
    var role: String { read("AXRole") as? String ?? "" }
}

extension AXUIElement {
    var point: CGPoint? {
        guard let attr = read("AXPosition"), CFGetTypeID(attr) == AXValueGetTypeID() else { return nil }
        var p = CGPoint.zero
        return AXValueGetValue(attr as! AXValue, .cgPoint, &p) ? p : nil
    }

    var labels: [String] {
        ["AXTitle", "AXDescription", "AXHelp", "AXValue"].compactMap {
            (read($0) as? String)?.lowercased().split(whereSeparator: { $0.isWhitespace }).joined(separator: " ")
        }
    }

    // Electron can put a popup's accessible name on its child text nodes.
    func captions(_ depth: Int = 4) -> [String] {
        if depth == 0 { return [] }
        return children.prefix(8).flatMap { child -> [String] in
            switch child.role {
            case "AXStaticText": return child.labels
            case "AXGroup", "AXHeading", "AXGenericContainer": return child.labels + child.captions(depth - 1)
            default: return []
            }
        }
    }
}

func pickerLabel(_ labels: [String], row: Bool) -> String? {
    let pairs = ["codex": "build, debug, and ship", "chatgpt": "create, learn, and explore"]
    let matches = pairs.compactMap { name, detail -> String? in
        let forms = row ? [name, name + " " + detail, name + ", " + detail]
            : [name, name + ", switch mode", "switch mode, " + name, "switch mode: " + name,
               name + " mode", "current mode: " + name]
        let allowed = Set(forms + (row ? [] : [
            "switch mode (\(name))", "switch mode (currently \(name))", "switch mode, currently \(name)",
            "switch modes: " + name, "switch product: " + name, "current product: " + name,
            name + ", switch product", name + ", switch modes", name + ", menu",
            "switch workspace, " + name, "change mode, " + name, "select mode, " + name
        ]))
        let matched = labels.contains { text in
            if allowed.contains(text) { return true }
            let words = text.split(whereSeparator: { !$0.isLetter }).joined(separator: " ")
            if row { return words == name + " " + detail.replacingOccurrences(of: ",", with: "") }
            return [name, name + " menu", name + " switcher", "current mode " + name,
                    name + " switch mode", "switch mode " + name, name + " switch product",
                    "mode " + name, "switch product " + name, "current view " + name].contains(words)
        }
        return matched ? name : nil
    }
    return matches.count == 1 ? matches[0] : nil
}

struct Picker<Node> {
    var triggers = [(String, Node)]()
    var options = [(String, Node)]()
    var popups = [Node]()
    var marked = Set<String>()

    var markedView: String? {
        guard options.count == 2, Set(options.map({ $0.0 })) == ["chatgpt", "codex"],
              marked.count == 1, let name = marked.first, ["chatgpt", "codex"].contains(name)
        else { return nil }
        return name
    }

    var current: String? { triggers.count == 1 ? triggers.first?.0 : nil }
    func destination(_ name: String) -> Node? {
        guard current != nil, options.count == 2,
              Set(options.map { $0.0 }) == ["chatgpt", "codex"] else { return nil }
        return options.first { $0.0 == name }?.1
    }
}

// Only compare names in the app's sidebar header. Hit testing retrieves
// accessibility elements, never clicks at a position or reads screen pixels.
func headerLabels(node: AXUIElement, point: CGPoint) -> [String] {
    var labels = node.labels + node.captions()
    if let ref = node.read("AXTitleUIElement"), CFGetTypeID(ref) == AXUIElementGetTypeID() {
        labels += (ref as! AXUIElement).labels
    }
    guard let raw = node.read("AXSize"), CFGetTypeID(raw) == AXValueGetTypeID() else { return labels }
    var size = CGSize.zero
    guard AXValueGetValue(raw as! AXValue, .cgSize, &size), size.width > 10, size.height > 8,
          size.width < 375, size.height < 90 else { return labels }
    var pid: pid_t = 0
    guard AXUIElementGetPid(node, &pid) == .success else { return labels }
    let application = AXUIElementCreateApplication(pid)
    for fraction in [0.25, 0.5] {
        var ref: AXUIElement?
        if AXUIElementCopyElementAtPosition(application, Float(point.x + size.width * fraction),
                                            Float(point.y + size.height / 2), &ref) == .success,
           let leaf = ref, leaf.role == "AXStaticText" {
            var ancestor = leaf
            for _ in 0..<5 {
                guard let parent = ancestor.read("AXParent"), CFGetTypeID(parent) == AXUIElementGetTypeID() else { break }
                ancestor = parent as! AXUIElement
                if CFEqual(ancestor, node) {
                    labels += leaf.labels
                    break
                }
            }
        }
    }
    return labels
}

func classify(_ node: AXUIElement, role: String, parent: String, window: AXUIElement,
              scan: inout Scan<AXUIElement>) {
    guard let p = node.point, let origin = window.point,
          (0...360).contains(p.x - origin.x), (0...285).contains(p.y - origin.y),
          node.read("AXEnabled") as? Bool != false else { return }
    let menu = parent == "AXMenu" || role == "AXMenuItem"
    let all = headerLabels(node: node, point: p)
    let subtitle = all.contains { $0.contains("create, learn, and explore") || $0.contains("build, debug, and ship") }
    if menu || subtitle {
        if let name = pickerLabel(all, row: true) {
            scan.picker.options.append((name, node))
            let mark = node.read("AXMenuItemMarkChar") as? String ?? ""
            if node.read("AXSelected") as? Bool == true || node.read("AXValue") as? Bool == true ||
                ["✓", "✔", "●"].contains(mark) || all.contains(name + ", selected") {
                scan.picker.marked.insert(name)
            }
        }
        return
    }
    guard p.y - origin.y < 145, p.x - origin.x < 150 else { return }
    scan.metrics["header." + role, default: 0] += 1
    let popup = role == "AXPopUpButton" || role == "AXMenuButton" ||
                node.read("AXHasPopup") as? Bool == true || node.read("AXExpanded") != nil
    let switcher = all.contains { ["switch mode", "select mode", "switch product", "switch modes",
                                  "switch between chatgpt and codex", "app switcher"].contains($0) }
    guard popup || switcher || (role == "AXButton" && p.x - origin.x < 70) else { return }
    // The unique popup sits just above New chat in the expanded sidebar.
    if role == "AXPopUpButton", p.x - origin.x < 75, p.y - origin.y >= 30,
       node.read("AXEnabled") as? Bool == true {
        scan.picker.popups.append(node)
    }
    if let name = pickerLabel(all, row: false) {
        scan.picker.triggers.append((name, node))
    } else if popup || switcher {
        scan.metrics["unlabelledPicker", default: 0] += 1
    }
}

// Explicit menu probe for renderers that expose a popup without its caption.
// Press only a unique sidebar popup, then require an exact, marked pair.
// A probe can open and close a popup. It never chooses a destination.
func menu<Node>(_ mode: String, initial: Scan<Node>, scan: () -> Scan<Node>,
                same: (Node, Node) -> Bool, press: (Node) -> Bool, pause: () -> Void) -> Report {
    func header(_ s: Scan<Node>) -> Node? {
        guard s.status == nil, s.picker.popups.count == 1,
              s.metrics["new chat", default: 0] > 0 else { return nil }
        return s.picker.popups[0]
    }
    let probe = mode == "probe"
    let unavailable = Report(status: "no_verified_switch", metrics: initial.metrics)
    guard let popup = header(initial), let fresh = header(scan()), same(popup, fresh) else { return unavailable }
    let failure = Report(status: "press_unconfirmed", pressed: true)
    if initial.picker.options.isEmpty && !press(popup) { return failure }
    for _ in 0..<4 {
        pause()
        let reading = scan()
        guard reading.status == nil else { return failure }
        if reading.picker.options.isEmpty { continue }
        guard let current = reading.picker.markedView,
              initial.picker.current == nil || initial.picker.current == current else {
            return Report(status: "press_unconfirmed", pressed: true, metrics: reading.metrics)
        }
        if probe || current == mode {
            guard let dismiss = header(reading), same(dismiss, popup), press(dismiss) else { return failure }
            pause()
            let closed = scan()
            guard closed.status == nil, closed.picker.options.isEmpty else { return failure }
            return Report(status: "menu_verified", active: current, pressed: true)
        }
        guard let option = reading.picker.options.first(where: { $0.0 == mode }),
              press(option.1) else { return failure }
        // Separate probes are required for confirmation when the title is hidden.
        return Report(status: "selection_unconfirmed", pressed: true)
    }
    return failure
}

func pick<Node>(_ mode: String, initial: Scan<Node>, scan: () -> Scan<Node>,
                same: (Node, Node) -> Bool, press: (Node) -> Bool, pause: () -> Void) -> Report {
    let picker = initial.picker
    guard initial.status == nil, let current = picker.current else {
        return Report(status: initial.status ?? "mode_unavailable", observed: initial.observed.sorted())
    }
    guard current != mode else { return Report(status: "already_selected", active: current) }
    let failure = Report(status: "press_unconfirmed", pressed: true)
    let recheck = scan()
    guard recheck.status == nil, recheck.picker.current == current,
          same(picker.triggers[0].1, recheck.picker.triggers[0].1) else {
        return Report(status: "window_changed")
    }
    if recheck.picker.options.isEmpty {
        guard press(recheck.picker.triggers[0].1) else { return failure }
    }
    for _ in 0..<4 {
        pause()
        let open = scan()
        guard open.status == nil, open.picker.current == current else {
            return Report(status: "press_unconfirmed", pressed: true, metrics: open.metrics)
        }
        if open.picker.options.isEmpty { continue }
        guard let node = open.picker.destination(mode), press(node) else { return failure }
        var confirmed = false
        for _ in 0..<7 {
            pause()
            let result = scan()
            if !confirmed && ["sidebar_unavailable", "product_unreadable", "conflicting_views", "row_unavailable"].contains(result.status ?? "") { continue }
            guard result.status == nil else { break }
            if result.picker.current == mode && result.picker.options.isEmpty {
                if confirmed { return Report(status: "selected", active: mode, pressed: true) }
                confirmed = true
            } else if confirmed { break }
        }
        return Report(status: "selection_unconfirmed", pressed: true)
    }
    return failure
}

func inspect(_ window: AXUIElement, client: Client) -> Scan<AXUIElement> {
    var scan = Scan<AXUIElement>()
    let deadline = ProcessInfo.processInfo.systemUptime + 3
    var queue = [window]
    var index = 0
    let controls = ["AXRadioButton", "AXButton", "AXTab", "AXCheckBox", "AXPopUpButton", "AXMenuButton", "AXMenuItem"]
    let groups = ["AXTabGroup", "AXRadioGroup", "AXToolbar", "AXGroup"]
    let ignored = ["AXStaticText", "AXTextField", "AXTextArea", "AXLink", "AXList", "AXTable",
                   "AXOutline", "AXImage", "AXRow", "AXHeading", "AXArticle"]
    while index < queue.count {
        guard queue.count <= 2000, ProcessInfo.processInfo.systemUptime < deadline else {
            scan.status = "scan_incomplete"
            break
        }
        let parent = queue[index]
        index += 1
        let role = parent.role
        if controls.contains(role) { continue }
        if ["AXWebArea", "AXTabGroup", "AXRadioGroup", "AXToolbar"].contains(role) {
            scan.metrics[role, default: 0] += 1
        }
        let children = parent.children
        var tabs = [Tab<AXUIElement>]()
        var unknown = false
        for child in children {
            let type = child.role
            guard controls.contains(type) else {
                // Some versions place the product menu in a sidebar list.
                if client == .chatgpt && ["AXList", "AXRow", "AXHeading"].contains(type),
                   let p = child.point, let origin = window.point,
                   (0...280).contains(p.y - origin.y), (0...320).contains(p.x - origin.x) {
                    queue.append(child)
                } else if !ignored.contains(type) { queue.append(child) }
                continue
            }
            scan.metrics["controls", default: 0] += 1
            let labels = child.labels
            if type == "AXPopUpButton" || type == "AXMenuButton" {
                scan.metrics[type, default: 0] += 1
                queue.append(contentsOf: child.children.filter { $0.role == "AXMenu" })
            }
            if client == .chatgpt {
                classify(child, role: type, parent: role, window: window, scan: &scan)
            }
            let matches = Set(labels).intersection(["chat", client.work] + client.views)
            let hints = Set(labels).intersection(["new chat", "new task", "new cowork task",
                "new work", "switch to chat", "switch to work", "switch to cowork", "switch to codex",
                "new conversation", "chat and cowork", "chat and work", "select model", "choose model"])
            for hint in hints { scan.metrics[hint, default: 0] += 1 }
            guard matches.count == 1, let name = matches.first else { unknown = true; continue }
            scan.observed.insert(name)
            scan.metrics["\(name).\(type)", default: 0] += 1
            let selected = type == "AXRadioButton"
                ? child.read("AXValue") as? Bool ?? child.read("AXSelected") as? Bool
                : child.read("AXSelected") as? Bool ?? child.read("AXValue") as? Bool
            if selected != nil { scan.metrics["\(name).state", default: 0] += 1 }
            tabs.append(Tab(node: child, name: name, selected: selected,
                            enabled: child.read("AXEnabled") as? Bool == true))
        }
        if groups.contains(role), !unknown, !tabs.isEmpty, role != "AXGroup" || tabs.allSatisfy({ $0.node.role == "AXRadioButton" }) {
            scan.groups.append(tabs)
        }
    }
    if client == .chatgpt {
        scan.metrics["triggers"] = scan.picker.triggers.count
        scan.metrics["options"] = scan.picker.options.count
        scan.metrics["popups"] = scan.picker.popups.count
        scan.metrics["marked"] = scan.picker.marked.count
        if let current = scan.picker.current { scan.observed.insert(current) }
    }
    return scan
}

func run(_ args: [String]) -> Report {
    if args == ["authorize"] {
        let options = [kAXTrustedCheckOptionPrompt.takeUnretainedValue() as String: true]
        return Report(status: AXIsProcessTrustedWithOptions(options as CFDictionary) ? "trusted" : "permission_required")
    }
    if args == ["authorize-screen"] {
        return Report(status: CGPreflightScreenCaptureAccess() || CGRequestScreenCaptureAccess()
            ? "trusted" : "screen_permission_required")
    }
    guard args.count == 2 || args.count == 3, let client = Client(rawValue: args[0]),
          args.count == 2 || ["allow-menu", "visual", "visual-click"].contains(args[2])
    else { return Report(status: "invalid_request") }
    let visual = ["visual", "visual-click"].contains(args.last ?? "")
    if visual && (client != .chatgpt || !["inspect", "chatgpt", "codex"].contains(args[1])) {
        return Report(status: "invalid_request")
    }
    guard AXIsProcessTrusted() else { return Report(status: "permission_required") }
    let apps = NSRunningApplication.runningApplications(withBundleIdentifier: client.bundle)
    guard apps.count == 1, let app = apps.first else {
        return Report(status: apps.isEmpty ? "app_not_running" : "multiple_instances")
    }
    let pid = app.processIdentifier
    guard client.authentic(pid) else { return Report(status: "identity_unverified") }
    let root = AXUIElementCreateApplication(pid)
    AXUIElementSetMessagingTimeout(root, 0.35)
    // Electron exposes renderer controls to assistive clients on request.
    if root.read("AXManualAccessibility") as? Bool != true,
       AXUIElementSetAttributeValue(root, "AXManualAccessibility" as CFString, kCFBooleanTrue) == .success {
        Thread.sleep(forTimeInterval: 0.45)
    }
    var counts = [String: Int]()
    func window() -> AXUIElement? {
        guard !app.isTerminated, !app.isHidden,
              let windows = root.read("AXWindows") as? [AXUIElement] else { return nil }
        counts["windows"] = windows.count
        let main = windows.filter { $0.read("AXSubrole") as? String == "AXStandardWindow" }
        counts["standard"] = main.count
        guard main.count == 1, let win = main.first,
              win.read("AXMinimized") as? Bool == false,
              (win.read("AXSheets") as? [AXUIElement] ?? []).isEmpty,
              windows.allSatisfy({ CFEqual($0, win) || $0.read("AXSubrole") as? String == "AXFloatingWindow" })
              else { return nil }
        return win
    }
    guard let original = window() else {
        return Report(status: "need_one_visible_window", metrics: counts)
    }
    func stable() -> Bool { window().map { CFEqual($0, original) } == true }
    var expectMenu = false
    func scan() -> Scan<AXUIElement> {
        guard stable() else { return Scan(status: "window_changed") }
        var result = inspect(original, client: client)
        if visual {
            guard app.isActive else { return Scan(status: "window_changed") }
            readProduct(&result, app: root, window: original, pid: pid, expectMenu: expectMenu)
        }
        result.metrics.merge(counts) { _, new in new }
        return stable() && (!visual || app.isActive) ? result : Scan(status: "window_changed")
    }
    // Never act after an expensive first-use Vision initialization. The user
    // can run a fresh inspection after the language model is ready.
    let deadline = ProcessInfo.processInfo.systemUptime + 13
    func actionable() -> Bool {
        stable() && app.isActive && ProcessInfo.processInfo.systemUptime < deadline && client.authentic(pid)
    }
    if client == .chatgpt && (client.views.contains(args[1]) || args[1] == "probe") {
        let initial = scan()
        func same(_ a: AXUIElement, _ b: AXUIElement) -> Bool { CFEqual(a, b) }
        func press(_ node: AXUIElement) -> Bool {
            guard actionable(), node.belongs(to: original), node.read("AXEnabled") as? Bool != false else { return false }
            let trigger = initial.picker.triggers.contains { CFEqual($0.1, node) }
            expectMenu = trigger
            if args.last == "visual-click" {
                return pressInApp(node, window: original, app: app)
            }
            let useMenu = trigger && !node.pressable && node.supported.contains("AXShowMenu")
            let action = useMenu ? "AXShowMenu" : "AXPress"
            return AXUIElementPerformAction(node, action as CFString) == .success
        }
        func pause() { Thread.sleep(forTimeInterval: 0.2) }
        if visual && initial.status != nil { return initial.result(client) }
        if args[1] == "probe" || (initial.picker.current == nil && args.last == "allow-menu") {
            return menu(args[1], initial: initial, scan: scan, same: same, press: press, pause: pause)
        }
        return pick(args[1], initial: initial, scan: scan, same: same, press: press, pause: pause)
    }
    if visual && args[1] == "inspect" {
        let snapshot = scan()
        if let current = snapshot.picker.current, snapshot.status == nil {
            return Report(status: "detected", active: current, observed: [current], metrics: snapshot.metrics)
        }
        return Report(status: snapshot.status ?? "no_verified_switch", metrics: snapshot.metrics)
    }
    return select(client, args[1], scan: scan, press: { (tab: AXUIElement) in
        guard actionable(),
              let fresh = inspect(original, client: client).pair(client),
              let dest = fresh.first(where: { $0.name == args[1] }),
              dest.selected == false, CFEqual(dest.node, tab), actionable() else { return false }
        return AXUIElementPerformAction(tab, kAXPressAction as CFString) == .success
    }, pause: { Thread.sleep(forTimeInterval: 0.12) })
}

#if !TESTING
@main struct ModeSelector {
    static func main() throws {
        if #available(macOS 14.0, *), ["visual", "visual-click", "authorize-screen"].contains(CommandLine.arguments.last ?? "") {
            SidebarFrame.prepare()
        }
        let result = run(Array(CommandLine.arguments.dropFirst()))
        FileHandle.standardOutput.write(try JSONEncoder().encode(result))
    }
}
#endif
