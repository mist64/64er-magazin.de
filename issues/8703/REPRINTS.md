# 8703 — reprint leads (step 330, Step 0)

Step 140 ran its overlap pass at its re-entry (LOG.md, 2026-12-04 02:18:34)
and wrote `reprints.txt` with three rows: `79 Checksummer MSE → 8609/fsd`,
`16 Leserforum → 8612/leserforum`, `16 Leserforum → 8701/leserforum`. This
file **extends** that list and replaces none of it; this step's own pass
found **no new lead**, so `reprints.txt` is unchanged.

**None of the rows has been page-confirmed in r330's sense.** Step 140 measured
them, and control's acceptance (LOG.md, 02:20:44) read the printed source tags
»Ausgabe 12/86« / »Ausgabe 1/87« on OUR Leserforum page. Nobody has compared
either reprint with the printed page of its ORIGINAL. So r330's line *a lead
already in `reprints.txt` has been confirmed* does not hold here, as it did not
hold for 8702. Every row below is a **hypothesis**, and step 1 runs on all of
them.

## How the leads were found

Measured 2026-12-04, after 280 and before 325, over all 52 articles of 8703
against every other `issues/*/*.html` (2300 files, the working tree).
Script and full output: `<tmp>/r330s0/step0.py` / `step0.txt` (scratch);
pair read-outs with `<tmp>/r330s0/pair.py` and `tokdiff.py`. Text was taken with
`r330_reprint_compare.py`'s own `extract` and `normalise`. That excludes
`<pre>`/`<code>`, `futureteufelchen` and `nachdruck`, and joins line-end
hyphens the way the diff will. Words are lower-cased.

- **Whole article**: 8-word shingles. `ours` = shared / our shingles,
  `theirs` = shared / its shingles, `min` = shared / the smaller set.
  Whole-article threshold ~0.5.
- **Per block**: a block of ours matches when ≥ 50 % of its own shingles
  occur in the candidate. `run` = the longest run of matching blocks / the
  shorter article's block count, read above ~0.4. `strong` = blocks at
  ≥ 80 %. Blocks with fewer than 2 shingles are not scored. Every block match
  was read.
- **Table cells**: identical `<td>`/`<th>` texts (≥ 6 chars, not bare
  numbers). **Listing lines**: identical `<pre>` lines ≥ 20 chars, taken from
  the raw HTML. None were found.
- A candidate is anything sharing ≥ 5 article shingles, one block, one cell
  or one listing line.
- **Leserforum source lines**: `16 Leserforum` prints four quoted reader
  questions under a source line: »Ausgabe 12/86« ×2 and »Ausgabe 1/87« ×2.
  All four were followed by hand to their issue and read against the
  original question there (below). The other twelve questions carry no source
  line. Every one has ≥ 15 words, so the shingle pass could score it, and none
  matched anything. The in-text references »Ausgabe 8/86 auf Seite 80«,
  »Leserforum 9/86«, »Ausgabe 12/86 auf Seite 180« and »Test in Ausgabe 2/87«
  are pointers inside new letters, not quoted text.

Separation: the issue contains no whole-article reprint apart from the
standing Checksummer/MSE box, which is its own article here. That box is
1.00 against 8702/66 and 0.77–0.78 against its three 1986 printings.
Everything that is not house furniture is at or below 0.11 whole-article.
The only other reuse is four reader questions in the Leserforum.

Direction: 8703 (3/87) is the youngest issue in the corpus with text, so every
claimed original is older by cover date: the 1986 monthlies, 8701 and 8702.
No `REVERSED` candidate is possible. Origin = the earliest MONTHLY carrying the
text (r140).

## Leads

