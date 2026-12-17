# App Weft · one Windows visit

You are the Windows coding assistant. Finish this acceptance run on the Windows x64 PC while its owner is available. Return just **AppWeft-Windows-Final-Results.zip** for the owner to upload to the original Mac chat. Use the extracted kit in a new short, local, non-synced writable folder. Read candidate.json for the exact release commit and hashes. Use these packaged candidates throughout. Keep the original kit unchanged as a baseline. No clone, GitHub login, separate App Weft account or API key is required.

This is a private development candidate. Do not publish it. Leave the experimental Mac view helper disabled. A Codex sign-in checks local Codex only. A successful handoff does not prove the ability to switch the ordinary ChatGPT or Claude UI.

## Ask once at the beginning

Confirm the owner is present for sign-ins, trust prompts and the visible desktop checks. Explain the scope before starting. You may send synthetic prompts using the signed-in ChatGPT and Claude subscriptions. The two isolated modes use six short model requests. The three visible tests use three more, plus the host chats themselves. Normal usage limits and history apply. No purchases, real files, image batches or unnecessary retries. Ask for permission to install the temporary unsigned App Weft extension for this folder, temporarily register this project in Claude Code and Codex, and restart idle clients if required. Explain that Codex registration is user-wide while enabled. Group requests where possible. Let the owner handle passwords and any required UI approval. Never ask for credentials in chat. Respect app controls, policy and computer-use restrictions. If UI access is restricted, give the owner the exact short actions below **now** and inspect only the resulting synthetic evidence. Keep this coordinating session open. Use separate new test chats.

## Prepare and check

1. Use native PowerShell and a short directory, for example a new unoccupied folder under the user's local temp directory. Avoid WSL and network drives. Do not run as administrator. Compare the outer ZIP hash against the Mac message before execution. Read the package names in candidate.json and check their SHA-256 with Get-FileHash. Resolve a mismatch from a clean copy before running. If Windows blocks an unsigned app, respect the block and record it. Never disable security, uninstall the user's apps, sign out of an existing session or edit an existing project.
2. Use the PC's existing uv installation and Python 3.12. Check current Windows and app versions and available space. With permission, open Claude Desktop's Local Code view and ChatGPT Desktop's local Codex mode once. Confirm Claude Code and Codex CLI are signed in with the intended subscriptions. If a client needs sign-in, let the owner complete it in that client. Use only the synthetic test project. Do not expose credentials or private settings. In a fresh shell, remove APPWEFT_* overrides from the **process** only. Work from the kit root.

```powershell
Get-ChildItem Env:APPWEFT_* | ForEach-Object { Remove-Item -LiteralPath ("Env:" + $_.Name) }
uv sync --locked --python 3.12
uv run --locked playwright install chromium
uv run --locked python distribution/final_windows.py preflight
```

Read each result even if the command exits 1. The runner checks the native ZIP and extension, starts both via MCP, exercises downloads and history, checks plugin-only discovery in a temporary Codex home, then checks automatic, desktop and terminal discovery and sign-in independently. It creates windows-run and checkpoints the results ZIP after each test. No live provider request in preflight. If uv is unavailable, use the official installer only with approval. If setup fails, keep going with independent native and UI checks, then use the fallback handoff below.

3. Resolve missing clients now. Verify Windows Store or per-user installation, app version, Code view, local project mode, CLI sign-in and command lookup. Look only in expected application install locations. Check the OpenAI.Codex and Claude packages' public install locations if needed. Record **redacted relative executable layouts**, version and architecture for both clients, including unexpected paths. Use placeholders such as %LOCALAPPDATA% and <version>. Never export actual account folders. If a desktop bundle supplies no executable, record that. Do not pass off a standalone terminal copy as desktop. If both types are installed, report **forced runtime isolation on a mixed PC**, never a clean PC. No uninstall is needed. Confirm desktop and terminal paths are distinct via local doctor output before counting them separately. If one is missing, continue the other mode and visible routes.

```powershell
uv run --locked python distribution/final_windows.py live
```

The runner clears path overrides and environment API keys, checks both signed-in sources, then runs each ready mode independently. Expect 13 tools, LARCH 727 → 735 → 731, the same local Codex thread, exact saved text and a fresh process reopening history and the evidence line `PASS terminal retry and shared history`. The packaged terminal check also verifies reading the MCP answer, exporting a second copy and rejecting unsupported chat modes. Inspect local failures and job status before one targeted retry with `live --mode desktop` or `live --mode terminal`. It skips a completed mode. Do not repeat successful prompts. For a blocked mode, investigate in this visit, retain any failed evidence, and rerun preflight after repairs. Never change a check just to get a pass.

## Visible app checks

Use this folder in each visible check. Keep project and client settings for this test separate. Use the exact requested tools and filenames. Wait for each job to finish, via status if needed. A model's claim of success is insufficient. Look for the actual MCP action, completed job and saved file. Do not create files yourself. No manual inbox. Do not send these instructions into the original Mac chat.

