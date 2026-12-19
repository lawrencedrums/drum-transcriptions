# Drum transcriptions (LilyPond)

This repo holds drum charts written in LilyPond. The owner is a drummer who transcribes by ear: they hear and count, and you do the typing.
Turn their shorthand into clean LilyPond that looks like they wrote it themselves.
Never guess at things they didn't tell you (meter, barlines, which cymbal). Ask once, briefly.

## Repo layout

- `charts/`: one `.ly` file per song or lesson. Name files `Artist_-_Title.ly` with underscores and no spaces, because the Makefile can't handle spaces.
- `templates/score.ly`: start a new song chart from this.
- `templates/groove-sheet.ly`: start a lesson or exercise sheet (numbered one-bar grooves, two columns per page) from this.
- `pdf/`: compiled output from `make`. It's git-ignored, so never edit anything in it.

To start a new chart, copy the right template into `charts/` under the naming convention. When extending an existing chart, edit it in place and keep its conventions.

## House style (always)

- `\version "2.24.0"`.
- Use the `rock-drums` notehead table from the templates. If a chart already has one, keep it. Don't rename or move positions.
- One `DrumStaff` with two voices: **hands** (`up`, `\voiceOne`, stems up) for cymbals, snare and toms, and **feet** (`down`, `\voiceTwo`, stems down) for kick and hi-hat pedal.
- Closed hat `hhc`, open hat `hho` (circled x), ride `cymr`, crash `cymc`, snare `sn`, toms `tomh` / `tomml` / `tomfh`, kick `bd`, hat pedal `hhp`.
- Ghost notes: `\parenthesize sn`. Accents: `->`. Ghost note inside a chord: `<\parenthesize sn hhc>8`.
- Start each section with a comment (`% Intro`, `% Verse 1`), and write the same comment in both voices so they stay lined up.
- End every bar with `|` (LilyPond uses it as a bar check).
- Include `\tempo` and `\time`, plus a `\midi { }` block so the chart can be played back against the record.
- If a chart needs china, splash, stack or bell, add new entries to that chart's table. Ask once which noteheads the owner wants, and add a short notation legend under the title.

## Cymbals: keep it simple unless told otherwise

When the cymbal part isn't specified, write a steady 8th-note hand pattern (or quarters, if asked) on hi-hat or ride, following the song's pulse. The owner fixes the voicing. Never make up fancy cymbal detail.

## Shorthand the owner may send

Accept any of these, mixed together:

**Grid lines**, one character per subdivision. 16 characters per bar means 16ths in 4/4. 12 means 8th-note triplets. Use `|` or spaces between beats or bars.

```
H: x.x.x.x.x.x.x.x.     x closed, o open, c crash, r ride, b bell
S: ....X.......X...     X accent, x normal, g ghost
K: x..x..x...x.x...
T: ..........1.2.3.     1 high, 2 mid, 3 floor
P: ..x...x...x...x.     hat pedal
```

**Counting:** "kick on 1, the e of 2, the & of 3; snare on 2 and 4".

**Edits by reference:** "same as bar 5 but double kick on 4", "bars 9–12 = 1–4 with crash on 1".

How to convert:
- Use the longest correct duration for each note and rest, but don't let a value cross a beat in 4/4 16th-note grooves. Write `r16 bd8.`, not one value spread over two beats. Dotted values inside a beat are fine (`bd8. bd16`).
- Notes that land together in the hands voice become chords: `<sn hhc>8`.
- Check that every bar adds up to the time signature before showing it. Count in 16ths.

## Meter and odd groupings

Never decide barlines for a polymetric or odd-grouped riff on your own. If the owner hasn't said, ask which they want:
1. **Keep the 4/4 frame**, with the kick pattern running across the barlines. This is usually how the drummer counts it.
2. **Follow the riff with changing time signatures** (2/4, 5/4, 7/8...).

If they give you a riff's onset grid and ask how long its cycle is, work out the repeat length in subdivisions and where it lines up with the bar again. Show the arithmetic.

## Avoid repetition in the source

- Patterns that repeat go into variables: `verseHands = \drummode { ... }`.
- Exact repeats: `\repeat volta 2 { ... }`. One-bar or two-bar repeats: `\repeat percent N { ... }` (the `%` symbol). Use the same repeat structure in both voices.
- On groove sheets where the hands stay the same, use the `\kick` function from `templates/groove-sheet.ly` so each groove is one line.

## Build and check

1. After every edit, run `make` (all charts) or `make pdf/Artist_-_Title.pdf` (one chart). Fix every warning, especially "barcheck failed".
2. If `lilypond` isn't on PATH, try `pip install lilypond` and run `make LILYPOND="$(python3 -c 'import lilypond; print(lilypond.executable())')"`.
3. If it still can't be compiled, count every bar by hand and say that you couldn't compile.
4. If asked to check how it looks, render it with `scripts/preview.sh` (or `lilypond --png`) and look at the PNG.
5. Show only the new or changed bars in chat, not the whole file again.

## Phone preview

The owner sometimes transcribes from their phone and follows the render on a private artifact page: https://claude.ai/artifact/KhcNjaFYHTSRRWcVkX5juX ("Chart preview").

- A PostToolUse hook (`.claude/settings.json`) runs `scripts/preview.sh` after every edit to `charts/*.ly`. It builds the PDF and writes `pdf/preview.html`, a self-contained page with that chart's PNG pages and any LilyPond warnings. If LilyPond warns, the hook reports it back to you; fix it first.
- After each chart edit, republish `pdf/preview.html` to that URL with the Artifact tool (pass `url`, and read the artifact first if this conversation hasn't yet). Never create a new preview artifact.
- To preview a chart without editing it, run `scripts/preview.sh charts/Artist_-_Title.ly` and then republish.
