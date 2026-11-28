// Metadata/focus for the owned emulator PID only; never capture the user's desktop.
import AppKit
import CoreGraphics
let pid = pid_t(CommandLine.arguments[1])!
if CommandLine.arguments[2] == "focus" {
    NSRunningApplication(processIdentifier: pid)?.activate(options: [])
} else {
    let windows = CGWindowListCopyWindowInfo(.optionAll, kCGNullWindowID) as? [[String: Any]] ?? []
    let title = CommandLine.arguments.count > 3 ? CommandLine.arguments[3] : ""
    let owned = windows.filter {
        ($0[kCGWindowOwnerPID as String] as? Int) == Int(pid) && ($0[kCGWindowLayer as String] as? Int) == 0 &&
        (title.isEmpty || ($0[kCGWindowName as String] as? String ?? "").contains(title))
    }
    let largest = owned.max { a, b in
        func area(_ w: [String: Any]) -> Double {
            let r = w[kCGWindowBounds as String] as? [String: Double] ?? [:]
            return (r["Width"] ?? 0) * (r["Height"] ?? 0)
        }
        return area(a) < area(b)
    }
    if let number = largest?[kCGWindowNumber as String] as? Int { print(number) }
}
