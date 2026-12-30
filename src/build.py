"""Render the public site and printable CV from content/."""

import calendar
import json
import re
import shutil
from datetime import datetime
from content import (
    ROOT,
    SITE,
    PREVIEW,
    profile,
    honors,
    news,
    email,
    orcid,
    review,
    dblp,
    acl,
    github,
    inline,
    checked_url,
)
from records import papers, author_line, esc
from graphics import ic, sprite
from overviews import diagram, defs
from cv import write_cv

SITE_URL = "https://yuanchangye.github.io/"
# Public IndexNow proof of site ownership. Building the site sends no notifications.
INDEXNOW_KEY = "2110b6ab7715b7a831ca39b607e4ff1c"
PAGE_TITLE = "Yuanchang Ye | Academic Homepage & CV"
DESCRIPTION = (
    "Yuanchang Ye studies Uncertainty Quantification and Conformal Prediction for large language "
    "models at the National University of Singapore. View publications and CV."
)
github_handle = github.rstrip("/").rsplit("/", 1)[-1]

# Copy only the assets used by the site. The repository itself is never served.
PREVIEW.mkdir(exist_ok=True)
(SITE / "assets").mkdir(parents=True, exist_ok=True)
for name in ("style.css", "main.js"):
    shutil.copyfile(ROOT / "static" / name, SITE / name)
for name in ("singapore.png", "yuanchang-ye.jpg"):
    shutil.copyfile(ROOT / "assets" / name, SITE / "assets" / name)
for font in ("bangers", "caveat", "dmsans", "mashanzheng"):
    fonts = SITE / "assets" / "fonts"
    fonts.mkdir(exist_ok=True)
    for suffix in (".woff2", "-OFL.txt"):
        shutil.copyfile(ROOT / "assets" / "fonts" / (font + suffix), fonts / (font + suffix))


def save(path, content):
    path.write_text(content.strip() + "\n", encoding="utf-8", newline="\n")


def both(en, zh):
    return f'<span class="en" lang="en">{en}</span><span class="zh" lang="zh-Hans">{zh}</span>'


def ext(url, body, cls=""):
    checked_url(url)
    return (
        f'<a href="{esc(url)}" class="{cls}" target="_blank" rel="noopener noreferrer">{body}</a>'
    )


def heading(en, zh):
    return f"<h2><span>{both(en,zh)}</span></h2>"


def label(en, zh):
    return f'aria-label="{en}" data-label-en="{en}" data-label-zh="{zh}"'


nav = [
    ("about", "About", "关于我"),
    ("research", "Research", "研究"),
    ("news", "News", "动态"),
    ("papers", "Publications", "论文"),
    ("education", "Education", "教育"),
    ("honors", "Honors", "荣誉"),
]
links = "\n".join(f'<a href="#{id}">{both(e,z)}</a>' for id, e, z in nav)
mark = """<svg viewBox="0 0 76 56" xmlns="http://www.w3.org/2000/svg" fill="none" aria-hidden="true">
<path d="M11 9 24 13 29 2 38 12 55 3 54 13 73 11 62 24 72 32 58 36 63 49 46 44 38 54 30 44 15 52 17 41 3 43 12 31 2 24 15 20Z" fill="#ffda3b" stroke="#131c2a" stroke-linejoin="round" stroke-width="2.6"/>
<g transform="rotate(-8 38 28)" fill="#121b2a"><path id="y" d="M19 15h7l1 9 6-9h7L29 31l-2 10h-7l2.8-11Z"/><use href="#y" x="15"/><path d="m56 15 6-1-6 19h-4zm-5 20h5l-1.2 5.7h-5.3Z"/></g></svg>"""
save(SITE / "assets" / "yy.svg", mark)


def localized(obj):
    return both(inline(obj["en"]), inline(obj["zh"]))


