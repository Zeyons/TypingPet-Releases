import json
import re
import sys
from pathlib import Path

pages = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
rows = ["| 版本 | Windows x64 | 更新说明 |", "| --- | --- | --- |"]
public = [r for page in pages for r in page if not r["draft"] and not r["prerelease"]]
for release in sorted(public, key=lambda r: r["published_at"], reverse=True):
    tag = release["tag_name"]
    if not re.fullmatch(r"v\d+\.\d+\.\d+", tag):
        raise ValueError(f"Unexpected stable release tag: {tag}")
    name = f"TypingPet-{tag}-windows-x64.zip"
    asset = next((a for a in release["assets"] if a["name"] == name and a["state"] == "uploaded"), None)
    if asset is None:
        raise ValueError(f"Missing published attachment: {name}")
    rows.append(f"| {tag} | [下载 ZIP]({asset['browser_download_url']}) | [查看更新]({release['html_url']}) |")

readme = Path("README.md")
source = readme.read_text(encoding="utf-8")
start, end = "<!-- versions:start -->", "<!-- versions:end -->"
if source.count(start) != 1 or source.count(end) != 1 or source.index(start) >= source.index(end):
    raise ValueError("Expected a single version table in README.md")
before = source.split(start)[0]
after = source.split(end)[1]
readme.write_text(before + start + "\n" + "\n".join(rows) + "\n" + end + after, encoding="utf-8")
