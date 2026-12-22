"""Rewrite the open source table in README.md from my public pull requests.

Lists pull requests I opened in repositories owned by someone else, skipping
the ones closed without merge. The table lives between the OSS:START and
OSS:END markers.
"""

import json
import os
import re
import urllib.parse
import urllib.request

USER = os.environ.get("GH_USER", "gabcrrstt")
LIMIT = int(os.environ.get("OSS_LIMIT", "10"))
README = "README.md"
START = "<!-- OSS:START -->"
END = "<!-- OSS:END -->"


def search_prs():
    query = f"is:pr author:{USER} -user:{USER} is:public"
    url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
        {"q": query, "sort": "created", "order": "desc", "per_page": 50}
    )
    headers = {"Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as resp:
        return json.load(resp)["items"]


def status(pr):
    if pr["pull_request"].get("merged_at"):
        return "✅ merged"
    if pr["state"] == "open":
        return "🟡 open"
    return None  # closed without merge


def escape(text):
    return text.replace("|", "\\|").replace("<", "&lt;").replace(">", "&gt;")


def render(prs):
    rows = [
        "<table>",
        '<tr><th align="left">project</th><th align="left">contribution</th>'
        '<th align="center">status</th><th align="center">when</th></tr>',
    ]
    shown = 0
    for pr in prs:
        label = status(pr)
        if label is None:
            continue
        repo = "/".join(pr["repository_url"].split("/")[-2:])
        rows.append(
            f'<tr><td><a href="{pr["html_url"]}"><b>{repo} #{pr["number"]}</b></a></td>'
            f"<td>{escape(pr['title'])}</td>"
            f'<td align="center">{label}</td>'
            f'<td align="center"><code>{pr["created_at"][:7]}</code></td></tr>'
        )
        shown += 1
        if shown >= LIMIT:
            break
    rows.append("</table>")
    return "\n".join(rows)


def main():
    with open(README, encoding="utf-8") as f:
        readme = f.read()
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(readme):
        raise SystemExit(f"markers {START} / {END} not found in {README}")
    block = f"{START}\n{render(search_prs())}\n{END}"
    updated = pattern.sub(lambda _: block, readme)
    if updated != readme:
        with open(README, "w", encoding="utf-8") as f:
            f.write(updated)
        print("README updated")
    else:
        print("README already up to date")


if __name__ == "__main__":
    main()
