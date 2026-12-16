# App Weft 0.3.0 • Windows acceptance and handoff

## Instructions for the Windows coding assistant

Finish a Windows acceptance run in this visit. Return one small ZIP to the owner for the Mac maintainer. You have permission to run synthetic local and signed-in provider tests in a new disposable project, including an image pair, reference editing and web research. These consume normal provider quota. Work on the actual Windows host. Do not connect to the Mac, change a real project, publish, push, upload, send messages, weaken security settings or bypass approval prompts.

### 1. Prepare once

- Use native Windows PowerShell and Windows tools, not WSL. Check the OS version and architecture, free disk, Git, uv, Python 3.12 via uv, Claude Code, Codex CLI, ChatGPT Desktop and Claude Desktop. Check their versions and whether client sign-in is ready. Do not collect credentials, full environment dumps or account details. Use `appweft doctor` locally and report only version numbers and sign-in success. A standalone CLI may be needed in addition to ChatGPT Desktop.
- Work from a new short local path on a drive supporting hard links. Clone https://github.com/vishalbg02/AppWeft.git there and check out the exact requested revision detached. If given a source ZIP instead, verify the requested SHA-256 if provided. Keep a clean baseline for any patch. Do not use a cloud-synced project. Never reset someone else's checkout.
- Check prerequisites early. If tools are missing, use official installers with the owner's approval for permanent changes. Ask once for any needed sign-ins, tool approvals and permission to temporarily register the test folder. Let the owner type credentials into the client. Continue independent checks while waiting. Never request a password, API key, session token or MFA code in chat. Do not use API-key billing. Use the native ChatGPT sign-in in Codex and the user's normal Claude subscription.
- Set `$env:APPWEFT_DATA` to a fresh, private directory for this PowerShell session. Do not replace a real App Weft data directory. Keep local diagnostics there. Never include it in the results ZIP. Stop before making a paid purchase or disabling security protections.

### 2. Run the reproducible checks

From the checkout root, run each line separately. Check exit codes. In a Git checkout the last command records the exact source commit. If using a source ZIP without Git, omit the final two arguments and record the source identity in the handoff.

```powershell
uv sync --locked --python 3.12
uv run --locked playwright install chromium
uv run --locked appweft doctor
uv run --locked python distribution/fieldcheck.py --live --commit (git rev-parse HEAD)
```

The final command takes several minutes and writes `dist/AppWeft-results.zip` after each phase. It checks lint, formatting, pytest, the bundle launcher, the standalone build, MCP over stdio, worker restart, dashboard and downloads. It uses existing sign-ins for three real turns, two images with automatic sample approval, document analysis, temporary Codex CLI, a web search and image review. It records only selected evidence. Read `summary.txt` and `checks.json`. Verify every expected check is present. A green offline run alone is insufficient.

- Confirm all 12 MCP tools and the real LARCH sequence 727 → 735 → 731. The same desktop thread must resume, the Claude output must match the saved file and a different process must reopen history.
- Check both images decode, dimensions and SHA-256 match status, the first file is unchanged after resume, thumbnails work and the exported copy is identical. Claude should identify fox and crab. PDF plus XLSX must produce 20, temporary Codex must produce 313 and research must return a W3C source.
- If an early failure skips a later phase, run that phase independently with synthetic inputs. Investigate errors locally. Retry only the failed checks first. With an unchanged executable and source, `--only-live --live` repeats the provider checks, including image generation. Check quota and existing jobs before retrying. Never run a tight retry loop.

### 3. Verify what users actually see

Use a separate disposable folder with spaces and a Unicode character. Record the checks below individually as PASS, FAIL or BLOCKED, including what was observed. CI, a protocol fixture or reopening an app alone cannot prove a signed-in conversation.

