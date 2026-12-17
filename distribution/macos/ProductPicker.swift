import AppKit
import ApplicationServices
import ScreenCaptureKit
import Vision

// Retain only the two product words and their positions in the sidebar.
struct ProductWord {
    let name: String
    let box: CGRect

    static func read(_ image: CGImage, in area: CGRect) throws -> [ProductWord] {
        let request = VNRecognizeTextRequest()
        request.recognitionLevel = .accurate
        request.recognitionLanguages = ["en-US"]
        request.usesLanguageCorrection = false
        request.customWords = ["Codex", "ChatGPT"]
        try VNImageRequestHandler(cgImage: image, options: [:]).perform([request])
        return (request.results ?? []).compactMap { line in
            guard let text = line.topCandidates(1).first, text.confidence >= 0.6 else { return nil }
            let value = text.string.lowercased().trimmingCharacters(in: .whitespacesAndNewlines)
            // Disclosure and checkmark glyphs vary by zoom, font and locale.
            let components = value.split(whereSeparator: { !$0.isLetter && !$0.isNumber })
            guard let first = components.first, ["chatgpt", "codex"].contains(first),
                  components.count == 1 || (components.count == 2 && components.last == "v")
            else { return nil }
            let name = String(first)
            let b = line.boundingBox
            let box = CGRect(x: area.minX + b.minX * area.width,
                             y: area.minY + (1 - b.maxY) * area.height,
                             width: b.width * area.width, height: b.height * area.height)
            return ProductWord(name: name, box: box)
        }
    }
}

struct ProductLayout {
    let current: String
    let rows: [ProductWord]

    init?(_ words: [ProductWord], header: CGRect) {
        let titles = words.filter { header.insetBy(dx: -4, dy: -3).contains($0.center) }
        guard titles.count == 1, let title = titles.first else { return nil }
        let choices = words.filter {
            $0.box.midY > header.maxY + 3 && $0.box.midY < header.maxY + 155 &&
            abs($0.box.minX - title.box.minX) < 48
        }.sorted { $0.box.midY < $1.box.midY }
        guard choices.isEmpty || (choices.map(\.name) == ["chatgpt", "codex"] &&
            abs(choices[0].box.minX - choices[1].box.minX) < 15 &&
            (26...94).contains(choices[1].box.midY - choices[0].box.midY)) else { return nil }
        current = title.name
        rows = choices
    }
}

extension ProductWord {
    var center: CGPoint { CGPoint(x: box.midX, y: box.midY) }
}

extension AXUIElement {
    var bounds: CGRect? {
        guard let p = point, let raw = read("AXSize"), CFGetTypeID(raw) == AXValueGetTypeID() else { return nil }
        var size = CGSize.zero
        guard AXValueGetValue(raw as! AXValue, .cgSize, &size) else { return nil }
        return CGRect(origin: p, size: size)
    }

    var supported: [String] {
        var list: CFArray?
        guard AXUIElementCopyActionNames(self, &list) == .success else { return [] }
        return list as? [String] ?? []
    }

    var pressable: Bool {
        supported.contains("AXPress") && read("AXEnabled") as? Bool != false
    }

    func belongs(to window: AXUIElement) -> Bool {
        if let win = read("AXWindow") { return CFEqual(win, window) }
        var node = self
        for _ in 0..<32 {
            guard let parent = node.read("AXParent"), CFGetTypeID(parent) == AXUIElementGetTypeID() else { return false }
            if CFEqual(parent, window) { return true }
            node = parent as! AXUIElement
        }
        return false
    }
}

// The pointer never moves. Use the word to locate a real, pressable element in
// the same window. Reject a row covering both labels or a background window.
func productControl(_ word: ProductWord, other: ProductWord?, app: AXUIElement,
                window: AXUIElement, pid: pid_t) -> AXUIElement? {
    var ref: AXUIElement?
    guard AXUIElementCopyElementAtPosition(app, Float(word.center.x), Float(word.center.y), &ref) == .success,
          var node = ref else { return nil }
    for _ in 0..<8 {
        var owner: pid_t = 0
        guard AXUIElementGetPid(node, &owner) == .success, owner == pid else { return nil }
        let trigger = other == nil
        let roles = trigger ? ["AXPopUpButton", "AXMenuButton", "AXButton", "AXGroup"] :
            ["AXMenuItem", "AXButton", "AXRadioButton", "AXGroup", "AXCheckBox"]
        if let box = node.bounds, box.insetBy(dx: -2, dy: -2).contains(word.center),
           other.map({ !box.contains($0.center) }) ?? true,
           box.width < 400, box.height < 100, roles.contains(node.role),
           node.read("AXEnabled") as? Bool != false, node.belongs(to: window),
           node.pressable || (trigger && node.supported.contains("AXShowMenu")) {
            return node
        }
        guard let parent = node.read("AXParent"), CFGetTypeID(parent) == AXUIElementGetTypeID() else { return nil }
        node = parent as! AXUIElement
    }
    return nil
}

