#!/bin/sh
# render.sh OUT.pdf SHEET_1.svg [SHEET_2.svg ...]: one A3 PDF page per SVG, plus a PNG beside each SVG.
set -eu
[ $# -ge 2 ] || { echo "usage: render.sh OUT.pdf SHEET.svg..." >&2; exit 2; }
out=$1; shift
B=${BROWSER_BIN:-}
[ -n "$B" ] || for c in "/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" "/c/Program Files/Microsoft/Edge/Application/msedge.exe" \
  "/c/Program Files/Google/Chrome/Application/chrome.exe" "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  "$(command -v google-chrome || command -v chromium || command -v microsoft-edge || true)"; do
  [ -n "$c" ] && [ -x "$c" ] && { B=$c; break; }
done
[ -n "$B" ] || { echo "no Edge or Chrome found; set BROWSER_BIN" >&2; exit 1; }
D=$(mktemp -d); trap 'rm -rf "$D" 2>/dev/null || true' EXIT
if command -v cygpath >/dev/null 2>&1; then W=$(cygpath -m "$D"); U="file:///$W"; else W=$D; U="file://$D"; fi
# Edge can return before its file is complete, so wait for the file's end marker.
shot(){ # output name, end marker, browser arguments
  f=$1; m=$2; shift 2
  "$B" --headless=new --disable-gpu --no-first-run --user-data-dir="$W/profile" "$@" >/dev/null 2>&1 || true
  i=0; until [ -s "$D/$f" ] && tail -c 32 "$D/$f" | grep -aq "$m"; do
    i=$((i+1)); [ $i -lt 120 ] || { echo "browser did not write $f" >&2; exit 1; }; sleep .25; done; }
n=0; pages=
for s in "$@"; do
  n=$((n+1)); cp "$s" "$D/$n.svg"
  pages="$pages<img src='$n.svg'>"
  echo "<body style='margin:0'><img src='$n.svg' style='width:2382px;height:1685px;display:block'>" > "$D/$n.html"
  shot $n.png IEND --hide-scrollbars --window-size=2382,1685 --screenshot="$W/$n.png" "$U/$n.html"
  cp "$D/$n.png" "${s%.svg}.png"; echo "${s%.svg}.png"
done
echo "<style>@page{size:420mm 297mm;margin:0}body{margin:0}img{width:420mm;height:296.9mm;display:block;break-after:page}img:last-child{break-after:auto}</style>$pages" > "$D/all.html"
shot all.pdf %%EOF --no-pdf-header-footer --print-to-pdf="$W/all.pdf" "$U/all.html"
cp "$D/all.pdf" "$out"; echo "$out"
