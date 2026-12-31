#!/usr/bin/env python3
"""Generate the entire bilingual static site from plain JSON and local assets."""
from pathlib import Path
from html import escape
from collections import defaultdict
from urllib.parse import urlparse
import json, math, shutil

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'_site'
LANGS=('ja','en')
PAGES=('','research','publications','people','log','lecture','join','contact')
NAV={
 '':{'ja':'ホーム','en':'Home'},'research':{'ja':'研究','en':'Research'},
 'publications':{'ja':'論文','en':'Publications'},'people':{'ja':'メンバー','en':'People'},
 'log':{'ja':'活動・成果','en':'Activity'},'lecture':{'ja':'講義','en':'Teaching'},
 'join':{'ja':'募集','en':'Join'},'contact':{'ja':'連絡先','en':'Contact'}}
DES={
 'research':('今泉研究室の3つの研究領域と代表論文を紹介します。','Explore the Imaizumi Lab’s three research areas and selected papers.'),
 'publications':('今泉允聡が著者に含まれる、採択済みまたは出版済みの英語論文を年別に掲載しています。','Accepted or published English-language papers authored or co-authored by Masaaki Imaizumi, listed by year.'),
 'people':('研究室で研究を進める教員・研究員、学生、学術職員。','The faculty, researchers, students, and academic staff of the laboratory.'),
 'log':('研究の成果、学位論文、メンバーの受賞歴と過去のニュース。','Theses, awards, alumni and an archive of lab news.'),
 'lecture':('担当講義、ガイダンス資料、過年度の案内。','Courses, guidance materials and teaching archives.'),
 'join':('統計学・機械学習の理論と方法に関心のある方へ。','For prospective students and researchers interested in statistics and machine learning.'),
 'contact':('お問い合わせ、アクセス、関連機関へのリンク。','Contact details, campus access and related institutions.')}
def load(name): return json.loads((ROOT/'data'/f'{name}.json').read_text(encoding='utf-8'))
LAB=load('lab'); RESEARCH=load('research'); PUBS=load('publications'); ACT=load('activity'); LECT=load('lecture')
def e(v): return escape(str(v),quote=True)
def txt(v,l): return v.get(l,v.get('ja',v.get('en',''))) if isinstance(v,dict) else v
def t(v,l): return e(txt(v,l))
def pick(l,ja,en): return ja if l=='ja' else en
def depth(l,p): return (1 if l=='en' else 0)+(1 if p else 0)
def base(l,p): return '../'*depth(l,p)
def rel(l,p,other,lang=None,anchor=None):
    lang=lang or l
    return base(l,p)+('en/' if lang=='en' else '')+(other+'/' if other else '')+'index.html'+('#'+anchor if anchor else '')
def ext(url,label):
    if not url or urlparse(url).scheme not in ('http','https','mailto'): return e(label)
    return f'<a href="{e(url)}">{e(label)}</a>'
def url_label(item,l): return ext(item.get('url'),txt(item['label'],l))
def affiliation_label(item,l):
    label=txt(item['label'],l)
    if item.get('secondary_url'):
        main,secondary=label.split(' / ',1)
        return ext(item['url'],main)+' / '+ext(item['secondary_url'],secondary)
    return url_label(item,l)
def links(items,l,key='label'):
    if not items: return ''
    return '<ul class="resource-list">'+''.join('<li>'+ (ext(x['url'],txt(x[key],l)) if x.get('url') else f'<span>{t(x[key],l)}</span>')+'</li>' for x in items)+'</ul>'
