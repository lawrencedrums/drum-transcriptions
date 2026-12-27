#!/usr/bin/env bash
# Render one chart to pdf/preview.html: a self-contained page (PNGs inlined
# as data URIs) that Claude republishes to the phone preview artifact.
#
# Usage: scripts/preview.sh charts/Artist_-_Title.ly
#    or: echo '<PostToolUse hook JSON>' | scripts/preview.sh --hook
#
# In --hook mode, non-chart files are ignored, and LilyPond warnings exit 2
# so Claude Code feeds them back to Claude.
set -euo pipefail
cd "$(dirname "$0")/.."

hook=0
if [[ "${1:-}" == "--hook" ]]; then
  hook=1
  chart=$(jq -r '.tool_input.file_path // .tool_response.filePath // empty')
else
  chart=${1:?usage: scripts/preview.sh charts/Name.ly}
fi
chart=${chart#"$PWD/"}
[[ "$chart" == charts/*.ly && -f "$chart" ]] || { ((hook)) && exit 0; echo "not a chart: $chart" >&2; exit 1; }

LILYPOND=${LILYPOND:-lilypond}
name=$(basename "$chart" .ly)
out=pdf/preview
rm -rf "$out" && mkdir -p "$out"

# Same PDF that `make` builds, plus PNG pages for the preview.
set +e
make -s "pdf/$name.pdf" >/dev/null 2>"$out/make.log"
"$LILYPOND" --loglevel=WARN --png -dresolution=150 -o "$out/$name" "$chart" 2>"$out/lily.log"
status=$?
set -e
log=$(grep -hiE 'warning|error|barcheck' "$out/make.log" "$out/lily.log" | sort -u || true)

pages=$(ls "$out/$name".png "$out/$name"-page*.png 2>/dev/null | sort -V || true)
esc() { sed -e 's/&/\&amp;/g' -e 's/</\&lt;/g' -e 's/>/\&gt;/g'; }
title=$(printf '%s' "$name" | sed 's/_-_/ — /; s/_/ /g' | esc)
stamp=$(date '+%a %-d %b, %H:%M')

{
  cat <<HTML
<title>Chart preview</title>
<meta name="claude:search" content="Live preview of the drum chart currently being transcribed in LilyPond. Shows the engraved notation pages as images, with any compiler warnings above them. Like a sheet music viewer that refreshes after each edit.">
<meta name="claude:viewport-fit-sides" content="cover">
<style>
:root{color-scheme:light dark;--bg:light-dark(#e9e7e2,#1b1c1f);--ink:light-dark(#17181b,#ecebe8);--mute:light-dark(#5d5f66,#a3a5ab);--warn:#c2410c}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif;margin:0;padding:16px max(3vw,12px,env(safe-area-inset-left,0px)) 40px max(3vw,12px,env(safe-area-inset-right,0px))}
header{max-width:900px;margin:0 auto 14px}
h1{font-size:clamp(22px,5vw,32px);line-height:1.1;margin:0 0 4px}
p{margin:0;color:var(--mute);font-size:14px}
pre{max-width:900px;margin:0 auto 14px;overflow-x:auto;background:var(--warn);color:#fff;padding:12px;border-radius:8px;font-size:13px;white-space:pre-wrap}
img{display:block;width:100%;max-width:900px;margin:0 auto 14px;background:#fff;border-radius:4px;box-shadow:0 1px 6px rgb(0 0 0/.25)}
</style>
<header><h1>$title</h1><p>Rendered $stamp · ${chart}</p></header>
HTML
  if [[ -n "$log" ]]; then printf '<pre>%s</pre>\n' "$(printf '%s' "$log" | esc)"; fi
  if [[ -z "$pages" ]]; then echo '<p>LilyPond produced no pages. See the warnings above.</p>'; fi
  for p in $pages; do
    printf '<img alt="%s page" src="data:image/png;base64,%s">\n' "$title" "$(base64 < "$p" | tr -d '\n')"
  done
} > pdf/preview.html

msg="Preview built: pdf/preview.html ($name). Republish it to the chart preview artifact (see AGENTS.md)."
if [[ -n "$log" || $status -ne 0 ]]; then
  printf '%s\nLilyPond reported:\n%s\n' "$msg" "$log" >&2
  ((hook)) && exit 2 || exit 1
fi
echo "$msg"
