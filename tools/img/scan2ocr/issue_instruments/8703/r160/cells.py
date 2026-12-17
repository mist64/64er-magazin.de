import sys,os,re
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(s): super().__init__(); s.t=[]; s.stack=[]; s.cell=None; s.cap=None; s.incap=False; s.fig=0
    def handle_starttag(s,tag,a):
        if tag=='figure': s.fig+=1; s.figcap=None
        if tag=='table': s.stack.append({'rows':[], 'cls':dict(a).get('class',''),'fig':s.fig>0,'cap':None})
        elif tag=='tr' and s.stack: s.stack[-1]['rows'].append([])
        elif tag in('td','th') and s.stack: s.cell=[tag,int(dict(a).get('colspan','1')),'']
        elif tag=='figcaption': s.incap=True; s.capt=''
    def handle_endtag(s,tag):
        if tag in('td','th') and s.cell is not None: s.stack[-1]['rows'][-1].append(s.cell); s.cell=None
        elif tag=='table': s.t.append(s.stack.pop()); s.t[-1]['figid']=s.fig
        elif tag=='figcaption':
            s.incap=False
            for t in s.t:
                if t['fig'] and t['cap'] is None and t.get('figid')==s.fig: t['cap']=s.capt.strip()
        elif tag=='figure': s.fig-=1
    def handle_data(s,d):
        if s.cell is not None: s.cell[2]+=d
        if s.incap: s.capt+=d
d='issues/8703'
for f in sorted(os.listdir(d)):
    if not f.endswith('.html'): continue
    p=P(); p.feed(open(os.path.join(d,f)).read())
    for i,t in enumerate(p.t):
        rows=t['rows']; cols=max(sum(c[1] for c in r) for r in rows) if rows else 0
        print('%s | T%d | %dx%d | class=%r | cap=%r'%(f,i+1,len(rows),cols,t['cls'],t['cap']))
        if '-v' in sys.argv:
            for ri,r in enumerate(rows): print('   r%d: %s'%(ri,' | '.join(re.sub(r'\s+',' ',c[2]).strip() for c in r)))
