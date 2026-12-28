#!/usr/bin/env python3
"""Validate static files, local navigation, fragment targets and data counts."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, sys
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'_site'
class Page(HTMLParser):
    def __init__(self,path):
        super().__init__(); self.path=path; self.links=[]; self.ids=set(); self.duplicate=[]; self.lang=None; self.h1=0
        self.feed(path.read_text(encoding='utf-8'))
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='html': self.lang=a.get('lang')
        if tag=='h1': self.h1+=1
        if 'id' in a:
            if a['id'] in self.ids:self.duplicate.append(a['id'])
            self.ids.add(a['id'])
        for key in ('href','src'):
            if key in a:self.links.append(a[key])
pages={p.resolve():Page(p) for p in OUT.rglob('*.html')}
errors=[]
if len(pages)!=17: errors.append(f'Unexpected page count: {len(pages)} (expected 17)')
for path,obj in pages.items():
    if obj.duplicate: errors.append(f'{path}: duplicate IDs {obj.duplicate}')
    if not obj.lang: errors.append(f'{path}: missing language')
    if obj.h1!=1: errors.append(f'{path}: expected exactly 1 h1; got {obj.h1}')
    for link in obj.links:
        u=urlsplit(link)
        if u.scheme or u.netloc: continue
        target=(path.parent/unquote(u.path)).resolve() if u.path else path
        if target.is_dir():target=target/'index.html'
        if not target.exists(): errors.append(f'{path.relative_to(OUT)}: broken link {link}')
        elif u.fragment and target in pages and u.fragment not in pages[target].ids:errors.append(f'{path.relative_to(OUT)}: missing fragment {link}')
for f in (ROOT/'data').glob('*.json'):json.loads(f.read_text(encoding='utf-8'))
if errors:
    print('\n'.join(errors));sys.exit(1)
print(f'OK: {len(pages)} HTML files; all local href/src links and fragment targets exist; JSON files valid.')
