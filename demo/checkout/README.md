# Can you catch the $5 checkout bug?

Choose one setup. Use [npm](https://www.npmjs.com/package/appweft/v/0.4.1) with Node 20+ on Apple Silicon or Windows x64, or install [the Python CLI](https://pypi.org/project/appweft/0.4.1/) with `python -m pip install appweft==0.4.1` in a Python 3.11+ virtual environment. For npm, use `npx --yes appweft@0.4.1` wherever a command starts with `appweft`.

A store offers free delivery on orders of $50 or more. Someone ordering exactly $50 still pays a shipping fee. This example includes a deliberately failing test.

## Ask both assistants from the terminal

Use a fresh copy of this example with [App Weft 0.4.1](https://github.com/vishalbg02/AppWeft#terminal-install) and both clients signed in. Inspect `handoff.json` first. It sends the example file to Codex and Claude Code, and shares the first review with Claude. Two model requests count toward your provider limits. No MCP registration is needed for this route.

```sh
appweft call submit "@handoff.json"
appweft overview
```

Look for `review.md` and `cases.md` in this folder. Check the suggested fix against the $50 row. This route leaves both Python files unchanged. Repeating the same submission retrieves the original job. To try the guided edit below, start in another fresh copy so the report names are available.

## Let Claude Code make the edit

1. Extract both Python files into a new folder. Inspect them first. They use Python 3 with no additional packages or network calls.
2. In this folder, run `python3 check.py` on macOS or `py check.py` on Windows with Python 3 installed. The middle case should fail. The command exits with code 1 until the bug is fixed.
3. [Connect App Weft](https://github.com/vishalbg02/AppWeft#quick-start) to this folder. Sign in to Claude Code and Codex. Approve only the requests you expect. The selected file goes to the provider and usage limits apply.
4. Paste the following into Claude Code.

> Use App Weft’s ask_chatgpt to ask Codex to find the bug in shipping.py. Attach the file and wait for the result. Make the smallest fix in shipping.py. Call ask_chatgpt on the same App Weft thread with the updated file attached. Ask Codex to verify the change. Set output to review.md and wait for completion. Leave check.py unchanged.

5. Inspect the change, open `review.md` and run the same command again. Look for three passes. Shipping should cost $5, $0 and $0 for orders of $49, $50 and $51.

To try the other direction, start in Codex and ask it to use App Weft’s `ask_claude` with the updated `shipping.py` attached. Ask for the three test cases as a table and set the output to `cases.md`. Compare the table with the actual results. Replies vary. Use new output names when repeating the exercise.

[Watch the run](https://vishalbg02.github.io/AppWeft/watch/) · [Send first-run feedback](https://github.com/vishalbg02/AppWeft/issues/new?template=first-run.yml)
