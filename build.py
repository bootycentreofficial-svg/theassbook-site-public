#!/usr/bin/env python3
"""Builds theassbook.net into ./dist from index.tpl.html + articles_src/*.md.
Run: python3 build.py   (articles dated in the future are skipped unless --all)"""
import re, sys, json, html, glob, os, datetime
ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://theassbook.net'
os.chdir(ROOT)
import shutil
import xml.dom.minidom
for f in glob.glob('static/ch/*.svg'): xml.dom.minidom.parse(f)  # a broken drawing stops the build
shutil.rmtree('dist', ignore_errors=True)
os.makedirs('dist/articles', exist_ok=True)
for f in glob.glob('static/*'):
    shutil.copytree(f, 'dist/' + os.path.basename(f)) if os.path.isdir(f) else shutil.copy(f, 'dist/')
today = (datetime.datetime.utcnow() + datetime.timedelta(hours=14)).date().isoformat()  # latest timezone on earth, so a dated article is never held back
SHOW_ALL = '--all' in sys.argv

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\[([^\]]+)\]\((/[a-z0-9/#-]*)\)', r'<a href="\2">\1</a>', s)  # links to our own pages only
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\*(.+?)\*', r'<em>\1</em>', s)
    return s

def md(body):
    out, lst = [], False
    for block in re.split(r'\n\s*\n', body.strip()):
        lines = block.strip().split('\n')
        if lines[0].startswith('## '):
            h = lines[0][3:].strip()
            cls = ' class="weak"' if h.lower().startswith('where the science is weak') else (' class="src"' if h.lower() == 'sources' else '')
            out.append('<h2%s>%s</h2>' % (cls, inline(h)))
            lines = lines[1:]
            if not lines: continue
        if all(l.startswith('- ') for l in lines):
            out.append('<ul>' + ''.join('<li>%s</li>' % inline(l[2:]) for l in lines) + '</ul>')
        else:
            out.append('<p>%s</p>' % inline(' '.join(lines)))
    return '\n'.join(out)

def load(path):
    raw = open(path, encoding='utf8').read()
    head, body = raw.split('\n---\n', 1)
    meta = dict(l.split(': ', 1) for l in head.strip().split('\n'))
    assert '\u2014' not in raw, 'em dash in ' + path
    meta['html'] = md(body)
    meta['words'] = len(re.findall(r'\w+', body))
    meta['nice'] = datetime.date.fromisoformat(meta['date']).strftime('%B %-d, %Y')
    return meta

arts = sorted((load(p) for p in glob.glob('articles_src/*.md')), key=lambda a: a['date'], reverse=True)
live = [a for a in arts if SHOW_ALL or a['date'] <= today]

FONT = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Inter:wght@400;500;600&family=Spectral:ital,wght@0,400;0,500;1,400&display=swap" rel="stylesheet">'
ACSS = open('article.css', encoding='utf8').read()
SIGNUP = '''<section class="signup" id="signup"><div class="wrap">
<h2>The Caveman Didn't Do It</h2>
<p>A free little read: twelve things that you've been told about men, women and love, and what anybody's really found. Leave your email and it opens now. After that you get one new piece every second Friday, only by mail.</p>
<form class="form" id="form" action="https://formspree.io/f/xrevjreb" method="POST"><input type="email" name="email" placeholder="Your email" required aria-label="Your email"><input type="hidden" name="_subject" value="New signup for THE ASS launch list (article)"><button type="submit" id="form-btn">Open it now, free</button></form>
<div class="thanks" id="thanks">You're in. ✦ <a href="/reading-room/the-caveman/">Read it now &rarr;</a><br>Look in your inbox as well. It may be hiding under Promotions.</div><div class="form-err" id="formErr"></div>
</div></section>
<footer><div class="f-soc"><a href="https://www.instagram.com/the.ass.book/" target="_blank" rel="noopener">Instagram</a><a href="https://www.youtube.com/@TheAssBook?sub_confirmation=1" target="_blank" rel="noopener">YouTube</a><a href="/watch/">Watch</a><a href="/articles/">Articles</a><a href="/quiz/">Quiz</a></div><div class="f-brand">THE ASS</div><div class="f-sub">Everything Nobody Told You About Love, Sex, People, and Yourself</div><p class="f-note">Good to know: studies show averages, not rules. Every couple is different, and what works is what the two of you agree on. This isn't professional advice. If you're afraid of your partner, please talk to somebody you trust or to a local help line.</p><p class="f-r"><span>© 2026 Navid Moravej. All rights reserved.</span><a href="/rights/">Copyright and Permissions</a></p></footer>
<script>
const f=document.getElementById('form');f.addEventListener('submit',async e=>{e.preventDefault();const b=document.getElementById('form-btn'),er=document.getElementById('formErr');er.textContent='';b.disabled=true;b.textContent='Sending...';
try{const r=await fetch(f.action,{method:'POST',body:new FormData(f),headers:{'Accept':'application/json'}});if(r.ok){f.style.display='none';document.getElementById('thanks').classList.add('show');}else{er.textContent='Something went wrong. Please try again.';b.disabled=false;b.textContent='Open it now, free';}}catch(_){er.textContent='Network error. Please try again.';b.disabled=false;b.textContent='Open it now, free';}});
document.querySelectorAll('.ep-frame').forEach(b=>b.addEventListener('click',()=>{const i=document.createElement('iframe');i.src='https://www.youtube-nocookie.com/embed/'+b.dataset.yt+'?autoplay=1&rel=0&playsinline=1';i.title='THE ASS, episode';i.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';i.allowFullscreen=true;b.innerHTML='';b.appendChild(i);},{once:true}));
</script>'''
TOP = '<nav class="anav"><a class="brand" href="/">THE <b>ASS</b></a><a class="cta" href="#signup">Free read</a></nav>'

def page(title, desc, url, body, ld, ogtype='article'):
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)} | THE ASS</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}"><meta name="theme-color" content="#211E19"><link rel="icon" type="image/png" href="/favicon.png">
<meta property="og:type" content="{ogtype}"><meta property="og:site_name" content="THE ASS"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{FONT}
<style>{ACSS}</style></head><body>
{TOP}
{body}
{SIGNUP}
</body></html>'''

for a in live:
    url = f"{SITE}/articles/{a['slug']}/"
    ep = ''
    if a.get('episode'):
        ep = f'''<aside class="ep-in"><button class="ep-frame" type="button" data-yt="{a['episode']}" aria-label="Play the one minute episode"><img src="/ep1.jpg" alt="Watch the one minute episode" loading="lazy" width="540" height="960"><span class="ep-play" aria-hidden="true"></span></button><div class="ep-cap">Watch this idea in one minute.</div></aside>'''
    mins = max(2, round(a['words'] / 220))
    # one quiet link inside the text, just before the third section
    parts = a['html'].split('<h2')
    if len(parts) > 3:
        parts[2] += '<p class="a-in">This is one idea from the book. <a href="/reading-room/introduction/">Read the Introduction free</a>.</p>\n'
    text = '<h2'.join(parts)
    others = [o for o in live if o['slug'] != a['slug']][:2]
    nxt = ('<div class="a-next"><div class="a-kicker">Read next</div>' + ''.join(f'<p><a href="/articles/{o["slug"]}/">{html.escape(o["title"])}</a></p>' for o in others) + '</div>') if others else ''
    body = f'''<article class="art"><div class="awrap">
