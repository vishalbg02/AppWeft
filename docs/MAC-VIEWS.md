# Desktop views on Mac

The optional view helper remains experimental and is excluded from standard builds. The terminal and Windows runtime checks run independently. The view helper is outside the 0.4.0 release.

[OpenAI’s shortcut list](https://learn.chatgpt.com/docs/app/commands) documents Control+3 on Mac and Alt+3 on Windows for switching to Codex. We could not verify a matching command back to ChatGPT. App Weft sends no global keystrokes or foreground mouse clicks in its standard workflow. Remove the test helper from Accessibility and Screen & System Audio Recording when finished.

## Choose the right operation

Use `ask_chatgpt` for the local Codex runtime and `ask_claude` for Claude Code. These operations send a prompt, wait for a result and can save project files. They work with signed-in runtimes from desktop bundles, terminal installations or a mix. The host may still require a sign-in or plan entitlement. Use `appweft call routing` to see the selected runtime for each provider. With only one provider installed you can still use that provider.

The separate `desktop_mode` tool changes a visible **view**. It has no prompt, file, clipboard or answer parameter. It cannot reroute the next ask operation or guarantee a different usage allowance. Terminal-only mode never launches the helper.

| App | Product views | Separate tabs, if available |
| --- | --- | --- |
| ChatGPT | `chatgpt`, `codex` | `chat`, `work` |
| Claude | `claude`, `code` | `chat`, `cowork` |

[OpenAI](https://help.openai.com/en/articles/20001733-bringing-chat-and-work-together-in-chatgpt) and [Anthropic](https://support.claude.com/en/articles/16761823-claude-cowork-and-chat-are-one-claude) describe combined experiences. The absence of a recognized switch alone cannot identify a user's plan or layout. Codex and Code are distinct products. App Weft never treats them as Work or Cowork.

## Local development check

Use a trusted checkout with the macOS Command Line Tools. Review the [selector](../distribution/macos/ModeSelector.swift) and [sidebar reader](../distribution/macos/ProductPicker.swift) first. A local ad hoc signature verifies integrity. It provides no public developer identity or notarization. Rebuilding can invalidate macOS permissions. Build once for each version you intend to test.

```sh
uv run --locked python distribution/macos/build.py
uv run --locked appweft modes macos authorize
```

In System Settings → Privacy & Security → Accessibility, enable **App Weft Sidebar** from the build folder. Approve only that application. The helper checks the app’s bundle and signing team, requests the [Electron accessibility tree](https://www.electronjs.org/docs/latest/tutorial/accessibility/) and looks for a single visible standard window. Activation expects a standard installation under /Applications. The prototype recognizes English labels.

For the optional visual check on macOS 14 or later, also run `uv run --locked appweft modes macos authorize-screen`. Enable the same helper in [Screen & System Audio Recording](https://support.apple.com/guide/mac-help/control-access-screen-system-audio-recording-mchld6aa7d23/27/mac/27). The system grants broad access. Revoke these permissions after testing. The helper requests a 252 × 240 point region near the top left of the verified ChatGPT window. It processes the image locally with Apple Vision and discards it. It records no audio, writes no screenshots and returns no OCR text beyond recognized product names. The region can include sidebar content. Leave one blank conversation open, expand the sidebar and keep the Mac idle during a switch.

## Enable the MCP tool

Use the same `--desktop-views` option with `config`, `connect`, `plugin` or `mcp`. The generated MCP configuration preserves the selected method. It is a host setting. An assistant cannot grant itself screen access by changing a tool argument.

| Host setting | Behavior |
| --- | --- |
| Omitted | The tool is disabled by default. Existing `APPWEFT_ENABLE_MODES=1` configurations still enable Accessibility. |
| `--desktop-views accessibility` | Use accessible controls. An explicit `probe_menu` can open the ChatGPT popup to inspect a marked choice. |
| `--desktop-views visual` | Check ChatGPT and Codex labels in the sidebar and request native Accessibility actions. Claude uses Accessibility alone. |
| `--desktop-views visual-click` | Instead of a native menu action, send a click to the verified ChatGPT process after checking the visible control at its current position. This is a separate opt-in. |

Generate the configuration without modifying any client settings.

```sh
uv run --locked appweft --desktop-views visual config
```

The following examples are arguments to `desktop_mode`. An inspection can bring the app forward with `activate`. Product changes bring the app forward by default. Only switch on explicit user direction. No automatic fallback follows an uncertain press. A failed request can leave the menu open or the product changed. Check the app before taking another action.

```json
{"target":"chatgpt","mode":"inspect","activate":true}
```

```json
{"target":"chatgpt","mode":"codex"}
```

## Verification

Run the opt-in check in a local checkout. It creates a disposable project and uses the real generated configuration over stdio MCP. It checks the starting view, switches, reads it independently, checks that selecting it again causes no press, restores the original and reads it again. It stops on uncertainty. The first local Vision request can take longer than subsequent reads.

```sh
uv run --locked python distribution/macos/check.py --target claude --switch
uv run --locked python distribution/macos/check.py --target chatgpt --visual --switch
```

Use `--exe /absolute/path/to/appweft` for a standalone package. Use `--visual-click` in place of `--visual` only when that input method is explicitly intended. The `--tabs` check separately tests literal Chat and Work or Cowork tabs. A successful product switch provides no evidence of those tabs.

For an offline macOS 14.4+ capture check, run the following from a logged-in desktop. The test builds a temporary window and limits capture to its own process. This exercises real ScreenCaptureKit and Vision against fixture content.

```sh
swiftc -parse-as-library -O -D TESTING distribution/macos/*.swift tests/ProductCaptureTests.swift -o build/test-capture
build/test-capture
```

Set `APPWEFT_BUILD_MODES=1` only when building and smoke-testing experimental Mac packages. Regular packages omit the helper.

## Release gates

- Verify both product changes and restoration in the live ChatGPT app. The approved helper recognized Codex but did not confirm the menu rows. A revised candidate passed the screenshot and test-window checks. With permissions granted, both live attempts returned `press_unconfirmed`. A manually opened menu showed both labels in the main window. Recognition alone cannot verify an automatic selection.
- Independently verify literal Chat and Work or Cowork selection and the requested full prompt and reply flow through a permitted integration. Review [OpenAI's terms](https://openai.com/policies/terms-of-use/) and [Anthropic's terms](https://www.anthropic.com/legal/consumer-terms) before extending the automation.
- After Mac verification, implement and test the Windows selector. Earlier Windows runtime reports cover the released bridge only.
