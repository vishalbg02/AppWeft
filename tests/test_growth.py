"""Count voluntary first runs separately from download events."""

import runpy
from pathlib import Path


def test_distinct_local_outcomes():
    root = Path(__file__).resolve().parents[1]
    count = runpy.run_path(str(root / "distribution/stats.py"))["first_runs"]
    template = (root / ".github/ISSUE_TEMPLATE/first-run.yml").read_text(
        encoding="utf-8"
    )

    def report(number, outcome="Got an answer or file", platform="macOS"):
        labels = [
            line.strip()[7:]
            for line in template.splitlines()
            if line.strip().startswith("label: ")
        ]
        return {
            "user": {"type": "User", "login": f"reader{number}", "id": number},
            "title": "[First run] Feedback",
            "body": "\r\n\r\n".join(
                f"### {label}\r\n\r\n{value}"
                for label, value in zip(
                    labels, [platform, outcome, "Tested pricing."], strict=True
                )
            ),
        }

    reports = [
        report(1),
        report(1, "Used it again on a different day"),
        report(2, "Completed a two-way handoff", "Windows"),
        report(3, "Connected a client"),
        report(4, platform="Interactive demo"),
        report(5, "Tried to install"),
        dict(report(6), pull_request={}),
        dict(report(7), user=None),
        dict(report(8), user={"type": "Bot", "id": 8}),
        dict(report(9), user={"type": "User", "id": 9, "login": "VishalBG02"}),
        dict(report(10), title="Unrelated question"),
        dict(report(11), body=None),
        report(12, "Got an answer or file maybe"),
    ]
    assert count(reports) == (2, 1)
    assert count([]) == (0, 0)

    def reaction(number, content="THUMBS_UP", **overrides):
        return {"user": {**report(number)["user"], **overrides}, "content": content}

    responses = [
        reaction(1),
        reaction(2, "ROCKET"),
        reaction(2),
        reaction(13, "ROCKET"),
        reaction(14),
        reaction(14),
        reaction(15, "HEART"),
        reaction(16, login="vishalBG02"),
        reaction(17, login="ghost"),
        reaction(18, login="automation[bot]"),
        reaction(19, type="Bot"),
        reaction(None),
        dict(reaction(20), user=None),
    ]
    assert count(reports, responses) == (4, 3)
    assert count([], responses) == (4, 2)


def test_feedback_pagination_and_incomplete_responses(monkeypatch, capsys):
    import json
    import subprocess

    root = Path(__file__).resolve().parents[1]
    report = runpy.run_path(str(root / "distribution/stats.py"))["report_first_runs"]

    def page(number):
        user = {"id": number, "type": "User", "login": f"private{number}"}
        reactions = {"nodes": [{"content": "THUMBS_UP", "user": user}]}
        return {"data": {"repository": {"discussion": {"reactions": reactions}}}}

    def check_output(args):
        assert "--paginate" in args and "--slurp" in args
        if "graphql" in args:
            assert "number=9" in args
            return json.dumps(pages)
        return json.dumps(issues)

    monkeypatch.setattr(subprocess, "check_output", check_output)
    issues = [[]]
    pages = [page(1), page(2)]
    report()
    output = capsys.readouterr().out
    assert "2/100" in output and "private" not in output
    for issues, pages in [
        ([[]], [page(1), {"errors": ["incomplete"]}]),
        ([[]], [{"data": {"repository": {"discussion": None}}}]),
        ([[]], []),
        ([], [page(1)]),
    ]:
        report()
        output = capsys.readouterr().out
        assert "unavailable" in output and "/100" not in output
