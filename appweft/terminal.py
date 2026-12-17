"""Shell commands that use the same project, queue and operations as MCP."""

import json
import re
import sys
import time
from pathlib import Path

from .api import invoke

ACTIVE = {"queued", "running", "pausing", "cancelling"}
ASSISTANTS = {"codex": "chatgpt", "claude": "claude"}


def commands(add):
    ask = add("ask", "Send a request through local Codex or Claude Code")
    ask.add_argument("assistant", choices=ASSISTANTS)
    ask.add_argument("prompt", help="Quoted text or - to read standard input")
    ask.add_argument("--kind", choices=["text", "image", "research"], default="text")
    ask.add_argument("--output", help="Unused project-relative filename", default="")
    ask.add_argument(
        "--region",
        type=int,
        nargs=4,
        metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"),
        help="Edit a box in the first reference, in percent",
    )
    batch = add("batch", "Generate Codex images from filename | prompt lines")
    batch.add_argument("file", help="UTF-8 list or - to read standard input")
    batch.add_argument("--sample", action="store_true", help="Pause after image one")
    for cmd in (ask, batch):
        cmd.add_argument(
            "--attach", action="append", default=[], help="Repeat for each project file"
        )
        cmd.add_argument("--thread", default="", help="Continue an App Weft thread")
        cmd.add_argument("--key", default="", help="Reuse for identical retries")
        cmd.add_argument("--preset", default="")
        cmd.add_argument(
            "--mode",
            choices=["auto", "saved", "temporary"],
            default="auto",
            help="Default is saved for Codex and temporary for Claude Code",
        )
        cmd.add_argument("--model", default="")
        cmd.add_argument("--effort", default="")
        cmd.add_argument(
            "--min-remaining",
            type=int,
            default=0,
            help="Saved Codex usage reserve in percent",
        )
        cmd.add_argument(
            "--detach",
            action="store_true",
            help="Print the job ID and return immediately",
        )
    wait = add("wait", "Wait for an existing job without resubmitting")
    wait.add_argument("job")
    for cmd in (ask, batch, wait):
        cmd.add_argument(
            "--json", action="store_true", help="Return the full job as JSON"
        )
        cmd.add_argument(
            "--timeout",
            type=int,
            default=600,
            help="Seconds to wait, 0 for one snapshot",
        )
    models = add("models", "List model and effort options without sending a prompt")
    models.add_argument("assistant", choices=ASSISTANTS)
    models.add_argument(
        "--usage", action="store_true", help="Include Codex usage windows"
    )
    for action in ("pause", "resume", "cancel", "reply"):
        cmd = add(action, f"{action.capitalize()} an existing job")
        cmd.add_argument("job")
        if action == "reply":
            cmd.add_argument("answer", help="Inbox reply or - to read standard input")
    export = add("export", "Copy a completed artifact to an unused project filename")
    export.add_argument("job")
    export.add_argument("output")
    export.add_argument("--index", type=int, default=0, help="Zero-based item index")
    for name, help_text in (
        ("overview", "List dashboard jobs and files"),
        ("workspace", "Show this project and its clients"),
        ("runtimes", "Show detected provider installations"),
    ):
        add(name, help_text)


def read_input(limit):
    value = sys.stdin.read(limit + 1)
    if len(value) > limit or not value.strip():
        raise ValueError(f"Expected 1 to {limit} characters on standard input")
    return value.strip()


def submit(bridge, args):
    options = {
        "attachments": args.attach,
        "mode": args.mode,
        "model": args.model,
        "effort": args.effort,
        "min_remaining": args.min_remaining,
    }
    if args.action == "ask":
        prompt = read_input(32000) if args.prompt == "-" else args.prompt
        tasks = [
            dict(
                options,
                target=ASSISTANTS[args.assistant],
                kind=args.kind,
                prompt=prompt,
                output=args.output,
                region=args.region,
            )
        ]
    else:
        if args.file == "-":
            lines = read_input(4_000_000)
        else:
            with Path(args.file).open(encoding="utf-8-sig") as stream:
                lines = stream.read(4_000_001)
            if len(lines) > 4_000_000:
                raise ValueError("Use a batch list up to 4 million characters")
        tasks = []
        for n, line in enumerate(lines.splitlines(), 1):
            if not line.strip():
                continue
            filename, _, prompt = line.partition("|")
            if not filename.strip() or not prompt.strip():
                raise ValueError(f"Expected filename | prompt on line {n}")
            tasks.append(
                dict(
                    options,
                    target="chatgpt",
                    kind="image",
                    output=filename.strip(),
                    prompt=prompt.strip(),
                )
            )
            if len(tasks) > 100:
                raise ValueError("Use at most 100 images per batch")
    return invoke(
        bridge,
        "submit",
        {
            "tasks": tasks,
            "thread": args.thread,
            "key": args.key,
            "preset": args.preset,
            "sample": getattr(args, "sample", False),
        },
    )


def clean(text):
    # A provider reply must not be able to control a user's terminal.
    return re.sub(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]", "", text)


def run_job(bridge, args):
    if args.timeout < 0:
        raise ValueError("Use a non-negative timeout")
    if args.action == "wait":
        job = bridge.inspect(args.job)
    else:
        summary = submit(bridge, args)
        if args.detach:
            print(json.dumps(summary) if args.json else summary["id"])
            return 0
        job = bridge.inspect(summary["id"])
    job_id = job["id"]
    if not args.json:
        print(f"Job {job_id}  Thread {job['thread']}", file=sys.stderr, flush=True)
    deadline = time.monotonic() + args.timeout
    try:
        while job["state"] in ACTIVE and (remaining := deadline - time.monotonic()) > 0:
            time.sleep(min(remaining, 0.35))
            bridge.reconcile()
            job = bridge.inspect(job_id)
    except KeyboardInterrupt:
        print(f"Stopped waiting. Check with appweft wait {job_id}", file=sys.stderr)
        return 130
    state = job["state"]
    if args.json:
        print(json.dumps(job))
    else:
        for item in job["items"]:
            if item["state"] != "done":
                continue
            if item["output"]:
                dimensions = (
                    f" ({item['width']}x{item['height']})" if "width" in item else ""
                )
                print(clean(item["output"]) + dimensions, file=sys.stderr)
            if state == "done" and item.get("answer"):
                print(clean(item["answer"]))
        if state != "done":
            hint = {"paused": "resume", "waiting": "reply"}.get(
                state, "wait" if state in ACTIVE else "jobs"
            )
            print(
                clean(f"{state}: {job['error']}  appweft {hint} {job_id}"),
                file=sys.stderr,
            )
    if state == "done":
        return 0
    return 2 if state in ACTIVE | {"paused", "waiting"} else 1


def query(bridge, args):
    action = args.action
    if action == "models":
        if args.usage and args.assistant != "codex":
            raise ValueError("Usage windows are available only for Codex")
        return invoke(
            bridge,
            "routing",
            {"target": ASSISTANTS[args.assistant], "include_usage": args.usage},
        )
    if action == "export":
        return invoke(
            bridge,
            "export",
            {"job": args.job, "output": args.output, "index": args.index},
        )
    if action in {"workspace", "runtimes", "overview"}:
        from .dashboard import details

        return details(bridge, action)
    params = {"job": args.job, "action": action}
    if action == "reply":
        params["answer"] = read_input(128000) if args.answer == "-" else args.answer
    return invoke(bridge, "control", params)