def logo(b): return f'<img class="brand-mark" src="{b}assets/logo.svg" alt="" width="39" height="39">'
def header(l,p):
    b=base(l,p)
    def nav():
        return ''.join(f'<a href="{e(rel(l,p,k))}"'+(' aria-current="page"' if k==p else '')+f'>{t(NAV[k],l)}</a>' for k in PAGES)
    return f'''<a class="skip" href="#main">{pick(l,'本文へ移動','Skip to content')}</a>
<header class="site-header"><div class="wrap header-inner">
  <a class="brand" href="{e(rel(l,p,''))}">{logo(b)}<span><strong>Imaizumi Lab</strong><small>{pick(l,'東京大学・今泉研究室','The University of Tokyo')}</small></span></a>
  <nav class="main-nav" aria-label="{pick(l,'主要ナビゲーション','Main navigation')}">{nav()}</nav>
  <details class="mobile-menu"><summary>{pick(l,'メニュー','Menu')}</summary><nav aria-label="{pick(l,'主要ナビゲーション','Main navigation')}">{nav()}</nav></details>
  <div class="lang-switch"><a href="{e(rel(l,p,p,'ja'))}" lang="ja" {'aria-current="true"' if l=='ja' else ''}>JP</a><span class="bar">/</span><a href="{e(rel(l,p,p,'en'))}" lang="en" {'aria-current="true"' if l=='en' else ''}>EN</a></div>
</div></header>'''
def footer(l,p):
    c=LAB['contact']; social=LAB['social']
    return f'''<footer class="footer"><div class="wrap">
<div class="footer-grid"><div><h2>Imaizumi Lab</h2><p>{t(LAB['subtitle'],l)}<br>{t(c['room'],l)}<br>{t(c['address'],l)}</p></div>
<div><h3>{pick(l,'所属','Affiliation')}</h3><ul>{''.join('<li>'+affiliation_label(x,l)+'</li>' for x in LAB['affiliation'])}</ul></div>
<div><h3>{pick(l,'お問い合わせ','Connect')}</h3><ul><li>{ext('mailto:'+c['email'],c['email'])}</li>{''.join('<li>'+url_label(x,l)+'</li>' for x in social)}<li><a href="{rel(l,p,'contact')}">{t(NAV['contact'],l)}</a></li></ul></div></div>
<div class="foot-end"><span>© Imaizumi Laboratory · The University of Tokyo</span><span>{pick(l,'統計数理・機械学習','Mathematical Statistics & Machine Learning')}</span></div>
</div></footer>'''
def eyebrow(l,k): return f'<p class="eyebrow">{e(k)}</p>'
def page_intro(l,p):
    return f'<section class="page-intro"><div class="wrap">{eyebrow(l,NAV[p]["en"])}<h1>{t(NAV[p],l)}</h1><p>{e(pick(l,*DES[p]))}</p></div></section>'
