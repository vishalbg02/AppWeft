# App Weft verification

## Automated checks

Run the commands in the README from a clean checkout. The local macOS run passed 38 pytest cases, Ruff lint and formatting, and `node --check appweft/static/ui.js`. [GitHub Actions](https://github.com/vishalbg02/AppWeft/actions/workflows/checks.yml) records each commit's OS-specific results. Use the run matching the commit under review.

Tests cover stdio MCP discovery and calls, a shared queue, retry keys, changed attachments, cancellation, recovery, path restrictions, image batches and exports, PDF and spreadsheet extraction, desktop configuration, plugin generation and browser interactions. Chromium checks include a narrow viewport, visual edit selection, download integrity and local site image comparisons. Provider replies in the automated suite use fixtures. CI needs no provider credentials.

## 0.3.0 preview

- The [cross-platform run](https://github.com/vishalbg02/AppWeft/actions/runs/49714210324) passed on all three systems. Test data for provider replies is synthetic in CI.
- The [deployed sample](https://vishalbg02.github.io/AppWeft/) loaded on Chromium at 1440 and 390 pixels. A visitor opened an example image and simulated a Claude job. Automated network checks recorded only static GETs from the sample site. The local test also exercises search, approval, saved replies, resetting the sample and layout down to 320 pixels.
- A separate macOS test installed 0.3.0 from the public Git repository at `9728eb1` into a clean tool folder. An MCP client discovered 12 tools. The local desktop thread returned LARCH 727. Claude added eight on the same App Weft thread and saved LARCH 735 in the project. The original desktop thread then subtracted four from Claude’s total and returned LARCH 731. No inbox step was used.

## Earlier live macOS checks

Observed with Claude Code 2.1.301 and Codex CLI 0.178.0-alpha.5 using existing client authentication. Inputs were synthetic. These runs used real provider calls and were separate from the automated suite.

| Scenario | Evidence |
| --- | --- |
| Claude Code to Codex | Claude Code invoked the local MCP server. Codex identified a Python zero denominator and returned the CEDAR marker with a suggested fix. |
| Codex to Claude Code | A fresh Codex session sent the same App Weft thread to Claude. Claude recovered CEDAR and wrote a matching pytest example. Noninteractive tool access had to be granted for the test session. |
| Batch of 10 | Job `19b822b71bd82fc545a6db60744dfb23` paused at one and resumed from a separate process. Ten distinct PNG files decoded at 1254 × 1254. The first image retained SHA-256 `affa575a363cfc215e50fd36f180631da86df580b404a53c971ae176f4705630`. |
| Reference edit | Claude described the blue wool knot. Codex returned the edited orange knot. See [dashboard capture](docs/reference-edit.png). |
| Files and research | Claude combined 13 PDF samples and 7 XLSX samples, returning 20 and JUNIPER. Codex continued with 21 and JUNIPER. A web search returned a direct Claude support article. |
| Desktop integration | Claude Code reported the server connected. A fresh MCP client launched the Claude Desktop configuration and listed the original ten tools. The Codex app server also listed ten tools and retrieved a known job using direct MCP registration. |

To repeat, connect both clients to a disposable project. Give each review a new marker. Verify that a fresh client returns it using the thread ID. For the batch, use ten different output names and sample approval, hash the first output before resuming and compare all ten to the hashes and dimensions in status. Run these tests on both operating systems before broad deployment.

### Automatic desktop bridge in 0.2.0

The [public build](https://github.com/vishalbg02/AppWeft/actions/runs/49614436049) passed 37 tests on each of macOS, Windows and Linux. Both native archives passed the extracted MCP and worker check. The downloaded archives matched the reported SHA-256 checksums and passed ZIP integrity checks. The same suite passed in a fresh anonymous clone on macOS.

- Claude Code invoked `ask_chatgpt` over stdio. The local app server reported ChatGPT authentication and a read-only OpenAI session. A persistent desktop thread returned MANGO 631 from 413 + 218. A separate desktop read confirmed the thread type was Codex on the local host.
- A new desktop app-server session called `ask_claude` on the same App Weft conversation. The recorded MCP event completed and Claude Code returned MANGO 624 after subtracting seven. The test allowed the specified tools in that test session only.
- A desktop image task produced a 1254 × 1254 PNG. A follow-up resumed the first desktop thread, described the yellow origami pear and repeated Claude's updated total. A subsequent research turn returned the official app-server documentation URL and a search event.
- The adapter did not use the manual inbox. The tests did not send messages into an existing cloud ChatGPT conversation. The desktop app server is a local Codex surface.
- The installed Claude Desktop stdio entry exposed 12 tools to an MCP client. An ask_chatgpt call returned IRIS 133. A separate call to ask_claude through the registered desktop app server returned IRIS 19 on that shared thread.
- In another live desktop batch the queue paused after the orange origami fox. The second call used the first image as a reference and produced a red origami crab on the same persistent thread. The first file retained its original modification time. Both 1254 × 1254 outputs matched their recorded SHA-256 hashes, and Claude identified both from the attachments.
- The suite also exercises protocol fixtures with out-of-order events, authentication rejection, refusal of active nested MCP connections, interrupted turns, cross-client context and malformed image results.

## Reproduce the signed-in checks

The [Windows handoff](docs/WINDOWS-CHECK.md) covers both the automatic checks and visible client conversations. Use a fresh checkout and a disposable project. After the development setup in the README, run `uv run --locked python distribution/fieldcheck.py` on Apple Silicon macOS or Windows x64. It builds the app and creates `dist/AppWeft-results.zip` with a text summary and structured results. Review both before sharing. CI exercises the offline checks only.

Add `--live` to send synthetic prompts, generate two images, approve the sample automatically, review the images, process sample documents and search the web through the installed clients. These checks consume provider quota and may leave synthetic requests in client history. They create an isolated temporary test project. The script does not register MCP clients or open existing chats. A pass does not establish visible desktop interaction. For just the three text turns, use `uv run --locked python distribution/live.py --live`.

## Open release checks

- Run the authenticated handoff, restart and image workflows on Windows. CI verifies the Windows software paths and launcher with test inputs.
- Repeat in visible desktop conversations. Claude Desktop was left running to preserve work already in progress. Loading its configured stdio command does not establish a successful in-app conversation.
- The optional Codex plugin installed locally, but plugin-only tool discovery was not confirmed. Keep direct registration enabled. The automatic route uses local Codex desktop threads. Ordinary cloud ChatGPT conversation control, a remote connector and a public plugin listing are outside the verified scope.
- The small launcher distribution requires uv and internet on first use. The separate standalone ZIP includes the runtime. Its smoke test unpacks to a new path, discovers tools via stdio, reads an image and completes an inbox request using detached workers. Trusted publisher signing, macOS notarization, clean-machine onboarding and a release review remain before general distribution.
