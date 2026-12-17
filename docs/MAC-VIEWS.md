# Desktop views on Mac

This is a development experiment. Keep the public release and Windows handoff on hold.

## Choose the right operation

Use `ask_chatgpt` for the local Codex runtime and `ask_claude` for Claude Code. These operations send a prompt, wait for a result and can save project files. They work with signed-in runtimes from desktop bundles, terminal installations or a mix. The host may still require a sign-in or plan entitlement. Use `appweft call routing` to see the selected runtime for each provider. With only one provider installed you can still use that provider.

The separate `desktop_mode` tool changes a visible **view**. It has no prompt, file, clipboard or answer parameter. It cannot reroute the next ask operation or guarantee a different usage allowance. Terminal-only mode never launches the helper.

| App | Product views | Separate tabs, if available |
| --- | --- | --- |
| ChatGPT | `chatgpt`, `codex` | `chat`, `work` |
| Claude | `claude`, `code` | `chat`, `cowork` |

[OpenAI](https://help.openai.com/en/articles/20001733-bringing-chat-and-work-together-in-chatgpt) and [Anthropic](https://support.claude.com/en/articles/16761823-claude-cowork-and-chat-are-one-claude) describe combined experiences. The absence of a recognized switch alone cannot identify a user's plan or layout. Codex and Code are distinct products. App Weft never treats them as Work or Cowork.

## Local development check

Only use a trusted checkout. Review [the Swift helper](../distribution/macos/ModeSelector.swift) before granting access. Build once with the macOS Command Line Tools installed.

```sh
uv run --locked python distribution/macos/build.py
uv run --locked appweft modes macos authorize
```

The authorization command asks macOS for approval. An initial `permission_required` response is expected. In System Settings → Privacy & Security → Accessibility, enable **App Weft Views** from the project’s build folder. This is a broad system permission. Grant it only to the helper. A rebuilt ad hoc binary can require removing and re-adding its entry. Revoke access after testing.

Open one standard window per app with an empty composer and expanded sidebar. The prototype recognizes English controls and verifies the running app’s identifier and signing team. Activation currently checks the standard /Applications location. The helper can request the [Electron accessibility tree](https://www.electronjs.org/docs/latest/tutorial/accessibility/). It reports only predefined labels, states and counts.

```sh
uv run --locked appweft modes claude inspect --activate
uv run --locked appweft modes chatgpt inspect --activate
```

An inspection reads accessible control metadata. The optional `--activate` flag brings the app forward. With explicit permission, `--probe-menu` allows opening the ChatGPT sidebar popup to look for a marked menu item. A failed probe can leave a menu open. The helper doesn't use coordinate clicks, type keys or read chat replies.

To enable the experimental tool in a local MCP server, set `APPWEFT_ENABLE_MODES=1` in that server's environment. Leave it unset for normal use. The tool takes `target`, `mode` (defaults to `inspect`), `activate` and `probe_menu`. Only request a change with the user's explicit direction. For a local round trip through stdio MCP, run the following while the Mac is idle.

```sh
uv run --locked python distribution/macos/check.py --target claude --switch
```

The script checks the current view, switches to the other view, independently confirms it, returns to the starting view and checks again. It stops on uncertainty. Check the app manually before retrying any unconfirmed operation. Select `--target chatgpt` to test the other app. The `--tabs` flag separately tests literal Chat and Work or Cowork tabs. A successful product-view switch provides no evidence of those tabs.

Set `APPWEFT_BUILD_MODES=1` only when building and smoke-testing experimental Mac packages. Regular packages omit the helper. The ad hoc signature verifies local integrity and provides no public developer identity or notarization.

## Release gates

- Confirm the ChatGPT menu selection and restoration on a live Mac. The latest test could not verify a marked choice.
- Independently verify literal Chat and Work or Cowork selection and the requested full prompt and reply flow through a permitted integration. Do not scrape consumer replies. Review [OpenAI's terms](https://openai.com/policies/terms-of-use/) and [Anthropic's terms](https://www.anthropic.com/legal/consumer-terms) before extending the automation.
- After Mac verification, implement and test the Windows desktop selector. Earlier Windows runtime reports cover the released bridge only.
