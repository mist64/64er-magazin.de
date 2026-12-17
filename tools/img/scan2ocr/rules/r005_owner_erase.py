"""reviewed/r005-owner-erase.txt -- the READER, and only the reader, of a hand change the owner made to a master.

NOT IN r005_masters_spread, BY DESIGN (control 2026-12-09).  An owner's erasure is a RECTANGLE AND A SOURCE (his saved
pixels), not a mechanism: r005's cut cannot re-derive it, so r005 has no reader for it and must not grow one that would
pretend to.  It lives here, in the repo beside r005, so that the declarations gate (tests/r005_declarations_check.py)
parses it with this code -- a declaration is input to code and is verified by that code -- and so that the apply
script (<tmp>/census/apply/apply_owner_erase.py) takes its boxes and before-hashes FROM THE FILE and carries no
constants: a disagreement between the declaration and the write is then impossible, not merely unlikely.

THE FILE'S SHAPE (control 2026-12-09, e86aa2b2).  TEN FIELDS, nothing else on a data row; '#' starts a comment:
    NNN  row  hair_x0 hair_y0 hair_x1 hair_y1  edit_x0 edit_y0 edit_x1 edit_y1
both INCLUSIVE, in 600 dpi master pixels.  TWO RECTANGLES, TWO AUTHORITIES: `hair` is the arc's extent as WE traced it
in the backup (the justification); `edit` is the bbox of the 8-connected component of HIS changes that contains the
hair (what is applied) -- recorded from his file, never predicted: the brush's reach is not derivable from the mark.  The census's mm2 and light/dark were values about the READER'S WINDOW, not
the hair (571's said `light` of a plainly dark arc), so they left the row for the comments, with the readers' words.  A
non-comment line that is not exactly such a row is REFUSED -- the digit-first-means-data hazard that broke every cut
of this issue on d18e8877 (a note continuation beginning "3 mm ..." read as a row).  And one comment line per page states the BEFORE
hash, which the apply asserts against the master before anything is written:
    #   NNN  <sha256, 64 hex>   <bytes, commas allowed> bytes
"""
import re
from pathlib import Path

import r000_issue

OWNER_ERASE_NAME = "r005-owner-erase.txt"
_ROW = re.compile(r'^(\d{3})\s+(\d+)' + r'\s+(\d+)' * 8 + r'$')
_BEFORE = re.compile(r'^#\s+(\d{3})\s+([0-9a-f]{64})\s+([\d,]+) bytes\s*$')


class OwnerEraseRefused(Exception):
    """The declaration does not parse.  Nothing may be applied from it."""


def owner_erase_record(path=None):
    """{page: {row, hair: (x0, y0, x1, y1), edit: (x0, y0, x1, y1), both inclusive, before_sha, before_bytes}}, or {} if there is no file or no data row
    (BEFORE hashes may stand without rows then: the declaration exists before its boxes are measured).
    Raises OwnerEraseRefused on any line that is neither a comment nor a complete row, on a duplicate page, on an
    empty or inverted box, and on a page whose BEFORE hash is missing."""
    f = Path(path) if path else (Path(__file__).resolve().parents[4] / "issues" / r000_issue.ISSUE / "reviewed"
                                 / OWNER_ERASE_NAME)
    if not f.exists():
        return {}
    out, before = {}, {}
    for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        mb = _BEFORE.match(line.strip())
        if mb:
            if mb.group(1) in before:
                raise OwnerEraseRefused(f"{OWNER_ERASE_NAME}:{n}: a second BEFORE hash for {mb.group(1)}")
            before[mb.group(1)] = (mb.group(2), int(mb.group(3).replace(",", "")))
            continue
        if not line.split("#", 1)[0].strip():
            continue
        m = _ROW.match(line.split("#", 1)[0].strip())
        if not m:
            raise OwnerEraseRefused(f"{OWNER_ERASE_NAME}:{n}: not a comment and not a complete row "
                                    f"'NNN row hair_x0 hair_y0 hair_x1 hair_y1 edit_x0 edit_y0 edit_x1 edit_y1', got {line!r}")
        page = int(m.group(1)); v = [int(m.group(k)) for k in range(3, 11)]; hair, edit = tuple(v[:4]), tuple(v[4:])
        if page in out:
            raise OwnerEraseRefused(f"{OWNER_ERASE_NAME}:{n}: page {page:03d} declared twice")
        for name, (x0, y0, x1, y1) in (("hair", hair), ("edit", edit)):
            if x1 < x0 or y1 < y0:
                raise OwnerEraseRefused(f"{OWNER_ERASE_NAME}:{n}: {name} box {x0} {y0} {x1} {y1} is inverted")
        # NO "edit contains hair" assertion here: the traced extent carries the blurred trace's white halo (099's hair
        # starts at x 4196, its edit at 4197, and px 4196 was white before and after).  That the edit holds every DARK
        # traced px is asserted on the pixels by census/apply/owner_edit_checks.py (7a), not on rectangles here.
        out[page] = dict(row=int(m.group(2)), hair=hair, edit=edit)
    if not out:
        return {}       # NO DATA ROWS is a legitimate state (dce6f561: the boxes wait on the trace); the APPLY refuses it
    for page, rec in out.items():
        b = before.get(f"{page:03d}")
        if b is None:
            raise OwnerEraseRefused(f"{OWNER_ERASE_NAME}: page {page:03d} has no BEFORE hash line")
        rec["before_sha"], rec["before_bytes"] = b
    stray = set(before) - {f"{p:03d}" for p in out}
    if stray:
        raise OwnerEraseRefused(f"{OWNER_ERASE_NAME}: BEFORE hashes for pages with no row: {sorted(stray)}")
    return out
