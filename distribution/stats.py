"""Read GitHub's aggregate project metrics with the signed-in maintainer's gh CLI."""

import json
import subprocess
from datetime import UTC, datetime

REPO = "vishalbg02/AppWeft"


def read(endpoint=""):
    return json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}{endpoint}"]))


def main():
    repo = read()
    print(REPO, datetime.now(UTC).date(), "UTC")
    print(
        "Stars",
        repo["stargazers_count"],
        "Forks",
        repo["forks_count"],
        "Watchers",
        repo["subscribers_count"],
    )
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
