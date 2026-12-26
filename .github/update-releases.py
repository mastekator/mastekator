"""Puts the latest release of each project into README.md, between the releases markers."""
import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime

GITHUB = "https://github.com/mastekator/"
DEMO = "https://mastekator.github.io/OpenCalorieTracker/demo/"
# repository, text after the date, text while there is no release
PROJECTS = [
    ("OpenCalorieTracker", f" No install needed to look around: [try the live demo]({DEMO}).", ""),
    ("OpenPagelex", "", "first version in the works for iPhone and Android."),
    ("ha-bmkg", "", ""),
]


def latest(repo):
    # the token only lifts the rate limit that anonymous requests share on the runners
    headers = {"Authorization": f"Bearer {os.environ['GH_TOKEN']}"} if os.environ.get("GH_TOKEN") else {}
    request = urllib.request.Request(f"https://api.github.com/repos/mastekator/{repo}/releases/latest", headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:  # no release yet; any other error stops the run and leaves README as it is
            return None
        raise


def line(repo, after, without):
    release = latest(repo)
    if not release:
        return f"- **[{repo}]({GITHUB}{repo})**, {without}"
    day = datetime.strptime(release["published_at"], "%Y-%m-%dT%H:%M:%SZ")
    version = release["tag_name"].lstrip("v")
    return f"- **[{repo} {version}]({GITHUB}{repo}/releases/latest)**, {day.day} {day:%b %Y}.{after}"


with open("README.md", encoding="utf-8") as f:
    old = f.read()
block = "<!-- releases:start -->\n" + "\n".join(line(*p) for p in PROJECTS) + "\n<!-- releases:end -->"
new, found = re.subn(r"<!-- releases:start -->.*?<!-- releases:end -->", lambda _: block, old, flags=re.S)
assert found == 1, "release markers are missing in README.md"
with open("README.md", "w", encoding="utf-8") as f:
    f.write(new)