@available(macOS 14.0, *)
final class SidebarFrame {
    // The launch helper has no storyboard or application event loop. Initialize
    // the window server on the main thread before ScreenCaptureKit callbacks.
    static func prepare() {
        precondition(Thread.isMainThread)
        _ = NSApplication.shared
        _ = NSScreen.screens
        _ = CGMainDisplayID()
    }

    private let done = DispatchSemaphore(value: 0)
    private var image: CGImage?

    func capture(pid: pid_t, frame: CGRect, area: CGRect, display: Bool = false) -> CGImage? {
        guard frame.contains(area), area.width <= 272, area.height <= 240 else { return nil }
        let captureWindow: (SCShareableContent?, Error?) -> Void = { content, _ in
            let matches = content?.windows.filter {
                $0.owningApplication?.processID == pid && $0.windowLayer == 0 &&
                abs($0.frame.minX - frame.minX) < 2 && abs($0.frame.minY - frame.minY) < 2 &&
                abs($0.frame.width - frame.width) < 2 && abs($0.frame.height - frame.height) < 2
            }
            guard let matches, matches.count == 1, let target = matches.first else {
                #if TESTING
                print("Fixture window match", frame, content?.windows.filter { $0.owningApplication?.processID == pid }.map { $0.frame } ?? [])
                #endif
                self.done.signal()
                return
            }
            let filter: SCContentFilter
            let config = SCStreamConfiguration()
            if display {
                // Only the same verified window is included. This path handles
                // compositors which ignore a single-window source rectangle.
                guard let screen = content?.displays.first(where: { $0.frame.contains(area) }) else {
                    self.done.signal()
                    return
                }
                filter = SCContentFilter(display: screen, including: [target])
                config.sourceRect = area.offsetBy(dx: -screen.frame.minX, dy: -screen.frame.minY)
                config.ignoreShadowsDisplay = true
            } else {
                filter = SCContentFilter(desktopIndependentWindow: target)
                config.ignoreShadowsSingleWindow = true
                config.sourceRect = area.offsetBy(dx: -frame.minX, dy: -frame.minY)
            }
            config.showsCursor = false
            config.width = Int(area.width) * 2
            config.height = Int(area.height) * 2
            config.scalesToFit = true
            SCScreenshotManager.captureImage(contentFilter: filter, configuration: config) { cg, error in
                #if TESTING
                if let error { print("Fixture capture", error) }
                #endif
                self.image = cg
                self.done.signal()
            }
        }
        #if TESTING
        guard #available(macOS 14.4, *), pid == getpid() else { return nil }
        SCShareableContent.getCurrentProcessShareableContent(completionHandler: captureWindow)
        #else
        SCShareableContent.getExcludingDesktopWindows(true, onScreenWindowsOnly: true, completionHandler: captureWindow)
        #endif
        let deadline = ProcessInfo.processInfo.systemUptime + 4
        while done.wait(timeout: .now() + 0.01) != .success {
            if ProcessInfo.processInfo.systemUptime > deadline {
                #if TESTING
                print("Frame timeout")
                #endif
                return nil
            }
            RunLoop.current.run(until: Date(timeIntervalSinceNow: 0.01))
        }
        return image
    }
}

// The accessible popup can describe only the chevron, or expose AXShowMenu
// instead of AXPress. Find the label independently before locating its owner.
func visibleLayout(_ words: [ProductWord], frame: CGRect) -> (ProductWord, ProductLayout)? {
    let candidates = words.filter {
        (0...75).contains($0.box.minX - frame.minX) &&
        (32...144).contains($0.box.midY - frame.minY) &&
        (10...38).contains($0.box.height)
    }.sorted { $0.box.midY < $1.box.midY }
    guard let title = candidates.first, words.count == 1 || words.count == 3,
          let layout = ProductLayout(words, header: title.box.insetBy(dx: -4, dy: -5)),
          layout.rows.count == words.count - 1 else { return nil }
    return (title, layout)
}

