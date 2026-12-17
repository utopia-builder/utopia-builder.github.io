#!/usr/bin/env python3
"""Builds the static site from content/*.json and assets/. Run: python3 build.py"""
import html, json, os, re, struct

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = json.load(open(os.path.join(ROOT, "content/site.json"), encoding="utf-8"))
PROJECTS = [p for p in json.load(open(os.path.join(ROOT, "content/projects.json"), encoding="utf-8")) if not p.get("hidden")]
DOORS = json.load(open(os.path.join(ROOT, "content/doors.json"), encoding="utf-8"))
e = html.escape
NAV = (("/marks/", "Text and marks"), ("/web/", "Web and motion"), ("/work/", "360 case studies"), ("/about/", "About"), ("/contact/", "Contact"))


def jpeg_size(path):
    with open(path, "rb") as f:
        data = f.read()
    if path.endswith(".svg"):  # animated vector tiles: size comes from the width and height attributes
        m = re.search(rb'width="(\d+)" height="(\d+)"', data)
        return (int(m.group(1)), int(m.group(2))) if m else (8, 5)
    if data[:8] == b"\x89PNG\r\n\x1a\n":  # PNG, used for cut-outs with a transparent background
        return struct.unpack(">II", data[16:24])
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
    names = sorted(n for n in os.listdir(d) if re.match(r"^\d+.*\.(jpg|png|svg)$", n))
    out = []
    for n in names:
        w, h = jpeg_size(os.path.join(d, n))
        video = n[:-4] + ".mp4"
        has = lambda ext: os.path.exists(os.path.join(d, n[:-4] + ext))
        # NN.controls marks a film with a play bar and sound; NN.loop marks a silent loop that plays by itself
        out.append({"src": f"/assets/work/{slug}/{n}", "w": w, "h": h,
                    "video": f"/assets/work/{slug}/{video}" if has(".mp4") else None,
                    "controls": has(".controls"), "auto": has(".loop")})
    return out


def figure(m, alt, cls=""):
    if m["video"]:
        auto = 'preload="none" data-auto' if m.get("auto") else 'preload="none"'
        mode = 'controls playsinline preload="none"' if m.get("controls") else f'muted loop playsinline {auto}'
        inner = (f'<video {mode} poster="{m["src"]}" '
                 f'width="{m["w"]}" height="{m["h"]}"><source src="{m["video"]}" type="video/mp4"></video>')
    else:
        inner = f'<img src="{m["src"]}" alt="{e(alt)}" width="{m["w"]}" height="{m["h"]}" loading="lazy">'
    if m["src"].endswith(".png"):
        cls += " cut"
    return f'<figure class="{cls.strip()}">{inner}</figure>'


def cover(p):
    if p["slug"] == "bite-size-advent":
        return {"src": "/assets/doors/door-04.jpg", "w": 1080, "h": 1350, "video": "/assets/doors/door-04.mp4", "auto": True}
    c = os.path.join(ROOT, "assets/work", p["slug"], "cover.jpg")
    if os.path.exists(c):
        w, h = jpeg_size(c)
        return {"src": f'/assets/work/{p["slug"]}/cover.jpg', "w": w, "h": h, "video": None}
    ms = media(p["slug"])
    return ms[0] if ms else None


def tile(p, cls):
    c = cover(p)
    pic = figure(c, p["title"], "tile-media") if c else f'<figure class="tile-media empty"><span>{e(p["client"])}</span></figure>'
    return (f'<a class="tile {cls}" href="/work/{p["slug"]}/">{pic}'
            f'<p class="eyebrow">{e(p["client"])} · {e(p["year"])}</p><h3>{e(p["title"])}</h3></a>')


def section(label, content, cls=""):
    """The site's one layout pattern: a label in columns 1-4, content in columns 5-12."""
    return (f'<section class="wrap grid band {cls}"><div class="label">{label}</div>'
            f'<div class="content grid sub">{content}</div></section>')


import hashlib
ASSET_V = hashlib.md5((open(os.path.join(ROOT, "assets/site.css"), "rb").read() + open(os.path.join(ROOT, "assets/site.js"), "rb").read())).hexdigest()[:8]


