"""ChatGPT-authenticated local desktop threads over Codex App Server stdio."""

import base64
import json
import os
import queue
import re
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from . import files, providers, routing


class AppServer:
    """One connection, one in-flight RPC. Keep notifications that race the turn ID."""

    def __init__(self, child, cancelled, timeout=600):
        self.child = child
        self.cancelled = cancelled
        self.deadline = time.monotonic() + timeout
        self.messages = queue.Queue()
        self.sequence = 0
        self.pending = []
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        try:
            for line in self.child.stdout:
                self.messages.put(json.loads(line))
        except (OSError, ValueError):
            pass
        finally:
            self.messages.put(None)

    def send(self, message):
        self.child.stdin.write(json.dumps(message).encode() + b"\n")
        self.child.stdin.flush()

    def receive(self):
        while True:
            if self.cancelled():
                raise InterruptedError("Desktop request cancelled")
            if time.monotonic() >= self.deadline:
                raise TimeoutError(
                    "Desktop request timed out. Check the local thread before retrying."
                )
            try:
                message = self.messages.get(timeout=0.25)
            except queue.Empty:
                continue
            if message is None:
                raise RuntimeError(
                    "ChatGPT desktop app server closed. Check your Codex version and sign-in."
                )
            if "method" in message and "id" in message:
                self.send(
                    {
                        "id": message["id"],
                        "error": {
                            "code": -32601,
                            "message": "App Weft does not grant tool or account approvals.",
                        },
                    }
                )
                continue
            return message

    def call(self, method, **params):
        self.sequence += 1
        self.send({"id": self.sequence, "method": method, "params": params})
        while True:
            msg = self.receive()
            if msg.get("id") == self.sequence:
                if "error" in msg:
                    raise RuntimeError(
                        f"{method} failed: {msg['error']['message'][:400]}"
                    )
                return msg["result"]
            if method == "turn/start" and msg.get("method") in (
                "item/completed",
                "turn/completed",
            ):
                self.pending.append(msg)

    def initialize(self):
        self.call("initialize", clientInfo={"name": "appweft", "version": "0.4.1"})
        self.send({"method": "initialized"})
        account = self.call("account/read", refreshToken=False).get("account") or {}
        if account.get("type") != "chatgpt":
            raise RuntimeError(
                "ChatGPT sign-in required. Choose Sign in with ChatGPT in Codex. API key accounts are not used for desktop handoffs."
            )

    def open(self, folder, previous, kind, *, model="", effort="", min_remaining=0):
        self.initialize()
        routing.guard(self, min_remaining)
        self.options = routing.selection(self, model, effort)
        config = self.call("config/read").get("config", {})
        overrides = {
            f"mcp_servers.{name}.enabled": False
            for name in config.get("mcp_servers") or {}
        }
        overrides.update(
            {
                "web_search": "live" if kind == "research" else "disabled",
                "features.image_generation": kind == "image",
            }
        )
        kwargs = {
            "cwd": str(folder),
            "sandbox": "read-only",
            "approvalPolicy": "never",
            "config": overrides,
            "modelProvider": "openai",
        }
        if self.options:
            kwargs["model"] = self.options["model"]
        if previous:
            opened = self.call("thread/resume", threadId=previous, **kwargs)
        else:
            opened = self.call("thread/start", ephemeral=False, **kwargs)
        if self.options and opened.get("model") != self.options["model"]:
            raise RuntimeError("Codex opened a different model. No prompt sent.")
        thread = opened["thread"]["id"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]{8,100}", thread) or (
            previous and thread != previous
        ):
            raise RuntimeError("Desktop returned an unexpected thread identifier")
        if (
            opened["modelProvider"] != "openai"
            or opened["sandbox"]["type"] != "readOnly"
        ):
            raise RuntimeError(
                "This desktop configuration does not support read-only OpenAI requests"
            )
        if opened["thread"].get("status", {}).get("type") == "active":
            raise RuntimeError(
                "This desktop thread is busy. Retry after the current turn."
            )
        servers = self.call("mcpServerStatus/list", threadId=thread, limit=100)
        if servers.get("nextCursor") or any(
            s.get("runtimeStatus") != "disabled" for s in servers["data"]
        ):
            raise RuntimeError(
                "Other MCP servers remain enabled on the desktop handoff. No prompt was sent."
            )
        return thread

    def turn(self, thread, inputs):
        result = self.call(
            "turn/start", threadId=thread, input=inputs, **getattr(self, "options", {})
        )
        turn = result["turn"]["id"]
        items = []
        try:
            while True:
                event = self.pending.pop(0) if self.pending else self.receive()
                params = event.get("params", {})
                if params.get("threadId") != thread:
                    continue
                if (
                    event.get("method") == "item/completed"
                    and params.get("turnId") == turn
                ):
                    items.append(params["item"])
                if (
                    event.get("method") == "turn/completed"
                    and params["turn"]["id"] == turn
                ):
                    completed = params["turn"]
                    if completed["status"] != "completed":
                        raise RuntimeError(
                            (completed.get("error") or {}).get(
                                "message", "Desktop turn failed"
                            )[:500]
                        )
                    return items
        except (InterruptedError, TimeoutError):
            self.send(
                {
                    "id": self.sequence + 1,
                    "method": "turn/interrupt",
                    "params": {"threadId": thread, "turnId": turn},
                }
            )
            raise


