# App Weft verification

## Automated checks

Run the commands in the README from a clean checkout. The suite includes pytest, Ruff lint and formatting, and `node --check appweft/static/ui.js`. [GitHub Actions](https://github.com/vishalbg02/AppWeft/actions/workflows/checks.yml) records each commit's OS-specific results. Use the run matching the commit under review.

Tests cover stdio MCP discovery and calls, a shared queue, retry keys, changed attachments, cancellation, recovery, path restrictions, image batches and exports, PDF and spreadsheet extraction, desktop configuration, plugin generation and browser interactions. Chromium checks include a narrow viewport, visual edit selection, download integrity and local site image comparisons. Provider replies in the automated suite use fixtures. CI needs no provider credentials.

## 0.4.4 · Retrying a handoff and restoring a file

[Release](https://github.com/vishalbg02/AppWeft/releases/tag/v0.4.4) · [Cross-platform checks and provenance](https://github.com/vishalbg02/AppWeft/actions/runs/50306201413) · [CodeQL](https://github.com/vishalbg02/AppWeft/actions/runs/50306200870)

The source at `112c380` passed 178 local tests. GitHub verified the Linux, macOS and Windows jobs. All six downloadable packages and SHA256SUMS matched their GitHub build attestations and the immutable release. Windows checks used fixtures, including the offline handoff and Store rehearsals. The native apps lack trusted OS publisher signatures.

On Apple Silicon, the installed wheel sent the Paper Club offer and price sheet to Claude Code. Codex initially reported a workspace credit limit. Resuming the same job preserved the first report byte for byte. Codex identified the fee charged at the exact threshold and Claude Code checked the change. The standalone Mac build found the same completed job.

Both the wheel and standalone ran a separate local MCP job. Repeating its submission key returned the original job. Exporting the answer twice left the file and modification time unchanged, consistent with the new idempotency hint. Both builds also returned all 13 published tool descriptions and produced different original and candidate browser captures at 1440 and 390 pixels without modifying the sample site.

## 0.4.3 · Model choices, job controls and file recovery

[Release source](https://github.com/vishalbg02/AppWeft/commit/3a2d3c31b94600b615128d96df21125a1c482bfd) · [Build and attestations](https://github.com/vishalbg02/AppWeft/actions/runs/50250130709) · [Swift review](https://github.com/vishalbg02/AppWeft/actions/runs/50247741972/job/154975347770)

- macOS passed 171 tests. Windows and Linux each passed 170 and skipped the macOS Swift SDK check. Windows package tests used fixtures without a live provider sign-in.
- All seven release files matched the build attestations for this commit. The wheel matched the Python source. On Apple Silicon, the wheel and standalone served the same 13 tool descriptions over stdio. Both produced the expected pixel changes in the four [cover comparison](https://vishalbg02.github.io/AppWeft/#compare) screenshots.
- On a signed-in Mac, the wheel ran the [Paper Club exercise](demo/gallery/launch.json) with Claude Code, Codex and Claude Code in order. The native executable found the same completed job. The three reports described the free shipping rule, the $55 checkout and the $49, $50 and $51 test cases.
- Two exports with `--index 1` matched `diagnosis.md` byte for byte. Exporting that report over the different `promise.md` failed as intended. The suite also checks that replacing a preset clears settings omitted from its replacement.

## 0.4.2 · Page comparisons through MCP

[Release source](https://github.com/vishalbg02/AppWeft/commit/f7ef14bf3a33296d0dc44336248d6cab9aa64730) · [Cross-platform build and attestations](https://github.com/vishalbg02/AppWeft/actions/runs/50243584897)

- macOS passed 169 tests. Windows and Linux each passed 168 and skipped the macOS Swift SDK check. Both native packages and both extension bundles passed the browser capture test through MCP. The Windows handoff and Store discovery rehearsals used no live credentials.
- The seven release files matched the build attestations for this revision. The Python wheel matched the source modules. All three ZIPs included the new setup guide.
- On Apple Silicon, the built wheel and native executable each served the 13 tool descriptions over stdio. The [cover comparison](https://vishalbg02.github.io/AppWeft/#compare) produced four PNGs at 1440 × 900 and 390 × 844. The candidate changed the rendered pixels and left the source files unchanged.
- A separate signed-in Mac run used the wheel to send the sample PDF and spreadsheet to Claude Code, check the shipping function with Codex, then verify the three boundary cases with Claude Code. Codex identified the $55 charge and proposed `cart >= 50`. The standalone executable found the same completed job. This run used sample files and the owner’s local clients.

[PyPI](https://github.com/vishalbg02/AppWeft/actions/runs/50245046139) served the same wheel bytes as GitHub. A clean PyPI install also passed the cover exercise. The [MCP Registry publisher](https://github.com/vishalbg02/AppWeft/actions/runs/50245050235) published both extension digests. The public npm tarball matched the [launcher checksum](npm/release.json). The fresh and cached launcher returned the same 13 tool descriptions on Apple Silicon.

## 0.4.1 · MCP discovery

The [PyPI publisher](https://github.com/vishalbg02/AppWeft/actions/runs/50212634563) verified the immutable wheel and GitHub build provenance before uploading it. On macOS, the wheel retrieved by pip matched the GitHub wheel byte for byte. In an isolated Python 3.12 environment, `pip check` passed and MCP discovery matched the public npm launcher. Both clients listed 13 tools with 54 documented top-level parameters and returned an empty waiting queue for an empty project. The [npm checks](https://github.com/vishalbg02/AppWeft/actions/runs/50211170652) passed on macOS and Windows. Signed-in testing of 0.4.1 used macOS. The previous Windows account checks are documented below.

The [0.4.1.post1 packaging run](https://github.com/vishalbg02/AppWeft/actions/runs/50214702870) updates the PyPI description to remove old 0.4.0 links. It compares all 26 other wheel files with the original, checks the metadata fields except the version and performs a clean install before publication. The original GitHub checksums apply only to the original downloads.

The stdio test inspects public tool titles, hints, parameter descriptions, task and preset schemas, and the job summary returned by the screenshot planner. An inbox round trip exercises the waiting filter. A separate test puts a newer job above the waiting one and checks filtering before pagination. These are local checks. Glama calculates its own scores after inspection.

## 0.4.0 · December 18, 2026

The signed-in checks below used candidate `ca360ec` before the release version change. The final distribution archives are rebuilt by the [public workflow](https://github.com/vishalbg02/AppWeft/actions/workflows/checks.yml). Check the workflow for the commit tagged v0.4.0 for the final package results. The experimental Mac helper is excluded from native packages.

**Windows 11 x64** · The reviewed report matched the candidate commit, runner and both package hashes. All nine automated checks and six operator observations finished with PASS. This was a mixed installation. The standalone Codex directory was missing from PATH on the first terminal check. Adding the existing directory to the test process resolved it without a binary change.

- Forced desktop and terminal runs each found 13 MCP tools, completed 727 → 735 → 731, matched the saved reply, resumed the original local Codex thread, retrieved a keyed result from the terminal and reopened history in a fresh process.
- The operator confirmed the installed extension in Claude Chat (ELM 84), Claude Desktop Local Code (PINE 341), the matching link and the reverse call to Claude from local Codex (PINE 332). Files matched the job records. The operator removed the test registrations and extension.
- These checks cover local Codex and Claude Code. The owner performed the visible actions. No automated ordinary ChatGPT tab switch was verified.

**Apple Silicon Mac** · Desktop and standalone clients each passed the same handoff, file and history checks. Both mixed directions passed with explicit model and effort settings. The test used a path override for bundled Claude in one direction. A 100% reserve paused before a request. A live batch produced two 1254 × 1254 PNGs with the sample preserved. Previews, image review, export, PDF and spreadsheet analysis, temporary Codex and web research passed.

## Terminal development checks · December 18, 2026

A Mac with both desktop apps installed ran the new commands under terminal-only discovery with standalone Codex 0.178.0 and Claude Code 2.1.301, with API key variables cleared. Using an isolated project with spaces and Unicode in the path, Codex took a piped prompt, detached and returned LARCH 727 through `wait`. Claude produced LARCH 735 on the same App Weft thread and saved the matching file. Codex resumed the original local thread, returned LARCH 731 and showed three jobs in `overview`. This measures forced discovery on one Mac. Results for the released version below do not certify this candidate.

## Mac sidebar reader · December 18, 2026

- The approved development helper detected Codex in a live ChatGPT window. Neither the Accessibility menu action nor the process-targeted click confirmed a ChatGPT selection. A fresh inspection still reported Codex. A separate System Events test returned assistive access error -25211.
- The Claude Desktop MCP check used a generated configuration. It changed Code to Claude, checked the new view, confirmed that a repeated request caused no press, restored Code and independently verified it.
- The revised reader separately recognized both rows in an owner-provided open-menu crop and found no rows in a closed crop. The opt-in ScreenCaptureKit test passed both product titles with open and closed fixture menus. These checks cover recognition. After both permissions were granted, live selection still returned `press_unconfirmed` with both methods. A manual check located both choices in the main window. The automatic round trip is unverified.
- Local validation passed 137 automated tests, Ruff lint and formatting, JavaScript syntax, the six fixture capture cases and the isolated ZIP and native extension smoke checks. The packaged MCP loaded the generated visual configuration and returned `permission_required` for the revised helper. The binary in the package matched the staged Mac candidate byte for byte.
- The view selector remains opt-in. Standard handoffs use Codex and Claude Code and require no capture access.

## Mac desktop experiments · December 17, 2026

This experiment used a local development build. The [Mac view check](docs/MAC-VIEWS.md) and the signed-in runtime check measure different things.

| Live Mac test | Result |
| --- | --- |
| Desktop Codex and desktop Claude Code | Passed with desktop discovery enforced |
| Terminal Codex and terminal Claude Code | Passed with terminal discovery enforced and a temporary standalone Codex installation |
| Desktop Codex and terminal Claude Code | Passed with automatic discovery |
| Terminal Codex and desktop Claude Code | Passed with an explicit executable path for the desktop Claude runtime |
| Claude Desktop view control | Passed Code → Claude → Code over stdio MCP with fresh state checks after each change |
| ChatGPT Desktop product menu | Blocked. The popup probe returned `press_unconfirmed`. The helper could not verify a marked choice. |
| Separate Chat and Work or Cowork | Blocked. The visible product pickers and accessibility scans did not establish separate tabs. |

Each of the four runtime tests ran `distribution/live.py --live` with API key variables removed. Each reported 727 → 735 → 731, checked the saved reply against the project file, resumed the original Codex thread and reopened history in a fresh process. These tests restricted discovery on a single signed-in Mac. They do not cover fresh installations or delivering a prompt through an ordinary chat composer.

The local suite passed 124 tests, Ruff lint and format checks, and JavaScript syntax validation. The isolated development ZIP and extension passed the portable smoke checks with `APPWEFT_BUILD_MODES=1`. The optional helper passed local signature verification and opt-in tool registration in both packages. Accessibility testing used the helper built in the checkout. The package smoke checks did not grant Accessibility or control live apps.

The automatic view selector and end-to-end Chat or Work requests are not release-ready. These desktop controls remain experimental.

## Local routing work · December 17, 2026

- The macOS checkout exposed 13 MCP tools. The signed-in Codex app server listed nine models and two usage windows. The dashboard displayed model and effort choices at 1280 and 390 pixels.
- Through stdio MCP, a saved Codex request with `gpt-6.2-sol` and low effort returned 63. Claude Code with `sonnet` and low effort returned 66 using the previous answer. A follow-up returned 68 on the original Codex thread. The test checked all three output files and the thread ID. A separate temporary Codex request returned 49. The request options were passed to the clients. These answers do not prove which internal inference settings a provider used.
- The isolated macOS build and extension passed the portable MCP smoke test. A 100% reserve paused a signed-in packaged request before the model turn. Fixture tests exercise unavailable limits, a low second window and resuming without repeating completed items.
- The installed clients offered no verified automatic switch to ordinary ChatGPT Chat or Work, or Claude Chat or Cowork. Requests for unsupported modes were rejected. The subsequent December 18 tests above cover the Windows candidate.

## 0.3.0

- The [initial cross-platform run](https://github.com/vishalbg02/AppWeft/actions/runs/49714210324) passed on all three systems. Test data for provider replies is synthetic in CI.
- The [deployed sample](https://vishalbg02.github.io/AppWeft/) loaded on Chromium at 1440 and 390 pixels. A visitor opened an example image and simulated a Claude job. Automated network checks recorded only static GETs from the sample site. The local test also exercises search, approval, saved replies, resetting the sample and layout down to 320 pixels.
- A separate macOS test installed 0.3.0 from the public Git repository at `9728eb1` into a clean tool folder. An MCP client discovered 12 tools. The local desktop thread returned LARCH 727. Claude added eight on the same App Weft thread and saved LARCH 735 in the project. The original desktop thread then subtracted four from Claude’s total and returned LARCH 731. No inbox step was used.

### Windows Store recheck

The [rebuilt candidate](https://github.com/vishalbg02/AppWeft/actions/runs/50008770344) at `ff7d753` passed all seven checks in the focused Windows 11 x64 report. The hash supplied with the result ZIP, three internal checksums, kit metadata, [runner](https://github.com/vishalbg02/AppWeft/actions/runs/50009597540), executable and both Windows packages matched the reviewed copies. The test machine also had standalone clients installed.

- Four automated checks verified package integrity, signed-in Store paths for Claude Code 2.1.345 and Codex 0.178.0-alpha.5, a live exchange, and a matching automatic job and output file. The live exchange discovered 12 tools and returned LARCH 727 → 735 → 731, resumed the desktop thread and reopened history from another process.
- The operator reported three additional passes. A fresh Claude Chat visibly used the extension and returned ASPEN 64. The process observer matched the Store Codex executable under App Weft. Cleanup removed the test extension and preserved direct MCP settings. The temporary standalone copy from the earlier test was absent. The operator reported no fallback or PATH changes.
- These results close the earlier Store discovery issue for the tested configuration. They cover the unsigned candidate. Signed downloads and clean-machine installation require separate release checks. See [the test procedure](docs/STORE-RECHECK.md) and [signing guide](docs/SIGNING.md).

### Previous Windows 11 x64 field report

The four checksums in the returned archive matched. The commit, runner, two distribution hashes and extracted executable hash matched the [b25033f kit](#one-visit-windows-kit). The machine had both terminal and desktop clients. The operator tested each runtime source separately on that machine.

| Check | Evidence |
| --- | --- |
| Packaged app, extension and plugin | The original executable and extension passed the offline MCP and worker checks. The isolated Codex plugin exposed 12 tools. |
| Terminal live | The runner recorded LARCH 727 → 735 → 731, the same Codex thread, exact saved text and a history check in a fresh process. This required temporary PATH entries for the standalone clients. |
| Desktop live | The original runner recorded two blocked checks, desktop discovery and the live exchange. The accompanying notes report that a separate build with the Store repair passed both, with Claude 2.1.345 and Codex 0.178.0-alpha.5. The repaired binaries were outside the return archive. |
| Visible apps | The operator observed ordinary Claude Chat using the extension with a temporary standalone Codex path (ELM 84) and Claude Desktop Local Code using direct registration (PINE 341). The owner confirmed the desktop link and reverse call from local ChatGPT Desktop (PINE 332). The runner matched the three files to automatic jobs, including the shared PINE thread. |
| Cleanup | The operator reported removing the test registrations, extension and temporary standalone copy. Disposable files, workspace trust and synthetic history may remain on that PC. |

The integrated repair looks up the registered Windows Codex package and versioned Claude-Data slots. It also recognizes the cached standalone npm Claude executable and distinguishes Store paths from terminal installations. Regression tests cover the reported layouts. The signed-in observations above predate the integrated rebuild.

### Earlier Windows 11 x64 field report

The supplied acceptance ZIP was checked against all four SHA-256 entries. Applying the reviewed patch to `82421d9` reproduced its recorded source fingerprint. The machine-readable report is for seven offline phases after the patch. The following signed-in evidence comes from the accompanying Windows test notes.

- Real Claude Code and local Codex calls returned 727, 735 and 731 on a persistent thread. A fresh process reopened history. The earlier Windows build generated two 1254 × 1254 images, paused and resumed, preserved the first SHA-256, exported an identical copy and returned both previews. Document analysis, live web search, screenshot planning, a region edit and a Claude review were observed.
- Windows Claude Desktop Local Code used the registered server after the executable discovery repair. Ordinary Claude Chat did not discover the legacy JSON registration. The reverse call completed in a local Codex app-server session. Visible ChatGPT UI and link navigation were unverified.
- The patched local Windows suite reported 38 passes and one skip because the PC lacked symlink privileges. The team observed a rejected external directory junction. The signed-in test used installed terminal clients alongside desktop apps.
- The three fixes preserve an explicit data directory across hosts, carry executable locations into clients with a minimal search path and keep redirected JSON readable for Unicode projects. The Windows notes describe temporary test files and client history that may remain on that machine.

### Runtime discovery and native extension

- A separate signed-in Mac check used the desktop-bundled executables only, then standalone terminal installations only, then both mixed pairs. All four completed the three-turn sequence and saved a reply. Both single-source runs also covered PDF and spreadsheet analysis, temporary Codex execution and web research. The machine had both kinds of installation and existing credentials. Runtime choice was isolated for each check.
- Fixtures cover all 16 combinations of desktop, terminal, both or missing for each provider under three discovery modes. Browser tests check the default recipient and prevent submitting to unavailable clients. CI launches the unpacked extension using its manifest and a synthetic selected folder. That test checks stdio, tools, attachments and file delivery independently from the Claude GUI.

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

- Separate clean installations with only one runtime source have not been tested with live accounts. The Windows field tests isolated each mode on a mixed PC. The focused Store check confirmed the extension used Store Codex on that PC.
- Codex CLI 0.178.0 on macOS installed a generated plugin in a fresh Codex home. With no direct registration, the local app server listed all 12 tools both before and after starting an ephemeral thread. A previous build with a competing root plugin manifest listed zero. This verifies discovery independently of login and model calls. The final Windows report also recorded 12 tools from the isolated plugin. The automatic route uses local Codex desktop threads. Ordinary cloud ChatGPT conversation control, a remote connector and a public plugin listing are outside the verified scope.
- The small launcher distribution requires uv and internet on first use. The separate standalone ZIP includes the runtime. Its smoke test unpacks to a new path, discovers tools via stdio, reads an image and completes an inbox request using detached workers. The GitHub edition ships without trusted publisher signing or macOS notarization. First-run behavior on clean machines with default protections remains unverified.

### One-visit Windows kit

The packaged plugin fix is in [b25033f](https://github.com/vishalbg02/AppWeft/commit/b25033f81d8629a384627acec941f6057228204e). Its [release build](https://github.com/vishalbg02/AppWeft/actions/runs/49729203555) passed the original 60 tests on every OS. The subsequent kit tests exercise report handling separately. To recreate the Windows kit, download the Windows artifact for that run, extract it, then run `uv run --locked python distribution/windows_kit.py b25033f81d8629a384627acec941f6057228204e PATH_TO_EXTRACTED_ARTIFACT` from a checkout containing both revisions. Use [the included procedure](docs/FINAL-WINDOWS.md). The kit records separate results for the two forced runtime modes, real project files and human observations. CI rehearses the offline route against its own build. An offline rehearsal deliberately leaves provider and GUI checks open.
