#!/usr/bin/env python3
"""Create a single-file offline preview from the *actual* rendered pages."""
from pathlib import Path
import re, json, base64, argparse
from functools import lru_cache
from html import unescape,escape
from urllib.parse import urlsplit,unquote
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'_site'
parser=argparse.ArgumentParser()
parser.add_argument('output',nargs='?',default='imalab-website-preview.html')
args=parser.parse_args()
output=Path(args.output).resolve()
routes={}
for f in OUT.rglob('index.html'):
    rel=f.relative_to(OUT).parts[:-1]
    lang='en' if rel and rel[0]=='en' else 'ja'
    p=rel[-1] if rel and rel[-1]!='en' else 'home'
    routes[f.resolve()]=lang+'/'+p
@lru_cache(maxsize=None)
def data_asset(path):
    mimes={'.svg':'image/svg+xml','.webp':'image/webp','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg'}
    mime=mimes.get(path.suffix.lower())
    if mime is None or not path.is_relative_to(OUT/'assets') or not path.is_file():
        raise ValueError(f'Unrecognized offline asset: {path}')
    return f'data:{mime};base64,'+base64.b64encode(path.read_bytes()).decode()
pages={}
for f,route in routes.items():
    doc=f.read_text(encoding='utf-8')
    title=unescape(re.search(r'<title>(.*?)</title>',doc,re.S)[1])
    content=re.search(r'<body>(.*)</body>',doc,re.S)[1]
    def replace(m):
        attr,url=m.group(1),unescape(m.group(2))
        parsed=urlsplit(url)
        if parsed.scheme or parsed.netloc:return m.group(0)
        target=(f.parent/unquote(parsed.path)).resolve() if parsed.path else f
        if attr=='src':
            return f'src="{data_asset(target)}"'
        if target not in routes:raise ValueError(f'Unrecognized offline destination: {url}')
        hash_='#'+routes[target]+('~'+parsed.fragment if parsed.fragment else '')
        return f'href="{escape(hash_,quote=True)}"'
    content=re.sub(r'\b(href|src)="([^"]+)"',replace,content)
    pages[route]={'title':title,'content':content}
style=(ROOT/'assets/styles.css').read_text()
style+='\n.preview-label{padding:8px 17px;background:#e5eefb;color:#24466f;font-size:.82rem;text-align:center;border-bottom:1px solid #cbd9ec}'
safejson=json.dumps(pages,ensure_ascii=False).replace('</','<\\/')
head='<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Imaizumi Lab — Preview</title><style>'+style+'</style></head>'
html=head+'''<body>
<noscript><p>この単体プレビューにはJavaScriptが必要です。ZIP内の _site/index.html からは通常のページを利用できます。</p></noscript>
<div id="preview-root"></div>
<script>
'''+(ROOT/'assets/site.js').read_text().replace('</script','<\\/script')+'''
const pages='''+safejson+''';
let currentRoute=null;
function render(){
 const spec=location.hash.slice(1)||'ja/home';
 const [route,fragment]=spec.split('~');
 const key=Object.prototype.hasOwnProperty.call(pages,route)?route:'ja/home';
 const en=key.startsWith('en/');
 document.documentElement.lang=en?'en':'ja';
 document.documentElement.classList.add('js');
 document.title=pages[key].title+' — Preview';
 const label=en?'Offline preview · Not yet publicly deployed':'オフラインプレビュー · 本番公開前の確認用';
 if(currentRoute!==key){
  document.getElementById('preview-root').innerHTML='<div class="preview-label">'+label+'</div>'+pages[key].content;
  currentRoute=key;
  initPublicationFilter();
 }
 if(fragment){const item=document.getElementById(fragment);if(item)requestAnimationFrame(()=>item.scrollIntoView());}
 else window.scrollTo(0,0);
}
window.addEventListener('hashchange',render);
render();
</script></body></html>'''
output.write_text(html,encoding='utf-8')
print(f'Wrote {output}: {len(pages)} routes, {output.stat().st_size:,} bytes')
