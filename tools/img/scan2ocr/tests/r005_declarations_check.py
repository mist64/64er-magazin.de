"""EVERY reviewed/ DECLARATION r005 READS, PARSED BY ITS OWN READER (control 2026-12-08, after d18e8877: a continuation
note beginning "3 mm ..." was read as a data row and every cut of the issue refused).  A declaration is input to
code, so it is verified by that code, not by eye.

usage: r005_declarations_check.py SCRATCH

  CLEAN: each declaration in issues/<ISSUE>/reviewed/ that r005 has a reader for is parsed by that reader; the run
         fails if any parse raises, and prints what each returned (pages, rows).
  PLANT: r005 is loaded from a copy in SCRATCH/x/tools/img/scan2ocr/rules/ (its readers resolve the issue folder from
         their own file, four levels up), beside SCRATCH/x/issues/<ISSUE>/reviewed/ holding each declaration with ONE
         line appended: a note-continuation whose first word is a digit.  Every reader must REFUSE it.
A declaration with no reader in r005 yet is listed as such, not skipped silently.

THE PARSE SWEEP (control 2026-12-09), run FIRST: every .py in tests/ and rules/ must parse (ast.parse), or the run
FAILS naming the file and the SyntaxError -- two gates did not parse at HEAD while recording EXIT 0 (bacb299a).  Its
PLANT: a scratch copy of r005_punch_cover_check.py without its docstring's closing quotes must be refused, read.
  RECORDED (2026-12-09): CLEAN 54 files, 0 do not parse; PLANT refused, reading the planted file.  THE REAL RED: this
  check copied into a tree of ded40d9d names exactly r005_no_source_check.py:1 and r005_paper_edge_check.py:1
  (unterminated triple-quoted string) -- and that run then dies importing r005_owner_erase, which ded40d9d lacks, so
  it ends non-zero without reaching its own EXIT line; the sweep had already named both.

THE TABLE CANNOT GO STALE SILENTLY (control 2026-12-09).  r005-owner-erase.txt was committed (dd37e700) and this check
ran green about a file it never opened: READERS was a hard-coded table of five, and "a declaration that grows past its
gate's table silently disarms it" happened as recorded.  So:
  - COMPLETE: every reviewed/r005-*.txt present must be named in the table, or the run FAILS.  A table entry is one of
      ('r005', fn)               read by r005_masters_spread.fn()
      ('module', mod, fn)        read by rules/mod.fn() -- a declaration r005 deliberately has no reader for
      ('record', why)            no code reads it, by design, and the entry says why
  - its PLANT: a scratch copy of the directory listing plus one unlisted r005-*.txt; the completeness test must name it.

RECORDED RUNS (2026-12-09):
  - THE REAL RED, the committed version (4335832b, before this change) over 8703's reviewed/ with dd37e700 in it: EXIT 0,
    "all assertions hold", and not one word about r005-owner-erase.txt -- green about a file it never opened.
  - This version with the owner-erase entry deleted from TABLE (a scratch copy): COMPLETE names it unlisted, EXIT 1.
  - CLEAN: 8 present, unlisted []; look-at and supplied-fold listed as records; owner-erase 2 pages / 2 rows by
    r005_owner_erase (outside r005, by design), the five r005 readers as before.  PLANT: all six readers refuse,
    each reading its planted file; PLANT COMPLETE names r005-unlisted-plant.txt.  EXIT 0.

RECORDED RUNS (2026-12-08):
  - CLEAN on the committed files: relevel 2 pages / 4 rows, outer-pull 4 / 4, punch-fill 15 / 18; paper-edge has no
    reader yet.  PLANT: all three readers refuse, each reading the planted file.  EXIT 0.
  - THE REAL RED: d18e8877's r005-punch-fill.txt, loaded the same way, is REFUSED (PageFailed at line 94, the note
    beginning "3 mm-from-box-centre ...").  Had this check run before that commit, it would have failed there.
  - The first version of the PLANT read the CLEAN relevel file (its reader resolves ISS.issue_dir, not its own path)
    and reported "accepted": the plant had not landed.  Each plant now asserts that its file was read."""
