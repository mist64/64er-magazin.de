#!/bin/bash

# Get script directory (before any cd commands)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# THE REPO VENV, NOT BARE python3 (CLAUDE.md, r000).  hypra-ass-decode.py was
# invoked as `python3`, so it ran on whichever python PATH offered -- and when
# that python cannot import what the script needs, the decode silently fails
# and every Hypra-Ass source on the disk is reported as a raw PRG instead.
# A decode that fails by exiting non-zero is indistinguishable here from a file
# that is not Hypra-Ass.
PY="${PYTHON:-$SCRIPT_DIR/../.venv/bin/python}"

# Check arguments
if [ $# -lt 1 ]; then
    echo "Usage: $0 <d64_file1> [d64_file2 ...]"
    echo "Example: $0 S8506A.D64 S8506B.D64"
    echo "Output: prg/ directory and prg.txt file"
    exit 1
fi

# All arguments are D64 files - convert to absolute paths
D64_FILES=()
for file in "$@"; do
    # Convert to absolute path
    if [[ "$file" = /* ]]; then
        # Already absolute
        D64_FILES+=("$file")
    else
        # Make it absolute
        D64_FILES+=("$(cd "$(dirname "$file")" && pwd)/$(basename "$file")")
    fi
done

# Hardcoded output directory
OUTPUT_DIR="prg"

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Create del subdirectory for deleted files
mkdir -p "$OUTPUT_DIR/del"

# WHICH SIDE EACH NAME CAME FROM, AND WHAT A COLLISION WAS RENAMED TO.  The
# HTML below is generated from the DISK LISTINGS, not from the files on disk,
# so a rename here has to be visible there or prg.txt points at a name that
# does not exist.  Both maps are temporary and never reach the issue.
OWNER_MAP=$(mktemp)      # side <TAB> stem
RENAME_MAP=$(mktemp)     # side <TAB> old stem <TAB> new stem
trap 'rm -f "$OWNER_MAP" "$RENAME_MAP"' EXIT

# SIDE labels a disk, and is used only to disambiguate a name that is a
# DIFFERENT file on two sides.  It comes from the IMAGE'S OWN NAME when that
# ends in a letter -- SH11A.D64 -> a, SH11B.D64 -> b -- and from the argument
# position otherwise.  Taking it from the position alone was wrong and was
# caught by running the two disks in the other order: the names stayed
# editor_a and editor_b while their CONTENTS swapped, which is the same defect
# as the silent overwrite, one step quieter.
side_of() {
    local stem letter
    stem=$(basename "$1"); stem="${stem%.*}"
    letter=$(printf '%s' "${stem: -1}" | tr 'A-Z' 'a-z')
    case "$letter" in
        [a-z]) printf '%s' "$letter" ;;
        *)     printf '%s' "${SIDES[$2]:-$2}" ;;
    esac
}
SIDES=(a b c d e f g h)
SIDE_IDX=0
for D64_FILE in "${D64_FILES[@]}"; do
    SIDE=$(side_of "$D64_FILE" "$SIDE_IDX")
    SIDE_IDX=$((SIDE_IDX + 1))
    echo "Processing $D64_FILE..." >&2

    # Create temp directory
    TMP_DIR="$OUTPUT_DIR/tmp"
    mkdir -p "$TMP_DIR"

    # READ ERRORS ARE REPORTED BEFORE ANYTHING IS EXTRACTED.
    #
    # c1541 -extract says nothing about them: on SH8604's SH04C, a disk with
    # two bad sectors, it printed four informational lines, exited 0 and
    # extracted the files.  This line additionally sent all of that to
    # /dev/null.  Nor can the file COUNT stand in -- `c1541 -list | grep -c
    # '"'` reads 48 on the healthy SH03A against 27 files extracted, because
    # the listing counts the disk-name line and types -extract does not write,
    # so a count comparison flags a good disk.  The signal is the image's own
    # appended error-info block; see r120_d64_errors.py, which also reads the
    # BAM and says whether each bad sector holds anything.
    "$SCRIPT_DIR/img/scan2ocr/rules/r120_d64_errors.py" "$D64_FILE" >&2 || true

    # Extract all files from D64 into tmp
    echo "  Extracting files..." >&2
    cd "$TMP_DIR"
    c1541 "$D64_FILE" -extract >/dev/null 2>&1

    # Add .prg suffix to all extracted files in tmp
    echo "  Adding .prg suffix to extracted files..." >&2
    for file in *; do
        [ -f "$file" ] || continue

        # Add .prg if not already present
        if [[ ! "$file" =~ \.prg$ ]]; then
            mv "$file" "$file.prg"
        fi
    done

    # Process each .prg file with petcat (while in tmp)
    echo "  Processing files with petcat..." >&2
    for prgfile in *.prg; do
        [ -f "$prgfile" ] || continue

        txtfile="${prgfile%.prg}.txt"

        # Run petcat
        petcat "$prgfile" > "$txtfile" 2>&1

        # Read the output
        header=""
        content_lines=()
        in_header=true

        while IFS= read -r line; do
            # Skip blank lines
            [[ -z "$line" ]] && continue

            if [ "$in_header" = true ]; then
                # First non-blank line is the header
                header="$line"
                in_header=false
            else
                # These are content lines
                content_lines+=("$line")
            fi
        done < "$txtfile"

        keep_txt=true

        # Check if header has load address
        if [[ ! $header =~ ==([0-9a-fA-F]+)== ]]; then
            # No load address found, not a valid BASIC program
            keep_txt=false
        else
            # Check if load address ends in 01
            hex_addr="${BASH_REMATCH[1]}"
            if [[ ! $hex_addr =~ 01$ ]]; then
                # Doesn't end in 01, not a BASIC program
                keep_txt=false
            fi
        fi

        # No content lines at all -> petcat produced no BASIC listing
        # (e.g. load addr $0801 but BASIC end-of-program marker immediately).
        # File loads at $0801 but isn't really BASIC -> treat as binary/MSE.
        if [ "$keep_txt" = true ] && [ ${#content_lines[@]} -eq 0 ]; then
            keep_txt=false
        fi

        # A SHORT PROGRAM THAT CALLS SYS IS A BOOT STUB ONLY IF IT JUMPS INTO
        # ITSELF.  This read "fewer than 3 lines and a sys" as "machine code
        # with a stub in front, so the printed listing is the MSE dump".  It is
        # not: a one-liner that SYSes into the ROM is a BASIC program the
        # magazine printed to be TYPED IN.  MEASURED on SH11: s-grafic-calc_d,
        # s-grafic-calc_g, s-teil3 and s-teil5 are one-line loaders calling
        # SYS(57812) and SYS62957 -- SETNAM and LOAD in the KERNAL -- and p009
        # prints them for the reader to type.  All four went out as raw PRG and
        # had to be moved back to .txt by hand.
        #
        # The discriminator is the target, and the file states it: a boot stub
        # jumps to a body INSIDE the loaded extent [load, load+len-2]; a call
        # to the ROM, or to an ML file loaded separately, points outside it.
        # Both halves are measured below, so the test is the same one either
        # way round.
        if [ "$keep_txt" = true ] && [ ${#content_lines[@]} -lt 3 ]; then
            _start=$(( $(xxd -p -l 2 "$prgfile" | sed 's/\(..\)\(..\)/0x\2\1/') ))
            _size=$(stat -f%z "$prgfile" 2>/dev/null || stat -c%s "$prgfile")
            _end=$(( _start + _size - 2 ))
            _outside=""
            for line in "${content_lines[@]}"; do
                for _t in $(printf '%s\n' "$line" \
                            | grep -oE 'sys[[:space:](]*[0-9]+' \
                            | grep -oE '[0-9]+'); do
                    if [ "$_t" -ge "$_start" ] && [ "$_t" -le "$_end" ]; then
                        keep_txt=false        # jumps into its own body: a stub
                        _outside=""
                        break 2
                    fi
                    _outside="$_outside $_t"
                done
            done
            if [ "$keep_txt" = true ] && [ -n "$_outside" ]; then
                printf "      (sys%s is outside \$%04X-\$%04X, so this is a BASIC program calling someone else's code, not a boot stub)\n" \
                       "$_outside" "$_start" "$_end" >&2
            fi
        fi

        # Keep txt or prg, move the other to del
        basename="${prgfile%.prg}"
        if [ "$keep_txt" = true ]; then
            mv "$prgfile" "../del/"
            printf "    %-18s BASIC\n" "$basename" >&2
        else
            mv "$txtfile" "../del/"
            # Try hypra-ass-decode
            if "$PY" "$SCRIPT_DIR/hypra-ass-decode.py" "$prgfile" > "$txtfile" 2>/dev/null; then
                # Check if output looks valid (has line numbers AND contains Hypra-Ass keywords)
                if head -1 "$txtfile" | grep -qE '^[0-9]+  -' && grep -qE '\.(LI|BA|GL|TX|BY|MA|RT) ' "$txtfile"; then
                    mv "$txtfile" "../del/"
                    printf "    %-18s Hypra-Ass\n" "$basename" >&2
                else
                    rm "$txtfile"
                    rm -f "../del/$txtfile"
                    load_addr=$(xxd -p -l 2 "$prgfile" | sed 's/\(..\)\(..\)/\2\1/' | tr 'a-f' 'A-F')
                    printf "    %-18s PRG (\$%s)\n" "$basename" "$load_addr" >&2
                fi
            else
                rm -f "$txtfile"
                rm -f "../del/$txtfile"
                load_addr=$(xxd -p -l 2 "$prgfile" | sed 's/\(..\)\(..\)/\2\1/' | tr 'a-f' 'A-F')
                printf "    %-18s PRG (\$%s)\n" "$basename" "$load_addr" >&2
            fi
        fi
    done

    # A NAME THAT EXISTS ON BOTH SIDES IS NOT OVERWRITTEN IN SILENCE.
    # `mv ./* ..` let the second disk's file replace the first's whenever the
    # two sides used the same name, and said nothing.  MEASURED on SH11: side
    # A's "editor" (p065's MESSAGES editor, 2714 B) and side B's "editor"
    # (p156's Lauftext editor, 1998 B) are different programs and only B's
    # survived -- found by hand, not by this script.  The SH8607 harvest asked
    # for a collision line and it was never written.
    #
    # NEITHER SIDE KEEPS THE BARE NAME.  Letting the first disk keep it makes
    # the meaning of "editor" depend on the order the disks were passed in, and
    # a re-run with the arguments swapped would silently point the same name at
    # the other program.  Both become <stem>_<side>, so the collision is
    # visible wherever the file is named and cannot change meaning later.
    # Identical on both sides is normal, and quiet.
    # Use ./* so filenames starting with - aren't treated as mv options.
    for _f in ./*; do
        [ -e "$_f" ] || continue
        _b=$(basename "$_f")
        _stem="${_b%.*}"; _ext="${_b##*.}"
        if [ "$_stem" = "$_b" ]; then _ext=""; fi
        if [ -e "../$_b" ]; then
            if cmp -s "$_f" "../$_b"; then
                printf "    %-18s identical on both sides, keeping one\n" "$_b" >&2
                rm -f "$_f"
                continue
            fi
            _prev=$(awk -F'\t' -v s="$_stem" '$2==s{print $1; exit}' "$OWNER_MAP")
            if [ -n "$_prev" ]; then
                _pnew="${_stem}_${_prev}"
                mv "../$_b" "../${_pnew}${_ext:+.$_ext}"
                printf '%s\t%s\t%s\n' "$_prev" "$_stem" "$_pnew" >> "$RENAME_MAP"
            fi
            _new="${_stem}_${SIDE}"
            mv "$_f" "../${_new}${_ext:+.$_ext}"
            printf '%s\t%s\t%s\n' "$SIDE" "$_stem" "$_new" >> "$RENAME_MAP"
            printf "  COLLISION: \"%s\" is a DIFFERENT file on side %s and side %s; kept as \"%s\" and \"%s\"\n" \
                   "$_stem" "$_prev" "$SIDE" "${_stem}_${_prev}" "$_new" >&2
            continue
        fi
        printf '%s\t%s\n' "$SIDE" "$_stem" >> "$OWNER_MAP"
        mv "$_f" ".." 2>/dev/null
    done
    cd ../..

    # Clean up tmp directory
    rm -rf "$TMP_DIR"
done

echo "Generating HTML..." >&2

# Generate HTML for all D64 files and write to prg.html
{
    HTML_SIDE_IDX=0
    for D64_FILE in "${D64_FILES[@]}"; do
        SIDE=$(side_of "$D64_FILE" "$HTML_SIDE_IDX")
        HTML_SIDE_IDX=$((HTML_SIDE_IDX + 1))
        # Add comment with D64 filename
        echo ""
        # PROVENANCE IS THE DIGEST, NOT THE PATH (r120).  Written here rather
        # than added by hand afterwards: a re-run of this script regenerates
        # prg.txt from scratch, so anything a human added is silently lost.
        # 8610's provenance was a /private/tmp path that the cleaner deleted;
        # 8611 re-applied its digests by hand after a tool fix, and said so.
        echo "<!-- $(basename "$D64_FILE"): $D64_FILE"
        echo "     sha256 $(shasum -a 256 "$D64_FILE" | cut -d' ' -f1)  $(stat -f%z "$D64_FILE" 2>/dev/null || stat -c%s "$D64_FILE") bytes -->"
        echo ""

        # Get the directory listing from c1541
        c1541 "$D64_FILE" -list 2>&1 | grep '"' | while IFS= read -r line; do
            # Extract filename and type from the listing
            if [[ $line =~ \"([^\"]+)\"[[:space:]]+(prg|del|seq|usr|rel) ]]; then
                filename="${BASH_REMATCH[1]}"
                filetype="${BASH_REMATCH[2]}"

                # Convert "/" to "_" for filesystem
                filename_alt="${filename//\//_}"

                # ...and apply the collision rename, or this entry names a
                # file that is no longer there under that name.
                _ren=$(awk -F'\t' -v s="$SIDE" -v n="$filename_alt" \
                            '$1==s && $2==n{print $3; exit}' "$RENAME_MAP")
                if [ -n "$_ren" ]; then
                    echo "<!-- ${filename}: this name is a DIFFERENT file on each side; this is side ${SIDE}'s -->"
                    filename_alt="$_ren"
                fi

                found=false

                # Check for .txt file (BASIC listing)
                if [ -f "${OUTPUT_DIR}/${filename_alt}.txt" ]; then
                    # $filename_alt, NOT $filename: the file on disk is
                    # ${filename_alt}.txt, and a <pre>'s data-filename is the
                    # KEY a later .prg download is paired against.  A disk name
                    # with a slash broke both -- SH8604's "1985/1986" emitted
                    # data-filename="1985/1986" for prg/1985_1986.txt.  Every
                    # other branch below already uses $filename_alt.
                    echo "<figure><pre data-filename=\"${filename_alt}\" data-name=\"XXXXXXXXXXXX\"></pre><figcaption>YYYYYYYYYYYYY</figcaption></figure>"
                    echo ""
                    found=true
                fi

                # Check for Hypra-Ass (prg in main dir AND txt in del)
                if [ -f "${OUTPUT_DIR}/${filename_alt}.prg" ] && [ -f "${OUTPUT_DIR}/del/${filename_alt}.txt" ]; then
                    echo "<!-- ${filename} -->"
                    echo "<figure><pre>"
                    sed 's/&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g' "${OUTPUT_DIR}/del/${filename_alt}.txt"
                    echo "</pre><figcaption>YYYYYYYYYYYYY</figcaption></figure>"
                    echo "<div class=\"binary_download\" data-filename=\"${filename_alt}.prg\" data-name=\"XXXXXXXXXXXXXXX\"></div>"
                    echo ""
                    found=true
                # A SEQ file is DATA, not a program: it has no load address,
                # so its first two bytes are payload and an MSE dump of it
                # invents a $F079 or $8041 out of them.  $filetype was captured
                # here and never used; 8611 got 17 bogus MSE proposals out of
                # that -- the .3d demo figures and the 4x-modul data -- each of
                # which step 130 then had to un-propose by hand.  Offer the
                # download and say what it is.
                elif [ "$filetype" = "seq" ] && [ -f "${OUTPUT_DIR}/${filename_alt}.prg" ]; then
                    echo "<!-- ${filename}: SEQ (sequential data, no load address) -->"
                    echo "<div class=\"binary_download\" data-filename=\"${filename_alt}.prg\" data-name=\"XXXXXXXXXXXXXXX\"></div>"
                    echo ""
                    found=true
                # Check for .prg file (MSE listing & binary download)
                elif [ -f "${OUTPUT_DIR}/${filename_alt}.prg" ]; then
                    echo "<figure><pre data-filename=\"${filename_alt}.prg\" data-name=\"XXXXXXXXXXXX\" data-mse=mse1></pre><figcaption>YYYYYYYYYYYYY</figcaption></figure>"
                    echo "<div class=\"binary_download\" data-filename=\"${filename_alt}.prg\" data-name=\"XXXXXXXXXXXXXXX\"></div>"
                    echo ""
                    found=true
                fi

                # If no file was found, add HTML comment
                if [ "$found" = false ]; then
                    echo ""
                    echo "<!-- ${line} -->"
                    echo ""
                fi
            fi
        done
    done
} > prg.txt

echo "Done! Output written to prg.txt" >&2
