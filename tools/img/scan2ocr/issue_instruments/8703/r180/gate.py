"""r180 byline gate for one issue dir: (a) XXX, (b) meta==address tokens, (c1) byline shapes outside <address>.
Exit 1 if any gate is red. Usage: gate.py <issue_dir>"""
import io, os, re, sys, html
d = sys.argv[1]
rc = 0
CODES = 'sc|aa|gk|ah|dm|kn|pd|hm|jk|og|ks|aw|bj|rf|nj|sk|tr|bs|do|mw'
ROLE = re.compile(r',\s*(Chefredakteur|Redaktionsdirektor)$')
def addr_tokens(s):
    out = []
    for a in re.findall(r'<address class="author">(.*?)</address>', s, re.S):
        inner = html.unescape(re.sub(r'<[^>]+>', '', a)).strip()
        inner = ROLE.sub('', inner).strip().strip('()')
        out += [x.strip() for x in re.split(r'[/,]', inner) if x.strip()]
    return out
SHAPES = [
  ('slash',   re.compile(r'\([^()<>\n]{0,60}/\s?[a-z]{2}\)')),                       # (Name/xx), (Name/Name/xx)
  ('comma',   re.compile(r'\([A-ZÄÖÜ][^()<>/\n]{1,40}, [a-z]{2}\)')),                 # (Name, xx)
  ('bare',    re.compile(r'\([a-z]{2}\)')),                                         # (xx)
  ('open',    re.compile(r'\([a-z]{1,2}(?=[\s<]|$)')),
  ('ocrcode', re.compile(r'\((?:[A-Z][a-z]|[a-z][A-Z]|[0-9][a-zA-Z0-9]|[a-zA-Z][0-9])\)(?=\s*(?:</p>|<|$|\s[A-ZÄÖÜ]))')),  # (Gk) (09) (0g) at a sentence/paragraph end
  ('single',  re.compile(r'\([a-z]\)')),                      # (rd  (d   -- close paren lost
  ('glued',   re.compile(r'\([A-ZÄÖÜ][^()<>\n]{2,40}?[a-zäöü.](?:f|l|1|I|t)(?:%s)\)' % CODES)),  # (Przyncoftr)
  ('slashopen', re.compile(r'\([A-ZÄÖÜ][^()<>\n]{2,40}/[a-z]{0,2}(?=[\s<]|$)')),     # (Name/t  truncated
]
xxx = []; b_fail = []; c_hits = []
for f in sorted(os.listdir(d)):
    if not f.endswith('.html'): continue
    s = io.open(os.path.join(d, f), encoding='utf-8').read()
    m = re.search(r'<meta name="author" content="([^"]*)"', s)
    if m and m.group(1) == 'XXX': xxx.append(f)
    if m and m.group(1) != 'XXX':
        meta = [p.strip() for p in html.unescape(m.group(1)).split(',') if p.strip()]
        body = addr_tokens(s)
        if meta != body:
            b_fail.append((f, meta, body))
    # (c1): strip head and every <address class="author">…</address>, scan the rest (pre included)
    i = s.find('<body'); body_s = s[i:] if i >= 0 else s
    scan = re.sub(r'<address class="author">.*?</address>', lambda mm: ' ' * len(mm.group(0)), body_s, flags=re.S)
    off = len(s) - len(body_s)
    for name, rx in SHAPES:
        for mm in rx.finditer(scan):
            ln = s.count('\n', 0, off + mm.start()) + 1
            ctx = scan[max(0, mm.start()-50):mm.end()+20].replace('\n', '⏎')
            c_hits.append((f, ln, name, mm.group(0), ctx))
print('(a) XXX metas: %d' % len(xxx)); [print('   ', f) for f in xxx]
print('(b) meta != address tokens: %d' % len(b_fail))
for f, m_, b_ in b_fail: print('   ', f, '\n      meta:', m_, '\n      addr:', b_)
ALLOW = set()
if len(sys.argv) > 2:
    for l in io.open(sys.argv[2], encoding='utf-8'):
        if l.strip() and not l.startswith('#'): ALLOW.add(tuple(l.rstrip('\n').split('\t')[:3]))
seen = set(); uniq = []; allowed = 0
for h in c_hits:
    k = (h[0], h[1], h[3])
    if k in seen: continue
    seen.add(k)
    ak = (h[0], h[3], h[4][:40])
    if ak in ALLOW: allowed += 1; continue
    uniq.append(h)
print('(c1) reviewed non-bylines skipped by the allow list: %d' % allowed)
print('(c1) byline-shaped strings outside <address>: %d' % len(uniq))
for f, ln, name, g, ctx in uniq: print('    %s:%d [%s] %s   …%s…' % (f, ln, name, g, ctx))
if len(sys.argv) > 3:
    with io.open(sys.argv[3], 'w', encoding='utf-8') as o:
        for f, ln, name, g, ctx in uniq: o.write('%s\t%s\t%s\n' % (f, g, ctx[:40]))
if xxx or b_fail or uniq: rc = 1
sys.exit(rc)
