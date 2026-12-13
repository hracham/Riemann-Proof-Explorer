"""Generate the English edition from the finished Armenian page, without duplicating experiments."""
import json, re, zlib, html
from pathlib import Path
from html.parser import HTMLParser

ROOT=Path(__file__).resolve().parent
SITE=ROOT/'site'
TR=ROOT/'translations'
nodes=json.loads((TR/'en-nodes.json').read_text(encoding='utf-8'))
pairs=json.loads((TR/'en-ui.json').read_text(encoding='utf-8'))
armenian=re.compile(r'[\u0531-\u058f]')
missing=set()
def replace_ui(s):
    for a,b in sorted(pairs,key=lambda p:len(p[0]),reverse=True):
        s=s.replace(a,b)
    return s

class Translate(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.out=[]
        self.raw=None
    def handle_starttag(self,tag,attrs):
        raw=self.get_starttag_text()
        if tag=='html':
            raw=re.sub(r'lang=(["\'])hy\1','lang="en"',raw)
        if tag=='script' and 'glossary.js' in raw:
            raw=raw.replace('glossary.js','glossary-en.js')
        if tag in ('script','style'):
            self.raw=tag
        if armenian.search(raw):
            raw=replace_ui(raw)
        self.out.append(raw)
    def handle_startendtag(self,tag,attrs):
        self.out.append(replace_ui(self.get_starttag_text()))
    def handle_endtag(self,tag):
        self.out.append('</'+tag+'>')
        if self.raw==tag:self.raw=None
    def handle_data(self,data):
        if not armenian.search(data):
            self.out.append(data);return
        if self.raw=='script':
            self.out.append(replace_ui(data));return
        if self.raw=='style':
            self.out.append(data);return
        stripped=data.strip()
        key=f'{zlib.crc32(stripped.encode()):08x}'
        if key in nodes:
            lead=data[:len(data)-len(data.lstrip())]
            trail=data[len(data.rstrip()):]
            translated=nodes[key]
            # English grammar needs a space after certain inline elements.
            if stripped.startswith('-ն նշանակում') and not lead:lead=' '
            if stripped.startswith('-ում') and not lead:lead=' '
            self.out.append(lead+html.escape(translated,quote=False)+trail)
        else:
            missing.add(stripped);self.out.append(replace_ui(data))
    def handle_entityref(self,name):self.out.append('&'+name+';')
    def handle_charref(self,name):self.out.append('&#'+name+';')
    def handle_comment(self,data):self.out.append('<!--'+data+'-->')
    def handle_decl(self,decl):self.out.append('<!'+decl+'>')
    def handle_pi(self,data):self.out.append('<?'+data+'>')

def language_nav(s,english=False):
    marker='</nav>'
    if marker not in s:raise RuntimeError('Navigation not found')
    label='Language' if english else 'Լեզու'
    nav='<label class="lab-language-control" for="lab-language-picker">'+label+' <select id="lab-language-picker" aria-label="'+label+'"><option value="hy" lang="hy"'+('' if english else ' selected')+'>Հայերեն</option><option value="en" lang="en"'+(' selected' if english else '')+'>English</option></select></label>'
    css='<style>.lab-language-control{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--dim);white-space:nowrap}.lab-language-control select{font:500 13px var(--reading-font);padding:7px 10px;min-height:36px;border:1px solid #50657d;border-radius:8px;background:#1b2d41;color:#edf4fc;cursor:pointer}[data-lab-theme="light"] .lab-language-control select{background:#f5f2eb;border-color:#b5c6d7;color:#223c54}@media(max-width:530px){.lab-language-control{margin-left:0}.lab-language-control select{font-size:12px;padding:5px 7px}}</style>'
    script="""<script>(function(){var el=document.getElementById('lab-language-picker');if(!el)return;el.addEventListener('change',function(){var file=el.value==='en'?'index.html':'hy.html';var url=new URL(file,location.href);url.hash=location.hash;location.assign(url.href);});})();</script>"""
    return s.replace(marker,nav+marker,1).replace('</head>',css+'</head>',1).replace('</body>',script+'</body>',1)


def language_metadata(s, english=False):
    """Give each static edition its own share metadata and handle explicit language URLs."""
    base='https://hracham.github.io/Riemann-Proof-Explorer/'
    canonical=base+('' if english else 'hy.html')
    title='Riemann Lab — Interactive Mathematical Laboratory' if english else 'Ռիմանի վարկած — ինտերակտիվ լաբորատորիա'
    description='Explore the Riemann Hypothesis through numerical experiments, accessible mathematical explanations, Lean source code and research updates.' if english else 'Պարզ թվերի բաշխում, Ռիմանի զրոներ, Lean ապացույցի աղբյուրներ և վերարտադրելի ստուգում'
    if english:
        s=re.sub(r'<title>.*?</title>',lambda m:'<title>'+html.escape(title)+'</title>',s,count=1,flags=re.S)
    def meta(match):
        tag=match.group(0)
        if english and re.search(r'\bproperty=["\']og:title["\']',tag):
            return '<meta property="og:title" content="'+html.escape(title,quote=True)+'">'
        if english and re.search(r'\b(?:name=["\']description["\']|property=["\']og:description["\'])',tag):
            field='name="description"' if 'name=' in tag else 'property="og:description"'
            return '<meta '+field+' content="'+html.escape(description,quote=True)+'">'
        return tag
    s=re.sub(r'<meta\b[^>]*>',meta,s)
    tags='<link rel="canonical" href="'+canonical+'"><link rel="alternate" hreflang="hy" href="'+base+'hy.html"><link rel="alternate" hreflang="en" href="'+base+'"><meta property="og:url" content="'+canonical+'"><meta property="og:type" content="website"><meta property="og:locale" content="'+('en_US' if english else 'hy_AM')+'">'
    current='en' if english else 'hy'
    # A query parameter is only an alias; use the real static English URL for social previews.
    route="""<script>(function(){var url=new URL(location.href);var lang=url.searchParams.get('lang');if(lang!=='en'&&lang!=='hy')return;url.searchParams.delete('lang');if(lang!=='CURRENT'){var target=new URL(lang==='en'?'index.html':'hy.html',url);target.search=url.search;target.hash=url.hash;location.replace(target.href);}else{history.replaceState(history.state,'',url.href);}})();</script>""".replace('CURRENT',current)
    return s.replace('<head>','<head>'+route+tags,1)


def publish_bilingual(source):
    # The source is the final assembled HTML, not the base template.
    parser=Translate()
    parser.feed(source)
    parser.close()
    en=''.join(parser.out)
    if missing:
        print('Untranslated text nodes:',len(missing))
        for m in sorted(missing):print(repr(m))
        raise RuntimeError('English translation coverage incomplete')
    en=en.replace("fetch('curated-news.json'","fetch('curated-news-en.json'").replace("fetch('summary.json'","fetch('summary-en.json'")
    en=en.replace('if(words<150||words>240)return;','if(words<120||words>300)return;')
    glossary=(SITE/'glossary.js').read_text(encoding='utf-8')
    entries=json.loads((TR/'en-glossary.json').read_text(encoding='utf-8'))
    glossary,n=re.subn(r'const entries=.*?;\s*const terms=',lambda m:'const entries='+json.dumps(entries,ensure_ascii=False,separators=(',',':'))+';\nconst terms=',glossary,count=1,flags=re.S)
    if n!=1:raise RuntimeError('Glossary source changed')
    glossary=replace_ui(glossary).replace('value.startsWith(w,i)','value.toLowerCase().startsWith(w.toLowerCase(),i)')
    (SITE/'glossary-en.js').write_text(glossary,encoding='utf-8')
    curated=json.loads((SITE/'curated-news.json').read_text(encoding='utf-8'))
    translated=[]
    for item in curated['items']:
        if all(item.get(k+'_en') for k in ('title','summary','category','source')):
            translated.append({**item,**{k:item[k+'_en'] for k in ('title','summary','category','source')}})
        else:
            translated.append({**item,'title':item.get('title_en') or 'New reviewed publication — see original source','summary':item.get('summary_en') or 'English translation is not yet available. Consult the original source.','category':item.get('category_en') or 'Research','source':item.get('source_en') or 'Original source'})
    (SITE/'curated-news-en.json').write_text(json.dumps({'updated':curated.get('updated',''),'items':translated},ensure_ascii=False,indent=2),encoding='utf-8')
    latest=max(translated,key=lambda i:i['date'])
    paragraphs=[
        "On November 20, 2026, mathematician Levent Alpöge presented a claimed proof of the Riemann hypothesis and its generalization to Dirichlet L-functions in Lean, developed with Anthropic's Claude. The announcement included a computer-verifiable formal structure, not merely a mathematical text.",
        "On November 21, Lean FRO and the Mathlib Initiative announced checks of both the statement and the formal proof. Andrew Sutherland published additional independent technical checks, and a shorter Lean version appeared on November 25. These checks addressed the assumptions as well as the execution of the proof.",
        "Formal verification does not mean that every mathematical idea has already been explained in ordinary language. The G.R.H. Polymath initiative on Terence Tao's blog and Michael Rubinstein's guides aim to make the arguments accessible. Several key steps in Rubinstein's exposition still refer to the Lean code.",
        latest['summary'],
        "On December 4, the Clay Mathematics Institute emphasized the significance of the development without awarding the prize. Formal verification, independent mathematical scrutiny, and official prize recognition remain distinct.",
        "In summary, the formal result and independent technical checks are important milestones. A complete human-readable explanation and assessment by the mathematical community remain central next steps."
    ]
    (SITE/'summary-en.json').write_text(json.dumps({'paragraphs':paragraphs},ensure_ascii=False,indent=2),encoding='utf-8')
    english_page=language_metadata(language_nav(en,True),True)
    (SITE/'en.html').write_text(english_page,encoding='utf-8')
    (SITE/'hy.html').write_text(language_metadata(language_nav(source)),encoding='utf-8')
    return english_page
