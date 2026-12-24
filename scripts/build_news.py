#!/usr/bin/env python3
"""Build YR Watches news pages. Usage: build_news.py TPLDIR STORIESDIR OUTDIR
STORIESDIR holds *.json story specs. Writes news/<slug>.html, ar/news/<slug>.html,
news/index.html, ar/news/index.html, content/news.json, sitemap additions list."""
import json, re, sys, glob, os, html
tpl, sd, out = sys.argv[1:4]
E = html.escape
AR_M = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
EN_M = ["January","February","March","April","May","June","July","August","September","October","November","December"]
def dates(d, lang):
    y, m, dd = map(int, d.split("-"))
    return f"{dd} {AR_M[m-1]} {y}" if lang == "ar" else f"{EN_M[m-1]} {dd}, {y}"
def parts(path):
    s = open(path, encoding="utf-8").read()
    styles = "\n".join(x for x in re.findall(r"<style>.*?</style>", s, re.S) if ".article h2.sec" not in x)
    banner = re.search(r'<div class="banner".*?</div>', s, re.S).group(0)
    header = re.search(r"<header>.*?</header>", s, re.S).group(0)
    footer = re.search(r"<footer>.*?</footer>", s, re.S).group(0)
    tail = s[s.index("</footer>") + 9:].replace("querySelectorAll('#yt,a[href*=\"youtube.com\"]')", "querySelectorAll('#yt,nav a[href=\"https://www.youtube.com/@YRwatches\"]')")
    fonts = re.search(r'<link rel="preconnect".*?rel="stylesheet">', s, re.S).group(0)
    consent = re.search(r"<script>window\.dataLayer.*?</script>\s*<script async.*?</script>\s*<script>gtag\('js'.*?</script>", s, re.S).group(0)
    return dict(styles=styles, banner=banner, header=header, footer=footer, tail=tail, fonts=fonts, consent=consent)
