# Drum transcriptions

Drum charts in [LilyPond](https://lilypond.org).

- `charts/`: one `.ly` per song or lesson (`Artist_-_Title.ly`)
- `templates/`: starting points for a full song chart and a groove sheet
- `make`: compiles every chart to `pdf/` (plus MIDI for playback)
- `make annotate`: opens Frescobaldi with the Annotate prototype (`frescobaldi/annotate`): ⌥-drag over the music to comment, and Claude edits the source
- `make clean`: removes the build output

Coding agents (Claude Code, Codex, Cursor) pick up the house style and shorthand conventions from `AGENTS.md`.
