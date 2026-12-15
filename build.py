#!/usr/bin/env python3
"""Builds the static site from content/*.json and assets/. Run: python3 build.py"""
import html, json, os, re, struct

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = json.load(open(os.path.join(ROOT, "content/site.json"), encoding="utf-8"))
PROJECTS = json.load(open(os.path.join(ROOT, "content/projects.json"), encoding="utf-8"))
DOORS = json.load(open(os.path.join(ROOT, "content/doors.json"), encoding="utf-8"))
e = html.escape


def jpeg_size(path):
    with open(path, "rb") as f:
        data = f.read()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        m = data[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return 4, 5


def media(slug):
    """Images and videos of a project, in file-name order. NN.mp4 pairs with NN.jpg as its poster."""
    d = os.path.join(ROOT, "assets/work", slug)
    if not os.path.isdir(d):
        return []
    names = sorted(n for n in os.listdir(d) if re.match(r"^\d+.*\.jpg$", n))
    out = []
    for n in names:
        w, h = jpeg_size(os.path.join(d, n))
        video = n[:-4] + ".mp4"
        out.append({"src": f"/assets/work/{slug}/{n}", "w": w, "h": h,
                    "video": f"/assets/work/{slug}/{video}" if os.path.exists(os.path.join(d, video)) else None})
    return out


def figure(m, alt, cls=""):
    if m["video"]:
        inner = (f'<video muted loop playsinline preload="none" poster="{m["src"]}" '
                 f'width="{m["w"]}" height="{m["h"]}"><source src="{m["video"]}" type="video/mp4"></video>')
    else:
        inner = f'<img src="{m["src"]}" alt="{e(alt)}" width="{m["w"]}" height="{m["h"]}" loading="lazy">'
    return f'<figure class="{cls}">{inner}</figure>'


def cover(p):
    if p["slug"] == "bite-size-advent":
        return {"src": "/assets/doors/door-03.jpg", "w": 1080, "h": 1350, "video": "/assets/doors/door-03.mp4"}
    ms = media(p["slug"])
    return ms[0] if ms else None


def tile(p, big=False):
    c = cover(p)
    if c:
        pic = figure(c, p["title"], "tile-media")
    else:
        pic = f'<figure class="tile-media empty"><span>{e(p["client"])}</span></figure>'
    return (f'<a class="tile{" tile-big" if big else ""}" href="/work/{p["slug"]}/">{pic}'
            f'<p class="eyebrow">{e(p["client"])} · {e(p["year"])}</p><h3>{e(p["title"])}</h3></a>')


def page(title, body, path, desc=""):
    nav = "".join(f'<a href="{h}">{t}</a>' for h, t in (("/work/", "Work"), ("/about/", "About"), ("/contact/", "Contact")))
    mail = f'<a href="mailto:{SITE["email"]}">{SITE["email"]}</a>' if SITE["email"] else ""
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc or SITE['intro'])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500&display=swap">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<header class="top wrap"><a class="mark" href="/">{e(SITE['name'])}</a><nav>{nav}</nav></header>
<main>
{body}
</main>
<footer class="foot"><div class="wrap">
<p class="foot-line">Let's work together.</p>
<nav>{mail}<a href="{SITE['instagram']}">Instagram</a><a href="{SITE['linkedin']}">LinkedIn</a></nav>
</div></footer>
<script src="/assets/site.js" defer></script>
</body>
</html>
"""
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out) or ROOT, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)


def home():
    reel = "".join(
        f'<figure><video muted loop playsinline autoplay preload="metadata" poster="/assets/doors/door-{n:02d}.jpg" width="720" height="900">'
        f'<source src="/assets/doors/door-{n:02d}.mp4" type="video/mp4"></video></figure>' for n in (1, 3, 7, 10, 13))
    feat = [p for p in PROJECTS if p["slug"] in ("baby-le-bebe", "bite-size-advent", "sous-le-manteau", "cheribe", "for-the-boys")]
    tiles = "".join(tile(p, i == 0) for i, p in enumerate(feat))
    body = f"""<section class="hero wrap">