| 8703 article | claimed original | overlap (min / ours / theirs; blocks; run) | status |
|---|---|---|---|
| 79 Checksummer MSE | 8609/46 | 0.77 / 0.77 / 0.04; 4 blocks (1.00, 0.88, 0.70, 0.63), strong 2, run 4 (0.67) | **in `reprints.txt` (140), not page-confirmed (hypothesis)**. PARTIAL shape on the original's side: 8609/46 (`fsd`, »Vollgas für die Floppy 1570/71«) carries the box inside an ordinary article and adds an `<ALT>`/`<ESC>`/`<HELP>` paragraph after »(tr)« that ours lacks. The first three paragraphs are the standing text. The last paragraph's pointer changes with each printing: 8609 has »3/86 … 55, der MSE in Ausgabe 2/86 … 57«, ours has »1/87 auf Seite 70«. 8609/46 is the earliest monthly carrying it, so it is the origin, as for 8702/66. 8508/54 (`mse`) opens with the same first sentence and then diverges: no 8-word shingle is shared, so it is not a printing of this box. Standing reprint (owner 2026-10-06): compare, no credit. Our `64er.id` is `checksummer`, so step 7's id key already excludes it. |
| 79 Checksummer MSE | 8611/99 + 8612/74 | 8611/99: 0.77 / 0.77 / 0.74, 4 blocks, run 4 (0.67); 8612/74: 0.78 / 0.78 / 0.06, 4 blocks, run 4 (0.67) | **further printings (hypothesis)**, as in 8702's record. **8611/99 is AMBIGUOUS** for `resolve`, which gives 3 candidates: `94 Tips & Tricks zum C 16, C 116, Plus_4`, `99 Checksummer und MSE` and `99 Fehlerteufelchen`. A row on it needs two `REJECTED` lines. |
| 79 Checksummer MSE | 8702/66 | **1.00 / 1.00 / 1.00**; 4 blocks (1.00 ×4), run 4 (0.67) | **new lead (hypothesis), not added to `reprints.txt`** (that file holds the origin only, r140). The 2/87 printing is the nearest one, with the same pointer paragraph (»1/87 auf Seite 70«). It is **token-identical after `normalise`, punctuation included**. Two independent transcriptions: 8703's was OCR'd from p079, and 190's hand-fix `p079 ([CLR)}) → ({CLR})` (`reviewed/190-hand-fixes.txt`) shows its own OCR produced the same garble 8702's did. So identity is agreement, not a copy. Step 1 decides whether it is diffed (zero differences expected) or only noted. **8702/66 is AMBIGUOUS** for `resolve`: page 66 is also inside `52 Nie wieder Probleme mit Kurvendiskussionen`. |
| 16 Leserforum | 8612/16 + 8701/14 | 8701/14: 0.07 / 0.07 / 0.06, 3 blocks (0.65, 0.89, 1.00), strong 2, run 2 (0.02); 8612/16: 0.03 / 0.03 / 0.03, 2 blocks (1.00, 1.00), run 1 (0.01) | **in `reprints.txt` (140), not page-confirmed (hypothesis)**. PARTIAL shape: only the four quoted reader questions are reprinted, each under its printed source line; the answers are new. **8612/16** (12/86, pp 16–17): »Zeichensatz als Ladeprogramm?« (Kurt Zanger) is identical, and »C 64 an Amiga-Monitor anschließen?« (Jörg Elsässer) differs by one hyphen. **8701/14** (1/87, pp 14–15): »Freeze Frame und Floppyspeeder« (G. Oberahn) has four hyphenation/compounding differences. »CP/M und User-Port auf dem C 128« (Klaus Zeidelhofer) is **cut** in ours: 8701 has »seit geraumer Zeit«, a second MMU sentence and a whole »PORTS.LIB« paragraph that ours lacks, so it needs `--partial`. Run one diff per original. Single-item reuse, so presumably no credit (8701/8702 precedent, owner 2026-10-07), declared by the body. |

### Word differences in the shared text (for 325 and the body; nothing decided)

These were read off a token diff of the shared blocks only. Each one is a
question for the printed pages, not a finding.

- **79 box against 8702/66:** none.
- **79 box against all three 1986 printings:** the same set 8702 recorded.
  The 1986 printings have »<SHIFT>-Taste« (8611: »>SHIFT>-«) where ours has
  »SHIFT-Taste«, and »<C=>-Taste« where ours has »Commodore-Taste«. They read
  »Auch er erzeugt« where ours reads »Auch erzeugt er«. 8609 and 8611 have
  »Der Checksummer wurde« and 8612 has »Der Checksummer und der MSE wurden«,
  where ours has »Der Checksummer und MSE wurde«. The pointer paragraph also
  differs, as above.
- **16, Amiga-Monitor:** ours has »FBAS Eingang«, 8612/16 has »FBAS-Eingang«.
- **16, Freeze Frame:** ours has »Floppyspeeder« in the heading and the body,
  8701/14 has »Floppy-Speeder« in both. Ours has »Floppylaufwerk«, 8701 has
  »Floppy-Laufwerk«. Ours has »Dreifach-Moduladapters«, 8701 has »dreifach
  Moduladapters«.
