# Security

## Report a problem

Use [private vulnerability reporting](https://github.com/vishalbg02/AppWeft/security/advisories/new). If that form is unavailable, open a public issue asking for a private reporting channel. Keep technical details private until a fix is available. Include the version, operating system and a minimal example with synthetic files. Never post credentials, dashboard URLs, account identifiers or real transcripts.

Security fixes target the current main branch. Preview builds are for evaluation in trusted local projects.

## What a connection grants

Connecting a project gives every client with access to that server the ability to supply project paths, request model calls, read job history and selected file contents, write new outputs, and access supported loopback pages via review. A client can select its own attachments. Filters and relative paths reduce mistakes but cannot identify every secret. Use a dedicated working directory, allow only clients you trust and keep host approvals enabled. Codex and Claude Desktop registrations are visible across projects.

The browser dashboard listens on loopback and uses a per-launch token. Keep its URL private. Do not expose the dashboard or stdio server to a public network. The project directory and local user profile must be trusted. The bridge is not a sandbox for malicious local users or concurrent filesystem tampering.

## Data and credentials

- App Weft stores queue data, prompts, replies and artifact copies in the user profile. Storage is local and unencrypted by the application. The doctor command prints the exact project state directory.
- Online requests send prompts, selected inputs and thread context to the chosen provider. Cross-provider follow-ups can share earlier replies. Desktop threads also remain in the host's history. Removing App Weft data does not erase host history or the original generated files.
- The desktop adapter checks for ChatGPT authentication, requests a read-only sandbox and refuses a turn if another MCP service remains enabled. It uses the host's account and never needs a copied browser cookie. Other provider commands use the installed clients and their authentication settings. Check the accounts and billing settings before running a batch.
- Attach only trusted documents. Review code, links and spreadsheet content before using them. Open only your own development sites in the comparison browser. Review retries after interruptions because a provider might already have completed the request.