schema = {
    "@context": "https://schema.org",
    "@type": "ProfilePage",
    "url": SITE_URL,
    "name": PAGE_TITLE,
    "mainEntity": {
        "@type": "Person",
        "@id": SITE_URL + "#person",
        "url": SITE_URL,
        "name": "Yuanchang Ye",
        "alternateName": ["叶原畅", github_handle],
        "email": "mailto:" + email,
        "affiliation": {"@type": "CollegeOrUniversity", "name": "National University of Singapore"},
        "alumniOf": {
            "@type": "CollegeOrUniversity",
            "name": "Zhejiang University of Finance and Economics",
        },
        "sameAs": [orcid, review, dblp, acl, github],
        "knowsAbout": ["Uncertainty Quantification", "Conformal Prediction", "Risk Control", "Retrieval-Augmented Generation"],
    },
}
intro = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(PAGE_TITLE)}</title>
  <meta name="description" content="{esc(DESCRIPTION)}">
  <link rel="canonical" href="{SITE_URL}">
  <meta property="og:type" content="profile">
  <meta property="og:url" content="{SITE_URL}">
  <meta property="og:title" content="{esc(PAGE_TITLE)}">
  <meta property="og:description" content="{esc(DESCRIPTION)}">
  <meta property="og:image" content="{SITE_URL}assets/yuanchang-ye.jpg">
  <meta property="og:image:alt" content="Yuanchang Ye">
  <meta name="theme-color" content="#fffdf6">
  <link rel="icon" href="assets/yy.svg" type="image/svg+xml">
  <link rel="stylesheet" href="style.css">
  <script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script>
  <script>document.documentElement.classList.add('js');try{{if(localStorage.getItem('yy-lang')==='zh')document.documentElement.lang='zh-Hans'}}catch(e){{}}</script>
  <script src="main.js" defer></script>
</head>
<body>
{sprite()}
{defs()}
<a class="skip" href="#about">{both('Skip to content','跳到正文')}</a>
<header id="masthead">
  <div class="wrap header-row">
    <a class="brand" href="#about" aria-label="Yuanchang Ye">{mark}<span>Yuanchang Ye</span></a>
    <nav id="nav" {label('Main navigation','主导航')}>{links}</nav>
    <div class="utilities">
      <button type="button" id="language" class="only-js" {label('切换为中文','Switch to English')}>{both('中文','EN')}</button>
      <a class="btn btn-cv" href="assets/Yuanchang-Ye-CV.pdf" download="Yuanchang-Ye-CV.pdf" {label('Download CV in English (PDF)','下载英文简历 PDF')}>{ic('download')}{both('CV','简历')}</a>
      <button type="button" id="menubtn" class="only-js" aria-expanded="false" aria-controls="nav" {label('Menu','菜单')}>{ic('menu')}{ic('close')}</button>
    </div>
  </div>
</header>
<main class="wrap">
  <section id="about" class="hero" aria-labelledby="name">
    <div class="profile">
      <figure class="photo">
        <img src="assets/yuanchang-ye.jpg" width="1279" height="1938" fetchpriority="high" alt="Yuanchang Ye 叶原畅">
      </figure>
      <div class="hero-text">
      <h1 id="name"><span class="latin" lang="en"><span>Yuanchang</span> <span>Ye</span></span></h1>
      <div class="bio">
        <p>{localized(profile['bio'])}</p>
        <p>{localized(profile['research'])}</p>
      </div>
      </div>
      <p class="invite">{localized(profile['invitation'])}</p>
      <div class="contacts">
        <div class="email"><a href="mailto:{email}">{ic('mail')}{email}</a><button class="copy-mail only-js" type="button" {label('Copy email address','复制邮箱地址')}>{ic('copy')}</button></div>
        {ext(orcid,ic('orcid')+'ORCID')}
        {ext(review,ic('review')+'OpenReview')}
        {ext(dblp,ic('dblp')+'DBLP')}
      </div>
    </div>
    <figure class="scene"><img src="assets/singapore.png" width="1536" height="1024" alt="Singapore · 滨海湾" fetchpriority="high"></figure>
  </section>