P = {"en": parts(f"{tpl}/en.html"), "ar": parts(f"{tpl}/ar.html")}
EXTRA_CSS = """<style>
.article h2.sec{font-family:Cairo,serif;font-size:24px;color:var(--gold2);text-align:start;margin:40px 0 14px;letter-spacing:0}.article h2.sec::after{display:none}.article ul,.article ol{padding-inline-start:22px;margin-bottom:18px;color:#c9c2b2;font-size:15px}.article li{margin-bottom:8px}.article p{color:#c9c2b2;margin-bottom:14px}.article a{text-decoration:underline}.article ul.src{font-size:13px}.article p.lede{margin-bottom:30px}
html[lang=en] .article h2.sec{font-family:'Cormorant Garamond',Georgia,serif;letter-spacing:.04em;font-size:28px}
.nitem{display:block;border:1px solid #2a2418;background:#0f0e0b;padding:26px 26px 22px;margin-bottom:18px;transition:.3s}
.nitem:hover{border-color:var(--gold)}
.nitem small{color:var(--gold);letter-spacing:.2em;font-size:11px;text-transform:uppercase}
.nitem h3{font-family:'Cormorant Garamond',Georgia,serif;font-weight:600;font-size:24px;margin:8px 0 6px;color:var(--ink)}
.nitem p{color:#c9c2b2;font-size:14px;margin:0 0 6px}.nitem .d{color:var(--mut);font-size:12px}
html[dir=rtl] .nitem small{letter-spacing:0}html[dir=rtl] .nitem h3{font-family:Cairo,serif}
.ncard{border:1px solid #2a2418;background:radial-gradient(circle at 50% 0,#1c1608 0,#0f0e0b 70%);padding:46px 28px;text-align:center;margin:0 0 34px}
.ncard .b{font-family:'Cormorant Garamond',Georgia,serif;font-size:clamp(34px,6vw,56px);color:var(--gold2);letter-spacing:.14em;text-transform:uppercase;line-height:1.1}
.ncard .c{margin-top:12px;color:var(--mut);font-size:12px;letter-spacing:.3em;text-transform:uppercase}
html[dir=rtl] .ncard .b,html[dir=rtl] .ncard .c{font-family:Cairo,serif;letter-spacing:0;text-transform:none}
.facts{width:100%;border-collapse:collapse;margin:8px 0 22px;font-size:14px}.facts td{border-bottom:1px solid #1d1a14;padding:9px 6px;color:#c9c2b2;vertical-align:top}.facts td:first-child{color:var(--gold2);white-space:nowrap;width:34%}
.vid{text-align:center;margin:18px 0 26px}.disc{color:var(--mut);font-size:12px;margin-top:30px;padding-top:18px;border-top:1px solid #1d1a14}
.ytfacade{display:block;position:relative;margin:18px 0 14px;border:1px solid #2a2418}.ytfacade img{width:100%;height:auto;display:block}.ytfacade .play{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:76px;height:54px;border-radius:14px;background:rgba(196,48,43,.94);color:#fff;font-size:26px;line-height:54px;text-align:center}.btn.sub{background:#c4302b;border-color:#c4302b;color:#fff}.shorts-links{display:flex;gap:12px;flex-wrap:wrap;justify-content:center;margin:0 0 26px}.shorts-links a{border:1px solid #2a2418;padding:10px 16px;font-size:14px;text-decoration:none}.shorts-links a:hover{border-color:var(--gold);color:var(--gold2)}
.card img{width:calc(100% + 56px);max-width:none;margin:-34px -28px 20px;aspect-ratio:16/9;object-fit:cover;display:block}
.filterbar{margin:0 0 30px;text-align:center}.filterbar input,.filterbar select{background:#0f0e0b;border:1px solid #2a2418;color:var(--ink);padding:12px 16px;font-size:15px;font-family:inherit;margin:0 4px 12px;max-width:100%}.filterbar input{width:min(420px,90%)}.filterbar input:focus,.filterbar select:focus{border-color:var(--gold);outline:none}
.chips{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin-bottom:14px}.chip{background:none;border:1px solid #2a2418;color:#c9c2b2;padding:8px 16px;font-size:13px;cursor:pointer;font-family:inherit}.chip:hover{border-color:var(--gold);color:var(--gold2)}.chip.on{background:var(--gold);border-color:var(--gold);color:#0a0a0a;font-weight:700}
.nitem.hide{display:none}.nores{color:var(--mut);text-align:center;padding:30px 0}.fcount{color:var(--mut);font-size:13px}
.share{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin:34px 0 8px}.share a,.share button{border:1px solid #2a2418;background:none;color:#c9c2b2;padding:10px 18px;font-size:14px;cursor:pointer;font-family:inherit;text-decoration:none}.share a:hover,.share button:hover{border-color:var(--gold);color:var(--gold2)}
.related{margin-top:44px}.relgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:18px}.relgrid .nitem{margin:0}
</style>"""
L = {
 "en": dict(lang="en", dir="ltr", dc="Latest news", eyebrow="News · Watches", sec_facts="Key facts", watch="Watch the YR video on YouTube", sec_src="Sources",
   back="&larr; All news", hub="News", idx_title="Watch News | Your Reference | YR Watches", idx_desc="Daily watch news in English and Arabic: new releases, industry figures and what they mean. Sources cited on every story.",
   idx_h="Watch News", idx_p="New releases, industry numbers and the stories behind them. Short, sourced summaries in our own words.",
   disc="Our own summary of the cited sources, written in our own words. Informational only, not investment advice. No manufacturer or publisher photos are used. Check the linked sources for full details and images.",
   home="/", hubp="/news/", revp="/reviews/", rev="Reviews", related="Related articles", share="Share", copy="Copy link", copied="Copied!", sub="Subscribe on YouTube", search_ph="Search by title or brand…", all="All", nores="No articles match your search.", other="ar", site="Your Reference | YR Watches", nav_other="العربية"),
 "ar": dict(lang="ar", dir="rtl", dc="آخر الأخبار", eyebrow="أخبار · ساعات", sec_facts="أهم المعلومات", watch="شاهد فيديو YR على يوتيوب", sec_src="المصادر",
   back="&rarr; كل الأخبار", hub="الأخبار", idx_title="أخبار الساعات | يور ريفرنس", idx_desc="أخبار يومية عن الساعات بالعربية والإنجليزية: إصدارات جديدة، أرقام السوق ومعناها. المصادر مذكورة في كل خبر.",
   idx_h="أخبار الساعات", idx_p="إصدارات جديدة وأرقام الصناعة والقصة وراءها. ملخصات قصيرة بالمصادر وبصياغتنا.",
   disc="هذا ملخص بصياغتنا لما ورد في المصادر المذكورة. محتوى معلوماتي وليس نصيحة استثمار. لا نستخدم صور الشركات أو المواقع. راجع المصادر للتفاصيل الكاملة والصور.",
   home="/ar/", hubp="/ar/news/", revp="/ar/reviews/", rev="مراجعات", related="مقالات ذات صلة", share="شارك", copy="نسخ الرابط", copied="تم النسخ!", sub="اشترك على يوتيوب", search_ph="ابحث بالعنوان أو الماركة…", all="الكل", nores="لا توجد مقالات مطابقة لبحثك.", other="en", site="يور ريفرنس | YR Watches", nav_other="English"),
}
def url(lang, slug=None):
    base = "https://yrwatches.com" + ("/ar" if lang == "ar" else "") + "/news/"
    return base + (slug + ".html" if slug else "")
