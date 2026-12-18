# App Weft

Connect Claude Code and local Codex to one project over MCP. Keep the extracted folder intact. Compare the ZIP's SHA-256 with [SHA256SUMS on the matching GitHub release](https://github.com/vishalbg02/AppWeft/releases) before running it. Native builds lack trusted publisher signatures. Keep system protections enabled.

## Start from the extracted folder

- **Apple Silicon** · Open Terminal in the folder containing the executable and run `./appweft`.
- **Windows x64** · Choose **Extract All**, then open `appweft.exe`.
- **Cross-platform Python ZIP** · If the archive contains `start.py`, install [uv](https://docs.astral.sh/uv/) and open `App Weft.command` on Mac or `App Weft.cmd` on Windows. This option downloads its runtime and dependencies on first use.

Sign in to Claude Code or local Codex, or both for a two-way review. Choose a dedicated project folder. Connect only the clients you use, then restart them. The dashboard runs while the setup window stays open.

## First check

Ask your connected assistant to list the App Weft jobs for this project. A new project returns an empty list. To try a review, use the [sample checkout project](https://vishalbg02.github.io/AppWeft/#shop). Automatic requests may send files and thread history to providers and use your plan limits. Read SECURITY.md before using private projects.

[Setup and troubleshooting](https://github.com/vishalbg02/AppWeft#quick-start) · [MCP tool examples](https://vishalbg02.github.io/AppWeft/tools/)
