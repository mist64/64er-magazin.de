"""Read the 15 <pre> bodies back OUT OF THE HTML and compare each with its disk .p file
(BASIC V2 tokens + Superbase keyword table; spaces outside strings/REM are the lister's
and are dropped on both sides; inside strings and REM tails, exact)."""
import sys, re, html, os
sys.path.insert(0, '/Users/mist/DNB/8703/tmp/r170')
from sbcmp import load_kw, disk_units, norm_disk, norm_print
PR = '/Users/mist/Documents/git/64er-magazin.de/issues/8703/prg/'
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
kw = load_kw('/Users/mist/DNB/8703/tmp/r170/kw.tsv')
total = bad = 0
for m in re.finditer(r'<pre>(.*?)</pre>\s*<figcaption>Listing (\d+)\..*?</figcaption>\s*</figure>\s*<div class="binary_download" data-filename="([^"]+)"', s, re.S):
    body, n, fn = m.group(1), int(m.group(2)), m.group(3)
    body = body.replace('<u>*</u>', '{c0}').replace('<span style="text-decoration: overline;">O</span>', '{b9}')
    assert '<' not in body, (n, 'stray tag')
    body = html.unescape(body)
    P = {}
    for l in body.split('\n'):
        mm = re.match(r'^(\d+) (.*)$', l); assert mm, (n, l)
        assert int(mm.group(1)) not in P, (n, 'dup', l); P[int(mm.group(1))] = mm.group(2)
    D = dict(disk_units(open(PR + fn, 'rb').read(), kw))
    diff = [k for k in sorted(set(P) | set(D)) if k not in P or k not in D or norm_disk(D[k]) != norm_print(P[k])]
    total += len(P); bad += len(diff)
    print(f'Listing {n:2d} {fn:24s} html {len(P):3d} lines, disk {len(D):3d}, differing {len(diff)} {diff[:5]}')
print(f'TOTAL {total} lines, {bad} differing'); sys.exit(1 if bad else 0)
