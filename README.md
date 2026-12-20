<p align="center"><img src="https://raw.githubusercontent.com/vishalbg02/AppWeft/v0.4.4/appweft/static/logo.png" width="88" alt=""></p>
<h1 align="center">App Weft</h1>
<p align="center"><strong>A local MCP server that lets Claude Code and Codex work together.</strong></p>
<p align="center">
<a href="https://github.com/vishalbg02/AppWeft/releases/tag/v0.4.4"><img alt="Download v0.4.4" src="https://img.shields.io/badge/download-v0.4.4-2341e9"></a>
<a href="https://github.com/vishalbg02/AppWeft/actions/workflows/checks.yml"><img alt="Cross-platform tests" src="https://github.com/vishalbg02/AppWeft/actions/workflows/checks.yml/badge.svg?branch=main"></a>
<a href="LICENSE"><img alt="Apache 2.0 license" src="https://img.shields.io/badge/license-Apache%202.0-2341e9"></a>
<a href="https://glama.ai/mcp/servers/vishalbg02/AppWeft"><img alt="App Weft on Glama" src="https://glama.ai/mcp/servers/vishalbg02/AppWeft/badges/score.svg"></a>
<a href="https://www.tensorblock.co/mcp/servers/github-vishalbg02-appweft-5d40570e"><img alt="App Weft on TensorBlock MCP Index" src="https://mcp-index.tensorblock.co/v1/servers/github-vishalbg02-appweft-5d40570e/badge.svg"></a>
</p>
<p align="center">
  <a href="https://vishalbg02.github.io/AppWeft/start/">Guided setup</a> · <a href="#quick-start">Install</a> ·
  <a href="https://www.npmjs.com/package/appweft/v/0.4.4">npm</a> · <a href="https://pypi.org/project/appweft/">PyPI</a> ·
  <a href="#try-with-npx">MCP config</a> ·
  <a href="#terminal-install">Python &amp; pip</a> ·
  <a href="#claude-desktop-extension">Claude Desktop</a> ·
  <a href="https://vishalbg02.github.io/AppWeft/#movie">Watch the film</a> ·
  <a href="https://vishalbg02.github.io/AppWeft/sample.html">Try the sample</a> ·
  <a href="https://registry.modelcontextprotocol.io/v0.1/servers/io.github.vishalbg02%2Fappweft/versions/latest">MCP Registry</a> ·
  <a href="#mcp-tools">MCP tools</a>
</p>

**Get a second code review without copying between chats.** Ask Claude Code to read a PDF offer, then have Codex check the checkout code against it. App Weft keeps both reviews on one thread and saves test cases in your project. Either assistant can go first.

