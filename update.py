"""Refresh the ASCII badges from public GitHub data."""
import json, os, re
from pathlib import Path
from urllib.request import Request, urlopen

def get(route):
    req = Request("https://api.github.com/users/the-volgarian" + route,
                  headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                           "Accept": "application/vnd.github+json"})
    with urlopen(req, timeout=30) as response:
        return json.load(response)

def update():
    user = get("")
    stars = 0
    all_repos = []
    page = 1
    while True:
        repos = get(f"/repos?type=owner&per_page=100&page={page}")
        all_repos.extend(repos)
        stars += sum(r["stargazers_count"] for r in repos if not r["fork"])
        if len(repos) < 100:
            break
        page += 1
    from dashboard import refresh
    refresh(user, stars, all_repos)
    for key, value in (("repo", user["public_repos"]), ("star", stars), ("follow", user["followers"])):
        p = Path("assets") / (key + ".svg")
        svg, count = re.subn(r'(?<=id="' + key + r'">)\d+(?=</text>)', str(value), p.read_text())
        assert count == 1
        p.write_text(svg)

if __name__ == "__main__":
    update()
