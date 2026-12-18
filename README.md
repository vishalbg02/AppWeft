<p align="center"><img src="https://raw.githubusercontent.com/vishalbg02/AppWeft/v0.4.0/appweft/static/logo.png" width="88" alt=""></p>
<h1 align="center">App Weft</h1>
<p align="center"><strong>A local MCP server that lets Claude Code and Codex work together.</strong></p>
<p align="center">
<a href="https://github.com/vishalbg02/AppWeft/releases/tag/v0.4.0"><img alt="Download v0.4.0" src="https://img.shields.io/badge/download-v0.4.0-2341e9"></a>
<a href="https://github.com/vishalbg02/AppWeft/actions/workflows/checks.yml"><img alt="Cross-platform tests" src="https://github.com/vishalbg02/AppWeft/actions/workflows/checks.yml/badge.svg?branch=main"></a>
<a href="LICENSE"><img alt="Apache 2.0 license" src="https://img.shields.io/badge/license-Apache%202.0-2341e9"></a>
<a href="https://glama.ai/mcp/servers/vishalbg02/AppWeft"><img alt="App Weft on Glama" src="https://glama.ai/mcp/servers/vishalbg02/AppWeft/badges/score.svg"></a>
</p>
<p align="center">
  <a href="#quick-start">Install</a> ·
  <a href="#terminal-install">Terminal</a> ·
  <a href="#claude-desktop-extension">Claude Desktop</a> ·
  <a href="https://vishalbg02.github.io/AppWeft/models/">Model &amp; effort demo</a> ·
  <a href="https://vishalbg02.github.io/AppWeft/">Try the sample</a> ·
  <a href="https://registry.modelcontextprotocol.io/v0.1/servers/io.github.vishalbg02%2Fappweft/versions/latest">MCP Registry</a> ·
  <a href="#mcp-tools">MCP tools</a>
</p>

**Ask for a second opinion without copying code between chats.** Claude Code can send a file to Codex, make an edit, then ask Codex to check the new version on the same thread. Or start in Codex and ask Claude to write a test plan. App Weft saves the reply in your project.

<p align="center">
  <a href="https://vishalbg02.github.io/AppWeft/watch/"><img width="660" src="demo/watch/app-weft.jpg" alt="Play the App Weft demo. Claude Code and Codex fix a checkout bug."></a><br>
  <a href="https://vishalbg02.github.io/AppWeft/watch/"><strong>▶ Watch the 41-second review</strong></a> ·
  <a href="https://vishalbg02.github.io/AppWeft/watch/#try">Try the $50 checkout example</a>
</p>

The video combines an edited transcript of a real run with dashboard footage. A separate Python check verifies the change.

