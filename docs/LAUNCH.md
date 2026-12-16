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

It uses existing client sign-ins. The ChatGPT Desktop integration works with local Codex threads. It can’t take over an ordinary cloud chat. The preview builds are unsigned.

[Try the simulated workspace](https://vishalbg02.github.io/AppWeft/) or [run the source](https://github.com/vishalbg02/AppWeft#quick-start). Which step of your first handoff was hardest to understand?

## Discovery

Use accurate phrases developers search for, such as “Claude Code Codex MCP server”, “ChatGPT Desktop local Codex thread” and “batch image generation”. Keep a working example next to each claim. [GitHub topics](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics) describe the implemented features.

Before submitting to the [official MCP Registry](https://modelcontextprotocol.io/registry/quickstart), establish ownership of a supported package, publish a versioned distribution with the required verification marker and test the installation in a clean environment. A GitHub repository or ZIP alone does not complete that submission.