1. Unpack the Windows x64 ZIP to another short path. Verify its checksum, run the packaged `appweft.exe` there, use its project selector and test the source launcher `App Weft.cmd --check`. Exercise the actual interface, not just the CLI. If a matching official CI or release ZIP is available, also test that ZIP and identify which binary produced each result. Never override SmartScreen or antivirus. Report a block and continue with source checks.
2. Open the local dashboard from the installed app. Try the empty state, connection checker, search by filename, status filters, dark and light themes, mobile and desktop widths, file previews, download and saved presets. Restart the dashboard and verify job history and identical file bytes. Verify a ten-item batch with the offline test suite. Use the two real images above for the live batch. Verify pause, resume, cancel, retry keys, existing-file refusal, changes to inputs, interruption recovery and project path restrictions with disposable fixtures.
3. Use a small generated reference image to try a single region edit and inspect the result. Check the original remains unchanged. Run a screenshot-to-asset plan, then compare two candidate images against an isolated localhost test page at desktop and phone widths. Test a synthetic PDF, XLSX, CSV, text and screenshot, plus a saved report. Distinguish passing fixture tests from real calls. Do not send real files to providers.
4. With explicit permission for temporary registration, check existing client entries without printing them. Use the exact project and executable for `connect claude`, `connect chatgpt` and `connect claude-desktop` as applicable. Avoid duplicate Codex registration. Protect pre-existing entries and pending work. Restart clients only with permission. Use a separate fresh conversation to avoid disrupting this task.
5. From actual Claude Code, ask App Weft's ask_chatgpt to return PINE and the sum of 117 and 224. Confirm the assistant really called MCP. From a new **local** Codex conversation in ChatGPT Desktop, use ask_claude on that same App Weft thread to subtract 9 from the last result and save a new text file. Check PINE 341 → PINE 332 and the saved bytes. Check the desktop thread link. In Claude Desktop independently invoke ask_chatgpt via the registered MCP server. Test the reverse route from Codex CLI too. Record each host separately. Ordinary cloud chats are outside this adapter's scope. Never use a manual inbox as evidence of a live automatic call.
6. Disconnect only entries you created, using the same folder and executable. Confirm unrelated settings were preserved, stop only your test processes, and leave the original clients and user's work intact. Report any cleanup still required.

### 4. Fix, verify and pack once

Diagnose reproducible App Weft issues now. Make minimal fixes only in the disposable checkout, add regression tests and rerun affected phases, the full suite and updated builds. For a host, sign-in or permission problem, seek the owner's help while they are still present. Never mark something passed without evidence. If blocked, document the precise step, safe error, likely cause, what was tried and the smallest remaining action. For patches, include only reviewed changes to App Weft source, tests or documentation. Do not commit or push.

1. Make a fresh empty staging directory. Extract **only** `summary.txt` and `checks.json` from the latest `dist/AppWeft-results.zip` into it. If setup itself failed, still prepare the handoff with the blocker and any safe evidence you could gather.
2. Write `WINDOWS.md` there with UTC date, exact commit, CPU architecture, OS and client versions, tested archive names and hashes, real versus simulated results, test counts, all checks above, outstanding problems, fixes, regression results and cleanup status. Include a short reproduction for each failure and any skipped steps. Include sanitized observations about screen layout. If you made fixes, include a reviewed UTF-8 `changes.patch` against the original commit, covering intentional new files too. Check it applies to a fresh copy. Include no executable files. Prefer text evidence over screenshots.
3. Inspect every file before packing. Remove personal paths, usernames, emails, device names, tokens, authentication or dashboard URLs, account IDs, job or thread identifiers, provider logs, prompts from private conversations and unrelated files. Never include whole logs, browser profiles, client configs, databases, virtual environments, generated binaries or project folders. Do not zip the repository or the entire dist directory.
4. Compute a SHA-256 manifest of the approved staging files. Create **one** `AppWeft-Windows-Results.zip` in a location the owner can easily find. Reopen it, verify the manifest, read the report, confirm all files are safe and ensure the ZIP is valid. If a report is missing explain why in WINDOWS.md. Ask the owner to review and upload just that ZIP into the original Mac chat. Give the path, a short verdict and any remaining blocker. Do not upload it yourself.