// Enlarge and normalize a label separately from nearby icons and captions.
// Areas bound recognition only. They are never used as input coordinates.
func labelWords(_ image: CGImage, area: CGRect, box: CGRect,
                metrics: inout [String: Int]) -> [ProductWord]? {
    guard area.contains(box), (26...230).contains(box.width),
          (14...70).contains(box.height) else { return nil }
    let scaleX = CGFloat(image.width) / area.width
    let scaleY = CGFloat(image.height) / area.height
    let rect = CGRect(x: (box.minX - area.minX) * scaleX, y: (box.minY - area.minY) * scaleY,
                      width: box.width * scaleX, height: box.height * scaleY)
    guard let crop = image.cropping(to: rect.integral) else { return nil }
    let w = crop.width * 2
    let h = crop.height * 2
    guard let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8,
                              bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(),
                              bitmapInfo: CGImageAlphaInfo.none.rawValue), let data = ctx.data else { return nil }
    ctx.interpolationQuality = .high
    ctx.draw(crop, in: CGRect(x: 0, y: 0, width: w, height: h))
    let values = UnsafeMutableBufferPointer(start: data.assumingMemoryBound(to: UInt8.self), count: w * h)
    let low = Int(values.min() ?? 0)
    let high = Int(values.max() ?? 0)
    metrics["contrast"] = high - low
    guard high - low > 24 else { return nil }
    let dark = values.filter { Int($0) < (low + high) / 2 }.count > w * h / 2
    for i in values.indices {
        let x = (Int(values[i]) - low) * 255 / (high - low)
        values[i] = UInt8(dark ? 255 - x : x)
    }
    guard let enlarged = ctx.makeImage(),
          let title = try? ProductWord.read(enlarged, in: box), title.count == 1 else { return nil }
    return title
}

func focusedWords(_ image: CGImage, area: CGRect, header: CGRect,
                  metrics: inout [String: Int]) -> [ProductWord]? {
    let box = CGRect(x: header.minX, y: header.minY,
                     width: header.width - 19, height: header.height)
    guard let title = labelWords(image, area: area, box: box, metrics: &metrics) else { return nil }
    metrics["focused"] = 1
    return title
}

// A renderer may combine a product with its description into one OCR line.
// Require two independently recognized labels in order and still resolve both
// to separate actionable controls in the verified app window.
func focusedMenu(_ image: CGImage, area: CGRect, header: CGRect) -> [ProductWord] {
    let scale = max(0.82, min(1.25, header.height / 32))
    var metrics = [String:Int]()
    var words = [ProductWord]()
    for (expected, offset) in [("chatgpt", 32.0), ("codex", 86.0)] {
        let box = CGRect(x: header.minX, y: header.midY + offset * scale,
                         width: 101 * scale, height: 25 * scale)
        guard let name = labelWords(image, area: area, box: box, metrics: &metrics)?.first,
              name.name == expected else { return [] }
        words.append(name)
    }
    return words
}

@available(macOS 14.0, *)
func sidebarLayout(_ frame: CGRect, pid: pid_t, header: CGRect?, expectMenu: Bool,
                   metrics: inout [String: Int]) -> (ProductWord, ProductLayout)? {
    let area = CGRect(x: frame.minX, y: frame.minY + 22, width: 252, height: 240)
    for display in [false, true] {
        guard let image = SidebarFrame().capture(pid: pid, frame: frame, area: area, display: display) else { continue }
        metrics["display"] = display ? 1 : 0
        guard var words = try? ProductWord.read(image, in: area) else { continue }
        metrics["products"] = words.count
        if let header {
            let inHeader = words.filter { header.insetBy(dx: -2, dy: -2).contains($0.center) }
            guard inHeader.count <= 1 else { return nil }
            if inHeader.isEmpty, let title = focusedWords(image, area: area, header: header, metrics: &metrics) {
                words += title
            }
        }
        if expectMenu, let header, words.count == 1 {
            let rows = focusedMenu(image, area: area, header: header)
            metrics["focusedRows"] = rows.count
            words += rows
        }
        if let match = visibleLayout(words, frame: frame) {
            if expectMenu && match.1.rows.isEmpty && !display { continue }
            return match
        }
    }
    return nil
}

