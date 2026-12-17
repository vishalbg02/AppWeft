"""Request options and public, credential-free client capabilities."""

import re
from typing import Annotated, Literal, get_args

from pydantic import Field

MODEL_PATTERN = r"^[a-zA-Z0-9][a-zA-Z0-9._:-]{0,95}$"
ModelName = Annotated[str, Field(pattern="^$|" + MODEL_PATTERN)]
Effort = Literal[
    "", "minimal", "low", "medium", "high", "xhigh", "max", "ultra", "persistent"
]
Reserve = Annotated[int, Field(strict=True, ge=0, le=100)]
Mode = Literal["auto", "saved", "temporary"]
CLAUDE_LEVELS = ("low", "medium", "high", "xhigh", "max")


def resolve(task):
    """Normalize the actual worker target before accepting a batch."""
    if task.kind == "inbox":
        if task.model or task.effort or task.min_remaining or task.mode != "auto":
            raise ValueError(
                "Manual inbox requests cannot select a client or usage reserve"
            )
        return task.target
    if task.target == "claude":
        if task.mode == "saved":
            raise ValueError("Claude Code supports temporary sessions only")
        if task.effort and task.effort not in CLAUDE_LEVELS:
            raise ValueError("Unsupported Claude Code effort")
        if task.effort and task.model.lower().startswith(("haiku", "claude-haiku")):
            raise ValueError("Leave effort at the client default for Haiku")
    if task.target == "codex" and task.mode == "saved":
        raise ValueError("Use target chatgpt for a saved Codex session")
    target = (
        "codex"
        if task.mode == "temporary" and task.target == "chatgpt"
        else task.target
    )
    if task.min_remaining and target != "chatgpt":
        raise ValueError("Usage reserve requires a saved Codex session")
    return target


def models(server):
    result = []
    cursor = None
    for _ in range(10):
        page = server.call(
            "model/list", limit=100, **({"cursor": cursor} if cursor else {})
        )
        for m in page["data"]:
            name = m.get("model") or m.get("id") or ""
            if m.get("hidden") or not re.fullmatch(MODEL_PATTERN, name):
                continue
            result.append(
                {
                    "id": name,
                    "default": m.get("isDefault") is True,
                    "efforts": [
                        e["reasoningEffort"]
                        for e in m.get("supportedReasoningEfforts", [])
                        if e.get("reasoningEffort")
                        and e["reasoningEffort"] in get_args(Effort)
                    ],
                }
            )
        cursor = page.get("nextCursor")
        if not cursor:
            return result
    raise RuntimeError("Could not read the complete Codex model list")


def usage(server):
    raw = server.call("account/rateLimits/read")
    buckets = raw.get("rateLimitsByLimitId") or {}
    bucket = buckets.get("codex") if buckets else raw.get("rateLimits")
    if not isinstance(bucket, dict):
        raise TypeError("No Codex usage bucket was returned")
    if bucket.get("limitId") not in (None, "codex"):
        raise ValueError("No Codex usage window was returned")
    windows = []
    for key in ("primary", "secondary"):
        window = bucket.get(key)
        if window is None:
            continue
        used = window.get("usedPercent")
        if type(used) not in (int, float) or not 0 <= used <= 100:
            raise ValueError("Invalid Codex usage window")
        minutes = window.get("windowDurationMins")
        reset = window.get("resetsAt")
        windows.append(
            {
                "window": key,
                "remaining": int(100 - used),
                "minutes": minutes if type(minutes) is int and minutes > 0 else None,
                "resets_at": reset if type(reset) is int and reset > 0 else None,
            }
        )
    allowed = raw.get("ordinaryUsageAllowed")
    return {"allowed": allowed if type(allowed) is bool else None, "windows": windows}


class ReserveStop(RuntimeError):
    """A guarded item was stopped before its prompt left the queue."""


def guard(server, minimum):
    if not minimum:
        return
    try:
        snapshot = usage(server)
    except (
        RuntimeError,
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        TimeoutError,
    ) as exc:
        raise ReserveStop("Cannot verify Codex usage. No prompt sent.") from exc
    if snapshot["allowed"] is not True or not snapshot["windows"]:
        raise ReserveStop(
            "Included Codex usage unavailable or unconfirmed. No prompt sent."
        )
    if any(w["remaining"] <= minimum for w in snapshot["windows"]):
        raise ReserveStop(
            f"Codex usage at or below the {minimum}% reserve. No prompt sent."
        )


def selection(server, model, effort):
    if not model and not effort:
        return {}
    catalog = models(server)
    entry = next(
        (m for m in catalog if (m["id"] == model if model else m["default"])), None
    )
    if not entry:
        raise ValueError(
            "Model unavailable. Check routing for the current Codex model list."
        )
    if effort and effort not in entry["efforts"]:
        raise ValueError(f"Unsupported effort for {entry['id']}. Check routing.")
    # Pin the catalog default for effort-only overrides so a resumed thread
    # cannot unexpectedly apply the effort to another model.
    return {"model": entry["id"], **({"effort": effort} if effort else {})}
