# Finding the first App Weft users

Start with developers who already use Claude Code and Codex. Show them a single trip from a prompt to a file they can open. Make the route through a local desktop thread clear before anyone installs the app.

## A first-week experiment

1. **Day 1.** Share the [41-second handoff](https://vishalbg02.github.io/AppWeft/watch/) with the reproducible checkout example. The film combines a real run’s edited transcript with dashboard footage. The [sample workspace](https://vishalbg02.github.io/AppWeft/sample.html) uses simulated data.
2. **Days 2–3.** Invite five developers who already use both clients to try the README exercise, including users on both platforms. Ask what they expected, where they got stuck and whether they finished without help. Collect feedback through the [first-run form](https://github.com/vishalbg02/AppWeft/issues/new?template=first-run.yml). Do not request private logs.
3. **Days 4–5.** Fix the most common setup problem. Ask the same testers to use App Weft on a second day for a task of their choice. Count repeat use only when they confirm it.
4. **Days 6–7.** Share a reproducible example in an appropriate developer community after checking its rules. For [Show HN](https://news.ycombinator.com/showhn.html), link to something people can try and stay available to answer technical questions. Avoid coordinated voting, paid stars and mass messages.

A useful first milestone is five independent testers, three successful two-way handoffs and two people who choose to use it again. These are targets. Compare [GitHub traffic](https://github.com/vishalbg02/AppWeft/graphs/traffic) and stars weekly. Run `python distribution/stats.py` with an authenticated GitHub CLI for a snapshot. GitHub reports [views and clones over 14 days](https://docs.github.com/en/rest/metrics/traffic). Overlapping windows must not be added together. Downloads and clones can include bots, CI, maintainers and repeated installs.

## Demo assets

Lead with the [Paper Club film](https://vishalbg02.github.io/AppWeft/#movie) or the [instant checkout tester](https://vishalbg02.github.io/AppWeft/#shop). In the [downloadable project](https://vishalbg02.github.io/AppWeft/paper-club.zip) the developer applies the patch, and a separate Python script verifies it. The [landscape](https://vishalbg02.github.io/AppWeft/launch/film.mp4) and [portrait](https://vishalbg02.github.io/AppWeft/launch/portrait.mp4) films share [20 English captions](https://vishalbg02.github.io/AppWeft/launch/captions.vtt).

[Model and effort selection](https://vishalbg02.github.io/AppWeft/models/) runs for 21 seconds. It pairs captured 0.4.0 dashboard controls with a real three-turn MCP exchange. Share the [landscape](https://vishalbg02.github.io/AppWeft/models/model-effort.mp4) or [portrait](https://vishalbg02.github.io/AppWeft/models/model-effort-vertical.mp4) clip with [captions](https://vishalbg02.github.io/AppWeft/models/captions.vtt). Encourage developers to [try the checkout example](https://vishalbg02.github.io/AppWeft/watch/#terminal) in a disposable folder.

Use the [landscape video](https://vishalbg02.github.io/AppWeft/watch/app-weft.mp4) for desktop and the [portrait video](https://vishalbg02.github.io/AppWeft/watch/app-weft-vertical.mp4) for phones. Both have an original instrumental soundtrack and share [English captions](https://vishalbg02.github.io/AppWeft/watch/captions.vtt). The [transcript and exercise](https://vishalbg02.github.io/AppWeft/watch/#try) explain the guided prompt, the local Codex thread and the separate Python check.

## Discovery

Link to the [interactive tool reference](https://vishalbg02.github.io/AppWeft/tools/) for inputs and copyable examples. Offer [npm](https://www.npmjs.com/package/appweft/v/0.4.3) for Node 20+ users on Apple Silicon and Windows x64 or [PyPI](https://pypi.org/project/appweft/) for Python 3.11+ environments. The [setup guide](https://vishalbg02.github.io/AppWeft/#install) includes both commands and an MCP configuration.

Use accurate phrases developers search for, such as “Claude Code Codex MCP server”, “ChatGPT Desktop local Codex thread” and “batch image generation”. Keep a working example next to each claim. [GitHub topics](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics) describe the implemented features.

App Weft is listed in the [MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.vishalbg02%2Fappweft/versions/latest), [Glama](https://glama.ai/mcp/servers/vishalbg02/AppWeft) and [mcp.tc](https://mcp.tc/i/app-weft). Before submitting to a new directory, check for an existing listing by repository and registry name. Count only publicly accessible listings.

For future releases, update the version, bundle URLs and SHA-256 values in `server.json` after publishing the immutable GitHub release. Validate with `mcp-publisher validate`, then run **Publish MCP Registry entry** from main. It checks both files against the release metadata and uses GitHub OIDC. Check the public registry record before announcing the update.

## Checkout exercise

The [AI Lounge project](https://ai.lounge.ai/@vishalbg02/appweft) links to the repository and film. The [Testing and Evals discussion](https://ai.lounge.ai/p/would-your-coding-agent-catch-a-5-checkout-bug-if-the-rule-dec-18-2026) asks for other examples of requirements that code gets almost right. Follow up there with useful test cases. Ask for a minimal public example or made-up numbers so people can participate without sharing internal documents.

## Page comparison example

[Compare the covers](https://vishalbg02.github.io/AppWeft/#compare) · [Download the exercise](https://vishalbg02.github.io/AppWeft/cover.zip) · [Read the MCP bug report and fix](https://github.com/vishalbg02/AppWeft/discussions/4)

> Would you ship the fox or the crab? I built App Weft to let Claude Code and Codex check each other’s work. During testing, I found that my screenshot tool passed in Python and failed through MCP. The fix now checks the actual pixels over stdio. Try the two covers locally and see where the mobile crop changes. No model call required.

For feedback, ask which image they chose and whether they connected from the terminal or a desktop client. Invite a [first-run report](https://github.com/vishalbg02/AppWeft/issues/new?template=first-run.yml) without private project data. Keep the example separate from adoption metrics.
