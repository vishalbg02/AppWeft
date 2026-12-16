"""Protect the distinction between operator observations and program evidence."""

import json
import zipfile
from hashlib import sha256
from pathlib import Path

import pytest


@pytest.fixture
def runner(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(
        str(Path(__file__).resolve().parents[1] / "distribution")
    )
    import final_windows

    monkeypatch.setattr(final_windows, "UI", tmp_path)
    monkeypatch.setattr(final_windows, "RUN", tmp_path)
    monkeypatch.setattr(final_windows, "RESULT", tmp_path / "result.zip")
    return final_windows


def test_checkpoints_and_manual_review(runner, tmp_path):
    data = {
        "commit": "a" * 40,
        "platform": "Windows",
        "attempts": [{"step": "desktop-live", "result": "FAIL"}],
    }
    notes = tmp_path / "WINDOWS.md"
    notes.write_text(
        "cleanup PASS add observation\nclean-launch PASS observed packaged dashboard\n"
    )
    (tmp_path / "private.log").write_text("irrelevant")
    runner.pack(data)
    assert "clean-launch" in data["outstanding"]
    data["attempts"].append({"step": "desktop-live", "result": "PASS"})
    runner.pack(data, True)
    assert "cleanup" in data["outstanding"]
    assert "terminal-live" in data["outstanding"]
    assert "clean-launch" not in data["outstanding"]
    assert "desktop-live" not in data["outstanding"]
    with zipfile.ZipFile(runner.RESULT) as archive:
        assert set(archive.namelist()) == {
            "summary.txt",
            "checks.json",
            "WINDOWS.md",
            "SHA256SUMS",
        }
        assert len(json.loads(archive.read("checks.json"))["attempts"]) == 2
        for row in archive.read("SHA256SUMS").decode().splitlines():
            digest, name = row.split()
            assert digest == sha256(archive.read(name)).hexdigest()
    snapshot = runner.RESULT.read_bytes()
    notes.write_text("cleanup PASS personal@example.org")
    with pytest.raises(ValueError):
        runner.pack(data, True)
    assert snapshot == runner.RESULT.read_bytes()


def test_visible_requires_files_and_linked_automatic_jobs(
    runner, monkeypatch, tmp_path
):
    jobs = []
    for name, target, text in (
        ("chat", "chatgpt", "ELM 84"),
        ("code", "chatgpt", "PINE 341"),
        ("reverse", "claude", "PINE 332"),
    ):
        file = tmp_path / (name + ".txt")
        file.write_text(text)
        jobs.append(
            {
                "thread": "shared",
                "state": "done",
                "items": [
                    {
                        "target": target,
                        "kind": "text",
                        "output": file.name,
                        "answer": text,
                        "desktop_thread": "example",
                        "desktop_url": "codex://threads/example",
                    }
                ],
            }
        )
    monkeypatch.setattr(runner, "run", lambda *_: jobs)
    assert runner.visible()[0] == "PASS"
    jobs[-1]["thread"] = "different"
    assert runner.visible()[0] == "BLOCKED"
    jobs[-1]["thread"] = "shared"
    jobs[0]["items"][0]["kind"] = "inbox"
    assert runner.visible()[0] == "BLOCKED"
    jobs[0]["items"][0]["kind"] = "text"
    (tmp_path / "code.txt").write_text("PINE 340")
    assert runner.visible()[0] == "BLOCKED"


def test_invalid_client_source_and_key_isolation(runner, monkeypatch):
    monkeypatch.setenv("APPWEFT_CODEX", "invalid")
    monkeypatch.setenv("OPENAI_API_KEY", "test-value")

    def doctor(cmd, env):
        assert "APPWEFT_CODEX" not in env and "OPENAI_API_KEY" not in env
        return {
            name: {
                "authenticated": True,
                "version": "client 1.2.3",
                "source": "terminal",
            }
            for name in runner.AGENTS
        }

    monkeypatch.setattr(runner, "run", doctor)
    assert runner.probe("desktop")[0] == "BLOCKED"
    assert runner.probe("terminal")[0] == "PASS"
