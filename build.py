#!/usr/bin/env python3
"""Builds theassbook.net into ./dist from index.tpl.html + articles_src/*.md.
Run: python3 build.py   (articles dated in the future are skipped unless --all)"""
import re, sys, json, html, glob, os, datetime
ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://theassbook.net'
os.chdir(ROOT)
import shutil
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
<h2>Read the Introduction now. Free.</h2>
<p>This is one idea from the book THE ASS. The book is not out yet. Leave your email and the full Introduction opens for you now. You also hear first when the book lands.</p>
<form class="form" id="form" action="https://formspree.io/f/xrevjreb" method="POST"><input type="email" name="email" placeholder="Your email" required aria-label="Your email"><input type="hidden" name="_subject" value="New signup for THE ASS launch list (article)"><button type="submit" id="form-btn">Open the Introduction</button></form>
<div class="thanks" id="thanks">You are on the list. ✦ <a href="/reading-room/introduction/">Read the Introduction now &rarr;</a></div><div class="form-err" id="formErr"></div>
</div></section>
<footer><div class="f-soc"><a href="https://www.instagram.com/the.ass.book/" target="_blank" rel="noopener">Instagram</a><a href="https://www.youtube.com/@TheAssBook?sub_confirmation=1" target="_blank" rel="noopener">YouTube</a><a href="/articles/">Articles</a><a href="/quiz/">Quiz</a></div><div class="f-brand">THE ASS</div><div class="f-sub">Why We Want What We Want · Navid Moravej · 2026</div></footer>
<script>
const f=document.getElementById('form');f.addEventListener('submit',async e=>{e.preventDefault();const b=document.getElementById('form-btn'),er=document.getElementById('formErr');er.textContent='';b.disabled=true;b.textContent='Sending...';
try{const r=await fetch(f.action,{method:'POST',body:new FormData(f),headers:{'Accept':'application/json'}});if(r.ok){f.style.display='none';document.getElementById('thanks').classList.add('show');}else{er.textContent='Something went wrong. Please try again.';b.disabled=false;b.textContent='Open the Introduction';}}catch(_){er.textContent='Network error. Please try again.';b.disabled=false;b.textContent='Open the Introduction';}});
document.querySelectorAll('.ep-frame').forEach(b=>b.addEventListener('click',()=>{const i=document.createElement('iframe');i.src='https://www.youtube-nocookie.com/embed/'+b.dataset.yt+'?autoplay=1&rel=0&playsinline=1';i.title='THE ASS, episode';i.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';i.allowFullscreen=true;b.innerHTML='';b.appendChild(i);},{once:true}));
</script>'''
TOP = '<nav class="anav"><a class="brand" href="/">THE <b>ASS</b></a><a class="cta" href="#signup">Free Introduction</a></nav>'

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
        parts[2] += '<p class="a-in">This is one idea from the book. <a href="#signup">Read the Introduction free</a>.</p>\n'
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
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": a['title'], "description": a['description'], "datePublished": a['date'], "dateModified": a['date'], "mainEntityOfPage": url, "image": SITE + "/og.jpg", "author": {"@type": "Person", "name": "Navid Moravej", "url": SITE + "/#author"}, "publisher": {"@type": "Organization", "name": "THE ASS", "url": SITE}, "isPartOf": {"@type": "Book", "name": "THE ASS: Why We Want What We Want"}}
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
    open(f"dist/reading-room/{a['slug']}/index.html", 'w', encoding='utf8').write(page(a['title'], a['description'], url, body, ld).replace('Read the Introduction now. Free.','Be one of the first to read it.').replace('This is one idea from the book THE ASS. The book is not out yet. Leave your email and the full Introduction opens for you now. You also hear first when the book lands.','The book is not out yet. Leave your email and you will know the moment it is, before anyone else.').replace('Open the Introduction','Put me on the list').replace('Free Introduction</a></nav>','Be one of the first</a></nav>').replace(' <a href="/reading-room/introduction/">Read the Introduction now &rarr;</a>','').replace('<meta name="theme-color"', '<meta name="robots" content="noindex"><meta name="theme-color"', 1))

# quiz
qurl = SITE + '/quiz/'
os.makedirs('dist/quiz', exist_ok=True)
qb = open('quiz.html', encoding='utf8').read(); assert '\u2014' not in qb
open('dist/quiz/index.html', 'w', encoding='utf8').write(page('Love Myths Quiz: How Many Do You Still Believe?', 'Six things everybody says about love. True or false? A free one minute quiz, with the study behind every answer.', qurl, qb, {"@context": "https://schema.org", "@type": "WebPage", "name": "Love Myths Quiz", "url": qurl}, 'website').replace('(article)', '(quiz)').replace('This is one idea from the book THE ASS. The book is not out yet.', 'The book THE ASS is not out yet.'))

# the chapter book on the home page. Articles find their chapter by themselves, from "Chapter N" in their kicker line.
CH = json.load(open('chapters.json', encoding='utf8'))
links = {n: [] for n in range(1, 17)}
def tie(a, url, word):
    m = re.search(r'Chapter (\d+)', a.get('kicker', ''))
    if m: links[int(m.group(1))].append(f'<a href="{url}"><b>{word}</b>{html.escape(a["title"])}</a>')
for a in rooms: tie(a, f'/reading-room/{a["slug"]}/', 'Read')
for a in live: tie(a, f'/articles/{a["slug"]}/', 'Read')
links[6].append('<a href="#watch"><b>Watch</b>The Slot Machine Effect</a>')
links[10].append('<a href="#watch"><b>Watch</b>Body Count Only Matters for Women?</a>')
def chapter(i, c):
    n = i + 1; t, claim, text = (html.escape(x, quote=False) for x in c)
    nx = f'<button class="bk-next" type="button" data-go="{n % 16 + 1}">' + (f'Next: {html.escape(CH[n][0], quote=False)}' if n < 16 else 'Back to Chapter 1') + ' <span aria-hidden="true">&rarr;</span></button>'
    return f'''<li class="bk-i" id="chapter-{n}"><h3><button class="bk-h" type="button" aria-expanded="false" aria-controls="cp{n}"><span class="bk-n">{n}</span><span class="bk-t">{t}</span><span class="bk-p" aria-hidden="true"></span></button></h3>
<div class="bk-page" id="cp{n}"><div class="bk-in"><img src="/ch/{n}.svg" alt="" width="850" height="710" loading="lazy"><div class="bk-k">Chapter {n}</div><div class="bk-tt" aria-hidden="true">{t}</div><p class="bk-c"><span>Everybody says</span> <mark>{claim}</mark></p><p class="bk-x">{text}</p>{'<div class="bk-l">' + ''.join(links[n]) + '</div>' if links[n] else ''}<div class="bk-nav">{nx}</div></div></div></li>'''
BOOK = open('book_block.html', encoding='utf8').read().replace('/*ITEMS*/', '\n'.join(chapter(i, c) for i, c in enumerate(CH)))
assert '\u2014' not in BOOK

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
t = t.replace('/*BOOK*/', BOOK).replace('/*NEWCSS*/', open('new_blocks.css').read()).replace('/*WATCH*/', open('watch_block.html').read()).replace('/*ARTICLES*/', home_arts).replace('/*LOCALFONTS*/\n', '')
assert '\u2014' not in t
open('dist/index.html', 'w', encoding='utf8').write(t)

urls = [(SITE + '/', today), (SITE + '/articles/', today), (qurl, today)] + [(f"{SITE}/articles/{a['slug']}/", a['date']) for a in live]
open('dist/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in urls) + '</urlset>\n')
open('dist/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
print('built', len(live), 'of', len(arts), 'articles:', [a['slug'] for a in live])
