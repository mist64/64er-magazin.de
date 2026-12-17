#!/usr/bin/env python3
"""Strip the page raster out of one-page tesseract OCR PDFs, for issues/<ID>/pdf/ocr/ (r006, THE PDF IS BUILT FROM
COMMITTED STREAMS: "THE STRIP IS A PLACEHOLDER, NOT A REMOVAL -- and it is saved RAW").

    strip_ocr_pdf.py <src_dir> <out_dir> NNN [NNN ...]

<src_dir>/NNN.pdf is the step-2 OCR page (<tmp>/masters600/.ocrcache/NNN.pdf); <out_dir>/NNN.pdf is written.

THE FORM, and why only this one (measured on SH11, r006): the page's one image XObject is REPLACED by a placeholder
-- /Im1-style 1x1 /DeviceGray, 8 bits, data b'\\xff', no filter, the same object as the committed
issues/SH11/pdf/ocr/*.pdf -- because assemble_pdf.py swaps exactly one named image and refuses a page with none.
Saved RAW: compress_streams=False, stream_decode_level=none, object streams preserved, deterministic_id=True. A
compressed re-save reorders stream-dictionary keys (same values, different bytes); a save without deterministic_id
writes a random trailer /ID, so the committed bytes -- and generate.py's cache key over them -- move on every strip.

CHECKS, run on every page every time (exit 1 on any):
  shape   the stripped page holds exactly one image, and it is the placeholder above
  text    `pdftotext -bbox` of the stripped page == of the source page: the text layer is untouched (r006's
          lossless test, word boxes included)
  determinism   stripping the same source again gives byte-identical output

PLANTS (STRIP_PLANT=shape|text|det): each sabotages the strip so its own check must fail; output goes to <out_dir>
exactly as a real run would, so plant into a scratch directory.
  shape  the placeholder's data is b'\\x00'     text  the page's content stream loses its last text object
  det    the second strip is saved without deterministic_id

This tool used to be SH11's ~/DNB/SH11/tmp/pilot_measure/strip_raw.py, which was swept with its tmp (HARVEST 8703,
2026-12-09); rebuilt from r006 and the SH11 placeholder object.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

import pikepdf
from pikepdf import Name

PLANT = os.environ.get("STRIP_PLANT", "")
PLACEHOLDER = b"\xff"


def strip(src: Path, dst: Path, deterministic: bool = True, plant: str = "") -> None:
    pdf = pikepdf.open(src)
    if len(pdf.pages) != 1:
        raise SystemExit(f"{src}: {len(pdf.pages)} pages, expected 1")
    page = pdf.pages[0]
    xo = page.Resources.XObject
    imgs = [k for k in xo.keys() if xo[k].get("/Subtype") == Name("/Image")]
    if len(imgs) != 1:
        raise SystemExit(f"{src}: {len(imgs)} images, expected 1")
    st = pikepdf.Stream(pdf, b"\x00" if plant == "shape" else PLACEHOLDER)
    st.Type = Name("/XObject")
    st.Subtype = Name("/Image")
    st.Width = 1
    st.Height = 1
    st.ColorSpace = Name("/DeviceGray")
    st.BitsPerComponent = 8
    xo[imgs[0]] = st
    if plant == "text":
        c = page.Contents.read_bytes()
        i = c.rfind(b"BT")
        page.Contents.write(c[:i] if i > 0 else c)
    pdf.save(dst, compress_streams=False, stream_decode_level=pikepdf.StreamDecodeLevel.none,
             object_stream_mode=pikepdf.ObjectStreamMode.preserve, deterministic_id=deterministic)


def bbox(p: Path) -> str:
    out = subprocess.run(["pdftotext", "-bbox", str(p), "-"], capture_output=True, text=True, check=True).stdout
    return re.sub(r"<title>.*?</title>", "", out, flags=re.S)


def main() -> int:
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    bad = []
    total = 0
    for n in sys.argv[3:]:
        a, b = src / f"{n}.pdf", out / f"{n}.pdf"
        strip(a, b, plant=PLANT if PLANT in ("shape", "text") else "")
        doc = pikepdf.open(b)            # held: a page outlives its Pdf only while the Pdf is referenced
        ims = [v for v in doc.pages[0].Resources.XObject.values() if v.get("/Subtype") == Name("/Image")]
        if (len(ims) != 1 or ims[0].Width != 1 or ims[0].Height != 1 or ims[0].BitsPerComponent != 8
                or ims[0].ColorSpace != Name("/DeviceGray") or "/Filter" in ims[0]
                or ims[0].read_raw_bytes() != PLACEHOLDER):
            bad.append(f"{n}: placeholder wrong")
        if bbox(a) != bbox(b):
            bad.append(f"{n}: pdftotext -bbox differs from the source")
        again = out / f".{n}.again.pdf"
        strip(a, again, deterministic=PLANT != "det")
        if again.read_bytes() != b.read_bytes():
            bad.append(f"{n}: a second strip is not byte-identical")
        again.unlink()
        total += b.stat().st_size
        print(n, b.stat().st_size, flush=True)
    print(f"{len(sys.argv) - 3} pages, {total} bytes" + (f"  PLANT {PLANT}" if PLANT else ""))
    print("FAIL: " + "; ".join(bad[:10]) + (f" ... ({len(bad)})" if len(bad) > 10 else "") if bad else "all checks hold")
    print("EXIT", int(bool(bad)))
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
