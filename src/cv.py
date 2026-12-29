"""The public, short academic CV uses the same bibliography as the site."""

from content import PREVIEW, profile, honors, email, orcid, review, inline
from records import papers, author_line, esc

cv = profile["cv"]


def work(p):
    info = esc(p["cv_label"])
    link = f'<a href="{esc(p["link"])}">{info}</a>'
    return f'<article><h3><a href="{esc(p.get("oa",p["link"]))}">{esc(p["title"])}</a></h3><p>{author_line(p)}. &nbsp;{link}</p></article>'


def entry(name, date, desc):
    return (
        f'<article><div class="row"><h3>{name}</h3><span>{date}</span></div><p>{desc}</p></article>'
    )


def university(row):
    degree = row["degree"]["en"] + ", " + row["faculty"]["en"]
    return entry(esc(row["school"]["en"]), esc(row["date"]["en"].replace("–", "-")), esc(degree))


def award(row):
    title = esc(row.get("cv_title", row["title"]["en"]))
    event = ", " + esc(row["event"]["en"]) if row.get("event") else ""
    return f'<div class="row"><p><strong>{title}</strong>{event}</p><span>{esc(row["year"])}</span></div>'


body = f"""
<header>
 <div class="row"><h1>Yuanchang Ye <span>叶原畅</span></h1><div class="date">Singapore &nbsp; / &nbsp; {esc(cv['date'])}</div></div>
 <div class="contact"><a href="mailto:{email}">{email}</a> &nbsp; · &nbsp; <a href="{orcid}">ORCID {orcid.rsplit('/',1)[-1]}</a> &nbsp; · &nbsp; <a href="{review}">OpenReview</a></div>
<p class="focus">{inline(cv['summary'])}</p>
</header>
<section>
  <h2>Education</h2>
  {''.join(university(row) for row in profile['education'])}
</section>
<section class="works">
  <div class="row"><h2>Publications and accepted papers</h2><span>† Equal contribution</span></div>
  {''.join(work(p) for p in papers if 'venue' in p)}
</section>
<section class="works">
  <h2>Preprints</h2>
  {''.join(work(p) for p in papers if 'venue' not in p)}
</section>
<section>
  <h2>Selected research projects</h2>
  {''.join(entry(esc(row['name']),esc(row['dates']),esc(row['description'])) for row in cv['projects'])}
</section>
<section class="honors">
  <h2>Honors and awards</h2>
  {''.join(award(row) for row in honors['individual'])}
</section>
<footer><strong>Technical skills</strong> &nbsp; {esc(cv['skills'])}</footer>
"""
css = """
@page {size:A4;margin:15mm 15mm}
@font-face{font-family:DM;src:url('../dist/assets/fonts/dmsans.woff2');font-weight:100 1000}
@font-face{font-family:Ma;src:url('../dist/assets/fonts/mashanzheng.woff2')}
*{box-sizing:border-box;padding:0;margin:0}
html{color:#1a3043;font:10pt/1.34 DM,Arial,sans-serif;letter-spacing:-.006em}
header{padding-bottom:9px;border-bottom:2px solid #19344c}
.row{display:flex;align-items:baseline;justify-content:space-between;gap:8px}
h1{color:#0e263d;font-size:25pt;font-weight:790;letter-spacing:-.04em;line-height:1.2}
h1 span{margin-left:7pt;font:16pt Ma;letter-spacing:1px}
.contact{margin-top:4px;font-weight:550;font-size:9.8pt}
a{color:#005f8c;text-decoration:none}
h3 a{color:#112a40}
.date,.row>span{color:#425b71;white-space:nowrap;font-size:9.1pt;font-weight:540}
.focus{margin-top:7px;line-height:1.4}
section{margin-top:15px}
h2{font:750 10.4pt/1.3 DM;letter-spacing:.069em;text-transform:uppercase;color:#00618a}
h3{font-weight:740;color:#10263b;font-size:10.65pt;line-height:1.27}
article{margin-top:8px;break-inside:avoid}
p{color:#294056;margin-top:1px}
strong{font-weight:760;color:#10293e}
.works article{margin-top:9px}
.works h3{font-size:10.55pt}
.works p{font-size:9.85pt}
.works p a{white-space:nowrap}
sup{font-size:7.2pt;line-height:0}
.honors .row{margin-top:3px}
footer{font-size:9.5pt;margin-top:14px;padding-top:8px;border-top:1px solid #b7c6d2}
"""
out = (
    '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Yuanchang Ye | Academic CV</title><style>'
    + css
    + "</style></head><body>"
    + body
    + "</body></html>"
)


def write_cv():
    (PREVIEW / "cv.html").write_text(out, encoding="utf-8")
