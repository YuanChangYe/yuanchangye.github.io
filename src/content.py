"""Read the public profile. Plain text is escaped before applying inline markup."""

import json
import re
from html import escape as esc
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "dist"
PREVIEW = ROOT / ".preview"


def read(name):
    return json.loads((ROOT / "content" / name).read_text(encoding="utf-8"))


profile = read("profile.json")
honors = read("honors.json")
news = read("news.json")
email = profile["email"]
if not re.fullmatch(r"[\w.+-]+@[\w.-]+\.[A-Za-z]+", email):
    raise ValueError("Check the public email in profile.json")


def checked_url(url):
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username:
        raise ValueError("Public links must be HTTPS URLs without credentials")
    return url


orcid, review, dblp, acl, github = (
    checked_url(profile[key]) for key in ("orcid", "openreview", "dblp", "acl", "github")
)


def inline(text):
    def anchor(match):
        body, key = match.groups()
        if key == "email":
            return f'<a href="mailto:{email}" class="academic">{body}</a>'
        url = esc(checked_url(profile[key + "_url"]))
        cls = "marker" if key == "school" else "academic"
        return f'<a href="{url}" class="{cls}" target="_blank" rel="noopener noreferrer">{body}</a>'

    safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(text, quote=False))
    return re.sub(r"\[(.+?)\]\((email|school|advisor)\)", anchor, safe)
