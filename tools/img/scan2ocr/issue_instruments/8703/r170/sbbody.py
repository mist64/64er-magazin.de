"""Build the <pre> body for one Superbase listing from the transcription boxes.
Wrapped rows are joined (owner: code wraps joined, no column-wrap breaks);
a row that wraps inside an open string is padded back to the printer's 60
cells, because the blanks at its end are on the paper but invisible."""
import sys, re, html
sys.path.insert(0, '/Users/mist/DNB/8703/tmp/r170')
from sbcmp import read_boxes
def body(specs):
    rows = []
    for spec in specs:
        f, bx = spec.split(':'); B = read_boxes(f)
        for b in bx.split(','): rows += B[b]
    lines = []
    for r in rows:
        # an uncertain glyph is taken only where sbcmp proved the whole line
        # equal to the disk (run before placing); it is logged to stderr
        if '⟦' in r: sys.stderr.write('uncertain resolved: %r\n' % r); r = re.sub(r'⟦(.*?)\?⟧', r'\1', r)
        assert '{G:' not in r, r
        if r.startswith('+>'):
            prev = lines[-1]
            # rows are 60 cells INCLUDING the one-cell margin, so pad the
            # row as printed (margin kept) to the next multiple of 60
            if prev.count('"') % 2 == 1: prev = prev.ljust(-(-len(prev) // 60) * 60)
            lines[-1] = prev + r[2:]
        else:
            assert not r.startswith('  '), r
            lines.append(r.rstrip())
    # strip the printer's uniform one-cell margin only now
    lines = [l[1:] if l.startswith(' ') else l for l in lines]
    return '\n'.join(html.escape(l, quote=False) for l in lines)
if __name__ == '__main__':
    sys.stdout.write(body(sys.argv[2:])); open(sys.argv[1], 'w').write(body(sys.argv[2:]))
