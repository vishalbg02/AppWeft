# App Weft

Run a local MCP server for Claude Code and Codex on Apple Silicon Macs or Windows x64. Use your signed-in clients to review code, analyze selected files and save images or reports. [Guided setup](https://vishalbg02.github.io/AppWeft/start/) · [Watch a real project](https://vishalbg02.github.io/AppWeft/#movie) · [Setup and security](https://github.com/vishalbg02/AppWeft#quick-start)

This launcher requires Node 20 or newer. There are no npm dependencies or install hooks. The first command downloads the native GitHub release ZIP, checks its SHA-256 before extraction and caches it in a versioned folder under `~/.appweft/releases`. Later runs use that local installation. The hash check covers the original download. Protect the local folder like any executable. The native builds lack trusted publisher signatures.

Use `tools` for discovery, `dashboard` for the app and `mcp` for stdio. Run inside a dedicated trusted project folder. Model calls send chosen files and context to the provider. Provider terms and usage limits apply.

To remove the cached app, close it and delete only the corresponding version folder under `~/.appweft/releases`. Project output and job history are separate.

## Check your installation

In an empty project folder, run the following command. You should see 13 MCP tools, including `ask_claude`, `ask_chatgpt` and `routing`. This check makes no model calls.

```sh
npx --yes appweft@0.4.4 tools
```

[Connect your MCP client](https://github.com/vishalbg02/AppWeft#try-with-npx) or [try the duplicate order example in your browser](https://vishalbg02.github.io/AppWeft/one-order/). Once you have a local result, [tell us what worked or where you got stuck](https://github.com/vishalbg02/AppWeft/issues/new?template=first-run.yml). GitHub reports are public. Leave out prompts, private files and account details.

## Try a local page comparison

[Download the cover example](https://vishalbg02.github.io/AppWeft/cover.zip) and follow its README. With the sample server running, open the extracted `cover` folder and run `npx appweft call review "@review.json"`. Compare the original and candidate images at desktop and phone widths. This needs Chrome or Playwright Chromium and makes no model requests.

## Run a two-way code review

[Download the Paper Club project](https://vishalbg02.github.io/AppWeft/paper-club.zip) and inspect `launch.json`. In the extracted folder with both clients signed in, run `npx appweft call submit "@launch.json"`. Claude Code reads the offer, Codex checks the shipping function and Claude Code checks the fix at three prices. Use `npx appweft overview` to follow the job.

After completion, replace `JOB_ID` in `npx appweft export JOB_ID recovered.md --index 1` to recover the second report from the archive without spending more provider usage. [Choose a model and reasoning effort](https://vishalbg02.github.io/AppWeft/models/) for each assistant on your next run.