def page(lang, title, desc, canon, alt_en, alt_ar, body, ld=None):
    l, p = L[lang], P[lang]
    hdr = p["header"]
    hdr = re.sub(r'<a class="h" href="[^"]*#watches">[^<]*</a>', f'<a class="h" href="{l["hubp"]}">{l["hub"]}</a>', hdr)
    hdr = re.sub(r'<a class="h" href="[^"]*#about">', f'<a class="h" href="{'/ar/about/' if lang=='ar' else '/about/'}">', hdr)
    if l["revp"] not in hdr:
        hdr = re.sub(r'(<a class="h" href="' + re.escape(l["hubp"]) + r'">[^<]*</a>)', r'\1' + f'<a class="h" href="{l["revp"]}">{l["rev"]}</a>', hdr, count=1)
    oth = L[l["other"]]
    hdr = re.sub(r'<a class="lang"[^>]*>[^<]*</a>', f'<a class="lang" href="{alt_ar if lang=="en" else alt_en}" hreflang="{l["other"]}">{l["nav_other"]}</a>', hdr)
    hdr = hdr.replace('<a class="mark markimg" href="/ar/"', '<a class="mark markimg" href="'+l['home']+'"').replace('<a class="mark markimg" href="/"', '<a class="mark markimg" href="'+l['home']+'"')
    locale = "ar_AR" if lang == "ar" else "en_US"
    ldj = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    hl = f'<link rel="alternate" hreflang="en" href="{alt_en}"><link rel="alternate" hreflang="ar" href="{alt_ar}">' if alt_en and alt_ar else ""
    return f'''<!doctype html>
<html lang="{lang}" dir="{l["dir"]}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#0a0a0a">
<link rel="canonical" href="{canon}">
{hl}
<meta property="og:type" content="article"><meta property="og:site_name" content="{E(l["site"])}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canon}">
<meta property="og:locale" content="{locale}">
<meta property="og:image" content="https://yrwatches.com/assets/17-og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://yrwatches.com/assets/17-og.png">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/14-favicon-32.png">
<link rel="icon" type="image/png" sizes="512x512" href="/assets/15-icon-512.png">
<link rel="apple-touch-icon" href="/assets/16-apple-touch-icon.png">
{p["fonts"]}
{p["consent"]}
{ldj}
{p["styles"]}
{EXTRA_CSS}
</head><body>
{p["banner"]}
{hdr}
<main>{body}</main>
{p["footer"]}{p["tail"]}'''
def related_html(s, lang):
    l = L[lang]
    pool = [x for x in stories if x["slug"] != s["slug"]]
    same = [x for x in pool if x["brand"]["en"] == s["brand"]["en"] or x["cat"]["en"] == s["cat"]["en"]]
    rel = (same + [x for x in pool if x not in same])[:3]
    cards = "".join(f'<a class="nitem" href="{("/ar" if lang=="ar" else "")}/news/{x["slug"]}.html"><small>{E(x["brand"][lang])} &middot; {E(x["cat"][lang])}</small><h3>{E(x[lang]["title"])}</h3><span class="d">{dates(x["date"], lang)}</span></a>' for x in rel)
    u = url(lang, s["slug"]); t = s[lang]["title"]
    from urllib.parse import quote
    qu, qt = quote(u, safe=""), quote(t, safe="")
    share = (f'<div class="share" aria-label="{l["share"]}">'
      f'<a href="https://wa.me/?text={qt}%20{qu}" rel="noopener" target="_blank">WhatsApp</a>'
      f'<a href="https://twitter.com/intent/tweet?text={qt}&url={qu}" rel="noopener" target="_blank">X</a>'
      f'<a href="https://www.facebook.com/sharer/sharer.php?u={qu}" rel="noopener" target="_blank">Facebook</a>'
      f'<button type="button" onclick="navigator.clipboard&&navigator.clipboard.writeText(\'{u}\').then(()=>this.textContent=\'{l["copied"]}\')">{l["copy"]}</button></div>')
    sub = f'<p class="vid"><a class="btn sub" href="https://www.youtube.com/@YRwatches?sub_confirmation=1" rel="noopener" target="_blank">{l["sub"]}</a></p>'
    return f'{share}{sub}<section class="related"><h2 class="sec">{l["related"]}</h2><div class="relgrid">{cards}</div></section>'
