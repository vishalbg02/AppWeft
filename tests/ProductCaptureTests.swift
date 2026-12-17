// Opt-in integration check for a logged-in Mac desktop. TESTING restricts
// SCShareableContent to this process. The fixture has no network capability.
import AppKit

@available(macOS 14.4, *)
private final class Sidebar: NSView {
    var name = "Codex"
    var expanded = false
    override var isFlipped: Bool { true }
    override func draw(_ rect: NSRect) {
        NSColor(white: 0.14, alpha: 1).setFill()
        bounds.fill()
        func line(_ text: String, _ y: CGFloat, _ size: CGFloat, _ x: CGFloat = 25) {
            (text as NSString).draw(at: NSPoint(x: x, y: y), withAttributes: [
                .font: NSFont.systemFont(ofSize: size, weight: .medium),
                .foregroundColor: NSColor.white,
            ])
        }
        line(name, 58, 19, 15)
        if expanded {
            line("ChatGPT", 103, 14)
            line("Create, learn, and explore", 124, 12)
            line("Codex", 160, 14)
            line("Build, debug, and ship", 181, 12)
        } else {
            line("New chat", 108, 14)
        }
        line("Codex", 315, 18)
    }
}

@main struct CaptureCheck {
    static func main() throws {
        guard #available(macOS 14.4, *) else { exit(77) }
        SidebarFrame.prepare()
        NSApp.setActivationPolicy(.prohibited)
        let rect = CGRect(x: 95, y: 100, width: 480, height: 360)
        let window = NSWindow(contentRect: rect, styleMask: [.borderless], backing: .buffered, defer: false)
        let sidebar = Sidebar(frame: CGRect(origin: .zero, size: rect.size))
        window.contentView = sidebar
        window.orderBack(nil)
        defer { window.orderOut(nil) }
        let frame = CGRect(x: rect.minX, y: NSScreen.screens[0].frame.maxY - rect.maxY,
                           width: rect.width, height: rect.height)
        let area = CGRect(x: frame.minX, y: frame.minY + 22, width: 252, height: 240)
        for view in ["Codex", "ChatGPT", "Codex"] {
            for expanded in [false, true] {
                sidebar.name = view
                sidebar.expanded = expanded
                sidebar.needsDisplay = true
                window.display()
                RunLoop.current.run(until: Date(timeIntervalSinceNow: 0.25))
                guard let image = SidebarFrame().capture(pid: getpid(), frame: frame, area: area) else {
                    print("Capture of local fixture failed")
                    exit(1)
                }
                let words = try ProductWord.read(image, in: area)
                guard let (_, layout) = visibleLayout(words, frame: frame),
                      layout.current == view.lowercased(), layout.rows.count == (expanded ? 2 : 0) else {
                    print("Layout mismatch", words)
                    exit(1)
                }
                let header = CGRect(x: frame.minX + 9, y: frame.minY + 53, width: view == "Codex" ? 88 : 117, height: 34)
                var metrics = [String:Int]()
                guard focusedWords(image, area: area, header: header, metrics: &metrics)?.first?.name == view.lowercased() else {
                    print("Focused title mismatch", view, metrics)
                    exit(1)
                }
                let rows = focusedMenu(image, area: area, header: header)
                guard rows.map(\.name) == (expanded ? ["chatgpt","codex"] : []) else {
                    print("Focused menu mismatch", view, expanded)
                    exit(1)
                }
                print("PASS", view, expanded ? "open" : "closed")
            }
        }
    }
}