import sys, os, shutil, importlib.util
from pathlib import Path
scratch = Path(sys.argv[1])
RULES = Path(__file__).resolve().parents[1] / 'rules'; sys.path.insert(0, str(RULES))
# THE PARSE SWEEP, FIRST, before anything is imported (a rules file that does not parse would kill the import before
# the sweep could name it).  Control 2026-12-09: r005_paper_edge_check.py and r005_no_source_check.py did not parse at
# HEAD (ded40d9d) while each recorded "EXIT 0" -- a gate is input to code too.  ast.parse over every .py in tests/ and
# rules/; any SyntaxError FAILS, named with its file and line.  Its PLANT is below, with the declarations' plants.
import ast
def parse_sweep(dirs):
    read, broken = [], []
    for d in dirs:
        for f in sorted(Path(d).glob('*.py')):
            read.append(f)
            try: ast.parse(f.read_text(encoding='utf-8'), filename=str(f))
            except SyntaxError as e: broken.append(f'{f.name}:{e.lineno}: SyntaxError: {e.msg}')
    return read, broken
_read, _broken = parse_sweep([Path(__file__).resolve().parent, RULES])
print(f'PARSE SWEEP: {len(_read)} .py files in tests/ and rules/, {len(_broken)} do not parse {_broken}', flush=True)
import r005_masters_spread as M
TABLE = {'r005-relevel.txt': ('r005', 'relevel_record'), 'r005-outer-pull.txt': ('r005', 'outer_pull_record'),
         'r005-punch-fill.txt': ('r005', 'punch_fill_record'), 'r005-paper-edge.txt': ('r005', 'paper_edge_record'),
         'r005-punch-tear.txt': ('r005', 'punch_tear_record'),   # the tear extent: a declaration too (control 2026-12-08)
         # The owner's hand erasure: a RECTANGLE AND A SOURCE, not a mechanism, so r005 cannot re-derive it and has no
         # reader for it BY DESIGN.  Its reader is rules/r005_owner_erase.py, which the apply script
         # (<tmp>/census/apply/apply_owner_erase.py) also uses, so the boxes it writes are the boxes this parses.
         'r005-owner-erase.txt': ('module', 'r005_owner_erase', 'owner_erase_record'),
         'r005-look-at.txt': ('record', 'the pages a person must look at and why: prose for people, read by no code'),
         'r005-supplied-fold.txt': ('record', 'the issue-data results behind tests/test_r005_supplied_fold.py, which '
                                              'tests only the mechanism: figures with sources, read by no code')}
READERS = {k: v[1] for k, v in TABLE.items() if v[0] == 'r005'}
MODULES = {k: (v[1], v[2]) for k, v in TABLE.items() if v[0] == 'module'}
REV = RULES.parents[3] / 'issues' / M.ISSUE / 'reviewed'
bad = [f'PARSE: {b}' for b in _broken]
def summary(r):
    if isinstance(r, dict): return f'{len(r)} pages, {sum(1 if isinstance(v, dict) else (len(v) if hasattr(v, "__len__") else 1) for v in r.values())} rows'
    return type(r).__name__
def unlisted(d):
    return sorted(f.name for f in Path(d).glob('r005-*.txt') if f.name not in TABLE)
u = unlisted(REV)
print(f'COMPLETE: {len(list(REV.glob("r005-*.txt")))} reviewed/r005-*.txt present, unlisted {u}')
if u: bad.append(f'COMPLETE: reviewed/ holds r005 declarations the table does not name: {u}')
for name, (kind, *rest) in TABLE.items():
    if kind == 'record': print(f'RECORD {name}: no reader, by design -- {rest[0]}')
import importlib
for name, (mod, fn) in MODULES.items():
    if not (REV / name).exists(): print(f'{name}: no file in {REV}'); continue
    try: print(f'CLEAN {name}: {mod}.{fn}() -> {summary(getattr(importlib.import_module(mod), fn)())}  [reader outside r005, by design]')
    except Exception as e: bad.append(f'CLEAN {name}: the reader raised {type(e).__name__}: {e}'); print(bad[-1])
for name, fn in READERS.items():
    if not (REV / name).exists(): print(f'{name}: no file in {REV}'); continue
    if not hasattr(M, fn): print(f'{name}: NO READER in r005 yet ({fn}) -- listed, not parsed'); continue
    try: print(f'CLEAN {name}: {fn}() -> {summary(getattr(M, fn)())}')
    except Exception as e: bad.append(f'CLEAN {name}: the reader raised {type(e).__name__}: {e}'); print(bad[-1])
# PLANT
root = scratch / 'x'
if root.exists(): shutil.rmtree(root)
(root / 'tools/img/scan2ocr/rules').mkdir(parents=True); (root / 'issues' / M.ISSUE / 'reviewed').mkdir(parents=True)
shutil.copy2(RULES / 'r005_masters_spread.py', root / 'tools/img/scan2ocr/rules/r005_masters_spread.py')
for name in list(READERS) + list(MODULES):
    if (REV / name).exists():
        t = (REV / name).read_text(encoding='utf-8')
        (root / 'issues' / M.ISSUE / 'reviewed' / name).write_text(
            t + ('' if t.endswith('\n') else '\n') + '                                3 mm note continued, starting with a digit\n', encoding='utf-8')
