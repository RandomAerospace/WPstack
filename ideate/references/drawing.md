# Drawing a concept sheet

A sheet is a small Perl script that draws to scale and writes an SVG. Perl ships with Git for Windows, macOS and most Linux systems, so no Python is needed.

## Set up

Copy `scripts/sheet.pl` and `scripts/render.sh` from this skill into the drawing folder's `src/`, so the sheet can be rebuilt without the skill. Do not overwrite a different file of the same name. Then, from the drawing folder:

```sh
perl src/<name>.pl && sh src/render.sh <NAME>.pdf <NAME>_1.svg
```

On Windows run this in Git Bash. List more SVGs for more pages.

## Minimal sheet

```perl
#!/usr/bin/perl
# Generates BRACKET_LAYOUT_1.svg. h = along the part, v = up, mm.
use strict; use warnings; use utf8;
require './src/sheet.pl';
our %C;
my ($L,$T,$H)=(80,6,40);                 # proposed sizes, named once

view(60,110,1,1);                        # A: origin at sheet 60,110, 1:1
rect('alu',0,0,$L,$T); rect('alu',0,$T,$T,$H);
line('cl',[$L/2,-5],[$L/2,$T+8]);
dh(0,$L,-12,0,$L); dv(0,$H,-10,0,$H);
bal(1,$L*.75,$T/2,150,85);
title($L/2,-24,'A: SIDE (1:1)');

my $y=17;
$y=note(318,$y,'PARTS (all proposed)','1  Bracket: 6061, 6 mm');
$y=note(318,$y,'OPEN POINTS','a. Screw size not chosen');
sheet(file=>'BRACKET_LAYOUT_1.svg',project=>'PROJECT X',title=>'bracket',date=>'2026-01-31');
```

## Helpers

`h,v` are real mm in the current view (v up). `x,y` are sheet mm from the top left (y down). The sheet is 420 x 297 with its border at 6; the title block covers x 290-414, y 268-291.

| Call | Draws |
|---|---|
| `view(x,y,scale,flip)` | Sets the view: its origin on the sheet, scale (.75 = 3:4), flip -1 to mirror h |
| `rect(style,h1,v1,h2,v2,r)` `circ(style,h,v,r)` | Box (optional corner radius), circle |
| `poly(style,[h,v],...)` `line(style,[h,v],...)` | Closed shape, open line |
| `arc(h,v,r,a1,a2)` | Returns points for `poly` or `line`, in degrees |
| `dh(h1,h2,v,vext,text)` | Horizontal dimension at height v, extension lines from vext |
| `dv(v1,v2,h,hext,text)` | Vertical dimension at h, extension lines from hext |
| `bal(n,h,v,x,y)` | Leader from h,v in the view to a numbered balloon at sheet x,y |
| `title(h,v,text)` `lab(h,v,text,size,anchor)` | View title, small label |
| `txt(x,y,text,size,anchor,weight)` `note(x,y,heading,lines...)` | Sheet text; `note` returns the next y |
| `box(style,x,y,w,h,line1,line2)` | Block for wiring or system diagrams |
| `image(file,x,y,w,h)` | Embeds a PNG or JPEG, such as the person's sketch |

Styles: `alu` grey metal, `nylon` pale blue part, `shell` yellow, `shellb` teal, `brass`, `part` green bought part, `tube` dark, `win` window, `pot` potting, `oring` black, `scr` fastener, `hose` cream, `void` white cavity, `gap` white without outline, `fair` dashed cover, `fov` view cone, `ref` dashed reference, `cl` centre line, `wire` magenta, `thin`. Add one with `$C{name}='fill:...;stroke:...;stroke-width:.3'`. Keep one colour per material across all views.

## Layout

- Main section top left, cross-section top centre, view from above below left, details and diagrams below centre, notes column from x 318. Project the views so shared features line up.
- Leave 12 mm or more between a view and its title, and stack dimensions 7 mm or more apart.
- Draw back to front: later shapes cover earlier ones.
- `sheet()` prints `CHECK:` lines for text that overlaps text or balloons, leaves the border or enters the title block. It estimates text widths and does not see shapes, so looking at the PNG is still needed.