- **16, CP/M:** the heading reads »User-Port« in ours and »Userport« in 8701.
  The asker is »Zeidelhofer« in ours and »Zeidlhofer« in 8701. The body has
  »Zero-Page« in ours and »Zero Page« in 8701. Ours runs »Vorausgesetzt …«
  into the preceding paragraph, where 8701 starts a new one with it. This is
  besides the cuts listed above.

## Not leads

- `187 Impressum`: 0.95 to 8702/179, 0.92 to 8701/187, 0.83–0.84 to
  8611/187 and 8612/195, 0.79–0.81 to 8609/8610. This is the shared masthead.
- `185 Einmal im Monat gibt es 2000 Mark für das Listing des Monats` and
  `185 Wir suchen die Anwendung des Monats`: 1.00 to the same house ad in
  every monthly from 8512/180 to 8702/176. This is recurring house furniture,
  kept out of the table on the 8701/8702 precedent.
- `72 Fehlerteufelchen` ← 8702/164 (0.06), 8701/22 (0.05), 8701/61 (0.04):
  each match is one block, the erratum text itself, sitting in the
  `fehlerteufelchen` aside of the article it corrects. These are the outbound
  copies of 8703's own errata: 8702/164's came from 198779cc, 8701's from
  5db6286b/680d251d. Not a reprint.
- `76 Abenteuer leicht gemacht` ← 8702/39 (0.11 / 0.07): one block, the
  rubric's standing introduction at 0.54. It is re-written: 8702 has »ab
  jetzt«, »Sie sind immer verkehrt herum gedruckt, damit es der
  Adventure-Freak nicht zu einfach hat und zudem …« and »die ersten Tips«,
  where ours has »in loser Reihenfolge«, »Sie stehen auf dem Kopf, damit der
  Adventure-Freak …« and »die neuen Tips«. The tips themselves are new. A
  second witness for 325 on the shared sentences: ours has
  »Adventure-Spielen«, 8702 has »Adventurespielen«.
- `28 Computerlexikon zum Sammeln` ← 8610/26, 8612/28 (10 shingles), 8702/18
  (5): the rubric's standing intro phrase (»Alles über Ihren Computer zum
  Ausschneiden und Sammeln. Machen Sie mit, basteln Sie sich ein …«).
- `149 Drucken wie die Profis` ← 8511/42 (69 shingles, 0.06 `theirs`,
  8 cells) and 8604/21 (28 shingles, 9 cells). All the sharing is in the data
  boxes, none in the prose. The Epson FX-105 box repeats values of 8511/42's
  FX-85 box: the font list, the »Master Betriebsart, Einstellung der relativen
  Punktposition, …« feature line and the speed line. The Star NX-15 box
  repeats 8604/21's NL-10 font list. These are sibling printers in a new test,
  not a reprint. One question for 325 all the same: ours has »Probetext:
  1:3«, the FX-85 box has »Probetext: 1:43«. The other printer tests
  (8602/31, 8602/33, 8606/26, 8610/174 …, 17–22 cells) share only the
  standard data-box labels.
- `14 Neue Produkte` ← 8612/39, 8701/10, 8609/9: one `p.source` block each,
  a supplier's address (Dela-Elektronik; Roßmöller GmbH ×2).
- `182 Wir suchen den schönsten Briefkopf` ← 8701/178, 8602/162 (one block),
  8608/155, 8506/160: the contests' standing exclusion sentence
  (»Mitarbeiter der Markt & Technik Verlag AG sowie deren Angehörige …«) and
  the publisher's address.
- `142 Bücher` ← 8702/136 (5 shingles): the same book (Schineis/Braun/
  Grellner, »C 128 ROM-Listing«) cited there as a source.
- `143 Die neunte Nadel des MPS 802` ← 8702/180 (6 shingles): 8702's
  Vorschau announcing this article by its title. The rest is cell labels
  (»Selbsttest«, »Hexdump«).
- `44 Universelle Dateiverwaltung` ← 8610/34 (15), 8609/9 (6), SH8605/120
  (5): supplier addresses in the `p.source` list.