spec = importlib.util.spec_from_file_location('r005_plant_decl', root / 'tools/img/scan2ocr/rules/r005_masters_spread.py')
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
# relevel_record() finds its file through ISS.issue_dir, not from its own source file as the others do: point that at
# the plant too, or the plant never reaches it (the first run of this check read the CLEAN relevel file and reported
# "accepted" -- the check's fault, caught by asking why one reader differed).  Each plant also asserts it was READ.
import types
P.ISS = types.SimpleNamespace(**{**vars(P.ISS), 'issue_dir': str(root / 'issues' / M.ISSUE)}) if not isinstance(P.ISS, dict) else P.ISS
_open = Path.read_text; seen = set()
def _spy(self, *a, **k):
    if str(self).startswith(str(root)): seen.add(self.name)
    return _open(self, *a, **k)
Path.read_text = _spy
for name, fn in READERS.items():
    if not (REV / name).exists() or not hasattr(P, fn): continue
    try:
        r = getattr(P, fn)()
        if name not in seen: bad.append(f'PLANT {name}: the reader did not read the planted file -- the plant did not land'); print(bad[-1]); continue
        bad.append(f'PLANT {name}: the reader ACCEPTED a digit-led continuation line ({summary(r)})'); print(bad[-1])
    except Exception as e:
        landed = name in seen
        if not landed: bad.append(f'PLANT {name}: raised without reading the planted file ({type(e).__name__})'); print(bad[-1])
        else: print(f'PLANT {name}: refused, as it must ({type(e).__name__}), reading the planted file')
for name, (mod, fn) in MODULES.items():
    if not (REV / name).exists(): continue
    shutil.copy2(RULES / f'{mod}.py', root / 'tools/img/scan2ocr/rules' / f'{mod}.py')
    sp = importlib.util.spec_from_file_location(f'{mod}_plant', root / 'tools/img/scan2ocr/rules' / f'{mod}.py')
    Q = importlib.util.module_from_spec(sp); sp.loader.exec_module(Q); seen.discard(name)
    try:
        r = getattr(Q, fn)()
        if name not in seen: bad.append(f'PLANT {name}: the reader did not read the planted file -- the plant did not land'); print(bad[-1]); continue
        bad.append(f'PLANT {name}: the reader ACCEPTED a digit-led continuation line ({summary(r)})'); print(bad[-1])
    except Exception as e:
        if name not in seen: bad.append(f'PLANT {name}: raised without reading the planted file ({type(e).__name__})'); print(bad[-1])
        else: print(f'PLANT {name}: refused, as it must ({type(e).__name__}), reading the planted file')
Path.read_text = _open
# PLANT for the PARSE SWEEP: a scratch copy of one gate with its docstring's closing quotes removed (the very defect)
pp = scratch / 'parse'
if pp.exists(): shutil.rmtree(pp)
pp.mkdir(parents=True)
src = (Path(__file__).resolve().parent / 'r005_punch_cover_check.py').read_text(encoding='utf-8')
cut_at = src.index('"""', 3)                                    # the closing quotes of the module docstring
(pp / 'r005_punch_cover_check.py').write_text(src[:cut_at] + src[cut_at + 3:], encoding='utf-8')
pr, pb = parse_sweep([pp])
if (pp / 'r005_punch_cover_check.py') not in pr: bad.append('PLANT PARSE: the sweep did not read the planted file'); print(bad[-1])
elif not pb: bad.append('PLANT PARSE: a gate with no closing docstring quotes PARSED -- the sweep cannot fail'); print(bad[-1])
else: print(f'PLANT PARSE: refused, as it must, reading the planted file: {pb}')
# PLANT for COMPLETE: the directory as it stands plus one r005 declaration the table does not name.
pd = scratch / 'complete'
if pd.exists(): shutil.rmtree(pd)
pd.mkdir(parents=True)
for f in REV.glob('r005-*.txt'): (pd / f.name).write_bytes(b'')
(pd / 'r005-unlisted-plant.txt').write_text('# planted\n', encoding='utf-8')
pu = unlisted(pd)
if 'r005-unlisted-plant.txt' in pu:
    print(f'PLANT COMPLETE: an unlisted r005-unlisted-plant.txt is named, as it must be ({pu})')
else:
    bad.append(f'PLANT COMPLETE: the completeness test did not name the planted file ({pu})'); print(bad[-1])
print('FAIL: ' + '; '.join(bad) if bad else 'all assertions hold')
print('EXIT', int(bool(bad))); sys.exit(int(bool(bad)))
