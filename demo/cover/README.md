# Which cover works better on a phone?

Compare two Paper Club images without editing the shop. This exercise uses a local browser and makes no model requests. Install [App Weft 0.4.2 or later](https://github.com/vishalbg02/AppWeft#quick-start), Python 3.11+ and Chrome or Playwright Chromium.

1. Extract the ZIP. Open two terminals in the extracted `cover` folder.
2. In the first, serve just the sample page with `python -m http.server 8765 --bind 127.0.0.1 --directory site`. Use `python3` on Mac if needed. If the port is busy, choose a free port and update `review.json` to match.
3. In the second, run `appweft call review "@review.json"`. With Node 20+ on Apple Silicon or Windows x64 you can instead run `npx --yes appweft@0.4.3 call review "@review.json"`. For MCP, connect App Weft to this folder and pass the contents of `review.json` to the `review` tool.
4. Open the four PNGs under `reviews`. The files ending in `-0.png` show the original fox. Those ending in `-1.png` show the crab. Compare the crop at 1440 and 390 pixels. Refresh the page to confirm the fox is still there.
5. Stop the server with Ctrl+C in the first terminal.

Only use pages you trust. Each run creates a new screenshot folder.