- `50 C 64 — Und er wird doch noch ein Rechengenie` ← SH8607/164 (6
  shingles): the stock MSE typing instruction. 2 single cells (»SQR(2)«,
  »KONFAC«).
- `87 VDC — 80 Zeichen ist nicht alles` ← SH8607/66 (5 shingles + 7
  cells): a bibliography line, colour names and CHR$ codes.
- `154 Werden Träume wahr?` ← every game review (7–8 cells): the rating-box
  labels, plus the publisher addresses (Peter West Records, Rushware) and
  game names. Its »Crystal Castles« is a new review of the U.S. Gold
  version and shares 1 shingle with 8507/50.
- `94 Gesamtinhaltsverzeichnis Sonderhefte` ← 152 candidates, chiefly
  8504/84 and 8602/85 (the annual indexes, 28–29 cells): category labels
  (»Grafik«, »Funktionstasten«, …). Single 2–3-shingle blocks against Sonderheft
  articles and 8606/16 are titles (article and book titles). This is an index, not a reprint.
- `139 Kennen Sie Ihren Drucker (Teil 7)`, `146 Alles unter Kontrolle mit
  »MECODIS«`, `42 dBase II kontra Superbase 128`, `46 Der C 128 als
  Speichergigant`, `48 Schnell und parallel`: single table cells only
  (»Befehl«, »Seitenvorschub«, »Widerstände«, »Sonstiges«, »Datensatzlänge«,
  »Programm«, »User-Port«, »Stückliste« …): generic labels.
- `16 Leserforum` ← 8612/180, 8607/92: one cell each (»Rückschritt«,
  »Sequenz«). The NL-10 answer lists only its changes against the 12/86
  Protext table it cites, and is not a reprint of it.
- `8 Dunkle Kanäle`, `8 Eine 2-Mark-Entscheidung ...`, `11`, `13`, `18`,
  `20`, `22`, `24`, `26`, `30`, `34`, `36`, `38`, `52`, `67`, `69`, `73`,
  `77`, `82`, `84`, `91`, `136`, `152`, `159`, `162`, `165`, `168`, `171`,
  `188`: no candidate sharing ≥ 5 shingles, and no block, table or listing
  match. By this measure they are original to this issue.

## Step 1 (330 body, 2026-12-04)

Every lead above was checked on both printed pages. Ours came from masters600 p16, p17 and p79. Theirs came from the published PDFs, with the folio read on every render: 8609 p51, 8611 p99, 8612 p16/17/78, 8701 p14/15, 8702 p66. All six lead × original pairs are confirmed as reprints:

- **79 ← 8611/99 and 79 ← 8702/66: CONFIRMED.** The box is printed as its own article on both sides. 8702/66 is the same words, with the same setting even down to the stray mark before »(tr)«, and has **0 differences**.
- **79 ← 8609/46 and 79 ← 8612/74: PARTIAL.** The box sits inside a host article there: 8609 p51, 8612 p78.
- **16 ← 8612/16 and 16 ← 8701/14: PARTIAL.** Only the four quoted reader questions are reprinted: two from 8612 p17 and two from 8701 p14. The CP/M one is cut in ours.

The rejected candidates are 8611/94 and 8611/99 Fehlerteufelchen for 8611/99, and 8702/52 for 8702/66. Each has its REJECTED line in LOG.md.

Every difference is PRINT, EDITORIAL or a re-pointed pointer paragraph, and each side matches its own page.
- **THEIRS: 0.** 8611 p99 prints »>SHIFT>-Taste«, and 8701 p14 prints »KLAUS ZEIDLHOFER« where ours prints ZEIDELHOFER. These are the pages' own readings, so the magazine's name stays as each page sets it.
- **OURS: 1.** On our p17, »Vorausgesetzt ist natürlich, daß die Register der MMU richtig vorprogrammiert sind.« is a new, indented paragraph (60 px, measured), and our HTML had run it on. It is now split.

Per-pair records: `reviewed/r330-*.txt`. Verdicts and evidence are in LOG.md, `## Step 330 (reprint_compare)`, the last such heading.

Neither article gets a credit. 79 is the standing Checksummer/MSE box (owner 2026-10-06). 16's reuse is single reader questions (owner 2026-10-07).

Recorded, not credited: `16 Leserforum.html`, `79 Checksummer MSE.html`
