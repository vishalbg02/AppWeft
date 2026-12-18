# App Weft

Run a local MCP server for Claude Code and Codex on Apple Silicon Macs or Windows x64. Use your signed-in clients to review code, analyze selected files and save images or reports. [Watch a real project](https://vishalbg02.github.io/AppWeft/#movie) · [Setup and security](https://github.com/vishalbg02/AppWeft#quick-start)

This launcher requires Node 20 or newer. There are no npm dependencies or install hooks. The first command downloads the native GitHub release ZIP, checks its SHA-256 before extraction and caches it in a versioned folder under `~/.appweft/releases`. Later runs use that local installation. The hash check covers the original download. Protect the local folder like any executable. The native builds lack trusted publisher signatures.

Use `tools` for discovery, `dashboard` for the app and `mcp` for stdio. Run inside a dedicated trusted project folder. Model calls send chosen files and context to the provider. Provider terms and usage limits apply.

To remove the cached app, close it and delete only the corresponding version folder under `~/.appweft/releases`. Project output and job history are separate.

## Try a local page comparison

[Download the cover example](https://vishalbg02.github.io/AppWeft/cover.zip) and follow its README. With the sample server running, open the extracted `cover` folder and run `npx appweft call review "@review.json"`. Compare the original and candidate images at desktop and phone widths. This needs Chrome or Playwright Chromium and makes no model requests.