def page(l,p,body):
    loc=('/en' if l=='en' else '')+('/'+p if p else '')+'/'
    title=('Imaizumi Lab | '+t(LAB['subtitle'],l)) if not p else (t(NAV[p],l)+' | Imaizumi Lab')
    description=txt(LAB['intro'],l) if not p else pick(l,*DES[p])
    b=base(l,p)
    # Relative navigation works on the default project URL, custom domain, and local files.
    return f'''<!doctype html>
<html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>
<meta name="description" content="{e(description)}"><meta name="theme-color" content="#f4f7fb">
<link rel="icon" href="{b}assets/logo.svg" type="image/svg+xml"><link rel="stylesheet" href="{b}assets/styles.css"><script src="{b}assets/site.js" defer></script></head>
<body>{header(l,p)}<main id="main">{body}</main>{footer(l,p)}</body></html>'''
def art():
    """Original futuristic wireframe of an abstract mathematical manifold (not empirical data)."""
    # Orthographic/perspective blend: a gently warped torus, shown as a luminous 3D mesh.
    W,H=1440,510
    def project(u,v):
        R=122+6*math.sin(3*u+0.4)
        r=44+5*math.sin(2*u-0.3)*math.cos(v)
        x=(R+r*math.cos(v))*math.cos(u)
        y=(R+r*math.cos(v))*math.sin(u)
        z=r*math.sin(v)+9*math.sin(2*u)
        tilt=0.84
        Y=y*math.cos(tilt)-z*math.sin(tilt)
        Z=y*math.sin(tilt)+z*math.cos(tilt)
        angle=-0.28
        X2=x*math.cos(angle)-Y*math.sin(angle)
        Y2=x*math.sin(angle)+Y*math.cos(angle)
        k=1.23*540/(540-Z)
        return 330+k*X2,199+k*Y2,Z
    def path(points,stroke,width,opacity,dash=''):
        coords=' '.join(f'{x:.2f},{y:.2f}' for x,y,*_ in points)
        return f'<polyline points="{coords}" fill="none" stroke="{stroke}" stroke-width="{width}" opacity="{opacity}" stroke-linecap="round" stroke-linejoin="round"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>'
    def grid():
        items=[]
        for i in range(-18,9):
            a=1030+i*58; b=1030+i*122
            items.append(f'<path d="M {a} 28 L {b} 510" stroke="#7399d8" stroke-opacity=".09"/>')
        for j in range(14):
            h=28+482*(j/13)**1.55
            items.append(f'<path d="M0 {h:.2f}H1440" stroke="#7399d8" stroke-opacity=".075"/>')
        return ''.join(items)
    # Mesh lines: rear trajectories are subdued, front-facing points brighter.
    rear=[]; front=[]
    for n in range(30):
        u=2*math.pi*n/30
        pts=[project(u,2*math.pi*j/64) for j in range(65)]
        depth=sum(z for _,_,z in pts)/len(pts)
        target=front if depth>0 else rear
        target.append(path(pts,'#80d4ff' if depth>0 else '#367ce2',.92 if n%5 else 1.4,.68 if depth>0 else .32))
    for n in range(15):
        v=2*math.pi*n/15
        pts=[project(2*math.pi*j/110,v) for j in range(111)]
        for offset in range(0,110,5):
            segment=pts[offset:offset+6]
            depth=sum(z for _,_,z in segment)/len(segment)
            target=front if depth>0 else rear
            target.append(path(segment,'#b1e5ff' if depth>0 else '#507fe7',.8 if n%3 else 1.3,.72 if depth>0 else .29))
    particles=[]
    for n in range(39):
        a=(n*37)%360*math.pi/180
        rad=146+((n*43)%91)
        x=330+rad*math.cos(a)
        y=199+rad*.69*math.sin(a)
        r=.75+(n%6==0)*1.45
        particles.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="#a1d8ff" opacity="{.32+(n%4)*.13:.2f}"/>')
    nodes=[]
    for n in range(18):
        u=2*math.pi*n/18; v=2*math.pi*((n*5)%15)/15
        x,y,z=project(u,v)
        if z>0:
            nodes.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5.4" fill="#63c9ff" opacity=".11"/><circle cx="{x:.2f}" cy="{y:.2f}" r="1.7" fill="#e1f6ff" opacity=".98"/>')
    ornaments='''<g fill="none" stroke-linecap="round">
<ellipse cx="330" cy="199" rx="238" ry="112" transform="rotate(-21 330 199)" stroke="#71baff" stroke-opacity=".36" stroke-width="1.1"/>
<ellipse cx="330" cy="199" rx="245" ry="121" transform="rotate(17 330 199)" stroke="#507fe5" stroke-opacity=".37" stroke-width="1" stroke-dasharray="2 8"/>
<circle cx="330" cy="199" r="181" stroke="#8ebfff" stroke-opacity=".16" stroke-dasharray="3 9"/>
<circle cx="330" cy="199" r="202" stroke="#6f9fe6" stroke-opacity=".12"/>
<path d="M43 86V43h43M574 43h43v43M43 335v34h43M574 369h43v-34" stroke="#8bb6f3" stroke-opacity=".55" stroke-width="1.1"/>
<path d="M43 104h13M43 119h7M43 134h13M617 104h-13M617 119h-7M617 134h-13" stroke="#91b8ff" stroke-opacity=".32"/>
<path d="M66 298h40l14-14h35M500 75h36l12 12h50" stroke="#73b8ff" stroke-opacity=".32"/>
<path d="M92 303h6M101 303h6M109 303h6M547 92h15M566 92h7" stroke="#7fb6ff" stroke-width="2" stroke-opacity=".4"/>
</g>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMaxYMid slice" aria-hidden="true" focusable="false">
<defs>
  <radialGradient id="hero-bg" cx=".76" cy=".48" r=".88"><stop offset="0" stop-color="#1b3e78"/><stop offset=".51" stop-color="#11264e"/><stop offset="1" stop-color="#07152e"/></radialGradient>
  <radialGradient id="hero-halo"><stop offset="0" stop-color="#4699ff" stop-opacity=".18"/><stop offset="1" stop-color="#4699ff" stop-opacity="0"/></radialGradient>
  <linearGradient id="hero-rim" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#4e8cff" stop-opacity=".08"/><stop offset=".48" stop-color="#b7edff" stop-opacity=".85"/><stop offset="1" stop-color="#4676f0" stop-opacity=".12"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#hero-bg)"/>
{grid()}
<!-- The full horizontal illustration includes the calm left field and a luminous right mesh. -->
<path d="M0 355 C265 310 442 395 695 285 S1145 124 1440 190" fill="none" stroke="#7daeff" stroke-width="1" stroke-opacity=".09"/>
<path d="M0 112 C260 200 414 124 665 183 S1110 365 1440 293" fill="none" stroke="#7daeff" stroke-width="1" stroke-opacity=".07"/>
<g transform="translate(615 -2) scale(1.26)">
<ellipse cx="330" cy="205" rx="250" ry="186" fill="url(#hero-halo)"/>
{ornaments}
{''.join(particles)}
{''.join(rear)}
<ellipse cx="330" cy="199" rx="243" ry="112" transform="rotate(-21 330 199)" fill="none" stroke="#4e9dff" stroke-width="4" opacity=".07"/>
<ellipse cx="330" cy="199" rx="243" ry="112" transform="rotate(-21 330 199)" fill="none" stroke="url(#hero-rim)" stroke-width="1.35"/>
{''.join(front)}
{''.join(nodes)}
<circle cx="542" cy="130" r="5.3" fill="#6cbfff" opacity=".23"/><circle cx="542" cy="130" r="2.2" fill="#d9f5ff"/>
<circle cx="119" cy="268" r="4.3" fill="#6cbfff" opacity=".2"/><circle cx="119" cy="268" r="1.8" fill="#d9f5ff"/>
</g>
</svg>'''
def topic_cards(l,p):
    cards=[]
    for x in RESEARCH:
        art_info=x['illustration']
        art_src=e(base(l,p)+'assets/'+art_info['file'])
        cards.append(f'''<a class="topic-card home-research-card" href="{rel(l,p,'research',anchor=x['id'])}">
        <img class="home-research-image" src="{art_src}" alt="" width="{e(art_info['width'])}" height="{e(art_info['height'])}" loading="lazy" decoding="async">
        <h3>{t(x['title'],l)}</h3><p>{t(x['summary'],l)}</p><span class="card-tail">{pick(l,'研究内容を見る','Explore this area')}</span>
      </a>''')
    return '<div class="topic-grid home-research-grid">'+''.join(cards)+'</div>'
