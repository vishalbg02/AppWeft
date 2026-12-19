"""Read GitHub's aggregate project metrics with the signed-in maintainer's gh CLI."""

import json
import re
import subprocess
from datetime import UTC, datetime

REPO = "vishalbg02/AppWeft"
USER_GOAL = 100
STAR_GOAL = 250
FEEDBACK_THREAD = 9


def read(endpoint=""):
    return json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}{endpoint}"]))


def outside_user(author):
    author = author or {}
    login = (author.get("login") or "").lower()
    if (
        author.get("type") == "User"
        and login not in {"", REPO.split("/")[0].lower(), "ghost"}
        and not login.endswith("[bot]")
    ):
        return author.get("id")


def first_runs(issues, reactions=()):
    """Count voluntary local outcomes once per outside GitHub account."""
    users, returning = set(), set()
    form = re.compile(
        r"^### Where did you try App Weft\?\n\n(?:macOS|Windows|Other)\n\n"
        r"### How far did you get\?\n\n"
        r"(Got an answer or file|Completed a two-way handoff|Used it again on a different day)"
        r"\n\n### What did you try, which client did you use, and what would make you use it again\?\n\n\S"
    )
    for issue in issues:
        account = outside_user(issue.get("user"))
        if (
            "pull_request" in issue
            or not issue["title"].startswith("[First run]")
            or not account
        ):
            continue
        match = form.match((issue.get("body") or "").replace("\r\n", "\n"))
        if match:
            users.add(account)
            if match[1].startswith("Used it again"):
                returning.add(account)
    for reaction in reactions:
        account = outside_user(reaction.get("user"))
        if account and reaction["content"] in {"THUMBS_UP", "ROCKET"}:
            users.add(account)
            if reaction["content"] == "ROCKET":
                returning.add(account)
    return len(users), len(returning)


def feedback_reactions():
    # Use the same numeric account ID as REST. Only the opening message
    # defines reaction meanings. Ignore comments and unrelated discussions.
    query = """
    query($owner: String!, $repo: String!, $number: Int!, $endCursor: String) {
      repository(owner: $owner, name: $repo) {
        discussion(number: $number) {
          reactions(first: 100, after: $endCursor) {
            nodes { content user { type: __typename id: databaseId login } }
            pageInfo { hasNextPage endCursor }
          }
        }
      }
    }"""
    owner, name = REPO.split("/")
    pages = json.loads(
        subprocess.check_output(
            [
                "gh",
                "api",
                "graphql",
                "--paginate",
                "--slurp",
                "-f",
                f"query={query}",
                "-f",
                f"owner={owner}",
                "-f",
                f"repo={name}",
                "-F",
                f"number={FEEDBACK_THREAD}",
            ]
        )
    )
    if not pages:
        raise ValueError("Empty discussion response")
    for page in pages:
        if page.get("errors"):
            raise ValueError("Incomplete discussion response")
        yield from page["data"]["repository"]["discussion"]["reactions"]["nodes"]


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
        if not pages or not all(isinstance(page, list) for page in pages):
            raise ValueError("Missing issues response")
        users, returning = first_runs(
            (issue for page in pages for issue in page), feedback_reactions()
        )
    except (subprocess.CalledProcessError, ValueError, KeyError, TypeError):
        print("First-run total unavailable. Check GitHub issues and discussions.")
        return
    print(
        f"Accounts reporting a local result {users}/{USER_GOAL}, including {returning} reporting repeat use"
    )
    print("Optional GitHub reports and reactions only. Total active users are unknown.")


def main():
    repo = read()
    print(REPO, datetime.now(UTC).date(), "UTC")
    print(
        "Stars",
        f"{repo['stargazers_count']}/{STAR_GOAL}",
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
    if views.get("views"):
        days = [v["timestamp"][:10] for v in views["views"]]
        print("View data spans", min(days), "through", max(days), "UTC")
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