<div class="a-kicker">{html.escape(a.get('kicker','From the book'))}</div>
<h1>{html.escape(a['title'])}</h1>
<div class="a-by">By <a href="/#author">Navid Moravej</a> · <time datetime="{a['date']}">{a['nice']}</time> · {mins} minute read</div>
{ep}
{text}
{nxt}
<p class="a-in">How many love myths do you still believe? <a href="/quiz/">Take the one minute quiz</a>.</p>
<p class="a-more"><a href="/articles/">&larr; All articles</a></p>
</div></article>'''
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": a['title'], "description": a['description'], "datePublished": a['date'], "dateModified": a['date'], "mainEntityOfPage": url, "image": SITE + "/og.jpg", "author": {"@type": "Person", "name": "Navid Moravej", "url": SITE + "/#author"}, "publisher": {"@type": "Organization", "name": "THE ASS", "url": SITE}, "isPartOf": {"@type": "Book", "name": "THE ASS: Everything Nobody Told You About Love, Sex, People, and Yourself"}}
    os.makedirs(f"dist/articles/{a['slug']}", exist_ok=True)
    open(f"dist/articles/{a['slug']}/index.html", 'w', encoding='utf8').write(page(a['title'], a['description'], url, body, ld))

def card(a):
    return f'''<a class="acard" href="/articles/{a['slug']}/"><div class="acard-k">{a['nice']}</div><h3>{html.escape(a['title'])}</h3><p>{html.escape(a['description'])}</p><span class="acard-go">Read it &rarr;</span></a>'''

listing = '<div class="alist">' + ''.join(card(a) for a in live) + '</div>'
body = f'''<section class="art"><div class="awrap wide"><div class="a-kicker">Articles</div><h1>The questions people only ask at 2am. Answered with evidence.</h1><p class="a-lead">Short, plain articles built on the research behind the book. Each one names its sources, and says where the science is weak.</p>{listing}</div></section>'''
ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Articles | THE ASS", "url": SITE + "/articles/"}
open('dist/articles/index.html', 'w', encoding='utf8').write(page('Articles: the science of attraction, desire and love', 'Short, plain articles on attraction, desire, dating and love, built on the research behind the book THE ASS. Every claim names its source.', SITE + '/articles/', body, ld, 'website'))

# reading room pages (draft: kept out of the sitemap and marked noindex until Navid decides the email gate)
rooms = sorted((load(p) for p in glob.glob('room_src/*.md')), key=lambda a: a['slug'])
for a in rooms:
    url = f"{SITE}/reading-room/{a['slug']}/"
    mins = max(2, round(a['words'] / 220))
    body = f'''<article class="art"><div class="awrap">
