// Exercise both directions without requiring permission or touching a live client.
import Foundation

@main struct ModeSelectorTests {
    static func main() {
        testViews()
        testProductWords()
        testMenu()
        for client in [Client.chatgpt, .claude] {
            let other = client.work
            func tab(_ name: String, _ active: Bool?, enabled: Bool = true) -> Tab<String> {
                Tab(node: name, name: name, selected: active, enabled: enabled)
            }
            let chat = tab("chat", true)
            let work = tab(other, false)
            let initial = Scan(groups: [[chat, work]])
            let changed = Scan(groups: [[tab("chat", false), tab(other, true)]])
            func forbidden(_ node: String) -> Bool { fatalError("Unexpected press") }
            for group in [
                [], [[chat]], [[work]], [[chat], [work]], [[chat, work, work]],
                [[chat, work], [chat, work]], [[chat, tab(other, nil)]],
                [[chat, tab(other, true)]], [[tab("chat", false), work]],
                [[chat, tab(other, false, enabled: false)]]
            ] {
                let blocked = select(client, other, scan: { Scan(groups: group) }, press: forbidden, pause: {})
                precondition(blocked.status == "no_verified_switch" && !blocked.pressed)
            }
            for (mode, status) in [("inspect", "detected"), ("chat", "already_selected"),
                                    (client == .claude ? "work" : "cowork", "invalid_mode")] {
                let result = select(client, mode, scan: { initial }, press: forbidden, pause: {})
                precondition(result.status == status && !result.pressed)
            }
            let partial = Scan(status: "scan_incomplete", groups: initial.groups)
            let blocked = select(client, other, scan: { partial }, press: forbidden, pause: {})
            precondition(blocked.status == "scan_incomplete")
            func simulate(_ mode: String, _ readings: [Scan<String>], _ expected: String, ok: Bool = true) {
                var index = 0
                var attempts = 0
                let result = select(client, mode, scan: {
                    defer { index += 1 }
                    return readings[min(index, readings.count - 1)]
                }, press: { name in
                    precondition(name == mode)
                    attempts += 1
                    return ok
                }, pause: {})
                precondition(attempts == 1 && result.status == expected && result.pressed)
                if expected == "selected" { precondition(result.active == mode && index >= 3) }
            }
            simulate(other, [initial, initial, changed, changed], "selected")
            simulate("chat", [changed, initial, initial], "selected")
            simulate(other, [initial, changed, initial], "selection_unconfirmed")
            simulate(other, [initial, changed, partial], "selection_unconfirmed")
            simulate(other, [initial], "selection_unconfirmed")
            simulate(other, [initial], "press_unconfirmed", ok: false)
        }
        print("PASS both tab pairs, ambiguous controls and interrupted selection")
    }
}

func testViews() {
    precondition(pickerLabel(["codex", "chatgpt"], row: false) == nil)
    precondition(pickerLabel(["chatgpt create, learn, and explore"], row: true) == "chatgpt")
    precondition(pickerLabel(["codex build, debug, and ship"], row: true) == "codex")
    precondition(pickerLabel(["codex settings"], row: false) == nil)
    for destination in ["codex", "chatgpt"] {
        let source = destination == "codex" ? "chatgpt" : "codex"
        let initial = Scan(picker: Picker(triggers: [(source, "trigger")]))
        let open = Scan(picker: Picker(triggers: [(source, "trigger")], options: [("chatgpt", "chatgpt"), ("codex", "codex")]))
        let duplicate = Scan(picker: Picker(triggers: [(source, "trigger")], options: [("codex", "codex"), ("codex", "codex")]))
        let done = Scan(picker: Picker(triggers: [(destination, "trigger")]))
        func exercise(_ steps: [Scan<String>], _ expected: [String], _ status: String) {
            var actions = [String]()
            var reads = steps.makeIterator()
            let result = pick(destination, initial: initial, scan: { reads.next() ?? initial },
                              same: ==, press: { actions.append($0); return true }, pause: {})
            precondition(result.status == status && actions == expected)
        }
        exercise([initial, initial, open, done, done], ["trigger", destination], "selected")
        exercise([open, open, done, done], [destination], "selected")
        exercise([initial, duplicate], ["trigger"], "press_unconfirmed")
        exercise([done], [], "window_changed")
        exercise([initial, open, done, initial], ["trigger", destination], "selection_unconfirmed")
    }
    for name in ["claude", "code"] {
        let group = Scan(groups: [["claude", "code"].map { Tab(node: $0, name: $0, selected: $0 == name, enabled: true) }])
        precondition(group.result(.claude).active == name)
        let rejected = select(.claude, "cowork", scan: { group }, press: { _ in fatalError() }, pause: {})
        precondition(rejected.status == "mode_unavailable")
    }
}

func testMenu() {
    let header = Scan(metrics: ["new chat": 1], picker: Picker(popups:["popup"]))
    var open = header
    open.picker.options = [("chatgpt", "chatgpt"), ("codex", "codex")]
    open.picker.marked = ["codex"]
    func exercise(_ mode: String, _ reading: Scan<String>, _ expected: [String], _ status: String) {
        var actions = [String]()
        var reads = [header, reading, header].makeIterator()
        let result = menu(mode, initial: header, scan: { reads.next() ?? header }, same: ==,
                          press: { actions.append($0); return true }, pause: {})
        precondition(result.status == status && actions == expected)
    }
    exercise("probe", open, ["popup","popup"], "menu_verified")
    exercise("chatgpt", open, ["popup","chatgpt"], "selection_unconfirmed")
    open.picker.marked = ["chatgpt", "codex"]
    exercise("chatgpt", open, ["popup"], "press_unconfirmed")
    open.picker.marked = []
    exercise("chatgpt", open, ["popup"], "press_unconfirmed")
    var duplicate = header
    duplicate.picker.popups.append("another")
    let rejected = menu("chatgpt", initial: duplicate, scan: { header }, same: ==,
                        press: { _ in fatalError() }, pause: {})
    precondition(rejected.status == "no_verified_switch")
}

func testProductWords() {
    let header = CGRect(x: 800, y: 110, width: 128, height: 32)
    func word(_ name: String, _ y: CGFloat, dx: CGFloat = 0) -> ProductWord {
        ProductWord(name: name, box: CGRect(x: 812 + dx, y: y, width: 57, height: 14))
    }
    for view in ["chatgpt", "codex"] {
        let title = word(view, 118)
        let chat = word("chatgpt", 155)
        let code = word("codex", 208)
        precondition(ProductLayout([title], header: header)?.current == view)
        precondition(ProductLayout([code, title, chat], header: header)?.rows.count == 2)
        for invalid in [[title, title], [chat, code], [title, chat], [title, code],
                        [title, chat, code, code], [title, chat, word("codex", 158)],
                        [title, word("codex", 155), word("chatgpt", 208)],
                        [title, chat, word("codex", 208, dx: 28)]] {
            precondition(ProductLayout(invalid, header: header) == nil)
        }
    }
}