"""
topics = profile["topics"]
valid_topics = {t["id"] for t in topics}
for p in papers:
    if not set(p["topics"].split()).issubset(valid_topics):
        raise ValueError(f"Unknown topic in {p['id']}. Check content/profile.json.")


def topic(i, t):
    topic_id = esc(t["id"])
    en, zh = (esc(t["name"][k]) for k in ("en", "zh"))
    return f"""<a href="#papers" data-topic="{topic_id}" class="topic" {label('Show papers on '+en.lower(),'查看'+zh+'相关论文')}>
          <span class="no">{i:02}</span><span class="topic-text"><strong>{localized(t['name'])}</strong><span class="explain">{localized(t['question'])}</span></span>{ic('go')}
        </a>"""


def item(row):
    date = datetime.strptime(row["date"], "%Y-%m")
    stamp = both(f"{calendar.month_abbr[date.month]} {date.year}", date.strftime("%Y.%m"))
    pid = row.get("paper")
    if pid and pid not in {p["id"] for p in papers}:
        raise ValueError(f"News links to an unknown paper: {pid}")

    def fmt(text):
        text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", esc(text, quote=False))
        if pid:
            return re.sub(r"\[([^\]]+)\]", rf'<a href="#{pid}" data-paper="{pid}">\1</a>', text)
        return text

    body = both(fmt(row["en"]), fmt(row["zh"]))
    return f'<li><time datetime="{date:%Y-%m}">{stamp}</time><div>{body}</div></li>'


overview = f"""
  <div class="overview duo">
    <section id="research">
      {heading('Research Interests','研究方向')}
      <div class="topics">
        {''.join(topic(i,t) for i,t in enumerate(topics,1))}
      </div>
    </section>
    <section id="news">
      {heading('News','近期动态')}
      <ul class="news">{"".join(item(i) for i in news)}</ul>
    </section>
  </div>
"""


def article(p):
    published = "venue" in p
    journal = bool(p.get("oa"))
    primary = p.get("oa", p["link"])
    badge = esc(p["venue"]) if published else both("Preprint", "预印本")
    if p.get("accepted"):
        badge += both(" · Accepted", " · 已录用")
    detail = ""
    if p.get("early"):
        detail = f"""<div class="previous">{both('Earlier single-author preprint','早期单作者预印本')} · Yuanchang Ye (2025)<br>{ext(p['arxiv'],esc(p['early']))}</div>"""
    actions = []
    if journal:
        actions += [
            ext(p["oa"], ic("book") + both("Full text", "全文")),
            ext(p["url"], both("Journal", "期刊") + ic("up")),
        ]
    else:
        actions.append(ext(p.get("pdf", "https://arxiv.org/pdf/" + p["ax"]), ic("pdf") + "PDF"))
        if "url" in p:
            actions.append(
                ext(
                    primary,
                    ("ACL Anthology" if "aclanthology.org/" in primary else both("Paper", "论文"))
                    + ic("up"),
                )
            )
    actions.append(
        ext(
            p["arxiv"],
            ("arXiv " + p["ax"] if not journal else both("Earlier preprint", "早期预印本"))
            + ic("up"),
        )
    )
    actions.append(
        f'<button class="cite only-js" type="button" aria-haspopup="dialog" data-key="{esc(p["key"])}">{ic("cite")}BibTeX</button>'
    )
    venue = esc(p.get("full", ""))
    return f"""
      <article id="{p['id']}" data-type="{'venue' if published else 'preprint'}" data-topics="{p['topics']}" data-keywords="{esc(p['keywords'])} {p['ax']} {venue} {p.get('doi','')}" class="paper">
        <figure class="overview-art">{diagram(p['id'])}</figure>
        <div class="pub-body">
          <h3 lang="en">{ext(primary,esc(p['title']))}</h3>
          <p class="authors" lang="en">{author_line(p)}</p>
          <div class="actions">
            <span class="pub-meta"><span class="venue">{badge}</span><time datetime="{p['date']}">{p['date'].replace('-',' / ')}</time></span>
            {' '.join(actions)}
            <details><summary>{both('Research question','研究问题')}{ic('more')}</summary>
            <div class="summary"><p>{localized(p)}</p>{detail}</div>
            </details>
          </div>
          <template class="bib">{esc(p['bib'])}</template>
        </div>
      </article>"""


publications = f"""
  <section id="papers" tabindex="-1">
    {heading('Publications <span class="amp">&amp;</span> Preprints','论文与预印本')}
    <div class="tools only-js">
      <div class="filters" role="group" {label('Filter by status','按状态筛选')}>
        <button type="button" data-type="all" aria-pressed="true">{both('All','全部')}</button>
        <button type="button" data-type="venue" aria-pressed="false">{both('Published &amp; accepted','已发表与录用')}</button>
        <button type="button" data-type="preprint" aria-pressed="false">{both('Preprints','预印本')}</button>
      </div>
      <div class="query-controls">
        <label class="year"><select id="year" {label('Filter by year','按年份筛选')}><option value="">All years</option>{''.join(f'<option>{y}</option>' for y in sorted(set(p["year"] for p in papers),reverse=True))}</select>{ic('more')}</label>
        <label class="search">{ic('search')}<input type="search" id="search" placeholder="Title, author, venue…" {label('Search papers','搜索论文')} autocomplete="off"></label>
      </div>
    </div>
    <div class="pub-info">
      <div class="pub-left"><span id="count" aria-live="polite" aria-atomic="true" class="only-js"></span><span>† {both('Equal contribution','共同贡献')}</span></div>
      <div class="pub-links">{ext(acl,'ACL Anthology'+ic('up'))}<a download="Yuanchang-Ye.bib" href="assets/publications.bib">{ic('download')}{both('All BibTeX','全部 BibTeX')}</a></div>
    </div>
    <div class="chosen" hidden><button type="button" id="clear-topic"><span></span>{ic('close')}</button></div>
    <div class="papers">{''.join(article(p) for p in papers)}
    </div>
    <div id="noresult" hidden>
      <p>{both('No papers match these filters.','没有符合这些条件的论文。')}</p>
      <button type="button" id="reset" class="btn">{both('Show all papers','显示全部论文')}</button>
    </div>
  </section>
