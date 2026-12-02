#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Build a searchable issue PDF that ships bilevel pages as 600 dpi JBIG2 and the rest as
150 dpi guetzli JPEG, with the JPEG quality scaled to land just under 100 MB.

Usage: make_issue_pdf_mixed.sh <input_dir> <output.pdf> <issue_tag>

  MODE=allbw       every colour-free page goes to JBIG2, halftone or not (DEFAULT)
  MODE=nohalftone  only colour-free pages with NO halftone go to JBIG2

WHY TWO MODES. A halftone at 600 dpi is resolved DOTS, and dots are noise to a bilevel coder:
measured on 8609, lossless JBIG2 of a screened page came out 706 KB against 554 KB for the
guetzli JPEG it would replace -- bigger, and thresholding flattens a photograph's mid-greys
(8609 p092's printer photo lost its grey background to solid black). Clean type goes the other
way: 205 KB against 587 KB, at four times the resolution.

`allbw` is the DEFAULT ANYWAY, decided on 8609 after seeing both: it converts 96 of 176 pages
rather than 44, which buys crisper type across far more of the issue, and the tonal loss on the
b&w photo pages is accepted. `nohalftone` is the conservative alternative when an issue's
photographs matter more than its type.

THE PAGE TEST, both parts measured on the 600 dpi master, both conservative -- anything ambiguous
stays a JPEG:

  colour    per-pixel chroma (max-min of R,G,B) after a blur, thresholded at 12%, eroded.
            The blur matters: scanner CCD fringing puts colour on the edge of every black
            letter. So does using ABSOLUTE chroma rather than HSB saturation, which for a dark
            pixel is (max-min)/max and reads 40% on an R10 G8 B6 black.
  halftone  fraction of the page that is mid-tone at 150 dpi after a median filter and an
            erode. Text survives as thin edges the erode removes; a screened region is a
            solid field of mid-tone that survives.

REQUIRES the OCR cache from make_issue_pdf.sh (<input_dir>/.ocrcache/NNN.pdf and NNN_150.png).
Run that first -- this script reuses its OCR and its rasters and never re-runs tesseract.

NOT PDF/A. Ghostscript transcodes any image it cannot pass through, and it passes through only
JPEG, so a JBIG2 page cannot survive the gs PDF/A step -- the whole document is assembled with
pikepdf instead (assemble_pdf.py). The sRGB OutputIntent and the XMP are written, but nothing
here validates the result as PDF/A.
EOF
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" || $# -ne 3 ]]; then
  usage; [[ $# -ne 3 && "${1:-}" != "-h" && "${1:-}" != "--help" ]] && exit 2 || exit 0
fi

IN="${1%/}"; OUT="$2"; TAG="$3"
HERE="$(cd "$(dirname "$0")" && pwd)"
MODE="${MODE:-allbw}"
PYBIN="$(ls -1d /opt/homebrew/Cellar/ocrmypdf/*/libexec/bin/python 2>/dev/null | sort -V | tail -1)"
# THE OUTPUT INTENT'S PROFILE IS COMMITTED, because it is EMBEDDED in the PDF and a
# brew-versioned path moves. The repo copy next to the other two profiles is the
# answer; the Cellar glob stays as a fallback so an older checkout still builds.
ICC="$HERE/../sRGB_ghostscript.icc"
[[ -f "$ICC" ]] || ICC="$(ls -1 /opt/homebrew/Cellar/ghostscript/*/share/ghostscript/iccprofiles/srgb.icc 2>/dev/null | tail -1)"
CACHE="$IN/.ocrcache"
LOG="${OUT%.pdf}.build.log"
LIMIT=$((100*1000*1000))
# guetzli's own floor is 84; it refuses to go below.  BOTH ARE OVERRIDABLE so a
# comparison build can be PINNED to the q an earlier build already landed on --
# QMIN=95 QMAX=95 does one encode instead of a four-step binary search, which is
# hours of guetzli.  The search is still the default and still what a keeper gets.
QMIN="${QMIN:-84}"; QMAX="${QMAX:-97}"
NCPU="$(sysctl -n hw.ncpu)"
# HALF OF WHAT IS FREE, and one thread per job.  This script used to export
# MAGICK_THREAD_LIMIT=1 on its own (8612: letting each magick take every core
# drove the load to ~900 and stalled for 25+ min) -- but tesseract's OMP limit
# was never set here, and the plain make_issue_pdf.sh never got even the magick
# half.  Both now come from one file, so neither script can be missing one.
# An explicit JOBS is clamped DOWN to the ceiling, never up.
_CLAMP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
# shellcheck source=load_clamp.sh
. "$_CLAMP_DIR/load_clamp.sh"
JOBS="$(clamp_jobs "${JOBS:-}")"
AUTHOR="Markt & Technik"
CREATOR="tesseract 5 + guetzli + jbig2enc + pikepdf"
TITLE="64'er $TAG"
# Page-test thresholds. Both are fractions of page area, and both are deliberately near zero: the
# question is "is there ANY colour ink / ANY screen", not "how much".
COLOUR_MAX=0.002
HALFTONE_MAX=0.002

[[ -n "$PYBIN" ]] || { echo "no ocrmypdf python (pikepdf) found"; exit 1; }
[[ -d "$CACHE" ]] || { echo "no OCR cache at $CACHE -- run make_issue_pdf.sh first"; exit 1; }
command -v jbig2 >/dev/null || { echo "jbig2enc not installed"; exit 1; }

# BILEVEL_THRESHOLD: ONE FIXED GREY CUTOFF FOR EVERY BILEVEL PAGE, AND 35 % IS
# THE DEFAULT.  Owner, 2026-10-09: "we should have one value for all, otherwise
# small dark areas become black."
#
# Otsu is per page and adapts to page CONTENT, not to paper -- step 005 has
# already normalised paper to p95 = 255, so what is left for it to adapt to is
# how much ink the page carries.  It therefore lands HIGHEST where the page is
# LIGHTEST, and anything whose ground sits below that cutoff goes solid black:
#
#   MEASURED on SH8606 (176 bilevel pages, Otsu):  24 pages have >= 1 % of
#   their area where a mid-grey GROUND floods black, 10 of them >= 3 %.
#     p033  Otsu 175/255, box ground 173  ->  55.6 % black, 18.0 % at 35 %
#     p030  Otsu 174/255, box ground 192  ->  52.7 % black, 13.5 % at 35 %
#     p036  Otsu 175/255, box ground 185  ->  36.0 % black, 13.6 % at 35 %
#     p080  Otsu 156/255, box ground 145  ->  16.5 % black, 12.3 % at 35 %
#   MEASURED on SH8603: 9 pages lost 62-82 % of their halftone photograph.
#
# p080 is why this cannot be a per-issue judgement call: its box is 4.9 % of the
# page, so the WHOLE-PAGE black fraction stays at an ordinary 16.5 % while the
# box itself is ruined.  No page-level gate can see that, and "offer the switch
# at review" needs someone's eye to land on the right page.
#
# WHY 35 % AND NOT MORE.  A cutoff floods any ground darker than itself, so the
# value must sit below the darkest ground worth keeping.  SH8606's p040 measures
# 92/255 against 35 %'s 89 -- three levels of margin -- and 40 % (102) would
# flood it.  35 % is the highest value that leaves every measured tint white,
# and it deliberately under-inks so halftone dots stay separate.  Ordinary text
# pages barely move: 13-17 % black under Otsu, 11-14 % at 35 %.
#
# BILEVEL_THRESHOLD=OTSU (or explicitly empty) restores the per-page Otsu for a
# comparison; it is not a shipping setting.  The JBIG2 cache is keyed by page
# only, so each setting gets its own cache dir -- otherwise a changed threshold
# silently reuses the old images.
BILEVEL_THRESHOLD="${BILEVEL_THRESHOLD-35%}"        # unset -> 35%; see above
if [[ -n "$BILEVEL_THRESHOLD" && "$BILEVEL_THRESHOLD" != [Oo][Tt][Ss][Uu] ]]; then
  THRESH=(-threshold "$BILEVEL_THRESHOLD"); JB="$CACHE/jbig2-t${BILEVEL_THRESHOLD%\%}"
else
  THRESH=(-auto-threshold OTSU);            JB="$CACHE/jbig2"
fi
mkdir -p "$JB"
exec >> "$LOG" 2>&1
echo "=== $(date '+%H:%M:%S') mixed build $IN -> $OUT  mode=$MODE  bilevel-threshold=${BILEVEL_THRESHOLD:-OTSU}  cache=$(basename "$JB") ==="

pages=""
for f in "$IN"/[0-9][0-9][0-9].png "$IN"/[0-9][0-9][0-9].tiff; do
  [[ -e "$f" ]] || continue
  b="$(basename "$f")"; pages="$pages ${b%.*}"
done
pages=$(printf '%s\n' $pages | sort -u)

# THE OCR CACHE IS AN INPUT, AND A MISSING ENTRY IS A REFUSAL, NOT A TRACEBACK.
# This script never runs tesseract (see the header): NNN.pdf carries the text
# layer AND the page box, NNN_150.png is the contone raster, and both come from
# make_issue_pdf.sh.  r006, RE-CUTTING A PAGE MEANS RE-OCR'ING IT, says to drop
# them when a page is re-cut -- and dropping them is only half the instruction.
# MEASURED on SH8607 2026-10-30: the five re-cut cover pages had their caches
# purged and were NOT re-OCR'd, so this script encoded all 176 bilevel pages,
# then died inside assemble_pdf.py on a missing 001.pdf, eleven minutes in.
# The work was not wasted but the diagnosis was buried in a Python traceback.
missing=""
for n in $pages; do
  [[ -s "$CACHE/$n.pdf"     ]] || missing="$missing $n:pdf"
  [[ -s "$CACHE/${n}_150.png" ]] || missing="$missing $n:150"
done
if [[ -n "$missing" ]]; then
  echo "OCR cache incomplete --$missing"
  echo "  $CACHE/NNN.pdf and NNN_150.png are INPUTS; this script never makes them."
  echo "  Re-OCR those pages with make_issue_pdf.sh's own parameters:"
  echo "    magick <page>.png -resize 67% +repage -strip \$CACHE/NNN_o.png"
  echo "    tesseract \$CACHE/NNN_o.png \$CACHE/NNN -l deu --psm 3 --oem 3 --dpi 402 pdf"
  echo "    magick <page>.png -resize 25% +repage -strip \$CACHE/NNN_150.png"
  exit 1
fi

# ---- THE COVER IS THE HAND-MADE FILE, AND THIS BUILD MUST PROVE IT ------------------------------
# This script does not build the 150 dpi pages -- it consumes the cache make_issue_pdf.sh left
# behind.  So a cache built without the cover silently ships a machine reduction of the cover
# master as page 1.  MEASURED on SH8601: exactly that shipped, and every verification passed,
# because the derived page has the same size (1240x1754) and the same codec as the real cover.
# Compare the PIXELS.  Shape proves nothing here.
TITLE_PNG="${TITLE_PNG:-$IN/title.png}"
first="$(echo $pages | awk '{print $1}')"
if [[ -f "$TITLE_PNG" ]]; then
  # `magick compare` EXITS NON-ZERO WHENEVER THE IMAGES DIFFER, which is the
  # normal case here -- and under `set -euo pipefail` that killed this script
  # silently, printing nothing after the header.  The guard must report the
  # mismatch, never become the mismatch.  MEASURED: two builds died this way,
  # exit 1, empty log, no PDF.
  # Threshold in GREY LEVELS, from the normalised figure compare prints in
  # parentheses -- the raw number is on an unrelated scale and `> 1` of it is
  # ~0.005 of a level, which no real cover survives.  title.png may carry an
  # alpha channel (SH8601's does: 0.54% of pixels non-opaque) that has to be
  # flattened onto white before encoding, and flattening plus quantisation
  # leaves ~0.01 of a level.  A MACHINE-DERIVED cover differs by ~24 levels --
  # three orders of magnitude clear of this line.
  mae=$( { magick compare -metric MAE "$TITLE_PNG" "$CACHE/${first}_150.png" null: 2>&1 || true; } \
         | sed -n 's/.*(\([-+0-9.eE]*\)).*/\1/p' | awk '{print $1*255}')
  mae="${mae:-999}"
  if awk "BEGIN{exit !($mae > 2)}"; then
    echo "cached page $first does not carry $TITLE_PNG ($mae grey levels)" >&2
    echo "  rebuild the cache with the cover:  TITLE_PNG=$TITLE_PNG make_issue_pdf.sh $IN ..." >&2
    exit 1
  fi
  echo "[cover] page $first carries $TITLE_PNG ($mae grey levels)"
elif [[ "${COVER_OPTIONAL:-0}" != "1" ]]; then
  echo "no cover at $TITLE_PNG -- see make_issue_pdf.sh; COVER_OPTIONAL=1 to build without one" >&2
  exit 1
fi
echo "pages: $(echo $pages | wc -w)"

src_of() { if [[ -f "$IN/$1.png" ]]; then echo "$IN/$1.png"; else echo "$IN/$1.tiff"; fi; }

# ---- Phase 1: classify every page (cached; the measurement is ~1.5 s a page) --------------------
CLASS="$CACHE/pageclass.tsv"
if [[ ! -s "$CLASS" ]]; then
  echo "[classify] measuring colour and halftone"
  classify_one() {
    S="$1"; n=$(basename "$S"); n="${n%.*}"
    # BLURRED measure: "does the page carry colour INK". It resizes to 50 dpi
    # first, so a PALE COLOUR HALFTONE averages away -- SH10 p020's colour
    # photograph (356 mm2, 91x56 mm) read 0.00079 here against a 0.002 cut and
    # shipped bilevel until the OWNER saw it. Kept because it is the measure
    # that is robust to paper tint and CCD fringing.
    c=$(magick "$S" -resize 8.333% -blur 0x1.5 \
        \( -clone 0 -separate -evaluate-sequence max \) \
        \( -clone 0 -separate -evaluate-sequence min \) \
        -delete 0 -compose MinusSrc -composite \
        -threshold 12% -morphology Erode Octagon:1 -format "%[fx:mean]" info:)
    # DOT-LEVEL measure, beside it: chroma >= 50/255 per PIXEL at full
    # resolution, no resize and no blur, so each halftone dot is counted as the
    # strongly chromatic thing it is. MEASURED over SH10's 168 pages: every
    # contone page is >= 0.0188, every bilevel page is <= 0.00006, and p020 sits
    # at 0.0061 -- a hundredfold gap on BOTH sides, which is why the cut is
    # 0.002 and not a tuned number. Lowering the BLURRED cut instead does not
    # work: at 8 % / 6 % it fires p162, whose "colour" is a pale cream strip of
    # PAPER at the window edge (RGB 252/246/231).
    d=$(magick "$S" \
        \( -clone 0 -separate -evaluate-sequence max \) \
        \( -clone 0 -separate -evaluate-sequence min \) \
        -delete 0 -compose MinusSrc -composite \
        -threshold 19.6% -format "%[fx:mean]" info:)
    h=$(magick "$S" -resize 25% -colorspace Gray -statistic Median 3x3 -write mpr:g +delete \
        \( mpr:g -threshold 25% \) \( mpr:g -threshold 78% \) -compose MinusSrc -composite \
        -morphology Erode Octagon:2 -format "%[fx:mean]" info:)
    # The page is CONTONE if EITHER measure says colour: the blurred one sees
    # solid colour ink, the dot-level one sees a pale halftone, and neither
    # sees both.
    printf "%s\t%.5f\t%.5f\t%.5f\n" "$n" "$c" "$h" "$d"
  }
  export -f classify_one
  for n in $pages; do src_of "$n"; done | xargs -P "$JOBS" -I{} bash -c 'classify_one {}' \
      | sort > "$CLASS"
fi
echo "  classified $(wc -l < "$CLASS" | tr -d ' ') pages"

# ---- Phase 2: decide, per page, what carries it -------------------------------------------------
bilevel=""; contone=""
# A pageclass.tsv written before the dot-level measure existed has THREE
# columns; treat a missing 4th as 0 so an old cache still classifies, rather
# than reading an empty string into awk and failing on every page.
while IFS=$'\t' read -r n c h d; do
  d="${d:-0}"
  keep=0
  # EITHER measure may call the page colour. $c is the blurred one (solid
  # colour ink, robust to paper tint); $d is the dot-level one (a pale colour
  # halftone, which $c averages away). Neither sees both -- SH10 p020 read
  # 0.00079 blurred and 0.0061 dot-level, with the owner's eye as the tiebreak.
  if awk "BEGIN{exit !($c < $COLOUR_MAX && $d < $COLOUR_MAX)}"; then
    if [[ "$MODE" == "allbw" ]]; then keep=1
    elif awk "BEGIN{exit !($h < $HALFTONE_MAX)}"; then keep=1; fi
  fi
  # FORCE_CONTONE="030 024": pages the classifier gets wrong, kept at 150 dpi.
  # Its colour test blurs and ERODES before thresholding, and the erode is what
  # removes scanner fringing -- but it also removes THIN COLOURED LINES. A page
  # whose only colour is a wireframe screenshot on a dark ground therefore reads
  # as colour-free, and JBIG2 renders it as a near-empty black box. MEASURED on
  # 8611 p030, where Bild 2-7 vanish entirely; an un-eroded chroma rank puts that
  # page 25x above the next bilevel page.
  [[ " ${FORCE_CONTONE:-} " == *" $n "* ]] && keep=0
  # FORCE_BILEVEL="003": the mirror case -- a black-and-white page the classifier
  # calls colour.  SH8602 p003: its banner bars are a black darker than the
  # grade's K anchor, the separation extrapolates them to a red-brown, and the
  # colour test (correctly, for its input) reads chroma 0.019.  Thresholded to
  # bilevel the brown is black again, which is what the page printed.
  [[ " ${FORCE_BILEVEL:-} " == *" $n "* ]] && keep=1
  # page 1 carries the cleaned cover when there is one, so it is never bilevel
  [[ "$n" == "$(echo $pages | awk '{print $1}')" && -f "$CACHE/${n}_150.png" && -n "${TITLE_PNG:-}" ]] && keep=0
  if (( keep )); then bilevel="$bilevel $n"; else contone="$contone $n"; fi
done < "$CLASS"
echo "  bilevel: $(echo $bilevel | wc -w)   contone: $(echo $contone | wc -w)"

# ---- Phase 3: JBIG2 the bilevel pages, lossless (cached) ----------------------------------------
for n in $bilevel; do
  # CACHED ON FRESHNESS, NOT ON EXISTENCE.  This used to be `[[ -s ... ]] &&
  # continue`, which keeps a .jb2 forever once it exists.  MEASURED on SH09
  # p111: its master was re-derived from a retouched raw to remove a pen note,
  # and a plain rebuild re-shipped the OLD jbig2 with the note still in it --
  # the repair was undone by the cache and nothing said so.  A one-page repair
  # upstream is exactly when this phase must NOT be skipped, so compare against
  # the source: regenerate when the source is newer than the cached stream.
  if [[ -s "$JB/$n.jb2" ]] && [[ ! "$(src_of "$n")" -nt "$JB/$n.jb2" ]]; then
    continue
  fi
  ( S="$(src_of "$n")"
    magick "$S" -colorspace Gray "${THRESH[@]}" -depth 1 "$JB/$n.pbm"
    jbig2 -p "$JB/$n.pbm" > "$JB/$n.jb2"
    magick identify -format "%w %h" "$JB/$n.pbm" > "$JB/$n.dim"
    rm -f "$JB/$n.pbm"
    echo "[jbig2] $n $(stat -f%z "$JB/$n.jb2") bytes" ) &
  while (( $(jobs -r | wc -l) >= JOBS )); do wait -n; done
done; wait

# ---- Phase 4: quality search over the contone pages ---------------------------------------------
build_at() {  # $1=quality -> byte size of the assembled PDF
  local q="$1" qd="$CACHE/guetzli-q$1" man="$CACHE/manifest-$MODE-q$1.tsv"
  mkdir -p "$qd"
  for n in $contone; do
    # Keyed on existence alone, a cover change reached ${n}_150.png and stopped
    # there: on 8612 the "rebuilt" PDF had page 1 byte-identical and the same
    # total size to the byte.  The plain script already does this for its cache.
    [[ -s "$qd/$n.jpg" && ! "$CACHE/${n}_150.png" -nt "$qd/$n.jpg" ]] && continue
    ( guetzli --quality "$q" "$CACHE/${n}_150.png" "$qd/$n.jpg" 2>/dev/null ) &
    while (( $(jobs -r | wc -l) >= JOBS )); do wait -n; done
  done; wait
  : > "$man"
  for n in $pages; do
    if [[ -s "$JB/$n.jb2" ]] && [[ " $bilevel " == *" $n "* ]]; then
      read -r w h < "$JB/$n.dim"
      printf "%s\tjbig2\t%s\t%s\t%s\n" "$CACHE/$n.pdf" "$JB/$n.jb2" "$w" "$h" >> "$man"
    else
      read -r w h <<< "$(magick identify -format "%w %h" "$qd/$n.jpg")"
      printf "%s\tjpeg\t%s\t%s\t%s\n" "$CACHE/$n.pdf" "$qd/$n.jpg" "$w" "$h" >> "$man"
    fi
  done
  "$PYBIN" "$HERE/assemble_pdf.py" "$man" "$qd/out-$MODE.pdf" "$TITLE" "$AUTHOR" "$CREATOR" "$ICC" >/dev/null
  stat -f%z "$qd/out-$MODE.pdf"
}

lo=$QMIN; hi=$QMAX; best=""; bestf=""
while (( lo <= hi )); do
  mid=$(( (lo+hi)/2 ))
  sz=$(build_at "$mid")
  printf "[search] q=%d -> %d bytes (%.2f MB)\n" "$mid" "$sz" "$(awk "BEGIN{print $sz/1e6}")"
  if (( sz <= LIMIT )); then best="$mid"; bestf="$CACHE/guetzli-q$mid/out-$MODE.pdf"; lo=$((mid+1)); else hi=$((mid-1)); fi
done
[[ -n "$best" ]] || { echo "even q$QMIN exceeds $LIMIT"; exit 1; }
cp "$bestf" "$OUT"

# assemble_pdf.py sets Title and Author but neither the dates nor XMP dc:title,
# so every mixed build needs this stamp -- it is not a repair step.  r006 names
# all four fields as the house standard.  exiftool writes an incremental update.
if command -v exiftool >/dev/null; then
  NOW="$(date -r "$OUT" '+%Y:%m:%d %H:%M:%S')"
  exiftool -overwrite_original -q \
    -Title="$TITLE" -XMP-dc:Title="$TITLE" \
    -CreateDate="$NOW" -ModifyDate="$NOW" "$OUT" \
    || echo "WARNING: exiftool stamp failed -- metadata incomplete"
else
  echo "WARNING: exiftool not found -- /CreationDate, /ModDate and dc:title unset"
fi

echo "=== $(date '+%H:%M:%S') DONE -> $OUT  mode=$MODE q=$best  $(stat -f%z "$OUT") bytes ==="
echo "    bilevel $(echo $bilevel | wc -w) pages @600dpi JBIG2, contone $(echo $contone | wc -w) pages @150dpi guetzli q$best"
