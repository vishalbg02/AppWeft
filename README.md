<p align="center"><img src="appweft/static/logo.png" width="88" alt=""></p>
<h1 align="center">App Weft</h1>
<p align="center">A local MCP server for Claude Code, Codex and ChatGPT Desktop.</p>
<p align="center">
<a href="https://github.com/vishalbg02/AppWeft/actions/workflows/checks.yml"><img alt="Cross-platform tests" src="https://github.com/vishalbg02/AppWeft/actions/workflows/checks.yml/badge.svg"></a>
<a href="LICENSE"><img alt="Apache 2.0 license" src="https://img.shields.io/badge/license-Apache%202.0-2341e9"></a>
</p>

<p align="center">
  <strong><a href="https://vishalbg02.github.io/AppWeft/">Try the interactive demo</a></strong> ·
  <a href="#quick-start">Install from GitHub</a> ·
  <a href="#portable-builds">Verify downloads</a> ·
  <a href="https://github.com/vishalbg02/AppWeft/issues/new?template=first-run.yml">Give feedback</a>
</p>

**Give Claude Code a second opinion from Codex, then send the answer back to Claude.** App Weft carries the conversation and selected files between your assistants. It saves results in your project folder and keeps working when you close the dashboard.

MCP stands for **Model Context Protocol**. It lets an assistant call tools. App Weft is an open-source MCP server that gives your assistants [12 tools](#mcp-tools). You can also use those tools from a terminal or manage jobs from the local dashboard.

- **Review code.** Ask Codex to find a bug and Claude to propose a test for it.
- **Generate ten website images.** Name each file, approve the first image if you like, then review the rest with Claude.
- **Work with documents.** Combine a PDF and a spreadsheet, check the answer with the other assistant and save a report.

**No separate App Weft account or API key.** The installed clients handle sign-in, usage limits, billing and permissions. ChatGPT Desktop uses a **local Codex thread**. Ordinary cloud chats are separate. Selected content goes to the provider you choose.

[![Interactive sample with four image previews, a two-way handoff and searchable jobs](docs/dashboard.png)](https://vishalbg02.github.io/AppWeft/)

**Try it in your browser.** Open the [sample workspace](https://vishalbg02.github.io/AppWeft/), select `fox.png`, then **Ask Claude**. Type “Will the ears fit a square crop?” and simulate the job. You’ll see a canned reply. The demo uses bundled examples, makes no model calls and resets on reload.

## Choose your setup

Each assistant needs a compatible local runtime and its own sign-in. A runtime is the executable App Weft calls to get a reply. App Weft can use one bundled with the desktop app, a terminal installation, or a mix. The desktop windows can stay closed during a terminal handoff. Account policies and client versions can affect availability.

| What you have | What you can do |
| --- | --- |
| Both desktop apps | Open [Claude Desktop’s Code tab](https://code.claude.com/docs/en/desktop-quickstart) and [ChatGPT Desktop’s local Codex mode](https://learn.chatgpt.com/docs/extend/mcp) once. If both supply usable signed-in runtimes, launch the [standalone app](#portable-builds) and connect your folder without installing separate CLIs. |
| Both terminal clients | Install Claude Code and Codex CLI. Use the [quick start](#quick-start) without either desktop app. A persistent Codex thread works through the local app server. |
| One desktop app and the other terminal client | Use automatic discovery. Each side is located independently. |
| Only Claude Code, bundled or standalone | Ask Claude to review selected documents, images and code, or save text reports. |
| Only Codex, bundled or standalone | Ask questions, generate images, edit references and run research. Use ChatGPT sign-in for a saved thread. |
| Neither runtime | Inspect saved work, manage presets and compare existing files locally. New AI replies need a provider. |

Both runtimes are needed for a two-way handoff. An explicit request for a missing provider fails with setup guidance. App Weft never sends that request to another provider automatically. The dashboard suggests an installed runtime for new questions. **MCP setup → Check clients** checks versions and sign-in.

## What runs where

| Destination | How the answer comes back |
| --- | --- |
| ChatGPT Desktop | A persistent **local Codex thread** via the Codex app server. The bridge checks ChatGPT sign-in, sends the turn and returns the result and a desktop link. |
| Claude Code | A restricted Claude Code process reads selected inputs and returns its answer automatically. |
| Codex CLI | An ephemeral process handles a separate request without creating a persistent desktop thread. |
| Claude Desktop and other local MCP clients | Registered clients can call the same tools subject to their own permissions. |

Ordinary cloud ChatGPT chats and existing Claude Desktop conversations cannot be driven by this adapter. Choose a local desktop conversation with MCP support. A manual inbox is optional for human review. The automatic tools never fall back to it.

Read about [desktop modes](https://learn.chatgpt.com/docs/use-chatgpt), [shared MCP settings](https://learn.chatgpt.com/docs/extend/mcp), [Codex App Server](https://learn.chatgpt.com/docs/app-server) and [Claude Code MCP](https://code.claude.com/docs/en/mcp). See [verified scenarios and limits](VERIFICATION.md) for the precise test coverage.

## Quick start

**Mac and Windows · GitHub only.** Install [uv](https://docs.astral.sh/uv/getting-started/installation/) once. In Terminal or PowerShell, install App Weft from the [reviewed source revision](https://github.com/vishalbg02/AppWeft/tree/ff7d7534dd00dbfb41bd54b3de190f253527a0d0). No Git checkout, separate Python setup or app store account is needed. The first install downloads Python if needed and resolves dependencies from the configured Python package index.

```sh
uv tool install --no-config --python 3.12 https://github.com/vishalbg02/AppWeft/archive/ff7d7534dd00dbfb41bd54b3de190f253527a0d0.zip
```

If your shell cannot find `appweft`, run `uv tool update-shell` and open a new terminal. Open a terminal in **a dedicated project folder** and run the following to see the local dashboard. This does not register any clients.

```sh
appweft dashboard
```

**Connect only what you use.** Sign in to Claude Code or Codex through your installed clients. For Codex use **Sign in with ChatGPT**. In the project folder, run `appweft doctor` to check availability. It prints local paths, versions and sign-in status. Use the dashboard’s MCP setup or the command for your host.

| Host | Command | Access |
| --- | --- | --- |
| Claude Code | `appweft connect claude` | Current project |
| ChatGPT Desktop local Codex or Codex CLI | `appweft connect chatgpt` | User-wide registration pointing at this folder |

To remove a connection, run the same command with `disconnect` in the original folder. Then remove the tool with `uv tool uninstall appweft`. Project files and local job history remain.

For Claude Desktop, use Local Code in the connected project or try the [desktop extension](#claude-desktop-extension). The legacy `appweft connect claude-desktop` command writes a JSON entry that some Chat versions do not surface. Restart clients when convenient to reload MCP. ChatGPT Desktop and Codex share the local host registration, so choose either `connect chatgpt` or `connect codex`. Claude Code is project-local. **Codex and Claude Desktop registrations are user-wide**, pinned to one project each. Review [what access this grants](SECURITY.md) first.

### Choose which runtime to use

Automatic mode checks the terminal search path and common installations first, then known desktop locations. To test just one source, run one of these commands.

```sh
appweft --runtime desktop doctor
appweft --runtime terminal doctor
```

Use the same flag with `dashboard`, `connect`, `config` or `call`, or set `APPWEFT_RUNTIME` to `auto`, `desktop` or `terminal`. Explicit `APPWEFT_CODEX` and `APPWEFT_CLAUDE` absolute executable paths take priority over discovery. Clear those overrides before testing a single source. Open the relevant desktop Code view once if a bundled binary is missing. If that version supplies no compatible binary, install the matching standalone client. Reconnect a project if an installation moves. Avoid running workers with different settings against the same project at once.

### Claude Desktop extension

The experimental [MCP bundle](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop) lets Claude Desktop launch App Weft directly. Choose the `.mcpb` for your OS and CPU from [Releases](https://github.com/vishalbg02/AppWeft/releases). Verify its checksum, open **Settings → Desktop app → Extensions → Manage** and select **Install Extension** where available. Select a trusted project folder. Check the tools in a new conversation. Avoid registering the same project twice. The bundle includes App Weft and Python. It needs a working provider runtime for model calls. Use the Local Code route if your client or organization does not expose local Chat extensions.

## Try both directions

For a first test with no attachments, send this to Claude Code after restarting it.

> Use App Weft to ask ChatGPT Desktop what 315 + 412 is. Pass the answer to ask_claude on the same App Weft thread, ask it to add 8, and save the answer to weft-check.txt. Wait for both jobs to finish.

Look for **735** in the new file. Use a fresh filename if it already exists. The local clients may ask you to approve tool access.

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

Run `appweft call submit "@handoff.json"` and check `appweft jobs JOB_ID`. The second step starts automatically. Each direct ask waits up to 25 seconds by default. If still running, poll status with the returned job ID. Reuse the **App Weft** thread field for follow-ups. The separate desktop link opens the persistent local thread. Attach source files again when switching clients. Recent completed replies are shared, limited to 24,000 characters from 20 jobs for text handoffs.

## Portable builds

The 0.3.0 preview is in testing. For the simplest setup use [Quick start](#quick-start). For prebuilt files, choose **AppWeft-verified** from a successful [main branch push](https://github.com/vishalbg02/AppWeft/actions/workflows/checks.yml?query=branch%3Amain+event%3Apush) that includes the provenance job. GitHub requires sign-in for Actions artifacts. Extract the outer archive once. Keep the inner downloads intact for verification.

**Verify before opening.** With the [GitHub CLI](https://cli.github.com/) installed and signed in, run this in the extracted folder. Replace the filename with the ZIP, wheel or extension you chose. For stronger verification, add `--source-digest` followed by the full commit shown on the run.

```sh
gh attestation verify App-Weft-0.3.0-Windows-amd64.zip --repo vishalbg02/AppWeft --signer-workflow vishalbg02/AppWeft/.github/workflows/checks.yml --source-ref refs/heads/main --deny-self-hosted-runners
```

A successful check ties the file to this GitHub workflow. It does not establish Apple or Microsoft publisher trust, certify that code is harmless or cover earlier builds. If verification fails, stop. Never disable OS protections. See [how the builds are verified](docs/SIGNING.md).

| Platform | Archive | Start |
| --- | --- | --- |
| macOS on Apple Silicon | `App-Weft-0.3.0-macOS-arm64.zip` | Run `./appweft` in the extracted folder |
| Windows x64 | `App-Weft-0.3.0-Windows-amd64.zip` | Open `appweft.exe` in the extracted folder |
| Other compatible Mac or Windows setups with uv | `App-Weft-0.3.0.zip` | Use the launcher below |

Compare the ZIP’s SHA-256 with the matching checksum using `shasum -a 256 FILENAME.zip` on macOS or `Get-FileHash FILENAME.zip -Algorithm SHA256` in PowerShell. Extract the whole folder. The standalone apps include Python. Enter a trusted project folder and select which clients to connect. Keep the installation in place while it is connected.

**Unsigned preview.** Use the source installation if your OS blocks the executable. Authenticated handoffs were observed on macOS and Windows. On Windows 11, the rebuilt extension ran from Claude Chat using the installed Microsoft Store Codex runtime without a PATH change or standalone fallback. The PC also had terminal software installed. See the [Store verification](VERIFICATION.md#windows-store-recheck) and [signing procedure](docs/SIGNING.md). See [known limitations](VERIFICATION.md#open-release-checks).

The smaller cross-platform ZIP requires uv and internet for first launch. Run `sh "App Weft.command"` on macOS or open `App Weft.cmd` on Windows. Pass `--check` for an installation check without client registration.

For a different local MCP host, use the entry from `appweft config`. The optional `appweft plugin` command generates a local Codex marketplace and skill. Direct MCP registration is the simplest setup. To try the plugin separately, run `appweft plugin`, then `codex plugin marketplace add "PATH"` and `codex plugin add NAME@NAME-local` using its returned marketplace path and name. If an older preview installed the plugin but showed no tools, remove that plugin and marketplace using the uninstall commands below, then regenerate and install from the new path. Do not register the same project twice.

## Generate a batch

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

Run `appweft tools` for descriptions. Each operation accepts a JSON object through MCP or `appweft call TOOL "@params.json"`. Use `-` for stdin.

| Tool | Use |
| --- | --- |
| ask_chatgpt | Start or continue a persistent local desktop thread with ChatGPT sign-in. |
| ask_claude | Request a reply from the installed Claude Code client. |
| submit | Queue 1–100 ordered tasks. Options include thread, preset, sample and key. Each task takes prompt, target, kind, attachments, output and optional region. |
| jobs / status | Filter recent work by thread or inspect a job by ID. Status can wait up to 30 seconds. |
| control | Supply job and action. Choose pause, resume, cancel or reply with an answer. |
| preview / export | Get a PNG thumbnail or restore an archived file to an unused output of the same type. Use a zero-based index. |
| presets | List saved presets or supply name and value with style, ratio and folder. |
| attachment | Read an attached file by job, index and name after a fingerprint check. |
| asset_plan | Suggest filenames, placements, crop constraints and prompts from a screenshot. Review before generating. |
| review | Compare up to six candidates against the first matching image selector on a trusted localhost URL. Saves desktop and mobile screenshots. Requires Chrome or Playwright Chromium. |

The dashboard defaults to ChatGPT Desktop. For backwards compatibility a submit task without a target uses the temporary Codex CLI. Use target claude for Claude Code. Use kind research for a Codex web search. App Weft checks for a search event and a URL in the answer. Verify source quality yourself.

## Local data and limits

- Use relative paths inside one trusted project. Up to five attachments per task, 32 MiB each. Input can include code, text, CSV, XLSX, text PDFs up to 100 pages, PNG, JPEG and WebP. Scans need OCR or screenshots. Spreadsheet formulas are read as stored. The assembled prompt must fit 160,000 characters.
- Output types are Markdown, TXT, JSON, CSV, PNG, JPEG and WebP. New files use atomic hard links, so use a filesystem supporting them. App Weft keeps a copy by SHA-256. For a reference edit, attach an image and optionally set region to left, top, right and bottom percentages.
- The project queue, prompts, answers and file copies persist locally in the state folder reported by `appweft doctor`. They are not encrypted by the app. Treat connected clients as trusted readers of the project and its history. Selected inputs and context go to the chosen provider. Avoid sending secrets. Review generated results before executing code or opening spreadsheet content.
- Keep the loopback dashboard URL private. It includes a temporary access token. Use review only on local development pages you control. Local sites can execute scripts in the browser.
- Set `APPWEFT_CODEX` or `APPWEFT_CLAUDE` to an executable path if discovery fails. Set `APPWEFT_DATA` consistently across clients to relocate state.

## Remove or update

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

Build the public sample with `python demo/build.py`, then serve `dist/site` with a local static HTTP server. It contains only the dashboard, sample data and licenses.

## Community

If App Weft helped you finish a task, [star the project](https://github.com/vishalbg02/AppWeft) or [tell us how your first handoff went](https://github.com/vishalbg02/AppWeft/issues/new?template=first-run.yml). A report of where you got stuck is just as valuable.

[Contributing](CONTRIBUTING.md) · [Community guidelines](https://github.com/vishalbg02/AppWeft/blob/main/CODE_OF_CONDUCT.md) · [Report a security concern](SECURITY.md) · [Architecture](PLAN.md) · [Test evidence](VERIFICATION.md)

App Weft is independent of OpenAI and Anthropic. Licensed under [Apache 2.0](LICENSE).