def section_head(l,title,kicker,sub='',link=None):
    return f'<div class="section-header"><div><span class="kicker">{e(kicker)}</span><h2>{e(title)}</h2>'+ (f'<p class="sub">{e(sub)}</p>' if sub else '')+'</div>'+ (f'<a class="more" href="{e(link[0])}">{e(link[1])} →</a>' if link else '')+'</div>'
def home(l):
    p=''; title=t(LAB['title'],l)
    social_url=LAB['social'][0]['url']
    social_handle='@'+urlparse(social_url).path.strip('/').split('/')[-1]
    return f'''<section class="hero">
      <div class="hero-art" aria-hidden="true">{art()}</div>
      <div class="wrap hero-content">
        <div class="hero-copy">{eyebrow(l,'THE UNIVERSITY OF TOKYO · IMAIZUMI LAB')}<h1>{title}</h1>
        <p class="tagline">{t(LAB['subtitle'],l)}</p><p class="lead">{t(LAB['intro'],l)}</p>
        <div class="actions"><a class="btn" href="{rel(l,p,'research')}">{pick(l,'研究を知る','Our research')}</a><a class="btn alt" href="{rel(l,p,'join')}">{pick(l,'研究室に参加する','Join the lab')}</a></div></div>
      </div>
      <div class="figure-note"><span>{pick(l,'数理モデルの概念図','Mathematical model · Conceptual illustration')}</span></div>
    </section>
    <section class="home-updates" aria-labelledby="home-updates-title">
      <div class="wrap"><div class="home-updates-panel">
        <div><h2 id="home-updates-title">{pick(l,'研究室の新着情報','Latest updates')}</h2>
          <p>{pick(l,'研究室の最新情報はX（旧Twitter）で発信しています。','Follow the lab’s latest updates on X (formerly Twitter).')}</p></div>
        <a class="home-x-link" href="{e(social_url)}">
          <span class="home-x-mark" aria-hidden="true">X</span>
          <span class="home-x-text"><strong>{e(social_handle)}</strong><span>{pick(l,'Xで新着情報を見る','View updates on X')}</span></span>
        </a>
      </div></div>
    </section>
    <section class="section"><div class="wrap">{section_head(l,pick(l,'研究領域','Research areas'),'RESEARCH',pick(l,'人工知能の仕組み、推論の信頼性、構造をもつデータの解析を数理的に研究します。','We study how AI works, how to make reliable inferences, and how to analyze structured data.'),(rel(l,p,'research'),pick(l,'研究紹介','Explore research')))}
      {topic_cards(l,p)}</div></section>
    <section class="section"><div class="wrap"><div class="callout"><div><span class="kicker" style="color:#aecfff">JOIN US</span><h2>{pick(l,'学生・研究員募集','Student and researcher recruitment')}</h2><p>{pick(l,'統計学・機械学習の研究に関心のある学生、研究者の方を歓迎します。進学・募集情報はこちらから。','We welcome students and researchers interested in statistics and machine learning. Learn about admission and recruitment.')}</p></div><a href="{rel(l,p,'join')}" class="btn">{pick(l,'募集・進学案内','Join the laboratory')}</a></div></div></section>'''
