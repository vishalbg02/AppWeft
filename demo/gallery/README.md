# Paper Club · Folded Wildlife

Choose one setup. Use [npm](https://www.npmjs.com/package/appweft/v/0.4.3) with Node 20+ on Apple Silicon or Windows x64, or install [the Python CLI](https://pypi.org/project/appweft/) with `python -m pip install --upgrade appweft` in a Python 3.11+ virtual environment. For npm, use `npx --yes appweft@0.4.3` wherever a command starts with `appweft`.

Open `index.html` locally to see the finished gallery. Both PNG images and the example text are included. Opening the page makes no model requests. The HTML is a static example. Edit it to use your own results.

## Catch a $5 checkout mistake

For the walkthrough, sign in to Claude Code and Codex. Inspect `launch.json`. It shares only the example offer, spreadsheet, Python file and prior answers with the selected providers. Run from the extracted folder.

```sh
appweft call submit "@launch.json"
appweft overview
```

Check `promise.md`, `diagnosis.md` and `cases.md`. The two paper kits cost $24 and $26. Delivery should be free at $50. Run `python check.py` with Python 3. The initial failure is deliberate. Change `cart > 50` to `cart >= 50` in `shipping.py` and rerun the checks. The HTML storefront illustrates the fixed price and runs independently of this Python exercise.

## Recover the diagnosis locally

After the three reports finish, substitute the job ID from the first command in `appweft export JOB_ID recovered.md --index 1`. This restores the second step from the local archive without another provider request. Compare the result with `diagnosis.md`. A different file at the destination is protected.

## Try a two-assistant handoff

1. [Install the App Weft CLI](https://github.com/vishalbg02/AppWeft#terminal-install) and sign in to Codex and Claude Code.
2. Open the extracted gallery folder in a terminal. Inspect `copy.json` first. The two assistants will receive the images. Claude also gets the earlier thread context. Your plans and usage limits apply.
3. Run `appweft call submit "@copy.json"` and then `appweft overview`. The job creates `titles.txt` and `alt.txt` beside this file. Compare them with the examples in `recorded/`. Check the descriptions against your images before publishing.

The job uses each client’s default settings. To customize them, check `appweft models codex` and `appweft models claude`, then add supported `model` and `effort` fields to each task before submitting. After changing a request use a new key and unused output paths.

## Generate your own pair

Copy only `images.txt` and `copy.json` into a fresh directory. Edit the prompts and keep the two output paths. Run `appweft batch images.txt --sample` there with a compatible Codex account. A pause after the first image is expected. Inspect the output, then use `appweft resume JOB_ID` with the printed id. Once both PNGs exist, follow step 3 above. The image prompts are examples. New results will vary.