<div class="a-kicker">{html.escape(a.get('kicker','The Reading Room'))}</div>
<h1>{html.escape(a['title'])}</h1>
<div class="a-by">From the book THE ASS · {mins} minute read</div>
{a['html']}
<p class="a-more"><a href="/#reading-room">&larr; The Reading Room</a></p>
</div></article>'''
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": a['title'], "description": a['description'], "mainEntityOfPage": url}
    os.makedirs(f"dist/reading-room/{a['slug']}", exist_ok=True)
    open(f"dist/reading-room/{a['slug']}/index.html", 'w', encoding='utf8').write(page(a['title'], a['description'], url, body, ld).replace('<meta name="theme-color"', '<meta name="robots" content="noindex"><meta name="theme-color"', 1))

# Free gift (not a chapter, so the final book stays free to change): opens after the sign-up. Not in the menu, not in the sitemap, not for search engines.
c1 = open('gift.html', encoding='utf8').read(); assert '\u2014' not in c1
os.makedirs('dist/reading-room/the-caveman', exist_ok=True)
c1url = SITE + '/reading-room/the-caveman/'
c1body = '<article class="art c1"><div class="awrap"><div class="a-kicker">A free little read</div><h1>The Caveman Didn\'t Do It</h1><div class="a-by">Twelve things you\'ve been told about love · by Navid Moravej, author of THE ASS · about 10 minutes</div><p class="c1d"><a href="/caveman/the-caveman-didnt-do-it.pdf" download>Take it with you: the little book as a PDF &darr;</a></p>' + c1 + '<p class="a-in">This is a part of the book THE ASS. Send this page to somebody who still believes in the caveman, or watch the short films: <a href="/watch/">Watch</a>.</p></div></article>'
c1p = page("The Caveman Didn't Do It", "A free little read by the author of THE ASS.", c1url, c1body, {"@context": "https://schema.org", "@type": "WebPage", "name": "The Caveman Didn't Do It", "url": c1url}).replace('<meta name="theme-color"', '<meta name="robots" content="noindex"><meta name="theme-color"', 1)
c1p = re.sub(r'<section class="signup".*?</section>', '', c1p, flags=re.S).replace('<a class="cta" href="#signup">Free read</a>', '').replace("const f=document.getElementById('form');f.addEventListener", "const f=document.getElementById('form');if(f)f.addEventListener")
open('dist/reading-room/the-caveman/index.html', 'w', encoding='utf8').write(c1p)

# quiz
qurl = SITE + '/quiz/'
os.makedirs('dist/quiz', exist_ok=True)
qb = open('quiz.html', encoding='utf8').read(); assert '\u2014' not in qb
open('dist/quiz/index.html', 'w', encoding='utf8').write(page('Love Myths Quiz: How Many Do You Still Believe?', 'Six things everybody says about love. True or false? A free one minute quiz, with the study behind every answer.', qurl, qb, {"@context": "https://schema.org", "@type": "WebPage", "name": "Love Myths Quiz", "url": qurl}, 'website').replace('(article)', '(quiz)'))

# the chapter book on the home page. Articles find their chapter by themselves, from "Chapter N" in their kicker line.
CH = json.load(open('chapters.json', encoding='utf8'))
NCH = len(CH)
links = {n: [] for n in range(1, NCH + 1)}
def tie(a, url, word):
    m = re.search(r'Chapter (\d+)', a.get('kicker', ''))
    if m: links[int(m.group(1))].append(f'<a href="{url}"><b>{word}</b>{html.escape(a["title"])}</a>')
for a in rooms: tie(a, f'/reading-room/{a["slug"]}/', 'Read')
for a in live: tie(a, f'/articles/{a["slug"]}/', 'Read')
# episodes: only the ones that are live. Newest first. Add a line to episodes.json and static/epN.jpg, the rest happens here.
EP = json.load(open('episodes.json', encoding='utf8'))
for e in EP: links[e['chapter']].append(f'<a href="/watch/#ep{e["n"]}"><b>Watch</b>{html.escape(e["title"])}</a>')
def ep(e):
    q = html.escape(e['title'])
    return f'<div class="ep2" id="ep{e["n"]}"><button class="ep-frame" type="button" data-yt="{e["yt"]}" aria-label="Play episode {e["n"]}, {q}"><img src="/ep{e["n"]}.jpg" alt="Cover of episode {e["n"]}, {q}" loading="lazy" width="540" height="960"><span class="ep-play" aria-hidden="true"></span></button><div class="ep-kicker">Episode {e["n"]} · <a href="/#chapter-{e["chapter"]}">Chapter {e["chapter"]}</a></div><h3>{q}</h3></div>'
# long videos: only the live ones, newest first. longs.json + static/longN.jpg (960x540)
LO = json.load(open('longs.json', encoding='utf8'))
for e in LO: links[e['chapter']].append(f'<a href="/watch/#long{e["n"]}"><b>Watch</b>{html.escape(e["title"])}</a>')
def lo(e):
    q = html.escape(e['title'])
    return f'<div class="ep2 lo" id="long{e["n"]}"><button class="ep-frame" type="button" data-yt="{e["yt"]}" aria-label="Play the long video, {q}"><img src="/long{e["n"]}.jpg" alt="Cover of the long video, {q}" loading="lazy" width="960" height="540"><span class="ep-play" aria-hidden="true"></span></button><div class="ep-kicker">Five minutes · <a href="/#chapter-{e["chapter"]}">Chapter {e["chapter"]}</a></div><h3>{q}</h3></div>'
WCSS = '<style>.epg{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:34px 26px;margin:34px 0 10px;}.ep2{text-align:center;scroll-margin-top:80px;}.ep-frame{position:relative;display:block;width:100%;aspect-ratio:9/16;border:0;padding:0;border-radius:14px;overflow:hidden;cursor:pointer;background:#211E19;margin-bottom:14px;}.ep-frame img,.ep-frame iframe{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;border:0;}.ep-play{position:absolute;right:12px;bottom:12px;width:50px;height:50px;border-radius:50%;background:#FFD22E;display:grid;place-items:center;}.ep-play::after{content:"";margin-left:5px;border-style:solid;border-width:9px 0 9px 15px;border-color:transparent transparent transparent #211E19;}.ep-kicker{font-family:Inter,sans-serif;font-size:.86rem;margin-bottom:5px;}.ep-kicker a{color:inherit;}.ep2 h3{font-size:1.25rem;line-height:1.2;margin:0;}.log{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,380px),1fr));gap:34px 26px;margin:30px 0 44px;}.ep2.lo{width:auto;max-width:640px;}.ep2.lo .ep-frame{aspect-ratio:16/9;max-width:none;}.w-h2{margin:0;}.ep2 .ep-frame .ep-play{left:auto;top:auto;right:12px;bottom:12px;margin:0;}@media(max-width:520px){.epg{grid-template-columns:1fr 1fr;gap:26px 14px;}.ep2 h3{font-size:1.08rem;}}</style>'
WJS = "<script>document.querySelectorAll('.ep-frame').forEach(b=>b.addEventListener('click',()=>{const f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.yt+'?autoplay=1&rel=0&playsinline=1';f.allow='autoplay; encrypted-media; picture-in-picture';f.allowFullscreen=true;f.title=b.getAttribute('aria-label');b.replaceChildren(f);}));</script>"
wurl = SITE + '/watch/'
os.makedirs('dist/watch', exist_ok=True)
wb = f'<section class="art"><div class="awrap wide">{WCSS}<div class="a-kicker">Watch</div><h1>One idea from the book. One minute.</h1><p class="a-lead">Something everybody says about love, tested against a study. A new one every Sunday and Wednesday, and a longer one every Friday.</p><h2 class="w-h2">The longer ones</h2><div class="log">{"".join(map(lo, LO))}</div><h2 class="w-h2">The one minute ones</h2><div class="epg">{"".join(map(ep, EP))}</div></div></section>{WJS}'
open('dist/watch/index.html', 'w', encoding='utf8').write(page('Watch: Love Myths, Tested in One Minute', 'Short videos from the book THE ASS. Something everybody says about love and desire, tested against a real study, in about one minute.', wurl, wb, {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Watch | THE ASS", "url": wurl}, 'website').replace('(article)', '(watch)'))
def chapter(i, c):
    n = i + 1; t, claim, text = (html.escape(x, quote=False) for x in c)
    lk = '<div class="bk-l">' + ''.join(links[n]) + '</div>' if links[n] else ''
    pic = f'<img src="/ch/{n}.svg" alt="" width="850" height="710">'
    say = f'<p class="bk-c"><span>Everybody says</span> <mark>{claim}</mark></p>'
    return f'''<article class="src" data-n="{n}"><div class="pgl">{pic}{say}<div class="bk-no">{n * 2 + 2}</div></div>
