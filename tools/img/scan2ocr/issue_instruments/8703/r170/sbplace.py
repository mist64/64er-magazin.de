"""Fill the 15 <pre>TODO</pre> in 171 with the Superbase transcriptions.
Disk overrides (owner default: what the reader types, the DISK wins silently):
the printer printed these PETSCII graphics as blanks; the disk holds them."""
import sys, re, html
sys.path.insert(0, '/Users/mist/DNB/8703/tmp/r170')
from sbbody import body
O = '/Users/mist/DNB/8703/tmp/r170/out/'
SH = '<u>*</u>'                                             # $C0 SHIFT-*  (8610/80 convention)
CO = '<span style="text-decoration: overline;">O</span>'   # $B9 CBM-O    (8610/80 convention)
L = {  # listing no -> (specs, {line: (old, new)})
 1: ([O+'J02.txt:L1'], {}),
 2: ([O+'J02.txt:L2'], {}),
 3: ([O+'J05.txt:L3'], {}),
 4: ([O+'J05.txt:L4'], {}),
 5: ([O+'J08.txt:L5'], {}),
 6: ([O+'J09.txt:L6a', O+'J10.txt:L6b'], {}),
 7: ([O+'J06.txt:L7a,L7b'], {}),
 8: ([O+'J07.txt:L8a,L8b'], {2020: ('"   "', '"' + CO*3 + '"')}),
 9: ([O+'J11.txt:L9a,L9b'], {}),
 10: ([O+'J12.txt:L10'], {110: ('"' + ' '*40 + '"', '"' + SH*40 + '"')}),
 11: ([O+'J13.txt:L11'], {}),
 12: ([O+'J13.txt:L12'], {3040: ('"' + ' '*40 + '"', '"' + SH*40 + '"'),
                         3050: ('"' + ' '*40 + '"', '"' + SH*40 + '"')}),
 13: ([O+'J14.txt:L13a', O+'J15.txt:L13b,L13c'], {}),
 14: ([O+'J16.txt:L14a,L14b'], {}),
 15: ([O+'J14.txt:L15'], {}),
}
def text(n):
    specs, ov = L[n]
    lines = body(specs).split('\n')
    for ln, (old, new) in ov.items():
        idx = [i for i, l in enumerate(lines) if l.startswith(f'{ln} ')]
        assert len(idx) == 1 and lines[idx[0]].count(old) == 1, (n, ln)
        lines[idx[0]] = lines[idx[0]].replace(old, new)
    return '\n'.join(lines)
if __name__ == '__main__':
    F = sys.argv[1]; s = open(F, encoding='utf-8').read()
    for n in sorted(L):
        pat = re.compile(r'<pre>TODO</pre>(\s*<figcaption>Listing %d\. )' % n)
        assert len(pat.findall(s)) == 1, n
        s = pat.sub(lambda m: '<pre>' + text(n) + '</pre>' + m.group(1), s)
    open(F, 'w', encoding='utf-8').write(s)
    print('placed', len(L))
