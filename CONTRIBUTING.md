# Contributing to App Weft

A small reproducible issue is a good first contribution. Include the operating system, client versions, input type, expected result and actual result. Replace file paths, screenshots and prompt content with synthetic examples. For sensitive defects follow [SECURITY.md](SECURITY.md).

## Development loop

1. Fork the repository, create a branch and install uv.
2. Run `uv sync --locked --python 3.12` and `uv run --locked playwright install chromium`.
3. Reproduce the change in a disposable folder. Keep real provider credentials out of fixtures and CI.
4. Add regression coverage and run the checks in the [README](README.md#development). Include narrow and wide screen checks for dashboard changes.
5. Open a pull request with a summary, test output, platform coverage and any changes to permissions or data flow.

The MCP server and CLI share operations in `appweft/api.py`. Queue transitions belong in `bridge.py`. Keep the desktop protocol in `desktop.py`, client invocation in `providers.py` and filesystem validation in `files.py`. Use native argument arrays for new processes. Preserve completed work on retries. Changes that make live provider calls should describe expected usage and failure recovery.

Please keep discussion respectful, assume good faith, and focus review on observable behavior. Contributions are accepted under the [Apache License 2.0](LICENSE).
