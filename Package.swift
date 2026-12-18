// swift-tools-version: 5.9
import PackageDescription

// Give SwiftPM and CodeQL a build target for the optional macOS helper.
// distribution/macos/build.py still creates and signs the local app bundle.
let package = Package(
    name: "AppWeftSidebar",
    platforms: [.macOS(.v13)],
    targets: [
        .executableTarget(
            name: "AppWeftSidebar",
            path: "distribution/macos",
            exclude: ["build.py", "check.py"],
            sources: ["ModeSelector.swift", "ProductPicker.swift"]
        )
    ]
)