def research_paper(x,l):
    description=f'<p>{t(x["description"],l)}</p>' if x.get('description') else ''
    venue=txt(x['status'],l)
    year=str(x['year'])
    meta=' · '.join(e(part) for part in [x['authors'], *([] if year in venue else [year]), venue])
    return f'''<li class="research-paper">
      <h3>{ext(x['url'],x['title'])}</h3>
      <p class="research-paper-meta">{meta}</p>
      {description}
    </li>'''
def research(l):
    p='research'
    nav=''.join(f'<a href="#{e(x["id"])}">{t(x["title"],l)}</a>' for x in RESEARCH)
    areas=[]
    for x in RESEARCH:
        slug=e(x['id'])
        aliases=''.join(f'<span class="research-legacy-anchor" id="{e(a)}" aria-hidden="true"></span>' for a in x['legacy_anchors'])
        paragraphs=''.join(f'<p>{t(v,l)}</p>' for v in x['paragraphs'])
        papers=''.join(research_paper(v,l) for v in x['papers'])
        paper_label=pick(l,'代表論文','Selected papers')
        art_info=x['illustration']
        art_src=e(base(l,p)+'assets/'+art_info['file'])
        previous=links(x['resources'],l,'title')
        resources=(f'<details class="details research-resources"><summary>{pick(l,"関連資料","Related resources")}</summary><div class="details-body">{previous}</div></details>' if previous else '')
        areas.append(f'''<section class="panel section-anchor research-area" id="{slug}" aria-labelledby="{slug}-title">
          {aliases}
          <div class="research-area-intro">
            <div class="research-area-copy"><h2 id="{slug}-title">{t(x["title"],l)}</h2>{paragraphs}</div>
            <figure class="research-illustration">
              <img src="{art_src}" alt="{t(art_info["alt"],l)}" width="{e(art_info["width"])}" height="{e(art_info["height"])}" loading="lazy" decoding="async">
              <figcaption>{pick(l,'概念図','Conceptual illustration')}</figcaption>
            </figure>
          </div>
          <details class="details research-paper-box">
            <summary>{paper_label}</summary>
            <div class="details-body"><ul class="research-papers">{papers}</ul></div>
          </details>
          {resources}
        </section>''')
    return page_intro(l,p)+f'''<div class="wrap content research-content">
      <nav class="research-nav" aria-label="{pick(l,'研究領域への移動','Jump to a research area')}">{nav}</nav>
      <div class="stack research-areas">{''.join(areas)}</div>
      <p class="research-all-papers"><a class="btn alt" href="{rel(l,p,'publications')}">{pick(l,'論文一覧を見る','View publications')}</a></p>
    </div>'''
