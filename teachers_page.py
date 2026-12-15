"""For teachers (Phase 16 C3, /teachers/ and /teachers/<course>/, tests/test_teachers_page.py): the Academy's courses by length, and for each course a printable
sheet: the lessons as they are on their pages (nothing rewritten), the quick checks with blank answers, and the answer key on its own page. No script. The
courses are not matched to any school standard and the page says so; nothing here claims one."""
import html

import academy_lessons as AL
import academy_pages as AP

SITE = "https://astroradar.io/"
e = html.escape
LETTERS = "ABCDEFG"

CSS = """
.tch-list{list-style:none;margin:0;padding:0}.tch-list li{padding:var(--s3) 0;border-top:1px solid var(--line)}.tch-list li:first-child{border-top:0}
.tch-list b{display:block;font-size:var(--t-l)}.tch-list span{color:var(--fg-2)}.tch-list .tch-go{display:flex;flex-wrap:wrap;gap:var(--s3);margin-top:var(--s2)}
.tch-key,.tch-quiz,.tch-lesson{margin:var(--s5) 0}.tch-q{margin:0 0 var(--s4)}.tch-q ol{list-style:none;margin:var(--s2) 0 0;padding:0}.tch-q li{padding:2px 0}
.tch-key ol{margin:0;padding-left:1.4em}.tch-key li{padding:2px 0}
@media print{.tch-key{break-before:page}.tch-quiz{break-before:page}.tch-lesson{break-inside:auto}.tch-q{break-inside:avoid}}
"""


def _courses():
    """(slug, title, blurb, lessons, minutes, code, level), shortest first"""
    cs = [(*c, *AP.META[c[0]]) for c in AP.courses()]
    return sorted(cs, key=lambda c: (c[4], c[1]))


def index(ctx, page):
    rows = "".join(
        f'<li><b>{e(t)}</b><span><span>{e(code)}</span> · <span>{e(level)}</span> · <span>{AP.lessons_n(len(ls))}</span> · <span>{m} min read</span></span><div class="tch-go">'
        f'<a href="/teachers/{e(s)}/">Printable sheet and answer key</a><a href="/academy/course/{e(s)}/">The course</a></div></li>'
        for s, t, _b, ls, m, code, level in _courses())
    body = ('<p class="sub">Free courses you can print. Each sheet has the lessons, the quick checks with blank answers and the answer key on its own page.</p>\n'
            '<h2>Courses, shortest first</h2>\n<ul class="tch-list">' + rows + "</ul>\n"
            '<h2>Share a course</h2><p>Every course has its own address, so you can send the one you want: open it and copy the address from your browser, or press Share on a lesson page. '
            "The address of this page is astroradar.io/teachers/ and a course page looks like astroradar.io/academy/course/launch/.</p>\n"
            '<h2>What these are not</h2><p>The courses are not matched to any school standard, and we do not say they meet one. They are short readings with a quick check, '
            "written in our own words from NASA, ESA and provider pages that each lesson lists with the day it was checked.</p>\n"
            '<p>Nothing here is saved or sent. Lesson progress and certificates stay in the learner\'s own browser. <a href="/academy/">Astro Academy</a></p>\n')
    return page("teachers", "For teachers", "Free space courses you can print: each course has a lesson sheet, the quick checks and an answer key. Not matched to any school standard.",
                body, ctx, here="academy")


def sheet(ts, ctx, page):
    slug, title, blurb, ls, mins, code, level = next(c for c in _courses() if c[0] == ts)
    lessons = []
    for l in ls:
        steps = "".join(f"<h3>{e(h)}</h3><p>{e(b)}</p>" for h, b, _ in l["steps"])
        src = "".join(f'<li><a href="{e(u)}" lang="en" target="_blank" rel="noopener">{e(t)}</a></li>' for t, u in l["sources"])
        lessons.append(f'<section class="tch-lesson"><h2>{e(l["title"])}</h2><p><em>{e(l["intro"])}</em></p>{steps}'
                       f'<details class="fold"><summary><h3>Sources, checked {e(AL.CHECKED)}</h3></summary><ul class="nl">{src}</ul></details></section>')
    quiz, key = [], []
    for l in ls:
        qs, ks = "", ""
        for n, (q, opts, right, why) in enumerate(l["quiz"], 1):
            qs += (f'<div class="tch-q"><p><b>{n}.</b> <span>{e(q)}</span></p><ol>' + "".join(f"<li><b>{LETTERS[i]}.</b> <span>{e(o)}</span></li>" for i, o in enumerate(opts)) + "</ol></div>")
            ks += f"<li><b>{LETTERS[right]}.</b> <span>{e(opts[right])}</span> <span>{e(why)}</span></li>"
        quiz.append(f'<h3>{e(l["title"])}</h3>{qs}')
        key.append(f'<h3>{e(l["title"])}</h3><ol>{ks}</ol>')
    body = (f'<p class="sub"><span>{e(code)}</span> · <span>{e(level)}</span> · <span>{AP.lessons_n(len(ls))}</span> · <span>{mins} min read</span>. <span>{e(blurb)}</span></p>\n'
            '<p class="muted">Print this page. The quick checks start on a new page and the answer key is on its own page after them. '
            'Not matched to any school standard. <a href="/teachers/">All courses</a></p>\n'
            + "".join(lessons) + '<section class="tch-quiz"><h2>Quick checks</h2><p>Circle one answer for each question.</p>' + "".join(quiz) + "</section>"
            + '<section class="tch-key"><h2>Answer key</h2>' + "".join(key) + "</section>\n")
    return page(f"teachers/{ts}", f"{title}: lesson sheet and answer key", f"A printable sheet for the course {title}: the lessons, the quick checks and the answer key. Not matched to any school standard.",
                body, ctx, here="academy")


def write_all(dist, ctx, page):
    urls = []
    (dist / "teachers").mkdir(parents=True, exist_ok=True)
    (dist / "teachers" / "index.html").write_text(index(ctx, page), encoding="utf-8")
    urls.append(SITE + "teachers/")
    for c in _courses():
        d = dist / "teachers" / c[0]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(sheet(c[0], ctx, page), encoding="utf-8")
        urls.append(SITE + f"teachers/{c[0]}/")
    return urls