<p class="eyebrow">{e(SITE['roles'])}</p>
<h1>{e(SITE['statement'])}</h1>
<p class="lede">{e(SITE['intro'])}</p>
</section>
<section class="reel" aria-label="Bite Size Advent door animations">{reel}</section>
<section class="wrap block">
<div class="rule"><h2>Selected work</h2><a href="/work/">All work</a></div>
<div class="grid two">{tiles}</div>
</section>
<section class="wrap block about-teaser">
<p class="eyebrow">About</p>
<p class="big">{e(SITE['about'][0])}</p>
<p><a class="more" href="/about/">More about Remy</a></p>
</section>"""
    page(f"{SITE['name']} · Creative Director", body, "index.html")


def work():
    tiles = "".join(tile(p) for p in PROJECTS)
    page(f"Work · {SITE['name']}", f'<section class="wrap hero small"><h1>Work</h1></section>'
         f'<section class="wrap block"><div class="grid three">{tiles}</div></section>', "work/index.html")


def meta(p):
    dl = "".join(f"<li>{e(d)}</li>" for d in p["deliverables"])
    return (f'<section class="wrap meta"><div><p class="eyebrow">Client</p><p>{e(p["client"])}</p></div>'
            f'<div><p class="eyebrow">Year</p><p>{e(p["year"])}</p></div>'
            f'<div><p class="eyebrow">Role</p><p>{e(p["role"])}</p></div>'
            f'<div><p class="eyebrow">Deliverables</p><ul>{dl}</ul></div></section>')


def case(i, p):
    nxt = PROJECTS[(i + 1) % len(PROJECTS)]
    head = (f'<section class="wrap hero small"><p class="eyebrow"><a href="/work/">Work</a> / {e(p["client"])}</p>'
            f'<h1>{e(p["title"])}</h1><p class="lede">{e(p["summary"])}</p></section>')
    if p["slug"] == "bite-size-advent":
        cells = []
        for n, (day, name, place) in enumerate(DOORS, 1):
            v = os.path.exists(os.path.join(ROOT, f"assets/doors/door-{n:02d}.mp4"))
            m = {"src": f"/assets/doors/door-{n:02d}.jpg", "w": 1080, "h": 1350,
                 "video": f"/assets/doors/door-{n:02d}.mp4" if v else None}
            cells.append(f'<div class="door">{figure(m, f"{day}: {name}")}'
                         f'<p class="eyebrow">{e(day)}</p><p class="door-name">{e(name)}</p><p class="door-place">{e(place)}</p></div>')
        gallery = (f'<section class="wrap block"><div class="rule"><h2>The doors so far</h2>'
                   f'<span>Hover or tap a door to open it</span></div><div class="doors">{"".join(cells)}</div></section>')
    else:
        ms = media(p["slug"])
        gallery = ('<section class="wrap block"><div class="gallery">'
                   + "".join(figure(m, f'{p["title"]}, image {k}') for k, m in enumerate(ms, 1)) + "</div></section>") if ms else ""
    foot = (f'<section class="wrap block next"><a href="/work/{nxt["slug"]}/"><p class="eyebrow">Next project</p>'
            f'<p class="big">{e(nxt["title"])}</p></a></section>')
    page(f'{p["title"]} · {SITE["name"]}', head + meta(p) + gallery + foot, f'work/{p["slug"]}/index.html', p["summary"])


def about():
    paras = "".join(f"<p>{e(t)}</p>" for t in SITE["about"])
    exp = "".join(f'<div class="row"><p class="row-a">{e(a)}</p><p>{e(b)}</p></div>' for a, b in SITE["experience"])
    clients = "".join(f"<li>{e(c)}</li>" for c in dict.fromkeys(p["client"] for p in PROJECTS if p["client"] != "Various brands"))
    rec = "".join(f"<li>{e(r)}</li>" for r in SITE["recognition"])
    cap = "".join(f"<li>{e(c)}</li>" for c in SITE["capabilities"])
    body = f"""<section class="wrap hero small"><p class="eyebrow">{e(SITE['roles'])}</p><h1>About</h1></section>
<section class="wrap block prose">{paras}</section>
<section class="wrap block"><div class="rule"><h2>Experience</h2></div>{exp}</section>
<section class="wrap block cols">
<div><p class="eyebrow">Brands and clients</p><ul>{clients}</ul></div>
<div><p class="eyebrow">Recognition</p><ul>{rec}</ul></div>
<div><p class="eyebrow">Capabilities</p><ul>{cap}</ul></div>
</section>"""
    page(f"About · {SITE['name']}", body, "about/index.html")


def contact():
    mail = f'<p class="big"><a href="mailto:{SITE["email"]}">{SITE["email"]}</a></p>' if SITE["email"] else ""
    body = f"""<section class="wrap hero"><p class="eyebrow">Contact</p><h1>Let's work together.</h1>
<p class="lede">Open to creative director roles, freelance direction, and brand and campaign projects.</p>{mail}
<p class="links"><a href="{SITE['linkedin']}">LinkedIn</a><a href="{SITE['instagram']}">Instagram</a></p></section>"""
    page(f"Contact · {SITE['name']}", body, "contact/index.html")


if __name__ == "__main__":
    home(); work(); about(); contact()
    for i, p in enumerate(PROJECTS):
        case(i, p)
    print("built", 4 + len(PROJECTS), "pages")