def person(x,l):
    name=x['name']; role=t(x['role'],l)
    nameblock=ext(x.get('url'),name) if x.get('url') else e(name)
    monogram=''.join(w[0] for w in name.split()[:2]) if ' ' in name else name[:1]
    # Monogram, not a portrait; no generated photos of real researchers.
    return f'<article class="person"><div class="avatar" aria-hidden="true">{e(monogram)}</div><div><h3>{nameblock}</h3><p>{role}</p></div></article>'
def alumnus(x,l):
    name=x['name']
    nameblock=ext(x['url'],name) if x.get('url') else e(name)
    return f'<article class="person former-person"><div class="avatar" aria-hidden="true">{e(name[:1])}</div><div><h4>{nameblock}</h4><p>{t(x["detail"],l)}</p></div></article>'

def former_people(l):
    categories=(
        ('phd-graduates','博士課程修了生','PhD Graduates'),
        ('former-faculty-researchers','元教員・研究員','Former Faculty and Researchers'),
    )
    sections=[]
    for key,ja,en in categories:
        cards=''.join(alumnus(x,l) for x in ACT['alumni'] if x['category']==key)
        sections.append(f'<section class="former-people-group"><h3>{pick(l,ja,en)}</h3><div class="former-people-grid">{cards}</div></section>')
    return f'<section class="people-group former-members"><h2>{pick(l,"旧メンバー","Former Members")}</h2>{"".join(sections)}</section>'

def people(l):
    p='people'
    groups=''.join(f'<section class="people-group"><h2>{t(g["group"],l)}</h2><div class="people-grid">'+''.join(person(x,l) for x in g['members'])+'</div></section>' for g in LAB['people'])
    note=pick(l,'所属・役職は現サイトに掲載されていた情報です。','Affiliations and roles are as listed in the original lab website. Japanese name spellings are retained.')
    return page_intro(l,p)+f'<div class="wrap content"><p class="notice">{note}</p>{groups}{former_people(l)}</div>'

def pub_card(x,l):
    link=ext(x.get('url'),x['title'])
    return f'<article class="pub-card" data-pub-item><h3>{link}</h3><p>{e(x["authors"])}</p><div class="pub-meta">{e(x["venue"])}</div></article>'
def publications(l):
    p='publications'
    groups=year_groups(PUBS)
    jump=''.join(f'<a href="#papers-{year}" data-pub-jump="{year}">{year}</a>' for year,_ in groups)
    rows=''.join(f'''<section class="publication-year section-anchor" id="papers-{year}" data-pub-group="{year}" aria-labelledby="papers-{year}-heading">
      <h2 id="papers-{year}-heading">{year}</h2><div class="pub-list">{''.join(pub_card(x,l) for x in records)}</div>
      </section>''' for year,records in groups)
    all_label=pick(l,'今泉允聡の研究業績ページ','Masaaki Imaizumi’s research page')
    return page_intro(l,p)+f'''<div class="wrap content publications-content">
      <p class="publication-source">{ext('https://sites.google.com/view/mimaizumi/research',all_label)}</p>
      <div class="filter-wrap"><label for="pub-search">{pick(l,'論文検索','Search papers')}</label><input id="pub-search" type="search" data-pub-filter placeholder="{pick(l,'タイトル・著者・掲載先・年','Title, author, venue, year')}"><span class="count" data-count aria-live="polite"></span></div>
      <nav class="publication-jump" aria-label="{pick(l,'出版年へ移動','Jump to publication year')}">{jump}</nav>
      <div class="publication-years">{rows}</div>
      <p class="no-results hidden" data-empty>{pick(l,'該当する論文がありません。','No matching publications.')}</p>
    </div>'''
def year_groups(items):
    res=defaultdict(list)
    for i in items: res[i['year']].append(i)
    return sorted(res.items(),reverse=True)
