"""Read GitHub's aggregate project metrics with the signed-in maintainer's gh CLI."""

import json
import re
import subprocess
from datetime import UTC, datetime

REPO = "vishalbg02/AppWeft"


def read(endpoint=""):
    return json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}{endpoint}"]))


def first_runs(issues):
    """Count voluntary local outcomes once per outside GitHub account."""
    users, returning = set(), set()
    form = re.compile(
        r"^### Where did you try App Weft\?\n\n(?:macOS|Windows|Other)\n\n"
        r"### How far did you get\?\n\n"
        r"(Got an answer or file|Completed a two-way handoff|Used it again on a different day)"
        r"\n\n### What did you try, which client did you use, and what would make you use it again\?\n\n\S"
    )
    for issue in issues:
        author = issue.get("user") or {}
        if (
            "pull_request" in issue
            or not issue["title"].startswith("[First run]")
            or author.get("type") != "User"
            or not author.get("id")
            or author.get("login", "").lower() in {REPO.split("/")[0], "ghost"}
        ):
            continue
        match = form.match((issue.get("body") or "").replace("\r\n", "\n"))
        if match:
            users.add(author["id"])
            if match[1].startswith("Used it again"):
                returning.add(author["id"])
    return len(users), len(returning)


def report_first_runs():
    try:
        pages = json.loads(
            subprocess.check_output(
                [
                    "gh",
                    "api",
                    "--paginate",
                    "--slurp",
                    f"repos/{REPO}/issues?state=all&per_page=100",
                ]
            )
        )
    except (subprocess.CalledProcessError, json.JSONDecodeError):
        print("First-run data unavailable.")
        return
    users, returning = first_runs(issue for page in pages for issue in page)
    print(
        f"Self-reported local successes {users}/10, including {returning} repeat users"
    )
    print("Optional GitHub reports only. Total active users are unknown.")


def main():
    repo = read()
    print(REPO, datetime.now(UTC).date(), "UTC")
    print(
        "Stars",
        f"{repo['stargazers_count']}/25",
        "Forks",
        repo["forks_count"],
        "Watchers",
        repo["subscribers_count"],
    )
    report_first_runs()
    for release in read("/releases"):
        if release["draft"]:
            continue
        for item in release["assets"]:
            if item["name"].endswith((".zip", ".mcpb", ".whl")):
                print(item["name"], "downloads", item["download_count"])
    try:
        views = read("/traffic/views")
        clones = read("/traffic/clones")
    except subprocess.CalledProcessError:
        print(
            "Traffic unavailable. Check repository permissions and GitHub connectivity."
        )
        return
    print("14-day views", views["count"], "Unique visitors", views["uniques"])
    print("14-day clones", clones["count"], "Unique cloners", clones["uniques"])
    print(
        "These numbers include testing and automated downloads. They do not measure active users."
    )
    try:
        sources = read("/traffic/popular/referrers")
    except subprocess.CalledProcessError:
        print("Referral data unavailable.")
        return
    print("Top referring sites over 14 days (unique visitors per site)")
    for source in sources:
        print(source["referrer"], source["uniques"])


if __name__ == "__main__":
    main()
