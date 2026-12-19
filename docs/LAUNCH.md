# Finding the first App Weft users

## First 100 users and 250 stars

Start at the [guided setup](https://vishalbg02.github.io/AppWeft/start/). Developers can try one assistant or have a second review the result. The [order replay](https://vishalbg02.github.io/AppWeft/one-order/) is a short exercise for anyone without a signed-in assistant.

1. Verify the setup links on GitHub, the project site and free directories. Track pending submissions separately from searchable listings. Keep submissions transparent about authorship, data sharing and client requirements.
2. Check the [first-run reports](https://github.com/vishalbg02/AppWeft/issues?q=is%3Aissue%20%22%5BFirst%20run%5D%22%20in%3Atitle) for setup problems. Reproduce the most common blocker on the affected platform, add a regression test and improve that step. Never ask for private logs.
3. Run `python distribution/stats.py` with the authenticated GitHub CLI. Count distinct outside GitHub accounts across [the result thread](https://github.com/vishalbg02/AppWeft/discussions/9) and the [form](https://github.com/vishalbg02/AppWeft/issues/new?template=first-run.yml). Only a thumbs up (local answer or file) or a rocket (repeat use on another day) on the opening message counts. The form also accepts a completed handoff. An account counts once even if it uses both methods. A removed reaction can lower the count. Keep account IDs in memory only. Review responses before describing a milestone. Sample views, install attempts and connection checks do not qualify. A missing report tells us nothing about private usage.
4. Track 250 GitHub stars as a separate goal. Invite a star after a successful exercise. Avoid trading stars, incentives or mass outreach. Compare [traffic](https://github.com/vishalbg02/AppWeft/graphs/traffic) and referrers weekly. Never sum overlapping 14-day windows or treat download and clone counts as individual users.

GitHub reactions are public and voluntary. Use the report as a count of accounts reporting results, never as a monthly active user count. Exclude maintainer tests. If a data source is unavailable, leave the total unknown. [PyPI Stats](https://pypistats.org/faqs) filters known mirrors from its headline count but includes CI downloads. Keep it separate from GitHub traffic and check the date range of each source.

## Demo assets

Lead with the [Paper Club film](https://vishalbg02.github.io/AppWeft/#movie) or the [instant checkout tester](https://vishalbg02.github.io/AppWeft/#shop). In the [downloadable project](https://vishalbg02.github.io/AppWeft/paper-club.zip) the developer applies the patch, and a separate Python script verifies it. The [landscape](https://vishalbg02.github.io/AppWeft/launch/film.mp4) and [portrait](https://vishalbg02.github.io/AppWeft/launch/portrait.mp4) films share [20 English captions](https://vishalbg02.github.io/AppWeft/launch/captions.vtt).

[Model and effort selection](https://vishalbg02.github.io/AppWeft/models/) runs for 21 seconds. It pairs captured 0.4.0 dashboard controls with a real three-turn MCP exchange. Share the [landscape](https://vishalbg02.github.io/AppWeft/models/model-effort.mp4) or [portrait](https://vishalbg02.github.io/AppWeft/models/model-effort-vertical.mp4) clip with [captions](https://vishalbg02.github.io/AppWeft/models/captions.vtt). Encourage developers to [try the checkout example](https://vishalbg02.github.io/AppWeft/watch/#terminal) in a disposable folder.

Use the [landscape video](https://vishalbg02.github.io/AppWeft/watch/app-weft.mp4) for desktop and the [portrait video](https://vishalbg02.github.io/AppWeft/watch/app-weft-vertical.mp4) for phones. Both have an original instrumental soundtrack and share [English captions](https://vishalbg02.github.io/AppWeft/watch/captions.vtt). The [transcript and exercise](https://vishalbg02.github.io/AppWeft/watch/#try) explain the guided prompt, the local Codex thread and the separate Python check.

## Discovery

Link to the [interactive tool reference](https://vishalbg02.github.io/AppWeft/tools/) for inputs and copyable examples. Offer [npm](https://www.npmjs.com/package/appweft/v/0.4.4) for Node 20+ users on Apple Silicon and Windows x64 or [PyPI](https://pypi.org/project/appweft/) for Python 3.11+ environments. The [setup guide](https://vishalbg02.github.io/AppWeft/#install) includes both commands and an MCP configuration.

Use accurate phrases developers search for, such as “Claude Code Codex MCP server”, “ChatGPT Desktop local Codex thread” and “batch image generation”. Keep a working example next to each claim. [GitHub topics](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics) describe the implemented features.

App Weft is listed in the [MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.vishalbg02%2Fappweft/versions/latest), [Glama](https://glama.ai/mcp/servers/vishalbg02/AppWeft) and [mcp.tc](https://mcp.tc/i/app-weft). Before submitting to a new directory, check for an existing listing by repository and registry name. Count only publicly accessible listings.

For future releases, update the version, bundle URLs and SHA-256 values in `server.json` after publishing the immutable GitHub release. Validate with `mcp-publisher validate`, then run **Publish MCP Registry entry** from main. It checks both files against the release metadata and uses GitHub OIDC. Check the public registry record before announcing the update.

## Checkout exercise

The [AI Lounge project](https://ai.lounge.ai/@vishalbg02/appweft) links to the repository and film. The [Testing and Evals discussion](https://ai.lounge.ai/p/would-your-coding-agent-catch-a-5-checkout-bug-if-the-rule-dec-18-2026) asks for other examples of requirements that code gets almost right. Follow up there with useful test cases. Ask for a minimal public example or made-up numbers so people can participate without sharing internal documents.

## Page comparison example

[Compare the covers](https://vishalbg02.github.io/AppWeft/#compare) · [Download the exercise](https://vishalbg02.github.io/AppWeft/cover.zip) · [Read the MCP bug report and fix](https://github.com/vishalbg02/AppWeft/discussions/4)

> Would you ship the fox or the crab? I built App Weft to let Claude Code and Codex check each other’s work. During testing, I found that my screenshot tool passed in Python and failed through MCP. The fix now checks the actual pixels over stdio. Try the two covers locally and see where the mobile crop changes. No model call required.

For feedback, ask which image they chose and whether they connected from the terminal or a desktop client. Invite a [first-run report](https://github.com/vishalbg02/AppWeft/issues/new?template=first-run.yml) without private project data. Keep the example separate from adoption metrics.