"""


def education(row):
    faculty = {k: row["faculty"][k] + " · " + row["place"][k] for k in ("en", "zh")}
    return f"""<li><div class="when">{localized(row['date'])}</div>
         <h3>{localized(row['school'])}</h3><p>{localized(row['degree'])}</p>
         <p class="sub">{localized(faculty)}</p></li>"""


def honor(row):
    details = f'<p>{localized(row["event"])}</p>' if row.get("event") else ""
    cls = ' class="scholarship"' if "event" not in row else ""
    return f"""<li{cls}><div class="when">{esc(row['year'])}</div>
          <div><h3>{localized(row['title'])}</h3>{details}</div></li>"""


last = f"""
  <div class="duo background">
    <section id="education">
      {heading('Education','教育经历')}
      <ul class="education">{''.join(education(row) for row in profile['education'])}</ul>
    </section>
    <section id="honors">
      {heading('Honors &amp; Awards','荣誉与奖励')}
      <ul class="honors">{''.join(honor(row) for row in honors['individual'])}</ul>
      <details class="team">
        <summary>{ic('award')}{both('HealChat team awards','HealChat 团队奖项')}{ic('more')}</summary>
        <ul>{''.join('<li>'+localized(row)+'</li>' for row in honors['team'])}</ul>
      </details>
    </section>
  </div>
</main>
<footer>
  <div class="wrap foot">
    <div><span class="sig">Yuanchang Ye</span> <span>© {profile['cv']['date'][-4:]}</span></div>
    <a href="mailto:{email}">{ic('mail')}{email}</a>
    {ext(github,'GitHub <span>@'+esc(github_handle)+'</span>'+ic('up'),'github-link')}
    <a href="#about" class="to-top">{both('Back to top','回到顶部')}{ic('back')}</a>
  </div>
</footer>
<dialog id="overviewbox" aria-labelledby="overviewtitle">
  <div class="dialog-top"><h2 id="overviewtitle">{both('Research question','研究问题')}</h2><button type="button" id="close-art" {label('Close','关闭')}>{ic('close')}</button></div>
  <div class="big-art"></div>
  <h3 lang="en"></h3>
  <p class="art-note"></p>
  <a class="art-link" target="_blank" rel="noopener noreferrer">{both('Read paper','阅读论文')}{ic('up')}</a>
</dialog>
<dialog id="bibbox" aria-labelledby="bibheading">
  <div class="dialog-top"><h2 id="bibheading">BibTeX</h2><button type="button" id="exit" {label('Close','关闭')}>{ic('close')}</button></div>
  <pre tabindex="0"><code></code></pre>
  <div class="dialog-foot">
    <span id="copy-status" role="status"></span>
    <a id="savebib" class="btn small" download="citation.bib">{ic('download')}.bib</a>
    <button type="button" id="copybib" class="btn small">{ic('copy')}{both('Copy','复制')}</button>
  </div>
</dialog>
<div id="toast" role="status"></div>
</body>
</html>"""
save(SITE / "index.html", intro + overview + publications + last)
(SITE / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")
# All language variants and section links share one indexable document.
save(SITE / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml")
save(
    SITE / "sitemap.xml",
    f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{SITE_URL}</loc></url>
</urlset>""",
)
save(SITE / "assets" / "publications.bib", "\n\n".join(p["bib"] for p in papers))
(SITE / ".nojekyll").touch()
write_cv()
print("Rendered", len(papers), "works to", SITE)