stories = []
for f in sorted(glob.glob(f"{sd}/*.json")):
    stories.append(json.load(open(f, encoding="utf-8")))
stories.sort(key=lambda s: (s["date"], s.get("order", 0)), reverse=True)
os.makedirs(f"{out}/news", exist_ok=True); os.makedirs(f"{out}/ar/news", exist_ok=True); os.makedirs(f"{out}/content", exist_ok=True)
for s in stories:
    for lang in ("en", "ar"):
        l, t = L[lang], s[lang]
        facts = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td></tr>" for a, b in t.get("facts", []))
        facts = f'<h2 class="sec">{l["sec_facts"]}</h2><table class="facts">{facts}</table>' if facts else ""
        paras = "".join(f"<p>{E(x)}</p>" if not x.startswith("##") else f'<h2 class="sec">{E(x[2:].strip())}</h2>' for x in t["body"])
        src = "".join(f'<li><a href="{E(u)}" rel="noopener" target="_blank">{E(n)}</a></li>' for n, u in s["sources"])
        vurl = s.get("video") or s.get("youtube")
        if vurl and s.get("image"):
            vid = (f'<a class="ytfacade article-short" href="{E(vurl)}" rel="noopener" target="_blank">'
                   f'<img src="{E(s["image"])}" alt="{E(t["title"])}" width="960" height="540" loading="lazy">'
                   f'<span class="play" aria-hidden="true">&#9654;</span></a>'
                   f'<p class="vid"><a class="btn sub article-short" href="https://www.youtube.com/@YRwatches?sub_confirmation=1" rel="noopener" target="_blank">'
                   f'{"Subscribe on YouTube" if lang == "en" else "اشترك على يوتيوب"}</a></p>')
        elif vurl:
            vid = f'<p class="vid"><a class="btn article-short" href="{E(vurl)}" rel="noopener" target="_blank">{l["watch"]}</a></p>'
        else:
            vid = ""
        if s.get("shorts"):
            links = "".join(
                f'<a class="article-short" href="{E(u)}" rel="noopener" target="_blank">Short: {E(name_en if lang == "en" else name_ar)}</a>'
                for name_en, name_ar, u in s["shorts"])
            vid += f'<div class="shorts-links">{links}</div>'
        body = f'''<article class="article">
<div class="eyebrow">{l["eyebrow"]}</div>
<h1>{E(t["title"])}</h1>
<div class="meta"><bdi>YR Watches</bdi> &middot; <bdi>{dates(s["date"], lang)}</bdi></div>
<div class="ncard"><div class="b">{E(s["brand"][lang])}</div><div class="c">{E(s["cat"][lang])}</div></div>
<p class="lede">{E(t["dek"])}</p>
{vid}
{paras}
{facts}
<h2 class="sec">{l["sec_src"]}</h2><ul class="src">{src}</ul>
<p class="disc">{l["disc"]}</p>
{related_html(s, lang)}
<a class="back" href="{l["hubp"]}">{l["back"]}</a>
</article>'''
        ld = {"@context":"https://schema.org","@type":"NewsArticle","headline":t["title"],"datePublished":s["date"],"author":{"@type":"Organization","name":"YR Watches","url":"https://yrwatches.com/"},"publisher":{"@type":"Organization","name":"YR Watches"},"mainEntityOfPage":url(lang, s["slug"]),"inLanguage":lang}
        pg = page(lang, t["title"] + " | " + ("يور ريفرنس" if lang=="ar" else "Your Reference"), t["dek"], url(lang, s["slug"]), url("en", s["slug"]), url("ar", s["slug"]), body, ld)
        open(f"{out}{'/ar' if lang=='ar' else ''}/news/{s['slug']}.html", "w", encoding="utf-8").write(pg)