def details(summary,body,open_=False):
    return f'<details class="details"{" open" if open_ else ""}><summary>{e(summary)}</summary><div class="details-body">{body}</div></details>'
def activity(l):
    p='log'
    theses=[]
    for i,(year,rows) in enumerate(year_groups(ACT['theses'])):
        title=pick(l,f'{year}年度卒業（{len(rows)}件）',f'FY {year} graduates ({len(rows)})')
        body=''.join(f'<div class="record"><strong>{e(x["name"])}</strong><span class="record-tag">{t(x["degree"],l)}</span><p class="record-title" lang="ja">{e(x["title"])}</p></div>' for x in rows)
        theses.append(details(title,body,i==0))
    awards=[]
    for i,(year,rows) in enumerate(year_groups(ACT['awards'])):
        title=pick(l,f'{year}年度（{len(rows)}件）',f'FY {year} ({len(rows)})')
        body=''.join(f'<div class="record"><strong>{e(x["name"])}</strong><p class="record-title">{t(x["detail"],l)}</p></div>' for x in rows)
        awards.append(details(title,body,i<2))
    archived=defaultdict(list)
    for x in ACT['news']: archived[x['date'][:4]].append(x)
    news=[]
    for year,rows in sorted(archived.items(),reverse=True):
        body=''.join(f'<div class="news-item"><time datetime="{e(x["date"])}">{e(x["date"])}</time><span>{ext(x.get("url"),txt(x["title"],l))}</span></div>' for x in rows)
        news.append(details(year,body))
    alumni=''.join(f'<div class="record"><strong>{e(x["name"])}</strong><p>{t(x["detail"],l)}</p></div>' for x in ACT['alumni'])
    return page_intro(l,p)+f'''<div class="wrap content"><section class="section-block"><h2>{pick(l,'学位論文','Theses')}</h2><p class="notice">{pick(l,'年度別に掲載しています。','Original thesis titles are retained in Japanese.')}</p><div class="stack">{''.join(theses)}</div></section>
    <section class="section-block"><h2>{pick(l,'学生・メンバー受賞歴','Awards')}</h2><div class="stack">{''.join(awards)}</div></section>
    <section class="section-block"><h2>{pick(l,'アラムナイ','Alumni')}</h2><div class="panel">{alumni}</div></section>
    <section class="section-block"><h2>{pick(l,'過去の新着情報','News archive')}</h2><p class="notice">{pick(l,'2022年3月までに旧サイトに掲載されたニュース。新着情報はXもご確認ください。','News posted on the previous site through March 2022. See X for further updates.')} {' · '.join(url_label(x,l) for x in LAB['social'])}</p><div class="stack">{''.join(news)}</div></section></div>'''
def lecture(l):
    p='lecture'; groups=[]
    for i,(year,rows) in enumerate(year_groups(LECT)):
        cards=''.join(f'<article class="course-panel record"><h3>{t(x["title"],l)}</h3><p>{t(x["summary"],l)}</p><ul>'+''.join(f'<li>{t(n,l)}</li>' for n in x['notes'])+'</ul>'+links(x['links'],l)+'</article>' for x in rows)
        groups.append(details(pick(l,f'{year}年度',f'FY {year}'),cards,i==0))
    return page_intro(l,p)+f'<div class="wrap content"><div class="bar-note">{pick(l,"過年度の案内・提出フォームはアーカイブです。最新の履修・オンライン授業の詳細はUTASや担当教員へご確認ください。","Past announcements and submission forms are archived. Consult UTAS or the course instructor for current enrolment and online access details.")}</div><div class="stack">{"".join(groups)}</div></div>'
