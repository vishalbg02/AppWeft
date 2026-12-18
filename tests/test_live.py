"""Check citation parsing offline, without starting the opt-in live test."""

import runpy
from pathlib import Path

import pytest

cites_alt_tree = runpy.run_path(
    str(Path(__file__).parents[1] / "distribution/live.py")
)["cites_alt_tree"]
TREE = "https://www.w3.org/WAI/tutorials/images/decision-tree/"


@pytest.mark.parametrize(
    "text",
    [
        f"[WAI decision tree]({TREE})",
        f"See {TREE}.",
        f"https://[invalid/ <{TREE}?ref=wai#examples>",
        "https://W3.ORG/WAI/tutorials/images/decision-tree",
    ],
)
def test_direct_citation(text):
    assert cites_alt_tree(text)


@pytest.mark.parametrize(
    "text",
    [
        f"https://example.com/?redirect={TREE}",
        "https://example.org/w3.org/WAI/tutorials/images/decision-tree/",
        "https://notw3.org/WAI/tutorials/images/decision-tree/",
        "https://www.w3.org@example.org/WAI/tutorials/images/decision-tree/",
        "https://www.w3.org/",
        TREE + "other",
    ],
)
def test_unrelated_citation(text):
    assert not cites_alt_tree(text)