for lang in ("en", "ar"):
    l = L[lang]
    def grp(c):
        c = c.lower()
        if "video" in c: return "Video"
        if "edition" in c or "model" in c or "dial" in c: return "New editions"
        if "launch" in c or "listing" in c or "rollout" in c or "pre-order" in c: return "Launches"
        if "history" in c or "icon" in c or "one-of" in c: return "Stories"
        if "industry" in c: return "Industry"
        return "New releases"
    G = {"en": {"Video":"Video","New editions":"New editions","Launches":"Launches","Stories":"Stories","Industry":"Industry","New releases":"New releases"},
         "ar": {"Video":"فيديو","New editions":"إصدارات جديدة","Launches":"إطلاقات","Stories":"قصص","Industry":"الصناعة","New releases":"إصدارات"}}
    groups = []
    for s in stories:
        g = grp(s["cat"]["en"])
        if g not in groups: groups.append(g)
    brands = sorted({s["brand"]["en"] for s in stories})
    chips = f'<button type="button" class="chip on" data-g="">{l["all"]}</button>' + "".join(f'<button type="button" class="chip" data-g="{E(g)}">{E(G[lang][g])}</button>' for g in groups)
    opts = f'<option value="">{l["all"]}</option>' + "".join(f'<option value="{E(b)}">{E(b)}</option>' for b in brands)
    items = "".join(f'<a class="nitem" data-g="{E(grp(s["cat"]["en"]))}" data-b="{E(s["brand"]["en"])}" data-s="{E((s["en"]["title"]+" "+s["ar"]["title"]+" "+s["brand"]["en"]+" "+s["brand"]["ar"]+" "+s["cat"]["en"]+" "+s["cat"]["ar"]).lower())}" href="{("/ar" if lang=="ar" else "")}/news/{s["slug"]}.html"><small>{E(s["brand"][lang])} &middot; {E(s["cat"][lang])}</small><h3>{E(s[lang]["title"])}</h3><p>{E(s[lang]["dek"])}</p><span class="d">{dates(s["date"], lang)}</span></a>' for s in stories)
    fjs = """<script>(function(){var q=document.getElementById('nq'),b=document.getElementById('nb'),chips=document.querySelectorAll('.chip'),items=document.querySelectorAll('.nitem[data-s]'),no=document.getElementById('nores'),cnt=document.getElementById('ncount'),g='';function run(){var v=q.value.trim().toLowerCase(),n=0;items.forEach(function(it){var ok=(!v||it.dataset.s.indexOf(v)>-1)&&(!g||it.dataset.g===g)&&(!b.value||it.dataset.b===b.value);it.classList.toggle('hide',!ok);if(ok)n++});no.hidden=n>0;cnt.textContent=n}q.addEventListener('input',run);b.addEventListener('change',run);chips.forEach(function(c){c.addEventListener('click',function(){chips.forEach(function(x){x.classList.remove('on')});c.classList.add('on');g=c.dataset.g;run()})});run()})();</script>"""
    filt = f'<div class="filterbar"><input id="nq" type="search" placeholder="{l["search_ph"]}" aria-label="{l["search_ph"]}"><select id="nb" aria-label="Brand">{opts}</select><div class="chips">{chips}</div><span class="fcount"><span id="ncount"></span></span></div>'
    body = f'<section class="article"><div class="eyebrow">{l["eyebrow"]}</div><h1>{l["idx_h"]}</h1><p class="lede" style="text-align:center">{l["idx_p"]}</p>{filt}{items}<p class="nores" id="nores" hidden>{l["nores"]}</p><a class="back" href="{l["home"]}">{"&larr; Home" if lang=="en" else "&rarr; الرئيسية"}</a></section>' + fjs
    pg = page(lang, l["idx_title"], l["idx_desc"], url(lang), url("en"), url("ar"), body)
    pg = pg.replace('<meta property="og:type" content="article">', '<meta property="og:type" content="website">')
    open(f"{out}{'/ar' if lang=='ar' else ''}/news/index.html", "w", encoding="utf-8").write(pg)
