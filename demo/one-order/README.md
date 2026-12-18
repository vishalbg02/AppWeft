# One paid order, ten packing requests

[Watch the 43-second video](https://www.linkedin.com/posts/vishalbg_claudecode-codex-mcp-ugcPost-7539658949965377536-H0A1/) · [Download the example](https://vishalbg02.github.io/AppWeft/one-order.zip) · [Install App Weft](https://github.com/vishalbg02/AppWeft#quick-start)

A fictional Bengaluru stationery shop packs one parcel per prepaid order. A payment notification can arrive again if the acknowledgement gets lost. Can we ignore duplicates while still accepting a second order from the same buyer?

## Reproduce the bug offline

Extract the ZIP and open the `one-order` folder in Terminal or PowerShell. Review [verify.py](verify.py) and run it with Python 3.11+ and SQLite 3.24+. The test uses temporary databases, synthetic data and the Python standard library. No login, model calls or real payments are involved.

| macOS | Windows |
| --- | --- |
| `python3 verify.py` | `py -3 verify.py` |

| Test | Original queue rows | After the fix |
| --- | ---: | ---: |
| Ten concurrent copies of one confirmation, starting empty | 10 | 1 |
| First paid order in a fresh database | 1 | 1 |
| Same confirmation after restarting the process | 2 | 1 |
| New order from the same buyer | 3 | 2 |

[Compare the test output](evidence/results.txt). The [original handler](packing.py) inserts every notification. The [fix](fixed.py) lets SQLite enforce a unique order ID. A unique buyer ID would block repeat customers.

This example checks the packing queue only. The courier still needs protection against duplicate requests. Existing databases need a migration, and shops with split shipments need a different rule.

## Run the review with App Weft

The [three-step request](review.json) passes findings between Claude Code and Codex. You can inspect the recorded reports before running it.

1. Claude Code reads the [shop policy](policy.md) and [event log](events.csv) to [work out the expected queue](evidence/expected.md).
2. Codex compares the handler with those findings and [proposes a patch](evidence/patch.md).
3. Claude Code [reviews the change](evidence/review.md) and suggests test cases. The Python script tests the reviewed code separately.

For a live run, install App Weft and sign in to both clients. Copy only `policy.md`, `events.csv`, `packing.py` and `review.json` to a new project folder. Open it in your terminal and run the following command.

```sh
appweft call submit "@review.json"
```

Replace `JOB_ID` in `appweft wait JOB_ID` with the returned ID. App Weft saves three reports in your folder. Selected files and earlier answers go to the providers. Account limits apply. Inspect any new proposal before running it.

**Try one change.** Allow two parcels for one order. Which identifier should now be unique, and which test would catch a lost parcel?
