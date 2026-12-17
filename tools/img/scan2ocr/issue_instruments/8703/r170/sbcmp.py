"""Compare a print transcription of a Superbase listing with the disk .p file.
Usage: sbcmp.py <kw.tsv> <disk .p> <outfile:BOX,BOX,...> [<outfile:BOX>...]
Disk rendered with BASIC V2 tokens + Superbase '!'+code keywords (kw table).
Comparison: outside strings and REM tails, spaces are dropped on both sides
(the lister supplies them); inside strings and REM tails, exact."""
import sys, re, os
sys.path.insert(0, os.path.dirname(__file__))
from sbdump import decode, TOK, pet

def load_kw(p):
    kw = {}
    for l in open(p, encoding='utf-8'):
        if l.strip() and not l.startswith('#'):
            k, v = l.rstrip('\n').split('\t')[:2]; kw[int(k, 16)] = v
    return kw

def disk_units(b, kw):
    """list of (lineno, [units]) where unit = ('k',word) keyword, ('c',ch) code char, ('s',ch) string/rem char"""
    i = 3; out = []
    while True:
        link = b[i] | b[i+1] << 8
        if link == 0: break
        ln = b[i+2] | b[i+3] << 8; i += 4; u = []; q = False; rem = False
        while b[i] != 0:
            c = b[i]; i += 1
            if rem: u.append(('s', pet(c))); continue
            if c == 0x22: q = not q; u.append(('c', '"')); continue
            if q: u.append(('s', pet(c))); continue
            if c == 0x21:
                k = b[i]; i += 1; u.append(('k', kw.get(k, '{!%02x}' % k))); continue
            if 0x80 <= c <= 0xcb:
                u.append(('k', TOK[c-0x80]))
                if c == 0x8f: rem = True
                continue
            u.append(('c', pet(c)))
        i += 1
        out.append((ln, u))
    return out

def norm_disk(u):
    s = ''
    for t, ch in u:
        if t == 'k': s += ch
        elif t == 'c':
            if ch != ' ': s += ch
        else: s += ch
    return s

GRAPH = {'horizontal bar': '{c0}'}
def norm_print(text):
    # replace uncertain markers by their guess
    text = re.sub(r'⟦(.*?)\?⟧', r'\1', text)
    text = re.sub(r'\{G:([^}]*)\}', lambda m: GRAPH.get(m.group(1).strip().lower(), '{G:%s}' % m.group(1)), text)
    s = ''; q = False; i = 0
    while i < len(text):
        ch = text[i]
        if not q and text[i:i+3] == 'rem':
            s += text[i:]; break
        if ch == '"': q = not q; s += ch
        elif ch == ' ' and not q: pass
        else: s += ch
        i += 1
    return s

def read_boxes(path):
    boxes = {}; cur = None
    for l in open(path, encoding='utf-8'):
        l = l.rstrip('\n')
        m = re.match(r'### BOX (\S+)', l)
        if m: cur = m.group(1); boxes[cur] = []; continue
        if l.startswith('UNCERTAIN') or l.startswith('NOTES'): cur = None; continue
        if cur is not None and l.strip() != '':
            boxes[cur].append(l)
    return boxes

WIDTH=[60]
def join(rows):
    lines = []
    for r in rows:
        if r.startswith('+>'):
            # the printer wraps at 60 cells; spaces at the end of a wrapped
            # row are invisible on paper, so the row is padded back to 60
            lines[-1] = lines[-1].ljust(-(-len(lines[-1]) // 60) * 60) + r[2:]
        else:
            lines.append(r)
    return lines

def main():
    kw = load_kw(sys.argv[1]); disk = disk_units(open(sys.argv[2], 'rb').read(), kw)
    rows = []
    for spec in sys.argv[3:]:
        f, bx = spec.split(':')
        B = read_boxes(f)
        for b in bx.split(','): rows += B[b]
    plines = join(rows)
    P = {}
    order = []
    for l in plines:
        m = re.match(r'^\s*(\d+) ?(.*)$', l)
        if not m: print('UNPARSED:', repr(l)); continue
        n = int(m.group(1)); P[n] = m.group(2); order.append(n)
    D = {n: u for n, u in disk}
    bad = 0
    for n in sorted(set(P) | set(D)):
        if n not in P: print(f'{n}: MISSING IN PRINT  disk={norm_disk(D[n])!r}'); bad += 1; continue
        if n not in D: print(f'{n}: NOT ON DISK  print={P[n]!r}'); bad += 1; continue
        a, b = norm_disk(D[n]), norm_print(P[n])
        if a != b:
            bad += 1
            k = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
            print(f'{n}: DIFF at {k}\n   disk : {a}\n   print: {b}')
    print(f'== {os.path.basename(sys.argv[2])}: print {len(P)} lines, disk {len(D)} lines, {bad} differing; order ok={order==sorted(order)}')
if __name__ == "__main__": main()