def page(title, body, path, desc=""):
    nav = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV)
    mail = f'<a href="mailto:{SITE["email"]}">{SITE["email"]}</a>' if SITE["email"] else ""
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc or SITE['intro'])}">
<link rel="icon" href="/favicon.svg?v=1" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png?v=1" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=1">
<link rel="preconnect" href="https://use.typekit.net" crossorigin>
<link rel="preconnect" href="https://p.typekit.net" crossorigin>
<script>document.documentElement.classList.add('js')</script>
<link rel="stylesheet" href="https://use.typekit.net/tqj2knm.css">
<link rel="stylesheet" href="/assets/site.css?v={ASSET_V}">
</head>
<body>
<header class="top wrap grid"><a class="mark" href="/">{e(SITE['name'])}</a><nav>{nav}</nav></header>
<script>(function(){{var t=document.querySelector('.top');function m(){{var s=t.classList.contains('slim');t.classList.add('measuring');t.classList.remove('slim');document.documentElement.style.setProperty('--head',t.offsetHeight+'px');if(s)t.classList.add('slim');t.offsetHeight;t.classList.remove('measuring')}}m();window.__head=m}})()</script>
<main>
{body}
</main>
<footer class="foot wrap grid">
<p class="foot-line"><a class="foot-mail" href="mailto:{SITE['footer_email']}">{SITE['footer_email']}</a></p>
<nav>{mail}<a href="{SITE['instagram']}">Instagram</a><a href="{SITE['linkedin']}">LinkedIn</a></nav>
</footer>
<script src="/assets/site.js?v={ASSET_V}" defer></script>
</body>
</html>
"""
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out) or ROOT, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)


def hero(eyebrow, title, lede="", after=""):
    l = f'<p class="lede">{e(lede)}</p>' if lede else ""
    return f'<section class="wrap grid hero"><p class="eyebrow">{eyebrow}</p><h1>{e(title)}</h1>{l}{after}</section>'


def home():
    reel = "".join(
        f'<figure><video muted loop playsinline autoplay preload="metadata" poster="/assets/doors/door-{n:02d}.jpg" width="720" height="900">'
        f'<source src="/assets/doors/door-{n:02d}.mp4" type="video/mp4"></video></figure>' for n in (1, 3, 5, 7, 10, 13))
    # Selected work: Text and Marks, then Web and motion, then every case study (Remy, Dec 16)
    tiles = ('<a class="tile s4" href="/marks/"><figure class="tile-media plate-tile">'
             '<img src="/assets/marks/opc.svg" alt="OPC mark"></figure>'
             '<p class="eyebrow">Wordmarks · Lettering</p><h3>Text and marks</h3></a>'
             '<a class="tile s4" href="/web/"><figure class="tile-media">'
             '<video muted loop playsinline preload="none" data-auto poster="/assets/home/web-tile.jpg" width="720" height="490">'
             '<source src="/assets/home/web-tile.mp4" type="video/mp4"></video></figure>'
             '<p class="eyebrow">Sites · Animation · Film</p><h3>Web and motion</h3></a>'
             + "".join(tile(p, "s8 wide" if i == 0 else "s4") for i, p in enumerate(PROJECTS)))
    clients = "&nbsp;| ".join(e(c.upper()).replace(" ", "&nbsp;") for c in SITE.get("previous_clients", []))
    drop = (f'<div class="clients"><p class="clients-in">Previously '
            f'<span class="clients-names">{clients}</span></p></div>') if clients else ""
    body = (hero(e(SITE["roles"]).replace(" · ", "&nbsp;· "), SITE["statement"], SITE["intro"], drop)
            + f'<section class="wrap grid reel" aria-label="Bite Size Advent door animations">{reel}</section>'
            + section('<h2>Selected work</h2><p><a class="more" href="/work/">All case studies</a></p>', tiles)
            + section('<h2>About</h2>', f'<p class="prose s8">{e(SITE["about"][0])}</p>'
                      f'<p class="s8"><a class="more" href="/about/">More about Remy</a></p>'))
    page(f"{SITE['name']} · Creative Director", body, "index.html")


def work():
    tiles = "".join(tile(p, "s4") for p in PROJECTS)
    page(f"360 case studies · {SITE['name']}", hero("Selected projects", "360 case studies")
         + f'<section class="wrap grid band index">{tiles}</section>', "work/index.html")


def meta(p):
    dl = "".join(f"<li>{e(d)}</li>" for d in p["deliverables"])
    return (f'<dl class="meta"><div><dt class="eyebrow">Client</dt><dd>{e(p["client"])}</dd></div>'
            f'<div><dt class="eyebrow">Year</dt><dd>{e(p["year"])}</dd></div>'
            + (f'<div><dt class="eyebrow">Role</dt><dd>{e(p["role"])}</dd></div>' if p.get("role") else '')
            + f'<div><dt class="eyebrow">Deliverables</dt><dd><ul>{dl}</ul></dd></div></dl>')


def fan(p):
    """Brand-guide pages fanned out; a page comes forward on hover, focus or tap."""
    d = os.path.join(ROOT, "assets/work", p["slug"], "fan")
    if not os.path.isdir(d):
        return ""
    fs = sorted(x for x in os.listdir(d) if x.endswith(".jpg"))
    pages = []
    for k, x in enumerate(fs):
        w, h = jpeg_size(os.path.join(d, x))
        pages.append(f'<button type="button" class="fan-page" style="--i:{k}" aria-label="{e(p["client"])}, page {k + 1} of {len(fs)}">'
                     f'<img src="/assets/work/{p["slug"]}/fan/{x}" alt="" width="{w}" height="{h}" loading="lazy"></button>')
    lab = os.path.join(d, "label.txt")
    note = open(lab).read().strip() if os.path.exists(lab) else "Brand guide · select a page to bring it forward"
    w0, h0 = jpeg_size(os.path.join(d, fs[0]))
    land = " land" if w0 > h0 else ""  # landscape cards, such as the tarot series
    return (f'<div class="fan-block s8"><div class="fan{land}" style="--n:{len(fs)}">{"".join(pages)}</div>'
            f'<p class="eyebrow fan-note">{e(note)}</p></div>')


def book(p):
    """A small printed publication as a two-page spread; select a page to turn it."""
    d = os.path.join(ROOT, "assets/work", p["slug"], "book")
    if not os.path.isdir(d):
        return ""
    fs = sorted(x for x in os.listdir(d) if x.endswith(".jpg"))
    w, h = jpeg_size(os.path.join(d, fs[0]))
    lab = os.path.join(d, "label.txt")
    note = open(lab).read().strip() if os.path.exists(lab) else "Publication · select a page to turn it"
    srcs = json.dumps([f"/assets/work/{p['slug']}/book/{x}" for x in fs])
    return (f'<div class="book-block s8"><div class="book" style="--pr:{w}/{h}" data-pages=\'{srcs}\' tabindex="0" '
            f'role="group" aria-label="{e(p["client"])} publication, {len(fs)} pages">'
            f'<div class="book-stage"><img class="pg L" alt=""><img class="pg R" alt="">'
            f'<button type="button" class="book-hint" aria-label="Open the publication">'
            f'<span class="book-hint-in"><svg viewBox="0 0 120 24" aria-hidden="true"><path d="M120 12H4M14 2L3 12l11 10" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'
            f'<span class="eyebrow">Open me</span></span></button></div>'
            f'<button type="button" class="book-btn prev" aria-label="Previous pages">‹</button>'
            f'<button type="button" class="book-btn next" aria-label="Next pages">›</button></div>'
            f'<p class="eyebrow fan-note">{e(note)}</p></div>')


def laptop_view(d, base, label, url, kind):
    """A slowly scrolling page capture inside a laptop, on a tinted panel."""
    w, h = jpeg_size(os.path.join(d, "home.jpg" if kind == "Website" else "pdp.jpg"))
    name = "home.jpg" if kind == "Website" else "pdp.jpg"
    view = (f'<div class="scroll-view"><img src="{base}{name}" alt="{e(label + " " + kind.lower())}" width="{w}" height="{h}" loading="lazy" '
            f'style="--d:{max(18, round(h / w * 9))}s"></div>')
    return (f'<div class="site s8"><div class="laptop-panel"><div class="laptop"><div class="laptop-lid">'
            f'<div class="site-bar"><i></i><i></i><i></i><span>{e(label)}</span></div>'
            f'{view}</div><div class="laptop-base"></div></div></div>'
            f'<p class="eyebrow fan-note">{kind} · <a href="{e(url)}" rel="noopener">{e(label)} ↗</a></p></div>')


def site_block(p):
    """Website captures: the home page scrolling slowly in a browser frame, then two phone screens."""
    d = os.path.join(ROOT, "assets/work", p["slug"], "site")
    if not os.path.isdir(d):
        return []
    info = json.load(open(os.path.join(d, "site.json")))
    base = f'/assets/work/{p["slug"]}/site/'

    def scroller(name, alt):
        w, h = jpeg_size(os.path.join(d, name))
        return (f'<div class="scroll-view"><img src="{base}{name}" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy" '
                f'style="--d:{max(18, round(h / w * 9))}s"></div>')

    out = []

    def laptop(name, kind, url):
        return (f'<div class="site s8"><div class="laptop-panel"><div class="laptop"><div class="laptop-lid">'
                f'<div class="site-bar"><i></i><i></i><i></i><span>{e(info["label"])}</span></div>'
                f'{scroller(name, info["label"] + " " + kind.lower())}</div><div class="laptop-base"></div></div></div>'
                f'<p class="eyebrow fan-note">{kind} · <a href="{e(url)}" rel="noopener">{e(info["label"])} ↗</a></p></div>')

    if os.path.exists(os.path.join(d, "home.jpg")):
        out.append(laptop("home.jpg", "Website", info["url"]))
    if os.path.exists(os.path.join(d, "pdp.jpg")):
        out.append(laptop("pdp.jpg", "Product page", info.get("pdp_url", info["url"])))
    # brand elements pulled out of the site, on flat grounds: wide ones full width, the rest in pairs
    for f in sorted(f for f in os.listdir(d) if re.match(r"el-.*\.(jpg|png|svg)$", f)):
        w, h = jpeg_size(os.path.join(d, f))
        out.append(figure({"src": base + f, "w": w, "h": h, "video": None}, info["label"] + " brand element",
                          "s8 wide" if w / h > 1.15 else "s4 tall"))
    phones = sorted((f for f in os.listdir(d) if re.match(r"mobile-[a-z]+\.jpg$", f)), key=lambda f: (f != "mobile-home.jpg", f))
    if phones and info.get("phones"):  # phone mockups are kept but switched off in site.json
        out.append('<div class="site-phones s8"><div class="phone-row">'
                   + "".join(f'<div class="phone"><i></i><div class="phone-screen" style="background:{e(info.get("phone_bg", "#fff"))}">{scroller(f, info["label"] + " on a phone")}</div></div>' for f in phones)
                   + f'</div><p class="eyebrow fan-note">Mobile · {e(info["label"])}</p></div>')
    mails = sorted(f for f in os.listdir(d) if re.match(r"email-\d+\.jpg$", f))
    if mails:
        out.append('<div class="site-email s8"><div class="email-row">'
                   + "".join(scroller(f, p["client"] + " email") for f in mails)
                   + f'</div><p class="eyebrow fan-note">Email design · {e(p["client"])}</p></div>')
    return out


def case(i, p):
    nxt = PROJECTS[(i + 1) % len(PROJECTS)]
    head = hero(f'<a href="/work/">360 case studies</a> / {e(p["client"])}', p["title"])
    if p["slug"] == "bite-size-advent":
        cells = []
        for n, (day, name, place) in enumerate(DOORS, 1):
            v = os.path.exists(os.path.join(ROOT, f"assets/doors/door-{n:02d}.mp4"))
            m = {"src": f"/assets/doors/door-{n:02d}.jpg", "w": 1080, "h": 1350,
                 "video": f"/assets/doors/door-{n:02d}.mp4" if v else None}
            cells.append(f'<div class="door s2">{figure(m, f"{day}: {name}")}'
                         f'<p class="eyebrow">{e(day)}</p><p class="door-name">{e(name)}</p><p class="door-place">{e(place)}</p></div>')
        gallery = "".join(cells)
    else:
        # two kinds only: verticals cropped to 4:5 in pairs, horizontals full width at natural height
        ms = media(p["slug"])
        hs = [m for m in ms if m["w"] / m["h"] > 1.15]
        vs = [m for m in ms if m["w"] / m["h"] <= 1.15]
        seq = []
        order_file = os.path.join(ROOT, "assets/work", p["slug"], "order.txt")
        fan_at = None
        if os.path.exists(order_file):  # a hand-set running order: file names, and "fan" where the guide goes
            by = {m["src"].rsplit("/", 1)[1]: m for m in ms}
            for line in open(order_file).read().split():
                if line == "fan":
                    fan_at = len(seq)
                elif line in by:
                    m = by[line]
                    seq.append((m, "s8 wide" if m["w"] / m["h"] > 1.15 else "s4 tall"))
            used = {id(m) for m, c in seq}  # anything not named in the file follows, in the usual rhythm
            hs = [m for m in hs if id(m) not in used]
            vs = [m for m in vs if id(m) not in used]
        while hs or vs:
            if hs:
                seq.append((hs.pop(0), "s8 wide"))
            for _ in range(2):
                if vs:
                    seq.append((vs.pop(0), "s4 tall"))
        parts = [figure(m, f'{p["title"]}, image {k}', c) for k, (m, c) in enumerate(seq, 1)]
        f = fan(p)
        if f:  # after the opening image group, so the guide sits high on the page
            at = fan_at if fan_at is not None else next((k for k, (m, c) in enumerate(seq) if k and "wide" in c), len(parts))
            parts.insert(at, f)
        bk = book(p)
        if bk:  # the publication follows the brand guide, a few rows further down
            at = (parts.index(f) + 4) if f else min(4, len(parts))
            parts.insert(min(at, len(parts)), bk)
        sb = site_block(p)
        if sb:  # the website sits straight after the brand guide, or after the opening images
            at = 0 if json.load(open(os.path.join(ROOT, "assets/work", p["slug"], "site/site.json"))).get("lead") else (parts.index(f) + 1) if f else min(3, len(parts))
            parts[at:at] = sb
        gallery = "".join(parts)
    body = ('<div class="scroll-cue" aria-hidden="true"><i></i></div>'
            + head + section(meta(p), f'<p class="prose s8">{e(p["summary"])}</p>', "intro")
            + section("", gallery, "gallery")
            + section('<p class="eyebrow">Next project</p>',
                      f'<p class="big s8"><a class="next" href="/work/{nxt["slug"]}/">{e(nxt["title"])}</a></p>'))
    page(f'{p["title"]} · {SITE["name"]}', body, f'work/{p["slug"]}/index.html', p["summary"])


def marks():
    """Text and Marks: one entry per row, black marks floated on the page ground, caption at left."""
    rows = []
    for m in json.load(open(os.path.join(ROOT, "content/marks.json"), encoding="utf-8")):
        cells = []
        pair = len(m["marks"]) > 1
        for name, pct in m["marks"]:
            svg = open(os.path.join(ROOT, "assets/marks", name + ".svg")).read()
            vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
            img = (f'<img src="/assets/marks/{name}.svg" alt="{e(m["title"])}" width="{round(vb[2])}" height="{round(vb[3])}" '
                   f'style="--h:{pct}%">')
            cells.append(f'<div class="plate {"s4" if pair else "s8 one"}">{img}</div>')
        label = f'<h2>{e(m["title"])}</h2><p>{e(m["client"])}</p><p class="mutep">{e(m["what"])}</p>'
        rows.append(section(label, "".join(cells), "markrow"))
    page(f"Text and marks · {SITE['name']}", hero("Lettering, logos and marks", "Text and marks") + "".join(rows), "marks/index.html")


def web():
    """Web and motion: sites in laptops, then door animations and a film."""
    W = json.load(open(os.path.join(ROOT, "content/web.json"), encoding="utf-8"))
    rows = []
    for st in W["sites"]:
        d = os.path.join(ROOT, st["dir"])
        base = "/" + st["dir"].strip("/") + "/"
        if os.path.exists(os.path.join(d, "screen.mp4")):  # the screen recording, once it is in
            poster = f' poster="{base}screen.jpg"' if os.path.exists(os.path.join(d, "screen.jpg")) else ""
            screen = (f'<div class="scroll-view"><video muted loop playsinline preload="none" data-auto{poster}>'
                      f'<source src="{base}screen.mp4" type="video/mp4"></video></div>')
        else:
            screen = f'<div class="scroll-view screen-todo"><p>Screen recording to come</p><p>{e(st["label"])}</p></div>'
        link = f' · <a href="{e(st["url"])}" rel="noopener">{e(st["label"])} ↗</a>' if st.get("url") else f' · {e(st["label"])}'
        view = (f'<div class="site s8"><div class="laptop-panel"><div class="laptop"><div class="laptop-lid">'
                f'<div class="site-bar"><i></i><i></i><i></i><span>{e(st["label"])}</span></div>{screen}</div>'
                f'<div class="laptop-base"></div></div></div><p class="eyebrow fan-note">{e(st["kind"])}{link}</p></div>')
        more = f'<p><a class="more" href="/work/{st["case"]}/">Case study</a></p>' if st.get("case") else ""
        rows.append(section(f'<h2>{e(st["name"])}</h2><p>{e(st["what"])}</p>{more}', view, "webrow"))
    mo = W["motion"]
    cells = []
    for n in mo["doors"]:
        day, name, place = DOORS[n - 1]
        m = {"src": f"/assets/doors/door-{n:02d}.jpg", "w": 1080, "h": 1350, "video": f"/assets/doors/door-{n:02d}.mp4", "auto": True}
        cells.append(f'<div class="mdoor">{figure(m, f"{day}: {name}")}<p class="eyebrow">{e(day)}</p><p class="door-name">{e(name)}</p></div>')
    rows.append(section('<h2>The 24 Doors Of Christmas</h2><p>Love Adorned</p><p class="mutep">Door animations</p>'
                        '<p><a class="more" href="/work/bite-size-advent/">Case study</a></p>',
                        f'<div class="motion-doors s8">{"".join(cells)}</div>', "webrow"))
    for f in mo.get("films", [mo["film"]] if "film" in mo else []):
        film = figure({"src": f["src"], "w": f["w"], "h": f["h"], "video": f["video"], "controls": True}, f["what"], "s8 wide")
        more = f'<p><a class="more" href="/work/{f["case"]}/">Case study</a></p>' if f.get("case") and any(p["slug"] == f["case"] for p in PROJECTS) else ""
        rows.append(section(f'<h2>{e(f["name"])}</h2><p>{e(f["what"])}</p>{more}',
                            film, "webrow"))
    page(f"Web and motion · {SITE['name']}", hero("Sites, animation and film", "Web and motion") + "".join(rows), "web/index.html")


def about():
    paras = f'<p class="prose s8">{e(SITE["about"][0])}</p>' + "".join(f'<p class="prose s6">{e(t)}</p>' for t in SITE["about"][1:])
    exp = "".join(f'<div class="row s8 grid sub"><p class="row-a">{e(a)}</p><p class="row-b">{e(b)}</p></div>' for a, b in SITE["experience"])
    li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    clients = li(dict.fromkeys(p["client"] for p in PROJECTS if p["client"] != "Various brands"))
    body = (hero(e(SITE["roles"]).replace(" · ", "&nbsp;· "), "About") + section("<h2>Remy Holwick</h2>", paras, "intro")
            + section("<h2>Experience</h2>", exp)
            + section("<h2>Brands and clients</h2>", f'<ul class="list s4">{clients}</ul>')
            + section("<h2>Recognition</h2>", f'<ul class="list s8">{li(SITE["recognition"])}</ul>')
            + section("<h2>Capabilities</h2>", f'<ul class="list s4">{li(SITE["capabilities"])}</ul>'))
    page(f"About · {SITE['name']}", body, "about/index.html")


def contact():
    mail = f'<p class="big s8"><a class="next" href="mailto:{SITE["email"]}">{SITE["email"]}</a></p>' if SITE["email"] else ""
    links = f'<p class="s8 links"><a class="more" href="{SITE["linkedin"]}">LinkedIn</a><a class="more" href="{SITE["instagram"]}">Instagram</a></p>'
    body = (hero("Contact", "Let's work together.")
            + section("<h2>Get in touch</h2>", '<p class="prose s8">Open to creative director roles, freelance direction, and brand and campaign projects.</p>' + mail + links, "intro"))
    page(f"Contact · {SITE['name']}", body, "contact/index.html")


if __name__ == "__main__":
    home(); work(); marks(); web(); about(); contact()
    for i, p in enumerate(PROJECTS):
        case(i, p)
    print("built", 6 + len(PROJECTS), "pages")
