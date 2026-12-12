import json, re, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse
p=Path('site/news.json')
old=json.loads(p.read_text()) if p.exists() else {'items':[]}
items={x['url']:x for x in old['items']}; status={}
feeds={'Nature':'https://www.nature.com/nature.rss','Terence Tao':'https://terrytao.wordpress.com/feed/','Lean Mathlib':'https://leanprover-community.github.io/blog/rss.xml','arXiv':'https://rss.arxiv.org/rss/math.NT'}
for name,url in feeds.items():
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'RiemannLab/1.0 (research news reader)'})
  with urllib.request.urlopen(req,timeout=30) as r: root=ET.fromstring(r.read(4000000))
  for e in root.iter():
   if e.tag.split('}')[-1] not in ('item','entry'): continue
   def get(*names):
    return next((''.join(c.itertext()).strip() for c in e if c.tag.split('}')[-1] in names),'')
   title=get('title'); desc=get('description','summary'); link=get('link') or next((c.get('href','') for c in e if c.tag.split('}')[-1]=='link' and c.get('rel','alternate')=='alternate'),'')
   if not re.search(r'riemann.{0,40}hypothesis|alp[oö]ge|grh polymath',title+' '+desc,re.I) or urlparse(link).scheme not in ('https','http'): continue
   items[link]={'title':title,'url':link,'source':name,'date':get('published','pubDate','updated'),'kind':'research' if name=='arXiv' else 'news'}
  status[name]='ok'
 except Exception as exc: status[name]='error: '+str(exc)[:160]
 print(f'{name}: {status[name]}')
if not any(v == 'ok' for v in status.values()):
 raise SystemExit('All feeds unavailable; preserving existing archive')
editorial_url='https://hracham.github.io/Riemann-Proof-Explorer/updates.html'
items[editorial_url]={
 'title':'Հայերեն ամփոփում․ ի՞նչ է կատարվում Ռիմանի հիպոթեզի հնարավոր ապացույցի շուրջ',
 'url':editorial_url,
 'source':'Riemann Lab · խմբագրական',
 'date':'2026-12-12',
 'kind':'analysis'
}
p.write_text(json.dumps({'checked':datetime.now(timezone.utc).isoformat(),'sources':status,'items':list(items.values())},ensure_ascii=False,indent=2)+'\n', encoding='utf-8')