nj = [{"slug": s["slug"], "date": s["date"], "brand": s["brand"], "cat": s["cat"], "title": {k: s[k]["title"] for k in ("en","ar")}, "dek": {k: s[k]["dek"] for k in ("en","ar")}, **({"image": s["image"]} if s.get("image") else {})} for s in stories]
json.dump(nj, open(f"{out}/content/news.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# home snippets
for lang in ("en", "ar"):
    l = L[lang]
    cards = "".join(f'<a class="card" href="{("/ar" if lang=="ar" else "")}/news/{s["slug"]}.html">' + (f'<img src="{E(s["image"])}" alt="{E(s[lang]["title"])}" width="800" height="450" loading="lazy">' if s.get("image") else "") + f'<small>{E(s["brand"][lang])}</small><h3>{E(s[lang]["title"])}</h3><p>{E(s[lang]["dek"])}</p></a>' for s in stories[:6])
    sec = f'<!--news-start--><section id="news"><h2>{l["dc"]}</h2><div class="grid" id="news-grid">{cards}</div><p style="text-align:center;margin-top:34px"><a class="btn" href="{l["hubp"]}">{"All news" if lang=="en" else "كل الأخبار"}</a></p></section><!--news-end-->'
    open(f"{out}/home_news_{lang}.html", "w", encoding="utf-8").write(sec)
sm = "".join(f'<url><loc>{url("en", s["slug"])}</loc><xhtml:link rel="alternate" hreflang="en" href="{url("en", s["slug"])}"/><xhtml:link rel="alternate" hreflang="ar" href="{url("ar", s["slug"])}"/></url>\n<url><loc>{url("ar", s["slug"])}</loc><xhtml:link rel="alternate" hreflang="en" href="{url("en", s["slug"])}"/><xhtml:link rel="alternate" hreflang="ar" href="{url("ar", s["slug"])}"/></url>\n' for s in stories)
sm = f'<url><loc>{url("en")}</loc><xhtml:link rel="alternate" hreflang="en" href="{url("en")}"/><xhtml:link rel="alternate" hreflang="ar" href="{url("ar")}"/></url>\n<url><loc>{url("ar")}</loc><xhtml:link rel="alternate" hreflang="en" href="{url("en")}"/><xhtml:link rel="alternate" hreflang="ar" href="{url("ar")}"/></url>\n' + sm
open(f"{out}/sitemap_news.txt", "w", encoding="utf-8").write(sm)
# Reviews hub: buying guides / lists / video companions / design stories.
# Method: the static top-5 guide plus stories whose cat marks them as
# video companion, design history or icon (no explicit review category exists yet).
REV_CATS = ("Video companion", "Video", "Design history", "Icon")
os.makedirs(f"{out}/reviews", exist_ok=True); os.makedirs(f"{out}/ar/reviews", exist_ok=True)
for lang in ("en", "ar"):
    l = L[lang]
    rev = [s for s in stories if s["cat"]["en"] in REV_CATS]
    guide = (f'<a class="nitem" href="{"/ar" if lang=="ar" else ""}/top-5-watches-under-100.html"><small>YR Watches &middot; {"Buying guide" if lang=="en" else "دليل شراء"}</small>'
             f'<h3>{"5 Watches With a Luxury Look Under $100" if lang=="en" else "أفخم 5 ساعات بأقل من 100 دولار"}</h3>'
             f'<p>{"Five affordable watches that look far more expensive, with prices and specs." if lang=="en" else "خمس ساعات اقتصادية تبدو أغلى بكثير من سعرها، مع الأسعار والمواصفات."}</p></a>')
    items = guide + "".join(f'<a class="nitem" href="{("/ar" if lang=="ar" else "")}/news/{s["slug"]}.html"><small>{E(s["brand"][lang])} &middot; {E(s["cat"][lang])}</small><h3>{E(s[lang]["title"])}</h3><p>{E(s[lang]["dek"])}</p><span class="d">{dates(s["date"], lang)}</span></a>' for s in rev)
    body = (f'<section class="article"><div class="eyebrow">{"Reviews · Guides" if lang=="en" else "مراجعات · أدلة"}</div>'
            f'<h1>{"Reviews & Guides" if lang=="en" else "المراجعات والأدلة"}</h1>'
            f'<p class="lede" style="text-align:center">{"Buying guides, lists and the stories behind the watches we film." if lang=="en" else "أدلة شراء وقوائم وقصص الساعات التي نصوّرها على القناة."}</p>'
            f'{items}<p class="vid"><a class="btn sub" href="https://www.youtube.com/@YRwatches?sub_confirmation=1" rel="noopener" target="_blank">{l["sub"]}</a></p>'
            f'<a class="back" href="{l["home"]}">{"&larr; Home" if lang=="en" else "&rarr; الرئيسية"}</a></section>')
    canon = "https://yrwatches.com" + l["revp"]
    pg = page(lang, ("Reviews & Guides | Your Reference" if lang=="en" else "المراجعات والأدلة | يور ريفرنس"),
              ("Watch buying guides, lists and reviews in English and Arabic." if lang=="en" else "أدلة شراء وقوائم ومراجعات ساعات بالعربية والإنجليزية."),
              canon, "https://yrwatches.com/reviews/", "https://yrwatches.com/ar/reviews/", body)
    pg = pg.replace('<meta property="og:type" content="article">', '<meta property="og:type" content="website">')
    open(f"{out}{'/ar' if lang=='ar' else ''}/reviews/index.html", "w", encoding="utf-8").write(pg)
print("built", len(stories))