[**Try the checkout bug in your browser**](https://vishalbg02.github.io/AppWeft/#shop) with sample data and no sign-in, or [**save your first test cases**](https://vishalbg02.github.io/AppWeft/start/) with one signed-in assistant. Already installed? Start with [Claude Code](https://vishalbg02.github.io/AppWeft/start/?method=installed&route=claude) or [Codex](https://vishalbg02.github.io/AppWeft/start/?method=installed&route=codex).

App Weft runs a local [Model Context Protocol](https://modelcontextprotocol.io/) server on macOS and Windows. Choose a model and reasoning effort per step, share selected files and generate image batches. Live requests send selected context to your providers through your existing sign-ins. Plan limits apply.

<p align="center">
<a href="https://vishalbg02.github.io/AppWeft/#movie"><img src="demo/launch/film.jpg" alt="Watch the Paper Club launch. Two products cost $50 but the checkout charges $55." width="790"></a><br>
<a href="https://vishalbg02.github.io/AppWeft/#movie"><strong>▶ Watch the shop launch · 1:36</strong></a> &nbsp; · &nbsp;
<a href="https://vishalbg02.github.io/AppWeft/#shop">Try the bug in your browser</a> &nbsp; · &nbsp;
<a href="https://vishalbg02.github.io/AppWeft/paper-club.zip">Download the example</a>
</p>

**One order, ten packing requests.** [Watch the 43-second demo and try the bug](https://vishalbg02.github.io/AppWeft/one-order/) or [run the SQLite test offline](demo/one-order/). Can you stop duplicate orders without blocking repeat customers?

**The final invoice looks right.** [Find the two incorrect drafts](https://vishalbg02.github.io/AppWeft/invoice/) in your browser or [download the sample contract and CSV](https://vishalbg02.github.io/AppWeft/invoice.zip). Codex audits the figures and Claude Code turns the findings into regression tests.

### Can you catch the extra $5?

The shop promises free delivery from $50. The fox kit costs $24 and the crab costs $26. At checkout the customer sees **$55**.

| On one App Weft thread | Saved in your project |
| --- | --- |
| Claude Code compares the PDF offer and spreadsheet. The order qualifies for free delivery. | `promise.md` |
| Codex checks the shipping function against Claude’s calculation. It spots `>` where the offer requires `>=`. | `diagnosis.md` |
| Claude Code independently checks the proposed change at $49, $50 and $51. | `cases.md` |

With [Node 20+](#try-with-npx) or [the Python CLI](#terminal-install) and both clients signed in, unzip the example and open the `paper-club` folder in your terminal. Inspect [the three requests](demo/gallery/launch.json), then run the review. With pip, replace `npx --yes appweft@0.4.4` with `appweft`.

```sh
npx --yes appweft@0.4.4 call submit "@launch.json"
npx --yes appweft@0.4.4 overview
```

You control the edit. Run `python check.py` with Python 3 before and after changing `shipping.py`. Expect one initial failure and three passing checks after the fix. The film combines edited real runs, dashboard captures and an example storefront. The [sample dashboard](https://vishalbg02.github.io/AppWeft/sample.html) uses simulated replies.

**Want to try it without a model call?** [Compare two covers on a local site](https://vishalbg02.github.io/AppWeft/#compare) without sending a prompt, or explore [model and effort selection](https://vishalbg02.github.io/AppWeft/models/) for either client.

<details>
<summary><strong>Restore a missing report without repeating the three requests</strong></summary>

In the same project, replace `JOB_ID` with the ID from `submit`. Once the job finishes, copy the second step’s report from the local archive.

```sh
npx --yes appweft@0.4.4 export JOB_ID recovered.md --index 1
```

App Weft counts every step from zero, including steps without files. The command leaves an identical copy unchanged and refuses to overwrite different content. No model call is needed. [See the 0.4.4 changes](https://github.com/vishalbg02/AppWeft/releases/tag/v0.4.4).

</details>

[Generate a matching image batch](#generate-a-batch) · [Explore the dashboard](https://vishalbg02.github.io/AppWeft/sample.html) · [Search all 13 tools and copy JSON examples](https://vishalbg02.github.io/AppWeft/tools/) · [Watch the checkout review](https://vishalbg02.github.io/AppWeft/watch/)

**No separate App Weft account or API key.** The local server sends selected content and thread context through the signed-in clients. Provider plans, limits and permissions apply. ChatGPT Desktop handoffs use a local Codex thread. Ordinary cloud chats are separate.

## Quick start

**[Choose your setup and run a first test →](https://vishalbg02.github.io/AppWeft/start/)** Pick macOS or Windows, desktop ZIP, npx or pip, and the assistants you already use. One client can write the test cases. With two, the second checks the first answer. The guide shows what gets sent and which file to open.

Already have `appweft` in your terminal? Pick [Claude Code](https://vishalbg02.github.io/AppWeft/start/?method=installed&route=claude), [Codex](https://vishalbg02.github.io/AppWeft/start/?method=installed&route=codex) or [both](https://vishalbg02.github.io/AppWeft/start/?method=installed&route=both). Check a free-delivery rule against three order totals and save the expected results in `tests.md`. The guide skips installation.

**Try the MCP server without installing anything.** Open [App Weft on Glama](https://glama.ai/mcp/servers/vishalbg02/AppWeft/schema), choose **Try in Browser**, leave the settings empty and select **Start Inspector**. Look for 13 tools. Select `jobs` and click **Execute** with the defaults. A fresh queue returns `{"result":[]}`. This runs on Glama. Keep private files and credentials out of the sandbox. For a review using your own assistants, continue with local setup.

Sign in to the assistants you use. For desktop apps, open Claude Desktop’s **Code** tab or ChatGPT Desktop’s **local Codex** mode once. For a two-way handoff, sign in to both. [Terminal clients work too](#terminal-install).

| Your computer | Download | Open |
| --- | --- | --- |
| Mac with Apple Silicon | [Download macOS ZIP](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.4/App-Weft-0.4.4-macOS-arm64.zip) | Unzip, open Terminal in the folder containing the `appweft` executable and run `./appweft`. |
| Windows x64 | [Download Windows ZIP](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.4/App-Weft-0.4.4-Windows-amd64.zip) | Right-click the ZIP, select **Extract All**, open the extracted folder and double-click `appweft.exe`. |

Both ZIPs include Python. [Verify your download](#portable-builds) before opening it. **These builds lack Apple and Windows publisher signatures.** If your system blocks the app, keep protections enabled and use the [terminal install](#terminal-install).

1. Paste the full path to a **dedicated project folder**. Use an empty folder or the [checkout example](#fix-the-checkout-bug).
2. Type `y` for the clients you want to connect. Press Enter to skip the others. For Claude Desktop **Chat**, skip the legacy `claude-desktop` prompt and use the [extension](#claude-desktop-extension).
3. Restart the connected client and open your project. Keep the setup window open while using the browser dashboard. MCP works after the dashboard closes. Keep the extracted files in place.

**What you’re sharing.** Claude Code connects to the current project. Codex and Claude Desktop registrations are user-wide and point to the folder you choose. Connected clients can read project files and job history, send selected content to providers and save new outputs. [Review permissions](SECURITY.md).

### Try your first handoff

With both clients connected, paste this into Claude Code and approve the tool requests you expect.

> Use App Weft to ask ChatGPT what 315 + 412 is. Pass the answer to ask_claude on the same App Weft thread, ask it to add 8 and save the answer to weft-check.txt. Wait for both jobs to finish.

Open `weft-check.txt` in the project. Look for **735**. Use a fresh filename for a second run. App Weft won’t overwrite an existing file.

Got a local answer or file? [Confirm it with a public GitHub reaction](https://github.com/vishalbg02/AppWeft/discussions/9) or [report a setup problem](https://github.com/vishalbg02/AppWeft/issues/new?template=first-run.yml). Both are optional. App Weft sends no usage telemetry.

### Try with npx

On Apple Silicon or Windows x64 with Node 20+, open Terminal or PowerShell in a trusted project folder. This opens the dashboard for that folder. It does not register App Weft in your clients. For that, use the MCP configuration below or the [setup wizard](#quick-start).

```sh
npx --yes appweft@0.4.4 dashboard
```

The [npm package](https://www.npmjs.com/package/appweft/v/0.4.4) has no dependencies or install scripts. The [launcher](npm/appweft.mjs) runs when you invoke the command. On first use it downloads the native ZIP from GitHub, checks the pinned SHA-256 before extraction and caches the app in `~/.appweft/releases`. Subsequent launches use that copy. Protect this folder like an installed app. OS publisher signatures are unavailable. Review the launcher and use only trusted project folders.

Replace `dashboard` with `tools` for discovery or `mcp` for stdio. To use the other terminal examples without installing the CLI, replace the first word `appweft` with `npx --yes appweft@0.4.4`.

<details>
<summary>Example for clients supporting mcpServers JSON</summary>

Replace the project placeholder with the absolute path to your trusted project. Windows paths can use forward slashes. The client needs access to npx on PATH. If your client cannot launch npx on Windows, [use the native executable](#quick-start).

```json
{
  "mcpServers": {
    "appweft": {
      "command": "npx",
      "args": ["--yes", "appweft@0.4.4", "--project", "/absolute/path/to/project", "mcp"]
    }
  }
}
```

</details>

<details>
<summary>Run the same version directly from GitHub Pages</summary>

```sh
npx --yes https://vishalbg02.github.io/AppWeft/appweft-0.4.4.tgz dashboard
```

</details>

### Terminal install

**Python 3.11+** · In an activated virtual environment, install [App Weft from PyPI](https://pypi.org/project/appweft/) and check the 13 tools. For the dashboard, run `appweft dashboard` inside your trusted project folder. The [npm launcher](#try-with-npx) is an alternative for Node users. Choose one installation.

```sh
python -m pip install --upgrade appweft
appweft tools
```

**Connecting a desktop MCP client after pip install?** Keep the environment active, open your trusted project folder and run `appweft config`. Merge the printed entry into your client’s `mcpServers` object and restart the client. The generated command uses an absolute path, so it works even when the app cannot find `appweft` on PATH. Keep the environment in place. Regenerate the entry if you move the project or environment.

**Check the connection without a model request.** Look for `routing`, `ask_claude` and `ask_chatgpt` in the client's tool list. If your client supports direct tool calls, run `jobs` with `{}` in a fresh project. An empty list means the server answered and the queue is empty. This checks MCP connectivity. You still need a signed-in client for assistant replies.

<details>
<summary>Verify the 0.4.4 GitHub wheel with pip</summary>

Use Python 3.11 or newer in an activated virtual environment. Run the same commands on macOS or Windows. The URL pins the published wheel and its SHA-256. Pip resolves Python dependencies separately.

```sh
python -m pip install "https://github.com/vishalbg02/AppWeft/releases/download/v0.4.4/appweft-0.4.4-py3-none-any.whl#sha256=e4b144ef5a001d4cf50cad6f9739deba4b258272c0c096f97ba8b218a18d2884"
python -m pip check
appweft tools
```

Expect 13 tools. Use `appweft dashboard` in a trusted project folder. For an MCP client, set the command to the absolute path of the environment’s `bin/appweft` on macOS or `Scripts/appweft.exe` on Windows. Use `["--project", "/absolute/path/to/project", "mcp"]` as the arguments.

</details>

**Prefer uv?** Install [uv](https://docs.astral.sh/uv/getting-started/installation/) once. Run this in Terminal on macOS or PowerShell on Windows. It downloads App Weft from GitHub, fetches Python if needed and installs dependencies from your configured Python package index.

```sh
uv tool install --no-config --python 3.12 https://github.com/vishalbg02/AppWeft/releases/download/v0.4.4/appweft-0.4.4-py3-none-any.whl
```

<details>
<summary>Verify the wheel before installation</summary>

Download the [0.4.4 wheel](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.4/appweft-0.4.4-py3-none-any.whl) to a trusted folder. Open that folder in your terminal. The commands below install only if the file matches the [release checksum](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.4/SHA256SUMS). Python dependencies are resolved separately.

**macOS**

```sh
wheel=appweft-0.4.4-py3-none-any.whl
printf '%s  %s\n' e4b144ef5a001d4cf50cad6f9739deba4b258272c0c096f97ba8b218a18d2884 "$wheel" | shasum -a 256 -c - &&
  uv tool install --no-config --python 3.12 "./$wheel"
```

**Windows PowerShell**

```powershell
$wheel = ".\appweft-0.4.4-py3-none-any.whl"
if ((Get-FileHash -LiteralPath $wheel -Algorithm SHA256).Hash -ne "e4b144ef5a001d4cf50cad6f9739deba4b258272c0c096f97ba8b218a18d2884") {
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

For Claude Chat, download the experimental **.mcpb** for [Apple Silicon](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.4/App-Weft-0.4.4-macOS-arm64.mcpb) or [Windows x64](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.4/App-Weft-0.4.4-Windows-amd64.mcpb). [Verify it](#portable-builds) and keep it intact. In Claude Desktop, open **Settings → Desktop app → Extensions → Manage → Install Extension**, select the file and choose your trusted folder. Check for App Weft tools in a new chat.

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

[![Dashboard with four image previews, a two-way handoff and searchable jobs](docs/dashboard.png)](https://vishalbg02.github.io/AppWeft/sample.html)

[Open the interactive demo](https://vishalbg02.github.io/AppWeft/sample.html), select `fox.png` and choose **Ask Claude**. Try “Will the ears fit a square crop?” The demo uses sample data, makes no model calls and resets on reload.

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

[![Choose a model and effort in Claude Code and Codex](demo/models/model-effort.jpg)](https://vishalbg02.github.io/AppWeft/models/)

**[Watch the 21-second walkthrough](https://vishalbg02.github.io/AppWeft/models/)** · [Landscape MP4](https://vishalbg02.github.io/AppWeft/models/model-effort.mp4) · [Portrait MP4](https://vishalbg02.github.io/AppWeft/models/model-effort-vertical.mp4)

Settings apply to the assistant **receiving** the request. Use a single App Weft thread for follow-ups. You can change the settings on each turn.

| From | Receiving tool | Example request settings |
| --- | --- | --- |
| Claude Code or Claude Desktop | `ask_chatgpt` for local Codex | A model ID from `appweft models codex` with a supported effort such as `low` |
| Codex CLI or ChatGPT Desktop’s local Codex mode | `ask_claude` for Claude Code | `model="sonnet"` with `effort="medium"` |

In the live demo, Codex returned **MAPLE 104**, Claude added seven and returned **MAPLE 111**, then Codex subtracted six and returned **MAPLE 105**. The demo shows the requested settings and the recorded replies. The available models and efforts depend on your client and plan. For Haiku, leave effort at the default.

**Model selection** · Use `appweft models codex --usage` or the MCP `routing` tool to see the choices available to your account. Finish any active jobs before upgrading, then restart connected clients.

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

[Search all tools, parameters and JSON examples](https://vishalbg02.github.io/AppWeft/tools/).

Run `appweft tools` for descriptions of all 13 tools. Each operation accepts a JSON object through MCP or `appweft call TOOL "@params.json"`. Use `-` for stdin.

### Compare two covers without a model call

[Download the sample page and both covers](https://vishalbg02.github.io/AppWeft/cover.zip). Extract the ZIP and open two terminals in the `cover` folder. This example uses Python 3.11+ and Chrome or Playwright Chromium.

1. Serve just the shop with `python -m http.server 8765 --bind 127.0.0.1 --directory site` in the first terminal. Use `python3` on Mac if needed.
2. Run `npx --yes appweft@0.4.4 call review "@review.json"` in the second. With pip, use `appweft call review "@review.json"`. For MCP, connect the server to the `cover` folder and pass the JSON to `review`.
3. Compare the four PNGs under `reviews`. Each width has the original fox and a candidate crab. Your site still serves the fox. Stop the server with Ctrl+C.

[See the results](https://vishalbg02.github.io/AppWeft/#compare) · [How we tested the MCP fix](https://github.com/vishalbg02/AppWeft/discussions/4)

### Tool reference

| Tool | Use |
| --- | --- |
| routing | [Check available models and effort levels](#choose-a-session-model-and-effort). Optionally include Codex usage windows. |
| ask_chatgpt | Start or continue a local Codex thread with ChatGPT sign-in. You can also request a temporary session. |
| ask_claude | Request a reply from the installed Claude Code client. |
| submit | Queue 1–100 ordered tasks. Options include thread, preset, sample and key. Each task takes prompt, target, kind, attachments, output and optional region. |
| jobs / status | Filter recent work by thread or inspect a job by ID. Pass `{"state":"waiting"}` to jobs to find inbox requests before applying the limit. Status can wait up to 30 seconds. |
| control | Supply job and action. Choose pause, resume, cancel or reply with an answer. |
| preview / export | Get a PNG thumbnail or copy an archived file with the same extension. Count every step from zero. Conflicting files are protected. |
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

[GitHub Releases](https://github.com/vishalbg02/AppWeft/releases/tag/v0.4.4) hosts the standalones, extensions, Python wheel and [small launcher ZIP](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.4/App-Weft-0.4.4.zip). The launcher requires uv and internet on first use. Extract it and run `sh "App Weft.command"` on macOS or open `App Weft.cmd` on Windows. Pass `--check` to test without connecting clients.

**Verify a download before opening it.** In your downloads folder, run the appropriate command and compare the result with [SHA256SUMS](https://github.com/vishalbg02/AppWeft/releases/download/v0.4.4/SHA256SUMS). Substitute the actual filename for an extension or another package. Stop if the values differ.

| System | Command |
| --- | --- |
| macOS | `shasum -a 256 App-Weft-0.4.4-macOS-arm64.zip` |
| Windows PowerShell | `Get-FileHash App-Weft-0.4.4-Windows-amd64.zip -Algorithm SHA256` |

<details>
<summary><strong>Verify the immutable release and build provenance with GitHub CLI</strong></summary>

With a recent [GitHub CLI](https://cli.github.com/) installed and signed in, run both checks on the file you downloaded.

```sh
gh release verify-asset v0.4.4 App-Weft-0.4.4-Windows-amd64.zip --repo vishalbg02/AppWeft
gh attestation verify App-Weft-0.4.4-Windows-amd64.zip --repo vishalbg02/AppWeft --signer-workflow vishalbg02/AppWeft/.github/workflows/checks.yml --source-ref refs/heads/main --deny-self-hosted-runners
```

The first checks the file against the published release. The second checks which workflow built it. Add `--source-digest` with the full tag commit to the second command to pin that revision. GitHub verification cannot establish OS publisher trust or guarantee software safety. See the [signing guide](https://github.com/vishalbg02/AppWeft/blob/v0.4.4/docs/SIGNING.md).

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

[Explore the tools on Glama](https://glama.ai/mcp/servers/vishalbg02/AppWeft/schema) · [Client setup on MCP-Bridge](https://mcpbridge.org/mcp-server/appweft/) · [MCP Explorer · Submitted](https://mcpexplorer.com/listings/8cca3af1-87df-4206-b521-77c85350ad51)

If App Weft saved you time, [star the project](https://github.com/vishalbg02/AppWeft). To [report a successful run](https://github.com/vishalbg02/AppWeft/discussions/9), use a thumbs up for a local answer or file, or a rocket if you used App Weft again on a different day. Reactions are public. [Tell us where you got stuck](https://github.com/vishalbg02/AppWeft/issues/new?template=first-run.yml) without sharing private data.

[Discussions](https://github.com/vishalbg02/AppWeft/discussions/2) · [Contributing](CONTRIBUTING.md) · [Community guidelines](https://github.com/vishalbg02/AppWeft/blob/main/CODE_OF_CONDUCT.md) · [Report a security concern](SECURITY.md) · [Architecture](PLAN.md) · [Test evidence](VERIFICATION.md)

App Weft is independent of OpenAI and Anthropic. Licensed under [Apache 2.0](LICENSE).
