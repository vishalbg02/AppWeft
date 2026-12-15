# App Weft

A local MCP server for handing work between Claude Code and Codex. Start a review from one client, continue from another, then collect answers and files in your project. The terminal and browser dashboard use the same queue. The dashboard can stay closed while jobs run.

**0.1.0 is a private preview.** Automatic replies use the installed Claude Code or Codex CLI and its own account. Ordinary ChatGPT conversations participate through a manual inbox. App Weft cannot read or drive an existing ChatGPT chat. See [verification](VERIFICATION.md) and the [build plan](PLAN.md).

![Claude inspecting a reference and Codex producing an edit in the App Weft dashboard](docs/dashboard.png)

## Install

1. Install the provider clients you want to use. Sign in to [Claude Code](https://code.claude.com/docs/en/quickstart) or [Codex](https://developers.openai.com/codex/cli/) through the provider. App Weft has no separate login. Requests can consume plan limits or incur provider charges.
2. Choose the standalone ZIP matching your system. Extract it into a permanent writable folder. Keep the entire folder together. Run `./appweft` on macOS or open `appweft.exe` on Windows. The standalone builds include Python and dependencies. Use these only in a trusted test environment that permits unsigned development software.
3. Enter the path of an existing trusted project. Choose clients. Restart the selected clients when convenient to reload MCP. Keep the dashboard terminal open while using the web interface.

The smaller cross-platform launcher ZIP requires [uv](https://docs.astral.sh/uv/getting-started/installation/) and internet for Python 3.12 and locked dependencies. Run `sh "App Weft.command"` on macOS or open `App Weft.cmd` on Windows. These scripts install a private runtime in the extracted directory. Use `--check` to verify the installation without connecting clients.

For command-line installation from the checkout, run `uv tool install --python 3.12 .`. Use `uv tool update-shell` if uv's tools directory is outside PATH. From the project you want to connect, run only the registrations you need.

```sh
appweft doctor
appweft connect claude
appweft connect codex
appweft connect claude-desktop
appweft dashboard
```

The current directory selects a project. Run `appweft --project "/absolute/path" jobs` from elsewhere. Claude Code registration is local to the project. **Codex and Claude Desktop registrations are user-wide** and stay pinned to the selected folder. Other sessions of these clients can see its tools. Keep tool approvals enabled. The registered server starts over stdio, with a name derived from the folder path.

For another local MCP client, copy the entry from `appweft config` into its local stdio configuration. The optional `appweft plugin` command creates a local Codex marketplace and skill under project state. Keep the direct MCP registration for tool discovery. No remote endpoint is exposed.

## Try a handoff

In Claude Code, try “Use App Weft to ask Codex to review src/pricing.py for rounding errors. Attach that file, wait for the result and give me the thread ID.” From Codex, try “Use App Weft to ask Claude for two regression tests on that thread. Attach src/pricing.py again and save the proposal to tests-proposal.md.”

Each call starts a fresh provider process. App Weft supplies recent completed turns for text follow-ups, up to 24,000 characters from 20 jobs. Attach files again as needed. The agent that requested advice decides how to apply it. The bridge does not automatically edit existing code or delegate recursively.

For a person using ChatGPT, submit a task with `"target":"chatgpt","kind":"inbox"`. Copy the request into ChatGPT and enter the answer in the waiting job. An MCP participant can also retrieve a job and post a reply. The target is a routing label. It does not authenticate who replied.

## Generate a batch

In the dashboard choose **New job** and enter one image per line as `filename.png | prompt`. Or save this as `batch.json` and run `appweft call submit "@batch.json"`.

```json
{
  "key": "site-art-v1",
  "sample": true,
  "tasks": [
    {"kind":"image","output":"art/hero.png","prompt":"A paper city at dawn, wide composition"},
    {"kind":"image","output":"art/about.webp","prompt":"A paper workshop at dawn, close up"}
  ]
}
```

Check `appweft jobs JOB_ID`. Approve the first sample with **Resume** in the dashboard. Subsequent tasks use it as a style reference. Reuse the same key and request to retrieve the job after a lost connection. For a new version choose a new key and filenames. Output names must be unused. Pause waits for the current provider call. Cancellation cannot reverse provider usage. Review interrupted requests before retrying.

Image creation and research require a compatible Codex build and account. The image adapter expects a single PNG in the local Codex generation directory for the returned thread. Aspect ratios and edit boxes guide the model. Verify actual dimensions and visual results before use.

## Tools

Run `appweft tools` for descriptions. Each operation accepts a JSON object through MCP or `appweft call TOOL "@params.json"`. Use `-` for stdin.

| Tool | Use |
| --- | --- |
| submit | Queue 1–100 ordered tasks. Options include thread, preset, sample and key. Each task takes prompt, target, kind, attachments, output and optional region. |
| jobs / status | Filter recent work by thread or inspect a job by ID. Status can wait up to 30 seconds. |
| control | Supply job and action. Choose pause, resume, cancel or reply with an answer. |
| preview / export | Get a PNG thumbnail or restore an archived file to an unused output of the same type. Use a zero-based index. |
| presets | List saved presets or supply name and value with style, ratio and folder. |
| attachment | Read an attached file by job, index and name after a fingerprint check. |
| asset_plan | Suggest filenames, placements, crop constraints and prompts from a screenshot. Review before generating. |
| review | Compare up to six candidates against the first matching image selector on a trusted localhost URL. Saves desktop and mobile screenshots. Requires Chrome or Playwright Chromium. |

The default task is text with Codex. Use target claude for Claude Code. Use kind research for a Codex web search. App Weft checks for a search event and a URL in the answer. Verify source quality yourself.

## Local data and limits

- Use relative paths inside one trusted project. Up to five attachments per task, 32 MiB each. Input can include code, text, CSV, XLSX, text PDFs up to 100 pages, PNG, JPEG and WebP. Scans need OCR or screenshots. Spreadsheet formulas are read as stored. The assembled prompt must fit 160,000 characters.
- Output types are Markdown, TXT, JSON, CSV, PNG, JPEG and WebP. New files use atomic hard links, so use a filesystem supporting them. App Weft keeps a copy by SHA-256. For a reference edit, attach an image and optionally set region to left, top, right and bottom percentages.
- The project queue, prompts, answers and file copies persist locally in the state folder reported by `appweft doctor`. They are not encrypted by the app. Treat connected clients as trusted readers of the project and its history. Selected inputs and context go to the chosen provider. Avoid sending secrets. Review generated results before executing code or opening spreadsheet content.
- Keep the loopback dashboard URL private. It includes a temporary access token. Use review only on local development pages you control. Local sites can execute scripts in the browser.
- Set `APPWEFT_CODEX` or `APPWEFT_CLAUDE` to an executable path if discovery fails. Set `APPWEFT_DATA` consistently across clients to relocate state.

## Remove or update

Run `appweft disconnect claude`, `appweft disconnect codex` and `appweft disconnect claude-desktop` as applicable from each connected project before moving the installation. If installed separately, remove the optional plugin and marketplace with `codex plugin remove NAME@NAME-local` and `codex plugin marketplace remove NAME-local`, substituting the name printed by `appweft plugin`. Stop the dashboard and workers. Remove the extracted installation or run `uv tool uninstall appweft` for a tool install. Project outputs and state remain. Back up anything you need before removing the specific state directory reported by doctor.

## Development

```sh
uv sync --locked --python 3.12
uv run --locked playwright install chromium
uv run --locked ruff check appweft tests distribution
uv run --locked ruff format --check appweft tests distribution
uv run --locked pytest -q
uv run --locked python distribution/build.py
```

Build outputs are the wheel, launcher ZIP and SHA256SUMS in dist. For a standalone build on macOS or Windows run `uv run --locked python distribution/native.py` and then `uv run --locked python distribution/smoke.py`. GitHub Actions tests the unpacked launcher on each target OS. Full provider tests require a signed-in machine and are kept separate from CI.
