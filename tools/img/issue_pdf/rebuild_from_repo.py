#!/usr/bin/env python3
"""Rebuild an issue's PDF from what the repo commits ALONE -- issues/<ID>/pdf/{build.json,ocr/,img/}, the ICC profile
under tools/img/ and assemble_pdf.py -- and prove it is the published file (r006, THE PDF IS BUILT FROM COMMITTED
STREAMS).

    rebuild_from_repo.py <issues/ID> <out.pdf>

STEPS, each checked (exit 1 on any mismatch):
  1. every file build.json names exists; the ICC under tools/img/ hashes to build.json's icc.sha256
  2. a manifest in build.json's page order -> assemble_pdf.py with build.json's title/author/creator, run by the
     assembly interpreter (the ocrmypdf python, as the build used) -> sha256 == reference.assembled_sha256
  3. BOTH exiftool passes from build.json's stamp.passes, in order (exiftool bumps the second /ID element once per
     pass, so one pass alone lands short) -> sha256 == reference.stamped_sha256

PLANT (REBUILD_PLANT=stream|stamp): stream -- the first page's stream is read with its last byte flipped (into a
scratch copy; the repo is never written) and step 2 must fail; stamp -- only the first exiftool pass is replayed and
step 3 must fail.

This tool used to be SH11's ~/DNB/SH11/tmp/pilot_measure/rebuild_from_repo.sh, swept with its tmp (HARVEST 8703,
2026-12-09).
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLANT = os.environ.get("REBUILD_PLANT", "")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def pybin() -> str:
    c = sorted(Path("/opt/homebrew/Cellar/ocrmypdf").glob("*/libexec/bin/python"))
    if not c:
        raise SystemExit("no ocrmypdf python (the assembly interpreter) found")
    return str(c[-1])


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    issue, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    d = issue / "pdf"
    b = json.loads((d / "build.json").read_text(encoding="utf-8"))
    bad = []
    icc = REPO / "tools/img/sRGB_ghostscript.icc"
    if sha(icc) != b["icc"]["sha256"]:
        bad.append(f"ICC {icc} sha256 {sha(icc)[:12]} != build.json {b['icc']['sha256'][:12]}")
    missing = [p for pg in b["pages"] for p in (d / pg["ocr"], d / pg["stream"]) if not p.is_file()]
    if missing:
        raise SystemExit(f"missing {len(missing)} files, first {missing[0]}")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        man = td / "manifest.tsv"
        rows = []
        for i, pg in enumerate(b["pages"]):
            stream = d / pg["stream"]
            if PLANT == "stream" and i == 0:
                bad_copy = td / stream.name
                data = bytearray(stream.read_bytes())
                data[-1] ^= 0xFF
                bad_copy.write_bytes(bytes(data))
                stream = bad_copy
            rows.append(f"{d / pg['ocr']}\t{pg['kind']}\t{stream}\t{pg['w']}\t{pg['h']}")
        man.write_text("\n".join(rows) + "\n", encoding="utf-8")
        subprocess.run([pybin(), str(HERE / "assemble_pdf.py"), str(man), str(out), b["title"], b["author"],
                        b["creator"], str(icc)], check=True)
    a = sha(out)
    ok_a = a == b["reference"]["assembled_sha256"]
    print(f"assembled {out.stat().st_size} bytes sha256 {a}  {'MATCH' if ok_a else 'DIFFERS from ' + b['reference']['assembled_sha256']}")
    if not ok_a:
        bad.append("assembled sha256 differs")
    passes = b["stamp"]["passes"][:1] if PLANT == "stamp" else b["stamp"]["passes"]
    for p in passes:
        subprocess.run(["exiftool", *p["exiftool"], str(out)], check=True)
    s = sha(out)
    ok_s = s == b["reference"]["stamped_sha256"]
    print(f"stamped   {out.stat().st_size} bytes sha256 {s}  {'MATCH' if ok_s else 'DIFFERS from ' + b['reference']['stamped_sha256']}")
    if not ok_s:
        bad.append("stamped sha256 differs")
    if PLANT:
        print(f"PLANT {PLANT}")
    print("FAIL: " + "; ".join(bad) if bad else "all checks hold")
    print("EXIT", int(bool(bad)))
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
