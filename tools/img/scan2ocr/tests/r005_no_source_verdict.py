"""The no-source check's RED/GREEN decision, as a pure function so it can be tested (control 2026-12-10, 8704).

THE PLANT IS THE RED, ALWAYS: without the invariant the planted stripe must be visible (>= plant_min mm2) and with it 0.000, once per
resolution present.  A NATURAL INSTANCE IS NOT REQUIRED (a check whose pass depends on the issue being defective is itself the defect r000
names), BUT IF ONE EXISTS the invariant must remove it: that is the CLEAN / NULL assertions, which stay in the check.  If none exists the
report says so plainly -- "this issue never needed the invariant" is a different claim from "the invariant worked on this issue's pages"."""


def verdict(natural_red_mm2, plants, plant_min, sample_note=""):
    """plants: {dpi: (with_mm2, without_mm2)}.  Returns (failures, lines): failures is a list of strings (empty = pass)."""
    bad, lines = [], []
    if not plants:
        bad.append("PLANT: no plant ran -- the check has no controlled instance of the defect")
    for dpi, (pw, pwo) in sorted(plants.items()):
        if pwo < plant_min:
            bad.append(f"PLANT {dpi} dpi: without the invariant the stripe reads only {pwo:.3f} mm2 (< {plant_min}) -- the plant did not land")
        if pw > 0:
            bad.append(f"PLANT {dpi} dpi: {pw:.3f} mm2 of the planted stripe survive the invariant")
    if natural_red_mm2 > 0:
        lines.append(f"NATURAL INSTANCE: {natural_red_mm2:.3f} mm2 of non-white no-source pixels without the invariant on the sampled pages; "
                     f"the CLEAN and NULL assertions require the invariant to clear all of it")
    else:
        lines.append("NO PAGE OF THIS ISSUE'S SAMPLE EXERCISES THE INVARIANT" + (f" ({sample_note})" if sample_note else "")
                     + ": the invariant was not NEEDED here, which is a different claim from 'the invariant worked on this issue's pages'; "
                       "the mechanism is shown by the plants alone")
    return bad, lines
