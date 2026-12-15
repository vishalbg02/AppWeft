# App Weft 0.1.0 verification

## Automated checks

Run the commands in the README from a clean checkout. The local macOS run passed 32 pytest cases, Ruff lint and formatting, and `node --check appweft/static/ui.js`. [GitHub Actions](https://github.com/vishalbg02/AppWeft/actions/workflows/checks.yml) records each commit's OS-specific results. Use the run matching the commit under review.

Tests cover stdio MCP discovery and calls, a shared queue, retry keys, changed attachments, cancellation, recovery, path restrictions, image batches and exports, PDF and spreadsheet extraction, desktop configuration, plugin generation and browser interactions. Chromium checks include a narrow viewport, visual edit selection, download integrity and local site image comparisons. Provider replies in the automated suite use fixtures. CI needs no provider credentials.

## Live macOS checks

Observed with Claude Code 2.1.301 and Codex CLI 0.178.0-alpha.5 using existing client authentication. Inputs were synthetic. These runs used real provider calls and were separate from the automated suite.

| Scenario | Evidence |
| --- | --- |
| Claude Code to Codex | Claude Code invoked the local MCP server. Codex identified a Python zero denominator and returned the CEDAR marker with a suggested fix. |
| Codex to Claude Code | A fresh Codex session sent the same App Weft thread to Claude. Claude recovered CEDAR and wrote a matching pytest example. Noninteractive tool access had to be granted for the test session. |
| Batch of 10 | Job `19b822b71bd82fc545a6db60744dfb23` paused at one and resumed from a separate process. Ten distinct PNG files decoded at 1254 × 1254. The first image retained SHA-256 `affa575a363cfc215e50fd36f180631da86df580b404a53c971ae176f4705630`. |
| Reference edit | Claude described the blue wool knot. Codex returned the edited orange knot. See [dashboard capture](docs/dashboard.png). |
| Files and research | Claude combined 13 PDF samples and 7 XLSX samples, returning 20 and JUNIPER. Codex continued with 21 and JUNIPER. A web search returned a direct Claude support article. |
| Desktop integration | Claude Code reported the server connected. A fresh MCP client launched the Claude Desktop configuration and listed ten tools. The Codex app server also listed ten tools and retrieved a known job using direct MCP registration. |

To repeat, connect both clients to a disposable project. Give each review a new marker. Verify that a fresh client returns it using the thread ID. For the batch, use ten different output names and sample approval, hash the first output before resuming and compare all ten to the hashes and dimensions in status. Run these tests on both operating systems before broad deployment.

## Open release checks

- Run the authenticated handoff, restart and image workflows on Windows. CI verifies the Windows software paths and launcher with test inputs.
- Repeat in visible desktop conversations. Claude Desktop was left running to preserve work already in progress. Loading its configured stdio command does not establish a successful in-app conversation.
- The optional Codex plugin installed locally, but plugin-only tool discovery was not confirmed. Keep direct registration enabled. Ordinary ChatGPT has a manual inbox in this release. No automatic ChatGPT conversation control, remote connector or public listing is included.
- The small launcher distribution requires uv and internet on first use. The separate standalone ZIP includes the runtime. Its smoke test unpacks to a new path, discovers tools via stdio, reads an image and completes an inbox request using detached workers. Trusted publisher signing, macOS notarization, clean-machine onboarding and a release review remain before general distribution.
