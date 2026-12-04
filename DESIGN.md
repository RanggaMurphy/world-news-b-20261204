# Design — Friday 4 December 2026

## Canvas

One page, 1024 by 1024, cream paper (`#FAF4E0`) with a thin
darker edge. A black masthead ribbon carries the title in bold
serif and the edition date in gold serif. Nothing on the page is
a photograph: every scene is a small vector drawing made by the
program, and every scene carries data — a number, a mini chart
or a callout.

## Vertical rhythm

| Band | Y | Contents |
| --- | --- | --- |
| Masthead | 0-60 | Title + date |
| Regions | 60-82 | Coloured dots + story counts |
| Markets | 82-120 | Two rows of four tickers |
| UTC | 120-138 | Six time stamps |
| Features | 138-332 | Stories 1-3, drawn scenes |
| Numbers | 332-392 | Six big coloured figures |
| Grid | 392-564 | Stories 4-13, two rows of five |
| Map | 566-750 | Landmass map + pin legend |
| Briefs | 758-948 | Stories 14-36, two columns |
| Date check | 956-1020 | Red frame, exclusions named |

## The three tiers

1. Features 1-3 are the most visual and dramatic stories of the
   day: the Bitcoin plunge, Kim Jong Un's train into Beijing, and
   the Myanmar bus crash. Each gets a wide drawn scene, a big
   headline, a two-to-three-line summary and a certainty chip.
2. The grid 4-13 is ten smaller cards: a compact scene with its
   data, a headline of at most two lines, one summary line and a
   certainty chip.
3. Briefs 14-36 are one line each in two columns: a red number,
   a small three-stripe flag chip, the country name in its own
   colour, then a short summary. The country name is never
   repeated at the start of the summary text.

## The map

The map is a real world map. Continents are filled silhouettes
plotted from a hand-built lon/lat landmass dataset embedded in
`render.py` — North and South America, Africa with Madagascar,
Eurasia, Britain, Japan, Australia, New Zealand, Indonesia and
Iceland — projected equirectangularly onto the map box. Pins
1-13 are red circles with white numbers; where true positions
crowd together (the Levant, the US east coast) a pin is nudged
with a thin leader line back to its true spot. The legend sits
to the right of the map, near the middle of the section, with
the note "Pins are numbered 1-13 in story order" above it.
Legend entries read: red number, country in its own colour,
place in black. Country colours are one per country and are
shared with the briefs.

## Certainty

Every story carries one of four labels, with the key printed
under the legend: CONFIRMED (two or more outlets), OFFICIAL
(on record), REPORTED (one wire or local outlet), CLAIM (one
side's claim). The labels are honest and varied: 14 CONFIRMED,
14 OFFICIAL, 6 REPORTED, 2 CLAIM.

## Legibility

Briefs are set at 13 pt and the page is checked at 300 px wide:
headlines, numbers and briefs stay readable. Where a line would
overflow, it is shortened at a word boundary with an ellipsis
rather than shrinking the type. The audit in `render.py --report`
flags any feature or grid headline wrapping past two lines.