```powershell
$project = (Resolve-Path 'windows-run/Visible test ü').Path
$exe = (Resolve-Path 'windows-run/native/appweft/appweft.exe').Path
& $exe --project $project dashboard
```

Launch the dashboard in a separate PowerShell window. Confirm first launch, client checks, and that reopening the same project shows the new files and history after the tests. Keep any dashboard URL private. Only stop your own process.

1. **Claude Chat extension first.** Before direct registration, open Claude Desktop → Settings → Desktop app → Extensions → Manage → Install Extension if offered. Pick the Windows .mcpb in dist. Select the exact folder above and enable only for this test. Do not replace an existing App Weft installation. In a fresh ordinary Claude Chat confirm the extension is selected. Send the following.

   > Use only App Weft's ask_chatgpt tool once. Set output to chat.txt. Send exactly "Return only ELM followed by a space and the sum of 41 and 43." Wait for completion. If unavailable say unavailable.

   Check ELM 84 in chat.txt. If unavailable, inspect extension status, workspace policy and app version. Record the exact safe reason. Do not substitute Local Code or legacy JSON for this result. Remove only the temporary extension after the test with the owner's permission.

2. **Claude Desktop Local Code.** Confirm the new server name from `& $exe --project $project config` is unused. With permission run `& $exe --project $project connect claude` and `& $exe --project $project connect chatgpt`. Track successes for cleanup. Do not also connect codex or claude-desktop. In a fresh Claude Desktop **Local Code** session select the same folder, approve only this server and its test actions, then send the following.

   > Use only the App Weft MCP server for this project. Call ask_chatgpt once with output code.txt and the exact prompt "Return only PINE followed by a space and the sum of 117 and 224." Wait for completion. Return the App Weft thread and desktop link from the tool. If unavailable say unavailable.

3. **ChatGPT Desktop reverse direction.** Run `uv run --locked python distribution/final_windows.py visible`. An incomplete result is expected here. The checker reads code.txt and the matching job and prints the exact local link and reverse prompt with the App Weft thread filled in. Do not put either ID in the report. Ask the owner to open that link and verify the correct visible PINE 341 conversation. Then use a **new local Codex session** in ChatGPT Desktop with this project selected. Paste the printed reverse prompt as one message. Confirm a visible ask_claude MCP call and PINE 332 in reverse.txt. If opening the link fails, test reverse independently. If Local Code was blocked, use a clearly labeled CLI fallback to seed code.txt via ask_chatgpt so reverse can still be tested. Record the fallback. It cannot count as a visible Local Code success.

4. Run `uv run --locked python distribution/final_windows.py visible` again. This compares the three results to job history and checks that the reverse handoff used the same App Weft thread. A match verifies files and job data only. Separately attest to exactly which actions were visible in each app. If UI automation is blocked, the owner may perform the visible steps and confirm the results. A command-line or app-server session cannot prove a visible desktop action.

## Resolve and return in this visit

- Address reproducible failures now. Keep the candidate immutable. Use a separate disposable copy for any product fixes with focused regression tests. Run the full locked tests, native rebuild, extension smoke and affected checks in the copy. Preserve the original failure and report patched evidence separately. Include a reviewed, UTF-8 text-only diff as windows-run/changes.patch only if a code change is necessary. Verify it applies to clean baseline files. Include new tests. No pushes or uploads. If blocked by client policy, report what was tried, where and which supported route worked. Prior image, reference edit, queue, document and research checks have already been recorded. Do not spend quota repeating them.
- Remove only registrations successfully created during this run using `& $exe --project $project disconnect claude` and `& $exe --project $project disconnect chatgpt` as applicable. Verify other registrations remain unchanged. Check cleanup of temporary extension, client settings, test processes and folders. Keep the kit and results until verified. Do not delete unrelated files or history. Record remaining local test data.
- Edit **windows-run/WINDOWS.md**. Keep every generated label on its own line. Replace PENDING and its placeholder with PASS, FAIL or BLOCKED and a specific observation. Add OS and client versions, redacted folder layouts, whether installations were mixed, actual tool events, cleanup, exact safe errors, retry results and remaining issues. Preserve separate evidence for fixture, live, GUI, fallback and patched results. Omit private paths, usernames, URLs, account details, thread IDs, screenshots, tokens, environment dumps, chats, logs and binary files. Review all text before packing.

```powershell
uv run --locked python distribution/final_windows.py finish
```

Exit 1 with a verified ZIP means there are still unresolved checks. Read summary.txt, checks.json and WINDOWS.md. Resolve outstanding items while the owner is present, then rerun finish. Never report unobserved results as passing. Confirm the final ZIP includes reviewed notes, not just an earlier checkpoint. The runner verifies ZIP contents and writes SHA256SUMS. If Python setup failed entirely, manually create that same ZIP containing only reviewed WINDOWS.md and its SHA256SUMS. Describe all blockers, safe diagnostics and the exact commit. Return the full path to **AppWeft-Windows-Final-Results.zip**, its SHA-256, the verdict and any remaining blockers. Ask the owner to upload only that file to the original Mac conversation. Never upload it yourself.
