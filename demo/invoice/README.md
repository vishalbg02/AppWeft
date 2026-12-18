# Check a draft invoice with Codex and Claude Code

[Try the four snapshots in your browser](https://vishalbg02.github.io/AppWeft/invoice/) · [Download the sample ZIP](https://vishalbg02.github.io/AppWeft/invoice.zip) · [Set up App Weft](https://vishalbg02.github.io/AppWeft/start/)

A contractor invoices 30% of the approved value. The final total looks right. Can you identify which earlier drafts were wrong? Read `contract.md` and `events.csv`. These are synthetic records. You can check them by hand without a model or login.

## Run the two-step review

Extract the ZIP, open the `invoice` folder in Terminal or PowerShell and review `review.json`. Use a fresh folder for this example. The live review requires signed-in Codex and Claude Code clients. Both receive the sample contract and CSV. Claude Code also receives the prior answer. Account limits apply.

With the installed Python CLI, run the first command and use the returned `id` in place of `JOB_ID` in the second. For Node 20+ on Apple Silicon or Windows x64, replace `appweft` with `npx --yes appweft@0.4.4`.

```sh
appweft call submit "@review.json"
appweft wait JOB_ID
```

Codex saves `audit.md`. Claude Code checks the same rows and saves `tests.md`. An identical submission with the same key returns the existing job. To change the exercise, use a fresh folder and change the key.

## Check the result

| Event | Correct invoice | Explanation |
| --- | ---: | --- |
| CO-17 pending | ₹30,000 | The base amount is ₹1,00,000. |
| CO-17 approved | ₹36,000 | Approval adds ₹20,000 to the contract. |
| CO-17 replayed | ₹36,000 | A repeated approval changes nothing. |
| CO-18 approved | ₹42,000 | A different ID counts even at the same price. |

Rows 1 and 3 each overstate one draft by ₹6,000. These are snapshots of a single invoice. Adding the discrepancies would double count the error.

If you ran the example, [tell us which step worked or failed](https://github.com/vishalbg02/AppWeft/issues/new?template=first-run.yml). Feedback is public and optional. Omit real invoices, prompts, paths and account details.
