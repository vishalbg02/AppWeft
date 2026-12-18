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