<div class="pgr"><div class="bk-pic">{pic}</div><div class="bk-k">Chapter {n}</div><h3 class="bk-tt">{t}</h3><div class="bk-say">{say}</div><p class="bk-x">{text}</p>{lk}<div class="bk-no">{n * 2 + 3}</div></div></article>'''
def toc(a, b): return f'<ol start="{a}">' + ''.join(f'<li><button type="button" data-go="{n}"><span class="bk-n">{n}</span><span>{html.escape(CH[n-1][0], quote=False)}</span></button></li>' for n in range(a, b + 1)) + '</ol>'
BI = '<a href="/back.jpg" target="_blank" rel="noopener" aria-label="Back cover, open it big"><img src="/back.jpg" alt="Back cover of THE ASS: Of course you turned it round. Everybody does." width="878" height="1600"></a>'
BACK = f'''<article class="src" data-n="{NCH + 1}"><div class="pgl bkc">{BI}</div><div class="pgr bkc"><div class="one">{BI}</div><div class="two"><h3 class="bk-tt">Of course you turned it round.</h3><p class="bk-x">Everybody does. The book isn't out yet, but there's something to read already, and it's free.</p><a class="bk-b" href="#signup">Get the free read</a></div></div></article>'''
BOOK = open('book_block.html', encoding='utf8').read().replace('/*TOC1*/', toc(1, (NCH + 1) // 2)).replace('/*TOC2*/', toc((NCH + 1) // 2 + 1, NCH)).replace('/*ITEMS*/', '\n'.join(chapter(i, c) for i, c in enumerate(CH)) + BACK).replace('/*BACKN*/', str(NCH + 1))
assert '\u2014' not in BOOK

# rights page
rb = '''<section class="art rights"><div class="awrap"><div class="a-kicker">Legal</div><h1>Copyright and Permissions</h1>
<p class="a-lead">© 2026 Navid Moravej. All rights reserved.</p>
<h2>Ownership</h2><p>Unless stated otherwise, all content published under the title THE ASS is the property of Navid Moravej. This includes the book and its text, the cover design, the line drawing, the chapter illustrations, the videos, the articles, and the design of this website.</p>
<h2>Permitted use</h2><p>The following does not require permission:</p>
<ul><li>Linking to any page of this website.</li><li>Sharing our posts and videos through the share function of each platform.</li><li>Quoting short passages for review, commentary, teaching or news reporting, with credit to THE ASS by Navid Moravej and a link to theassbook.net.</li></ul>
<h2>Use that requires written permission</h2>
<ul><li>Reproducing or adapting the cover design, the line drawing or the illustrations.</li><li>Using any of the content on merchandise or prints, in advertising, or in other books, courses or products.</li><li>Republishing or re-uploading the text, the articles or the videos, in full or in substantial part.</li><li>Translating the book or the articles for publication.</li></ul>
<h2>Text and data mining</h2><p>All rights are reserved for text and data mining, including the use of this content to train or develop artificial intelligence systems.</p>
<h2>Permission requests</h2><p>Please send requests to <a href="mailto:rights@theassbook.net">rights@theassbook.net</a>. Include the material you would like to use, the purpose, the format and the period of use.</p>
<h2>Third-party works</h2><p>Studies, books and other works cited here remain the property of their respective authors and publishers. They are cited for reference only, and no endorsement is implied.</p>
<p class="r-date">Last updated: January 2027</p></div></section>'''
os.makedirs('dist/rights', exist_ok=True)
open('dist/rights/index.html', 'w', encoding='utf8').write(page('Copyright and Permissions', '© 2026 Navid Moravej. All rights reserved. Permitted use of THE ASS and how to request permission.', SITE + '/rights/', rb, {"@context": "https://schema.org", "@type": "WebPage", "name": "Copyright and Permissions", "url": SITE + '/rights/'}, 'website'))

# RIGHTS_NO_CTA: a legal page carries no sign-up box
_r = open('dist/rights/index.html', encoding='utf8').read()
_k = _r.index('id="signup"'); _a = _r.rindex('<section', 0, _k); _e = _r.index('</section>', _k) + 10
open('dist/rights/index.html', 'w', encoding='utf8').write(_r[:_a] + _r[_e:])

# home page
t = open('index.tpl.html', encoding='utf8').read()
home_arts = ''
if live:
    home_arts = '''  <!-- ARTICLES -->
  <section class="arts" id="articles">
    <div class="wrap">
      <div class="sec-label reveal">Articles</div>
      <h2 class="sec-title reveal d1">Straight answers, with the evidence.</h2>
      <p class="sec-sub reveal d2">Short articles built on the research behind the book.</p>
      <div class="alist reveal">''' + ''.join(card(a) for a in live[:6]) + '''</div>
      <p class="arts-all reveal"><a class="soc" href="/articles/">All articles</a></p>
    </div>
  </section>
'''
t = t.replace('/*BOOK*/', BOOK).replace('/*NEWCSS*/', open('new_blocks.css').read()).replace('/*WATCH*/', open('watch_block.html').read().replace('/*EPS*/', ''.join(map(ep, EP[:2])))).replace('/*ARTICLES*/', home_arts).replace('/*LOCALFONTS*/\n', '')
assert '\u2014' not in t
open('dist/index.html', 'w', encoding='utf8').write(t)

urls = [(SITE + '/', today), (SITE + '/articles/', today), (qurl, today), (wurl, today)] + [(f"{SITE}/articles/{a['slug']}/", a['date']) for a in live]
open('dist/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in urls) + '</urlset>\n')
open('dist/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
print('built', len(live), 'of', len(arts), 'articles:', [a['slug'] for a in live])
