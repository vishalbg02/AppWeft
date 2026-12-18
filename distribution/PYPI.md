# App Weft

Connect Claude Code and local Codex over MCP. Let one assistant read a brief and the other check the implementation. Both can use the same review thread, choose a model and reasoning effort per turn, and save results in a project folder.

[Watch the 96-second demo](https://vishalbg02.github.io/AppWeft/#movie) · [Try the checkout bug](https://vishalbg02.github.io/AppWeft/#shop) · [Explore all 13 MCP tools](https://vishalbg02.github.io/AppWeft/tools/) · [GitHub](https://github.com/vishalbg02/AppWeft)

## Install

Use a Python 3.11+ virtual environment on macOS or Windows. Open the terminal in a trusted project folder.

```sh
python -m pip install --upgrade appweft
appweft tools
appweft dashboard
```

Prefer Node? Run `npx --yes appweft@0.4.3 dashboard` with Node 20+ on Apple Silicon or Windows x64. The [npm launcher](https://www.npmjs.com/package/appweft) downloads the native GitHub ZIP and verifies its SHA-256 before extraction. Choose one installation.

For a desktop MCP client, run `appweft config` from your trusted project to print absolute paths. For manual setup, run the installed executable with `--project /absolute/path/to/project mcp`. Use the full executable path if the client cannot see your virtual environment. [Client setup and permissions](https://github.com/vishalbg02/AppWeft#quick-start).

## Catch a $5 checkout bug

Sign in to both clients. Download and extract the [Paper Club example](https://vishalbg02.github.io/AppWeft/paper-club.zip). Open the extracted folder and inspect `launch.json`. The three requests send the sample offer, price sheet, code and earlier answers to the selected providers. Provider permissions and usage limits apply.

```sh
appweft call submit "@launch.json"
appweft overview
```

Claude Code reads the offer. Codex checks the shipping rule. Claude compares the proposed fix with three order values. Read the reports before editing the code and run `python check.py` to verify the result.

The server runs locally. Connected clients can read project files and history. App Weft uses signed-in Claude Code and local Codex sessions. Ordinary ChatGPT Chat, Work and Claude Cowork tabs are separate. [Security guide](https://github.com/vishalbg02/AppWeft/blob/main/SECURITY.md).

## Version 0.4.3

Nine MCP tools now explain how to choose compatible models and reasoning effort, resume unfinished jobs and recover a saved file. All 13 tool names remain available. When restoring a file, App Weft accepts an identical copy and protects a different file from being overwritten. Use a new path to keep both versions.

[Compare two covers locally](https://vishalbg02.github.io/AppWeft/#compare) using Chrome or Playwright Chromium. The sample makes no model requests.
