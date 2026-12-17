# Finding the first App Weft users

Start with developers who already use Claude Code and Codex. Show them a single trip from a prompt to a file they can open. Make the route through a local desktop thread clear before anyone installs the app.

## A first-week experiment

1. **Day 1.** Record a short real handoff in a disposable project. Show the question in Claude Code, the desktop answer, Claude’s follow-up and the saved file. Hide paths, IDs and account details. Use the [sample workspace](https://vishalbg02.github.io/AppWeft/) for a no-install walkthrough and label it as simulated.
2. **Days 2–3.** Invite five developers who already use both clients to try the README exercise, including users on both platforms. Ask what they expected, where they got stuck and whether they finished without help. Collect feedback through the [first-run form](https://github.com/vishalbg02/AppWeft/issues/new?template=first-run.yml). Do not request private logs.
3. **Days 4–5.** Fix the most common setup problem. Ask the same testers to use App Weft on a second day for a task of their choice. Count repeat use only when they confirm it.
4. **Days 6–7.** Share a reproducible example in an appropriate developer community after checking its rules. For [Show HN](https://news.ycombinator.com/showhn.html), link to something people can try and stay available to answer technical questions. Avoid coordinated voting, paid stars and mass messages.

A useful first milestone is five independent testers, three successful two-way handoffs and two people who choose to use it again. These are targets. Compare [GitHub traffic](https://github.com/vishalbg02/AppWeft/graphs/traffic) and stars weekly. Run `python distribution/stats.py` with an authenticated GitHub CLI for a snapshot. GitHub reports [views and clones over 14 days](https://docs.github.com/en/rest/metrics/traffic). Overlapping windows must not be added together. Downloads and clones can include bots, CI, maintainers and repeated installs.

## Draft launch post

**Show HN: App Weft – a local MCP server for Claude Code and Codex**

I kept copying answers and files between assistants. I built App Weft so Claude Code can ask Codex to review an idea, then use the reply to write a test in the same project. The same queue can generate a batch of website images, pause for approval and send the results to Claude for review.

It uses existing client sign-ins. The ChatGPT Desktop integration works with local Codex threads. It can’t take over an ordinary cloud chat. The first release has GitHub build attestations and lacks Apple and Windows publisher signatures.

[Try the simulated workspace](https://vishalbg02.github.io/AppWeft/) or [install App Weft](https://github.com/vishalbg02/AppWeft#quick-start). Which step of your first handoff was hardest to understand?

## Discovery

Use accurate phrases developers search for, such as “Claude Code Codex MCP server”, “ChatGPT Desktop local Codex thread” and “batch image generation”. Keep a working example next to each claim. [GitHub topics](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics) describe the implemented features.

App Weft is listed in the [MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.vishalbg02%2Fappweft/versions/latest), [Glama](https://glama.ai/mcp/servers/vishalbg02/AppWeft) and [mcp.tc](https://mcp.tc/i/app-weft). Before submitting to a new directory, check for an existing listing by repository and registry name. Count only publicly accessible listings.

For future releases, update the version, bundle URLs and SHA-256 values in `server.json` after publishing the immutable GitHub release. Validate with `mcp-publisher validate`, then run **Publish MCP Registry entry** from main. It checks both files against the release metadata and uses GitHub OIDC. Check the public registry record before announcing the update.
