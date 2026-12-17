import sys, os, glob, re, json, collections
REPO="/Users/mist/Documents/git/64er-magazin.de"
sys.path.insert(0, REPO+"/tools/img/scan2ocr/rules")
from r330_reprint_compare import extract
K=8
WORD=re.compile(r"\w+", re.U)
def toks(t): return [w.lower() for w in WORD.findall(t)]
def shingles(ws): return {" ".join(ws[i:i+K]) for i in range(len(ws)-K+1)}
ID=re.compile(r'<meta\s+name="64er\.id"\s+content="([^"]*)"')
def getid(p):
    m=ID.search(open(p,encoding="utf-8").read()); return m.group(1) if m else "?"
def order(issue):  # chronological key
    if issue.startswith("SH"):
        s=issue[2:]
        return (int(s),1) if len(s)==4 else (None,1)
    return (int(issue),0)
corpus=[p for p in glob.glob(REPO+"/issues/*/*.html") if "/issues/8703/" not in p and "/_tmp" not in p]
idx=collections.defaultdict(set)
names=[]
for n,p in enumerate(corpus):
    names.append(p)
    _,bl=extract(p)
    for b in bl:
        for s in shingles(toks(b.text)): idx[s].add(n)
print("corpus",len(corpus),"shingles",len(idx),file=sys.stderr)
res=[]
for p in sorted(glob.glob(REPO+"/issues/8703/*.html")):
    _,bl=extract(p)
    art=os.path.basename(p)
    blocks=[(b, toks(b.text)) for b in bl]
    totw=sum(len(w) for _,w in blocks) or 1
    per=collections.defaultdict(lambda: {"w":0,"blocks":[]})
    for bi,(b,ws) in enumerate(blocks):
        sh=shingles(ws)
        if not sh: continue
        cnt=collections.Counter()
        for s in sh:
            for n in idx.get(s,()): cnt[n]+=1
        for n,c in cnt.items():
            f=c/len(sh)
            if f>=0.25 and f<0.5 and len(ws)>=15:
                per[n]["w"]+=len(ws); per[n]["blocks"].append((bi,round(f,2),len(ws),b.text[:90]))
    for n,d in per.items():
        q=names[n]
        _,qb=extract(q); qw=sum(len(toks(b.text)) for b in qb) or 1
        res.append(dict(art=art,orig=q.split("/issues/")[1],oid=getid(q),
            frac_this=round(d["w"]/totw,3),frac_shorter=round(d["w"]/min(totw,qw),3),
            words=d["w"],nblocks=len(d["blocks"]),blocks=d["blocks"]))
res.sort(key=lambda r:-r["words"])
json.dump(res,open(os.path.dirname(__file__)+"/low.json","w"),ensure_ascii=False,indent=1)
for r in res:
    print(f'{r["words"]:6d} {r["frac_this"]:.3f} {r["frac_shorter"]:.3f} {r["nblocks"]:3d}  {r["art"][:45]:45s} -> {r["orig"][:60]} [{r["oid"]}]')