def join(l):
    p='join'
    life=LAB['student_life']
    activity_cards=''.join(f'''<article class="join-card">
      <p class="join-frequency">{t(x["frequency"],l)}</p>
      <h3>{t(x["title"],l)}</h3><p>{t(x["description"],l)}</p>
    </article>''' for x in life['activities'])
    theme_cards=''.join(f'''<article class="join-card">
      <h3>{t(x["title"],l)}</h3><p>{t(x["description"],l)}</p>
    </article>''' for x in life['themes'])
    def recruitment_cards(items):
        return ''.join(f'<article class="panel"><h3>{t(x["title"],l)}</h3>'+''.join(f'<p>{t(v,l)}</p>' for v in x['paragraphs'])+links(x['links'],l)+'</article>' for x in items)
    admissions=recruitment_cards(LAB['join'][:4])
    other=recruitment_cards(LAB['join'][4:])
    return page_intro(l,p)+f'''<div class="wrap content join-content">
    <section class="join-section join-intro">
      <h2>{t(life["title"],l)}</h2><p>{t(life["intro"],l)}</p>
    </section>
    <section class="join-section">
      <h2>{t(life["activities_title"],l)}</h2>
      <div class="join-activity-grid">{activity_cards}</div>
    </section>
    <section class="join-section">
      <h2>{t(life["themes_title"],l)}</h2>
      <div class="join-theme-grid">{theme_cards}</div>
      <p class="join-theme-note">{t(life["themes_note"],l)}</p>
    </section>
    <section class="join-section join-mentoring">
      <h2>{t(life["mentorship_title"],l)}</h2><p>{t(life["mentorship"],l)}</p>
    </section>
    <section class="join-section join-admissions">
      <h2>{pick(l,"入学・進学方法","Admissions and degree programs")}</h2><div class="stack">{admissions}</div>
    </section>
    <section class="join-section">
      <h2>{pick(l,"研究員募集・共同研究","Research positions and collaboration")}</h2><div class="stack">{other}</div>
    </section>
    <div class="section-block"><div class="callout"><div><h2>{pick(l,"見学・お問い合わせ","Visit or contact us")}</h2><p>{pick(l,"研究内容や進学・共同研究に関するご相談を歓迎します。","For questions about research, applications, or collaboration, please contact the lab.")}</p></div><a class="btn" href="{rel(l,p,"contact")}">{pick(l,"連絡先","Contact")}</a></div></div></div>'''
def contact(l):
    p='contact'; c=LAB['contact']
    related=''.join(f'<a class="link-tile" href="{e(x["url"])}">{t(x["label"],l)}</a>' for x in LAB['links'])
    return page_intro(l,p)+f'''<div class="wrap content"><div class="two-col">
    <section class="panel"><span class="kicker">EMAIL</span><h2>{pick(l,'メール','Email')}</h2><p class="contact-email">{ext('mailto:'+c['email'],c['email'])}</p><p>{pick(l,'今泉允聡（研究室主宰）','Masaaki Imaizumi (Principal Investigator)')}</p>{links(LAB['social'],l)}</section>
    <section class="panel"><span class="kicker">ACCESS</span><h2>{pick(l,'アクセス','Access')}</h2><p>{t(c['address'],l)}<br>{t(c['room'],l)}</p><h3>{pick(l,'所属','Affiliation')}</h3><ul>{''.join('<li>'+affiliation_label(x,l)+'</li>' for x in LAB['affiliation'])}</ul></section></div>
    <section class="section-block"><h2>{pick(l,'関連リンク','Related links')}</h2><div class="links-grid">{related}</div></section></div>'''
def build():
    OUT.mkdir(exist_ok=True)
    shutil.copytree(ROOT/'assets',OUT/'assets',dirs_exist_ok=True)
    (OUT/'.nojekyll').write_text('',encoding='utf-8')
    builders={'':home,'research':research,'publications':publications,'people':people,'log':activity,'lecture':lecture,'join':join,'contact':contact}
    for l in LANGS:
        for p in PAGES:
            d=OUT/('en' if l=='en' else '')/p
            d.mkdir(parents=True,exist_ok=True)
            (d/'index.html').write_text(page(l,p,builders[p](l)),encoding='utf-8')
    error='<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>404 | Imaizumi Lab</title></head><body style="font:18px system-ui;margin:40px"><h1>404 · Page not found</h1><p>ページが見つかりません。</p><a href="https://www.imalab.org/">Imaizumi Lab</a></body></html>'
    (OUT/'404.html').write_text(error,encoding='utf-8')
    print(f'Generated {len(LANGS)*len(PAGES)} pages in {OUT}')
if __name__=='__main__': build()
