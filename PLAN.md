# App Weft build and release plan

App Weft connects local assistants through a durable project inbox. A developer can start from either terminal client or a desktop conversation, ask the other agent for an opinion, continue the exchange, and collect files from any client. Image production is one end-to-end use case.

## Architecture and delivery order

1. Package a Python application with a console entry point, a local MCP stdio server and a browser dashboard. Support macOS and Windows using platform paths, native executable discovery and no shell interpolation. Make every client point at the same explicit project. Keep private state outside source control under the OS user profile.
2. Define one shared job contract. Persist requests, immutable input fingerprints, replies, artifacts, status and timestamps in SQLite. Serialize generation per project, use leases via OS locks, stop on uncertainty and require explicit retry. A handoff uses a durable thread ID. Include selected context in each new call and keep a common history across providers. No nested agent delegation.
3. Implement Codex and Claude Code using their own installed CLIs. Use JSON events, sandboxed tools and explicit files. Include an inbox mode in which an existing client retrieves a request and posts a reply. Verify with synthetic inputs, then run live round trips where authenticated. Use ChatGPT sign-in and Codex App Server to create persistent desktop threads. Verify account type, read-only settings and disabled MCP services before sending a prompt. Match results by thread and turn ID. Reserve inbox for explicitly human requests. Hosted connections require their own access and deployment.
4. Build file and research tools. Extract bounded text from PDF, XLSX, CSV and code, attach screenshots, export answers, support reference edits, set brand and ratio presets, pause after a style sample, make thumbnails, validate actual dimensions, retain prior versions. Include page inspection and responsive candidate comparison against a local site.
5. Provide CLI, MCP and graphical access to the same operations. The dashboard is a project inbox for developers. Pair a compact queue with a threaded reading pane, color-coded sender marks and a composer. Make cancellation and restart visible. Install adapters with reversible, named registrations.
6. Verify offline scenarios on a clean install, including idempotency, restart, competing workers, input changes, traversal, malformed output, manual replies, cancellation, desktop configuration and real MCP transport. Verify dashboard on wide and narrow screens. Run live generation, edits and agent handoffs separately. Ship a portable wheel, lockfile and Mac/Windows CI. Record observed results and pending host checks in VERIFICATION.md.

## Release criteria

- Start in Claude Code, ask Codex a question and get the answer. Continue from Codex with Claude. Repeat from Claude Desktop and an eligible ChatGPT desktop thread. Confirm both directions survive disconnects.
- Run ten distinct named images sequentially. Interrupt after the first result, resume and verify filenames, hashes, dimensions and that earlier successful jobs were skipped. Verify reference editing, preview, in-page comparison and export.
- Analyze a document, a spreadsheet and a screenshot, save a report and check the bytes from another client. Exercise web research with source URLs.
- Run the same package and test suite on both operating systems. Require live client checks on each before claiming complete compatibility. Distinguish local tests, fixtures, account limitations and external installation steps.

## Boundaries

A project is trusted explicitly when the user connects its directory. App Weft sends selected inputs and recent conversation context to the provider. The desktop host maintains separate history. The requesting client owns any code application, publishing or deployment. The worker returns suggestions or files. App Weft never stores service credentials. Each account, installed client, workspace policy and tool entitlement governs its own capabilities. External model calls use the network. A client that can call a tool need not expose its own conversation as a callable model.