def output(thread, kind, items):
    messages = [
        i["text"]
        for i in items
        if i["type"] == "agentMessage" and i.get("phase") != "commentary"
    ]
    answer = messages[-1] if messages else ""
    if kind == "research" and not any(i["type"] == "webSearch" for i in items):
        raise RuntimeError("No desktop web search was recorded")
    if kind != "image":
        return answer, None
    generated = [i for i in items if i["type"] == "imageGeneration"]
    if len(generated) != 1 or generated[0].get("failure"):
        raise RuntimeError("This desktop turn must return exactly one generated image")
    item = generated[0]
    if item.get("savedPath"):
        path = Path(item["savedPath"])
        home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
        expected = home / "generated_images" / thread
        if (
            path.parent.resolve() != expected.resolve()
            or path.is_symlink()
            or expected.is_symlink()
            or path.suffix.lower() != ".png"
        ):
            raise ValueError("Unexpected desktop image location")
        return answer, files.read(path)
    if item.get("result") and len(item["result"]) < 45_000_000:
        return answer, base64.b64decode(item["result"], validate=True)
    raise RuntimeError("The desktop server did not provide a local image")


def arguments():
    args = providers.command("codex") + ["app-server"]
    for feature in ("shell_tool", "apps", "plugins", "hooks", "multi_agent"):
        args.extend(["--disable", feature])
    return args


def capabilities(include_usage):
    with (
        tempfile.TemporaryDirectory(prefix="appweft-models-") as folder,
        providers.process(arguments(), Path(folder), interactive=True) as child,
    ):
        server = AppServer(child, lambda: False, timeout=20)
        server.initialize()
        response = {"models": routing.models(server)}
        if include_usage:
            try:
                response["usage"] = routing.usage(server)
            except (
                ValueError,
                KeyError,
                TypeError,
                AttributeError,
                RuntimeError,
                TimeoutError,
            ):
                response["usage"] = None
        return response


def request(folder, previous, kind, prompt, images, cancelled, **options):
    folder.mkdir(exist_ok=True, mode=0o700)
    args = arguments()
    if kind == "image":
        prompt = (
            "Use the built-in image generation tool once and return one image. "
            + prompt
        )
    inputs = [{"type": "text", "text": prompt}]
    for ext, data in images:
        mime = "jpeg" if ext in {".jpg", ".jpeg"} else ext.lstrip(".")
        inputs.append(
            {
                "type": "image",
                "url": f"data:image/{mime};base64," + base64.b64encode(data).decode(),
            }
        )
    with providers.process(args, folder, interactive=True) as child:
        server = AppServer(child, cancelled)
        thread = server.open(folder, previous, kind, **options)
        items = server.turn(thread, inputs)
        child.stdin.close()
        try:
            child.wait(timeout=3)
        except subprocess.TimeoutExpired:
            pass
    return *output(thread, kind, items), thread