**New in 0.4.0** · Choose a model and reasoning effort in **both directions**. Claude Code can ask Codex for a quick first pass. Codex can send the same thread to Claude Code for a deeper review. [Watch the 21-second demo](https://vishalbg02.github.io/AppWeft/models/) or [try a two-assistant review in one command](https://vishalbg02.github.io/AppWeft/watch/#terminal).

| What you want to do | Where to start |
| --- | --- |
| Explore without signing in | [Try the sample dashboard](https://vishalbg02.github.io/AppWeft/) with simulated replies. |
| Connect your assistants | [Mac and Windows downloads](#quick-start) · [Terminal](#terminal-install) · [Claude Desktop Chat](#claude-desktop-extension) |
| Review a change or save a test plan | [Run the checkout exercise](#fix-the-checkout-bug) with Claude Code or Codex. |
| Generate website assets | [Name each image, approve a sample and resume the batch](#generate-a-batch). |

App Weft runs on your computer and speaks the **Model Context Protocol (MCP)** over stdio. **No separate App Weft account or API key is required.** Requests send selected content to the providers using your signed-in clients. Their plans, limits and permissions apply. ChatGPT Desktop handoffs use a **local Codex thread**. Ordinary cloud chats are separate.

## Quick start

Sign in to the assistants you use. For desktop apps, open Claude Desktop’s **Code** tab or ChatGPT Desktop’s **local Codex** mode once. For a two-way handoff, sign in to both. [Terminal clients work too](#terminal-install).

| Your computer | Download | Open |
| --- | --- | --- |
| Mac with Apple Silicon | [Download macOS ZIP](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.0/App-Weft-0.4.0-macOS-arm64.zip) | Unzip, open Terminal in the folder containing the `appweft` executable and run `./appweft`. |
| Windows x64 | [Download Windows ZIP](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.0/App-Weft-0.4.0-Windows-amd64.zip) | Right-click the ZIP, select **Extract All**, open the extracted folder and double-click `appweft.exe`. |

Both ZIPs include Python. [Verify your download](#portable-builds) before opening it. **These builds lack Apple and Windows publisher signatures.** If your system blocks the app, keep protections enabled and use the [terminal install](#terminal-install).

1. Paste the full path to a **dedicated project folder**. Use an empty folder or the [checkout example](#fix-the-checkout-bug).
2. Type `y` for the clients you want to connect. Press Enter to skip the others. For Claude Desktop **Chat**, skip the legacy `claude-desktop` prompt and use the [extension](#claude-desktop-extension).
3. Restart the connected client and open your project. Keep the setup window open while using the browser dashboard. MCP works after the dashboard closes. Keep the extracted files in place.

**What you’re sharing.** Claude Code connects to the current project. Codex and Claude Desktop registrations are user-wide and point to the folder you choose. Connected clients can read project files and job history, send selected content to providers and save new outputs. [Review permissions](SECURITY.md).

### Try your first handoff

With both clients connected, paste this into Claude Code and approve the tool requests you expect.

> Use App Weft to ask ChatGPT what 315 + 412 is. Pass the answer to ask_claude on the same App Weft thread, ask it to add 8 and save the answer to weft-check.txt. Wait for both jobs to finish.

Open `weft-check.txt` in the project. Look for **735**. Use a fresh filename for a second run. App Weft won’t overwrite an existing file.

### Terminal install

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) once. Run this in Terminal on macOS or PowerShell on Windows. It downloads App Weft from GitHub, fetches Python if needed and installs dependencies from your configured Python package index.

```sh
uv tool install --no-config --python 3.12 https://github.com/vishalbg02/AppWeft/releases/download/v0.4.0/appweft-0.4.0-py3-none-any.whl
```

<details>
<summary>Verify the wheel before installation</summary>

Download the [0.4.0 wheel](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.0/appweft-0.4.0-py3-none-any.whl) to a trusted folder. Open that folder in your terminal. The commands below install only if the file matches the [release checksum](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.0/SHA256SUMS). Python dependencies are resolved separately.

**macOS**

```sh
wheel=appweft-0.4.0-py3-none-any.whl
printf '%s  %s\n' 4547ce0071c68546386cac733bd0d473b48f53a86d0e8948487d719db681f791 "$wheel" | shasum -a 256 -c - &&
  uv tool install --no-config --python 3.12 "./$wheel"
```

**Windows PowerShell**

```powershell
$wheel = ".\appweft-0.4.0-py3-none-any.whl"
if ((Get-FileHash -LiteralPath $wheel -Algorithm SHA256).Hash -ne "4547ce0071c68546386cac733bd0d473b48f53a86d0e8948487d719db681f791") {
    throw "Unexpected wheel checksum. Installation stopped."
}
uv tool install --no-config --python 3.12 $wheel
```

</details>

Open a terminal in your project and run `appweft doctor` to check client versions and sign-in. If the command isn’t found, run `uv tool update-shell` and open a new terminal.

Try `appweft ask codex "Suggest three tests for a checkout page"` or `appweft ask claude "Suggest three tests for a checkout page"`. These commands use the matching signed-in client directly. MCP registration is optional for terminal use.

If Windows finds desktop Codex but misses a separate CLI, run `Get-Command codex` in PowerShell. Check that its install directory is on your PATH, restart the terminal and run `appweft --runtime terminal doctor`.

| To use App Weft in… | Run once in your project |
| --- | --- |
| Claude Code | `appweft connect claude` |
| Codex CLI or ChatGPT Desktop’s local Codex mode | `appweft connect chatgpt` |

Restart the client to load MCP. Codex and ChatGPT share a registration. Run `appweft dashboard` whenever you want to see the queue, check connections or review results.

### Claude Desktop extension

For Claude Chat, download the experimental **.mcpb** for [Apple Silicon](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.0/App-Weft-0.4.0-macOS-arm64.mcpb) or [Windows x64](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.0/App-Weft-0.4.0-Windows-amd64.mcpb). [Verify it](#portable-builds) and keep it intact. In Claude Desktop, open **Settings → Desktop app → Extensions → Manage → Install Extension**, select the file and choose your trusted folder. Check for App Weft tools in a new chat.

Extensions include Python and are unsigned. A signed-in provider is still required for replies. If your client or organization restricts [local extensions](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop), use Claude Code in your project. Avoid registering the same server twice.

<details>
<summary><strong>Other MCP clients and manual configuration</strong></summary>

Run `appweft config` from the project. Merge the generated entry into your client’s MCP settings. It includes absolute paths for apps that don’t inherit your terminal’s PATH. For clients that can find `appweft`, this minimal configuration works with the terminal install.

```json
{
  "mcpServers": {
    "appweft": {
      "command": "appweft",
      "args": ["--project", "/absolute/path/to/project", "mcp"]
    }
  }
}
```

Replace the project path before starting the client. On Windows, use forward slashes such as `C:/Users/you/Projects/sample`.

For an optional local Codex plugin, run `appweft plugin`, then `codex plugin marketplace add "PATH"` and `codex plugin add NAME@NAME-local` using the returned path and name. Use either the plugin or direct MCP registration for a project.

</details>

## See it in action

[![Dashboard with four image previews, a two-way handoff and searchable jobs](docs/dashboard.png)](https://vishalbg02.github.io/AppWeft/)

[Open the interactive demo](https://vishalbg02.github.io/AppWeft/), select `fox.png` and choose **Ask Claude**. Try “Will the ears fit a square crop?” The demo uses sample data, makes no model calls and resets on reload.

## Choose your setup

App Weft looks for each client independently. A compatible runtime is the local executable that handles requests. Use **MCP setup → Check clients** to see what’s available.

| Available clients | What works |
| --- | --- |
| Both desktop apps with compatible runtimes | Two-way handoffs without separate terminal installs. |
| Both terminal clients | Claude Code and Codex CLI can work with the desktop apps closed. Sign in to Codex with ChatGPT for persistent threads. |
| One desktop and one terminal client | Automatic discovery can use both together. |
| Only Claude Code | Ask Claude to review code, images or documents and save reports. |
| Only Codex | Ask questions, generate images, edit references or run research with a compatible account. |
| Neither | Browse saved work, manage presets or compare existing images locally. |

A missing provider returns setup guidance. Automatic requests never switch providers or fall back to the optional manual inbox. The bridge can resume a local Codex thread and share recent replies across providers. It cannot take over an existing Claude Desktop conversation or a cloud ChatGPT chat.

<details>
<summary><strong>Troubleshooting client discovery</strong></summary>

Automatic mode checks terminal installations before desktop locations. To check each source separately, run these commands.

```sh
appweft --runtime desktop doctor
appweft --runtime terminal doctor
```

Use the same flag with `dashboard`, `connect`, `config` or `call`, or set `APPWEFT_RUNTIME` to `auto`, `desktop` or `terminal`. Explicit `APPWEFT_CODEX` and `APPWEFT_CLAUDE` paths take priority. Clear overrides before testing a single source. Open the desktop Code view once if a bundled binary is missing. If that version supplies no compatible binary, install the matching standalone client. Reconnect a project if the installation moves. New jobs keep the requested discovery mode. Use consistent executable overrides across workers. Conflicting overrides stop the request before sending.

See [Claude Code MCP](https://code.claude.com/docs/en/mcp), [Codex App Server](https://learn.chatgpt.com/docs/app-server) and [verified scenarios and limits](VERIFICATION.md).

</details>

### Run a project from the terminal

From the source checkout use `uv run --locked appweft` in place of `appweft`. For a native build use the executable's full path, or `./appweft` on Mac and `.\appweft.exe` in PowerShell. Run inside your project or add `--project "path to project"`. The dashboard, terminal and MCP share a queue when they use the same folder and data directory.

```sh
appweft runtimes
appweft ask codex "Read the brief. List the two biggest risks." --attach brief.md
appweft ask claude "Suggest a test for each risk." --thread THREAD_ID --output tests.md
appweft ask codex "Review those tests for gaps." --thread THREAD_ID
```

Replace `THREAD_ID` with the **App Weft thread** printed by the first command. Each follow-up can see recent replies. Attach any source files needed by the next assistant. Use `--runtime terminal` for standalone clients or `--runtime desktop` for bundled clients. Neither route needs Accessibility or screen recording.

| Dashboard task | Terminal command |
| --- | --- |
| Check connections and project | `appweft doctor`, `appweft workspace` |
| Model, effort and usage | `appweft models codex --usage`, `appweft models claude` |
| One-off analysis | `appweft ask claude "Summarize totals" --attach report.xlsx --model sonnet --effort medium` |
| Research with sources | `appweft ask codex "Find the W3C alt text guide" --kind research --output sources.md` |
| Edit a reference | `appweft ask codex "Replace the sky" --kind image --attach coast.png --region 0 0 100 40 --output new.png` |
| Image batch | `appweft batch images.txt --sample --detach` with one `filename.png \| prompt` per line |
| History and files | `appweft overview`, `appweft jobs JOB_ID`, `appweft export JOB_ID copy.png --index 0` |
| Queue and sample approval | `appweft pause JOB_ID`, `appweft resume JOB_ID`, `appweft cancel JOB_ID`, `appweft wait JOB_ID` |
| Optional inbox | `appweft reply JOB_ID "My answer"` |
| Presets, previews, attachments, asset plans and local page review | `appweft tools` lists every MCP operation. Run `appweft call TOOL "@params.json"` with its parameter object. Images return as base64 PNG. |

For a temporary Codex session add `--mode temporary`. For a saved Codex session use `--min-remaining 15` to pause at a 15% usage reserve. Use `--preset NAME` to reuse style, ratio and folder. Image regions use left, top, right and bottom percentages. No prompt is submitted if a batch line is invalid.

Use `-` as the prompt to read standard input. Plain output puts answers on stdout and job IDs, thread IDs and saved paths on stderr. Use `--json` for the job record, which includes prompt and response data. `--detach` prints the job ID immediately, or a summary with `--json`. Reuse `--key NAME` for an identical retry in the same project. Keep private data out of shell history and logs.

`ask`, `batch` and `wait` wait up to 600 seconds by default. Use `--timeout 0` for a snapshot. Exit 0 means success or a detached submission, 1 means failure or cancellation, 2 means unfinished work or invalid command syntax and 130 means interrupted waiting. A timeout or Ctrl-C leaves the job alone. Check `appweft overview` and use `appweft wait JOB_ID` to pick up the reply. Check interrupted jobs before resuming to avoid repeating provider usage.

### Choose a session, model and effort

[![Claude Code and Codex model and effort selection in App Weft 0.4.0](demo/models/model-effort.jpg)](https://vishalbg02.github.io/AppWeft/models/)

**[Watch the 21-second walkthrough](https://vishalbg02.github.io/AppWeft/models/)** · [Landscape MP4](https://vishalbg02.github.io/AppWeft/models/model-effort.mp4) · [Portrait MP4](https://vishalbg02.github.io/AppWeft/models/model-effort-vertical.mp4)

Settings apply to the assistant **receiving** the request. Use a single App Weft thread for follow-ups. You can change the settings on each turn.

| From | Receiving tool | Example request settings |
| --- | --- | --- |
| Claude Code or Claude Desktop | `ask_chatgpt` for local Codex | A model ID from `appweft models codex` with a supported effort such as `low` |
| Codex CLI or ChatGPT Desktop’s local Codex mode | `ask_claude` for Claude Code | `model="sonnet"` with `effort="medium"` |

In the live demo, Codex returned **MAPLE 104**, Claude added seven and returned **MAPLE 111**, then Codex subtracted six and returned **MAPLE 105**. The demo shows the requested settings and the recorded replies. The available models and efforts depend on your client and plan. For Haiku, leave effort at the default.

**New in 0.4.0** · Use `appweft models codex --usage` or the MCP `routing` tool to see the choices available to your account. Finish any active jobs before upgrading, then restart connected clients.

In **New job**, choose **Send to**, then expand **Model, effort and usage** for saved Codex sessions or **Model and effort** for Claude Code and temporary Codex. Select **Load models & usage** for choices from the signed-in Codex runtime. Pick a model and effort or leave the controls blank to use the client settings. For Claude Code, select **Show model aliases** or enter a full model ID. Changing the destination clears its model, effort and reserve.

| Destination | MCP request | Session and usage |
| --- | --- | --- |
| Codex · saved thread | `ask_chatgpt` with `mode="saved"` | Reuses a local Codex thread. Supports an optional usage reserve. |
| Codex · temporary | `ask_chatgpt` with `mode="temporary"` | Runs Codex CLI in an ephemeral session. The App Weft job and any saved files remain. |
| Claude Code · temporary | `ask_claude` | Starts a fresh Claude Code process. Pass the App Weft thread ID for prior replies. |

These routes cannot select ordinary ChatGPT Chat or Work, or Claude Chat or Cowork. Explicit requests for unsupported modes fail before queueing. A different session or model does not guarantee a separate allowance. [OpenAI describes how usage varies by plan](https://help.openai.com/en/articles/20001516-managing-usage-with-gpt-6-astra-in-chatgpt-and-codex).

With automatic discovery, each provider can use a different installation. The `runtimes` field in `routing` shows which clients App Weft found. A missing provider leaves the other one available. Use `--runtime desktop` or `--runtime terminal` to restrict discovery for a test. Explicit executable overrides take precedence.

The native downloads omit the [experimental Mac view helper](docs/MAC-VIEWS.md). Standard handoffs need no screen recording or Accessibility access. Automatic ChatGPT tab switching is outside this release.

**Check before sending.** Save the following as `options.json` and run `appweft call routing "@options.json"`. This queries the signed-in client without submitting a model prompt.

```json
{"target":"chatgpt","include_usage":true}
```

The response lists available model IDs, supported effort levels, and any reported Codex usage windows with remaining percentages and reset times. Account IDs and credit balances are omitted. Claude aliases are suggestions. The client and plan determine which choices it honors.

**Protect a reserve.** Send this object to `ask_chatgpt` to request a saved session and stop before a turn when any reported Codex window has 15% or less remaining.

```json
{
  "prompt": "Review the attached checkout rule for a boundary error.",
  "attachments": ["shipping.py"],
  "mode": "saved",
  "effort": "low",
  "min_remaining": 15,
  "output": "review.md"
}
```

Add `model` with an ID returned by `routing` to request a specific model. On the saved route, effort alone selects the catalog default model. A resumed thread may inherit earlier settings. If the client cannot confirm included usage, App Weft pauses the guarded job. Resume explicitly to check again. Completed items stay completed. A reserve checks availability before sending and cannot predict the cost of the next turn. Zero or omission disables this check.

For the reverse direction, send this object to `ask_claude`.

```json
{"prompt":"Suggest three edge cases for shipping.py.","attachments":["shipping.py"],"model":"sonnet","effort":"low","output":"cases.md"}
```

Each `submit` task also accepts these controls. Choose `target="chatgpt"` for a saved Codex task. The default batch target is temporary Codex. Inbox tasks have no model settings.

## Examples

### Fix the checkout bug

The store promises free delivery from $50. A cart of exactly $50 still pays $5. [Compare the cases in your browser](https://vishalbg02.github.io/AppWeft/watch/#try) or [download the exercise ZIP](https://vishalbg02.github.io/AppWeft/watch/checkout.zip). It contains [two short Python files and instructions](demo/checkout/).

Extract the example, inspect both files and connect App Weft to the extracted folder. With Python 3 installed, run `python3 check.py` on macOS or `py check.py` on Windows. Expect the middle case to fail. Choose a starting point below.

**Claude Code → Codex** · Find, fix and recheck the bug.

```text
Use App Weft’s ask_chatgpt with shipping.py attached. Ask Codex to find
the bug and wait for the result. Make the smallest fix in shipping.py.
Use ask_chatgpt again on the same App Weft thread with the updated file
attached. Ask Codex to verify the fix. Set output to review.md and wait
for completion. Leave check.py unchanged.
```

Inspect the change and `review.md`, then run the check again. Shipping on carts of $49, $50 and $51 should now cost **$5, $0 and $0**. All three cases should pass.

**Codex → Claude Code** · Ask for tests before changing anything in a fresh copy.

```text
Use App Weft’s ask_claude with shipping.py attached. Ask for the expected
shipping fees for carts of $49, $50 and $51 in a table. Set output to
cases.md and wait for the result. Compare that table with shipping.py.
Explain the mismatch without editing the code.
```

Open `cases.md` and compare it with the failing case. A shared thread carries past replies. Attach the latest version of a file whenever you want a new review.

### Review a file with both assistants

For a code review, try this in Claude Code.

> Use App Weft's ask_chatgpt to review src/pricing.py for rounding errors. Attach the file. Return the answer and App Weft thread ID.

In a local desktop conversation, continue with the returned ID.

> Use App Weft's ask_claude on that thread to propose two regression tests. Attach src/pricing.py and save the proposal as tests-proposal.md.

To run both steps from the terminal, save this as `handoff.json` in a folder with a sample file named `brief.md`.

```json
{
  "tasks": [
    {"target":"chatgpt","prompt":"Summarize the project goals.","attachments":["brief.md"]},
    {"target":"claude","prompt":"Turn the previous summary into a checklist.","output":"checklist.md"}
  ]
}
```

Run `appweft call submit "@handoff.json"` and check `appweft jobs JOB_ID`. The second step starts automatically. Each MCP ask waits up to 25 seconds by default. If still running, poll status with the returned job ID. Reuse the **App Weft** thread field for follow-ups. The separate desktop link opens the persistent local thread. Attach source files again when switching clients. Recent completed replies are shared, limited to 24,000 characters from 20 jobs for text handoffs.

### Generate a batch

<p>
<img src="https://raw.githubusercontent.com/vishalbg02/AppWeft/main/docs/fox.png" alt="Generated orange origami fox" width="38%">
<img src="https://raw.githubusercontent.com/vishalbg02/AppWeft/main/docs/crab.png" alt="Generated red origami crab" width="38%">
</p>

In a live test, App Weft paused after the fox, used it as the style reference for the crab, then asked Claude to identify both animals. Both images were saved at 1254 × 1254 pixels. The first file stayed unchanged after resume.

In the dashboard choose **New job** and enter one image per line as `filename.png | prompt`. Or save this as `batch.json` and run `appweft call submit "@batch.json"`.

```json
{
  "key": "site-art-v1",
  "sample": true,
  "tasks": [
    {"target":"chatgpt","kind":"image","output":"art/hero.png","prompt":"A paper city at dawn, wide composition"},
    {"target":"chatgpt","kind":"image","output":"art/about.webp","prompt":"A paper workshop at dawn, close up"}
  ]
}
```

Check `appweft jobs JOB_ID`. Approve the first sample with **Resume** in the dashboard. Subsequent tasks use it as a style reference. Reuse the same key and request to retrieve the job after a lost connection. For a new version choose a new key and filenames. Output names must be unused. Pause waits for the current provider call. Cancellation cannot reverse provider usage. Review interrupted requests before retrying.

Image creation and research require a compatible Codex build and account. The desktop adapter checks the completed turn for a generated image. The temporary CLI route expects a single PNG in that thread’s local generation directory. Aspect ratios and edit boxes guide the model. Verify actual dimensions and visual results before use.

## MCP tools

Run `appweft tools` for descriptions of all 13 tools. Each operation accepts a JSON object through MCP or `appweft call TOOL "@params.json"`. Use `-` for stdin.

| Tool | Use |
| --- | --- |
| routing | [Check available models and effort levels](#choose-a-session-model-and-effort). Optionally include Codex usage windows. |
| ask_chatgpt | Start or continue a local Codex thread with ChatGPT sign-in. You can also request a temporary session. |
| ask_claude | Request a reply from the installed Claude Code client. |
| submit | Queue 1–100 ordered tasks. Options include thread, preset, sample and key. Each task takes prompt, target, kind, attachments, output and optional region. |
| jobs / status | Filter recent work by thread or inspect a job by ID. From 0.4.1, pass `{"state":"waiting"}` to jobs to find inbox requests before applying the limit. Status can wait up to 30 seconds. |
| control | Supply job and action. Choose pause, resume, cancel or reply with an answer. |
| preview / export | Get a PNG thumbnail or restore an archived file to an unused output of the same type. Use a zero-based index. |
| presets | List saved presets or supply name and value with style, ratio and folder. |
| attachment | Read an attached file by job, index and name after a fingerprint check. |
| asset_plan | Send a project screenshot to a planner. Poll status with the returned job ID for placements, crop guidance and prompts. Review before generating. |
| review | Compare up to six candidates against the first matching image selector on a trusted localhost URL. Saves desktop and mobile screenshots. Requires Chrome or Playwright Chromium. |

The dashboard defaults to ChatGPT Desktop. For backwards compatibility a submit task without a target uses the temporary Codex CLI. Use target claude for Claude Code. Use kind research for a Codex web search. App Weft checks for a search event and a URL in the answer. Verify source quality yourself.

## Local data and limits

- Use relative paths inside one trusted project. Up to five attachments per task, 32 MiB each. Input can include code, text, CSV, XLSX, text PDFs up to 100 pages, PNG, JPEG and WebP. Scans need OCR or screenshots. Spreadsheet formulas are read as stored. The assembled prompt must fit 160,000 characters.
- Output types are Markdown, TXT, JSON, CSV, PNG, JPEG and WebP. New files use atomic hard links, so use a filesystem supporting them. App Weft keeps a copy by SHA-256. For a reference edit, attach an image and optionally set region to left, top, right and bottom percentages.
- The project queue, prompts, answers and file copies persist locally in the state folder reported by `appweft doctor`. They are not encrypted by the app. Treat connected clients as trusted readers of the project and its history. Selected inputs and context go to the chosen provider. Avoid sending secrets. Review generated results before executing code or opening spreadsheet content.
- Keep the loopback dashboard URL private. It includes a temporary access token. Use review only on local development pages you control. Local sites can execute scripts in the browser.
- Set `APPWEFT_CODEX` or `APPWEFT_CLAUDE` to an executable path if discovery fails. Set `APPWEFT_DATA` consistently across clients to relocate state.

## Portable builds

[GitHub Releases](https://github.com/vishalbg02/AppWeft/releases/tag/v0.4.0) hosts the standalones, extensions, Python wheel and [small launcher ZIP](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.0/App-Weft-0.4.0.zip). The launcher requires uv and internet on first use. Extract it and run `sh "App Weft.command"` on macOS or open `App Weft.cmd` on Windows. Pass `--check` to test without connecting clients.

**Verify a download before opening it.** In your downloads folder, run the appropriate command and compare the result with [SHA256SUMS](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.0/SHA256SUMS). Substitute the actual filename for an extension or another package. Stop if the values differ.

| System | Command |
| --- | --- |
| macOS | `shasum -a 256 App-Weft-0.4.0-macOS-arm64.zip` |
| Windows PowerShell | `Get-FileHash App-Weft-0.4.0-Windows-amd64.zip -Algorithm SHA256` |

<details>
<summary><strong>Verify the immutable release and build provenance with GitHub CLI</strong></summary>

With a recent [GitHub CLI](https://cli.github.com/) installed and signed in, run both checks on the file you downloaded.

```sh
gh release verify-asset v0.4.0 App-Weft-0.4.0-Windows-amd64.zip --repo vishalbg02/AppWeft
gh attestation verify App-Weft-0.4.0-Windows-amd64.zip --repo vishalbg02/AppWeft --signer-workflow vishalbg02/AppWeft/.github/workflows/checks.yml --source-ref refs/heads/main --deny-self-hosted-runners
```

The first checks the file against the published release. The second checks which workflow built it. Add `--source-digest` with the full tag commit to the second command to pin that revision. GitHub verification cannot establish OS publisher trust or guarantee software safety. See the [signing guide](https://github.com/vishalbg02/AppWeft/blob/v0.4.0/docs/SIGNING.md).

</details>

## Remove or update

If you used a standalone ZIP, run the commands below from its folder with `./appweft --project "FULL_PATH"` on Mac or `.\appweft.exe --project "FULL_PATH"` in PowerShell in place of `appweft`. For a Claude extension, remove it from Claude Desktop’s Extensions settings.

Run `appweft disconnect claude`, `appweft disconnect chatgpt` and `appweft disconnect claude-desktop` as applicable from each connected project before moving the installation. If installed separately, remove the optional plugin and marketplace with `codex plugin remove NAME@NAME-local` and `codex plugin marketplace remove NAME-local`, substituting the name printed by `appweft plugin`. Stop the dashboard and workers. Remove the extracted installation or run `uv tool uninstall appweft` for a tool install. Project outputs and state remain. Back up anything you need before removing the specific state directory reported by doctor.

## Development

```sh
uv sync --locked --python 3.12
uv run --locked playwright install chromium
uv run --locked ruff check appweft tests distribution demo
uv run --locked ruff format --check appweft tests distribution demo
uv run --locked pytest -q
uv run --locked python distribution/build.py
```

Build outputs are the wheel, launcher ZIP and SHA256SUMS in dist. Native builds also produce a platform-specific Claude Desktop extension. For a standalone build on macOS or Windows run `uv run --locked python distribution/native.py` and then `uv run --locked python distribution/smoke.py`. GitHub Actions tests the unpacked launcher on each target OS. Full provider tests require a signed-in machine and are kept separate from CI.

Build the public sample with `python demo/build.py`, then serve `dist/site` with a local static HTTP server. The build copies a fixed set of sample and video assets and packages three files from `demo/checkout`.

## Community

If App Weft helped you finish a task, [star the project](https://github.com/vishalbg02/AppWeft) or [tell us how your first handoff went](https://github.com/vishalbg02/AppWeft/issues/new?template=first-run.yml). A report of where you got stuck is just as valuable.

[Discussions](https://github.com/vishalbg02/AppWeft/discussions/2) · [Contributing](CONTRIBUTING.md) · [Community guidelines](https://github.com/vishalbg02/AppWeft/blob/main/CODE_OF_CONDUCT.md) · [Report a security concern](SECURITY.md) · [Architecture](PLAN.md) · [Test evidence](VERIFICATION.md)

App Weft is independent of OpenAI and Anthropic. Licensed under [Apache 2.0](LICENSE).
