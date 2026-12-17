# App Weft · verify the Store fix

Work on this Windows 11 x64 PC in a fresh short, non-synced folder. Use only this kit and the synthetic inputs here. The owner wants to verify the actual rebuilt app and extension with both Microsoft Store runtimes. No older package, executable copy, CLI install, registration or PATH workaround. Do not change protections, edit a real project, use an API key, publish or send any files. Leave unrelated apps, approvals and sessions intact. Use the owner's normal subscriptions. Expect three short calls in the forced desktop test and one Claude Chat request to the ChatGPT local runtime. If a UI requires the owner, give the exact action while they are present.

1. Compare the outer ZIP's SHA-256 to the supplied prompt. Check candidate.json and both inner package hashes with Get-FileHash. Use native PowerShell in the kit root. Confirm the previous temporary Codex copy and test registrations are absent. Do not remove or overwrite anyone's existing installations. Confirm Claude Desktop Local Code and ChatGPT Desktop local Codex are signed in. The owner handles authentication. If APPWEFT overrides, API-key billing or client policy could affect this test, stop the affected check and record it. Do not print credentials, account data or private paths.

2. Use the existing uv installation. Run these lines separately and check exit codes.

```powershell
uv sync --locked --python 3.12
uv run --locked python distribution/final_windows.py preflight
uv run --locked python distribution/final_windows.py live
```

The runner checks the two native distributions, extracts the verified app, forces desktop discovery, checks both Store layouts and sign-ins, then tests 12 tools, LARCH 727 → 735 → 731, matching saved bytes and history after restart. A blocked discovery must stay blocked. Diagnose locally and retry the same command once only after a repair to client readiness. Do not install or move terminal clients. The app must pass as shipped. You can also inspect auto and terminal doctor locally without model calls. Record redacted runtime types only. This is a mixed PC unless standalone clients are actually absent.

3. Ask permission to install the temporary unsigned Windows extension from dist. Use Claude Desktop Settings → Desktop app → Extensions → Manage where available. Select only the new **windows-run/Visible test ü** project in this extraction. Do not enable any other App Weft server or add direct registrations. Respect restrictions and prompts. Use a fresh ordinary Claude Chat with the extension enabled. If the UI is inaccessible, let the owner operate it.

4. While the test runs, confirm the actual Codex child process launched by App Weft. In a second PowerShell window run this short read-only observer just before sending the prompt. It checks process names, parent relationship and Store location locally. It prints only the verdict. Do not share raw process lists.

```powershell
$until = (Get-Date).AddMinutes(3)
$seen = $false
while (-not $seen -and (Get-Date) -lt $until) {
    foreach ($child in (Get-CimInstance -ClassName Win32_Process -Filter "Name = 'codex.exe'" -Property ParentProcessId,ExecutablePath)) {
        $parent = Get-Process -Id $child.ParentProcessId -ErrorAction SilentlyContinue
        if ($parent.ProcessName -eq 'appweft' -and $child.ExecutablePath -like '*\OpenAI.Codex_*__2p2nqsd0c76g0\app\resources\codex.exe') {
            $seen = $true
            break
        }
    }
    Start-Sleep -Milliseconds 400
}
if ($seen) { 'Observed Store Codex under App Weft' } else { 'Store child unconfirmed' }
```

Send this in **Claude Chat** while the observer runs.

> Use App Weft's ask_chatgpt tool once with output store.txt. Send exactly "Return only ASPEN followed by one space and the sum of 27 and 37." Wait for the result. If unavailable say unavailable. Do not create the file yourself.

5. Check the visible tool event and run `uv run --locked python distribution/final_windows.py visible`. The file and automatic job must both match. The process observer is separate evidence. Without an observed child, mark store-process BLOCKED and describe any safe alternative evidence. Do not substitute a terminal call or manual answer. No need to repeat prior batch, document, research or reverse-chat tests.

6. Remove only the extension you added, with the owner's approval. Verify other settings are unchanged. Record remaining test data. Edit **windows-run/WINDOWS.md** in UTF-8. Fill all three labeled lines with PASS, FAIL or BLOCKED plus concrete evidence. Include OS, desktop versions, mixed or clean installation, the process observation, any failure stage, redacted layout and safe troubleshooting details. Omit credentials, URLs, IDs, personal paths, logs and screenshots. Do not change the candidate or attach binaries.

7. Run `uv run --locked python distribution/final_windows.py finish` even if a check failed. A verified ZIP with exit code 1 means unresolved evidence. Verify the summary, checks.json, WINDOWS.md and SHA256SUMS inside **AppWeft-Windows-Final-Results.zip**. Keep it separate from prior results. If the runner is blocked entirely, return a ZIP of just the sanitized observations and their checksum. Give the owner the exact local path and hash. The owner will transfer the ZIP manually.