func readProduct(_ scan: inout Scan<AXUIElement>, app: AXUIElement, window: AXUIElement, pid: pid_t, expectMenu: Bool) {
    guard scan.status == nil, let frame = window.bounds else {
        scan.status = scan.status ?? "sidebar_unavailable"
        return
    }
    if let box = scan.picker.popups.first?.bounds {
        scan.metrics["popupWidth"] = Int(box.width)
        scan.metrics["popupY"] = Int(box.minY - frame.minY)
    }
    guard #available(macOS 14.0, *) else { scan.status = "visual_unsupported"; return }
    guard CGPreflightScreenCaptureAccess() else {
        scan.status = "screen_permission_required"
        return
    }
    let header = scan.picker.popups.count == 1 ? scan.picker.popups.first?.bounds : nil
    guard let (title, layout) = sidebarLayout(frame, pid: pid, header: header, expectMenu: expectMenu, metrics: &scan.metrics),
          window.bounds == frame else {
        scan.status = scan.metrics["display"] == nil ? "sidebar_capture_failed" : "product_unreadable"
        return
    }
    if !scan.picker.triggers.isEmpty && scan.picker.current != layout.current {
        scan.status = "conflicting_views"
        return
    }
    // A tiny popup beside the title is useful even when hit-testing the
    // actual word yields just a static text node.
    let adjacent = scan.picker.popups.filter {
        guard let box = $0.bounds, $0.belongs(to: window), box.width < 300, box.height < 80 else { return false }
        return abs(box.midY - title.box.midY) < 18 &&
            box.insetBy(dx: -25, dy: -3).intersects(title.box)
    }
    let hit = productControl(title, other: nil, app: app, window: window, pid: pid)
    guard let popup = hit ?? (adjacent.count == 1 ? adjacent.first : nil) else {
        scan.status = "header_unavailable"
        return
    }
    scan.metrics["press"] = popup.pressable ? 1 : 0
    scan.metrics["showMenu"] = popup.supported.contains("AXShowMenu") ? 1 : 0
    scan.picker.triggers = [(layout.current, popup)]
    scan.observed.insert(layout.current)
    guard layout.rows.count == 2 else {
        if !scan.picker.options.isEmpty { scan.status = "conflicting_views" }
        return
    }
    var items = [(String, AXUIElement)]()
    for (index, word) in layout.rows.enumerated() {
        let other = layout.rows[1 - index]
        let hit = productControl(word, other: other, app: app, window: window, pid: pid)
        let known = scan.picker.options.filter {
            guard $0.0 == word.name, let box = $0.1.bounds else { return false }
            return box.contains(word.center) && !box.contains(other.center) && $0.1.belongs(to: window)
        }
        guard let row = hit ?? (known.count == 1 ? known.first?.1 : nil) else {
            scan.status = "row_unavailable"
            return
        }
        items.append((word.name, row))
    }
    guard !CFEqual(items[0].1, items[1].1) else {
        scan.status = "row_unavailable"
        return
    }
    scan.picker.options = items
    scan.metrics["options"] = items.count
}

// A separate, explicitly selected input method for Electron controls that
// advertise an AX action but ignore it. Never retry a failed action this way.
// The caller cannot pass points. Only the recognized product controls qualify.
func pressInApp(_ node: AXUIElement, window: AXUIElement, app: NSRunningApplication) -> Bool {
    guard app.isActive, let box = node.bounds, let frame = window.bounds, frame.contains(box),
          box.width > 5, box.width < 345, box.height > 5, box.height < 98,
          box.midX - frame.minX < 270, box.midY - frame.minY < 265 else { return false }
    let p = CGPoint(x: box.midX, y: box.midY)
    var ref: AXUIElement?
    guard AXUIElementCopyElementAtPosition(AXUIElementCreateSystemWide(), Float(p.x), Float(p.y), &ref) == .success,
          var hit = ref else { return false }
    for _ in 0..<8 {
        if CFEqual(hit, node) { break }
        guard let parent = hit.read("AXParent"), CFGetTypeID(parent) == AXUIElementGetTypeID() else { return false }
        hit = parent as! AXUIElement
    }
    guard CFEqual(hit, node), node.belongs(to: window), node.bounds == box,
          let down = CGEvent(mouseEventSource: nil, mouseType: .leftMouseDown, mouseCursorPosition: p, mouseButton: .left),
          let up = CGEvent(mouseEventSource: nil, mouseType: .leftMouseUp, mouseCursorPosition: p, mouseButton: .left),
          app.isActive, !app.isTerminated else { return false }
    for event in [down, up] {
        event.flags = []
        event.setIntegerValueField(.mouseEventClickState, value: 1)
        event.postToPid(app.processIdentifier)
    }
    return true
}
