---
name: seal
description: "Use for Parker O-ring sizing, gland selection and tolerance checks on flange faces, static radial seals, piston and rod, rotating shaft, crush and straight-thread boss seals."
---
# Seal

For a size lookup return the dimensions directly. For selection or verification read available requirements and drawings first. Ask only for missing inputs in small batches using ask_user when available.

Start with what moves, which surface carries the groove, medium and direction of differential pressure (including reversals). Ask for units, controlling diameters and tolerances, available space or existing groove dimensions, maximum differential and transients, temperatures, material and hardness, exposure and leak criterion. For motion get rpm or stroke/speed, duty, lubrication, runout and finish. For submerged or pressure-tested equipment, distinguish external service pressure from internal test pressure. Cite the project's requirement IDs if it has them, and mark confirmed, proposed and assumed inputs.

## Lookup
Use PowerShell (`pwsh` on macOS or Linux) in this skill folder, or filter the two CSV files with any other tool. Filter before printing. Example for a liquid flange and a known ring:

```powershell
$use='faceLiquid'
$r=Import-Csv rings.csv | Where-Object ring -eq '2-214'
$n=[int]($r.ring.Split('-')[1])
$r
Import-Csv glands.csv | Where-Object { $_.use -eq $use -and [int]$_.first -le $n -and [int]$_.last -ge $n }
```

For unknown sizes filter rings by chart ranges and actual physical fit. Rank up to three by worst-case margins. Never interpolate missing rows. Ring ID, section and symmetric pm tolerances in inches. OD reference = ID + 2 CS. HOLD means conflicting inch/metric ID tolerance (2-201, 2-209), require supplier confirmation. Gland lengths in **thousandths of an inch** multiply by 0.0254 for mm. Hyphen separates inclusive limits. L assembled gland depth, G width, R groove radius, E diametral clearance, G1/G2 one/two Parker backup widths, TIR maximum indicator reading. Blanks unavailable or inapplicable. Keep precision through calculations.

- Flange face uses faceLiquid or faceGas (gas/vacuum). Internal pressure seats against groove OD, external against ID. Check chart 4-3 diameter allowances and surface finish.
- Fixed piston or fixed shaft uses staticRadial. Sliding hydraulic piston or rod uses recip. Piston L = (bore - groove root OD)/2. Rod L = (housing groove root ID - rod)/2. Include eccentricity. Check pneumatic service separately.
- Rotating shaft uses rotary. Compute surface ft/min = pi × shaft inches × rpm / 12. Below 200 consult 5-2 per Parker. Respect max_fpm, chart 5-4 material, bearing, heat and pressure notes. Never assume piston stretch applies.
- Static triangular crush uses crush. Check section drawing 4-6 and actual cavity volume. Ask about replacement on opening.
- boss gives ring dimensions only. Require port standard and thread designation, confirm fitting drawing and dash mapping. Never infer SAE from BSPP or nominal diameter.

## Verification
Source is [Parker ORD 5700, copyright 2007](https://www.espint.com/pdfs/content/products/ORD_5700_parker_O-Ring_handbook_1.pdf), tables 9-1/9-2 (pdf_page one-based), charts 4-2, 4-3, 4-6, 5-2a, 5-4 on PDF pages 89, 98, 101, 136, 145. Check relevant drawing and footnotes before recommending. Compare with [Parker handbook](https://www.parker.com/Literature/O-Ring%20Division%20Literature/ORD%205700.pdf) and supplier data before release. Report conflicts and unavailable evidence. Scope is standard shrinkage sizes only.

### Calculator
Run `scripts/seal_check.py` from this skill folder for every rectangular gland check (face, static radial, recip, rotary). Do not redo its arithmetic by hand. It needs Python 3.8+ and no packages. If Python, the script or either CSV is missing, follow [INSTALL.md](INSTALL.md).

```powershell
python scripts/seal_check.py --use faceLiquid --ring 2-041 --L 1.27:1.37 --G 2.57:2.72 --seat 76.11 `
  --pressure 4.5 --gap 0.05 --hardness 70 --material nitrile --housing aluminium --temp 5:40 --swell=0:5
```

Lengths in mm (`--units in` for inches), pressure in bar, ranges LOW:HIGH. `--help` lists every option. Read the drawing for inputs first, ask the user for whatever the `NEED` lines name, then rerun. Never invent an input to clear a `NEED`; the numbers in this example are not defaults.

- `--L` assembled depth including any face gap. `--seat` diameter under the ring ID (non-round groove: inner perimeter / pi). `--seat-od` groove OD for a face seal with internal pressure.
- `--gap` worst loaded gap including housing breathing: diametral for radial seals, separation for flanges. `--pressure` highest differential, proof test included.
- `--offset` worst radial offset of the parts. `--backup-width` total backup width. `--id-pm` supplier tolerance for a HOLD ring.

It covers minimum and maximum squeeze, stretch and section loss, gland fill, extrusion gap, thermal expansion, swell and worst-case tolerances. Each line prints its limit and handbook page. Exit 0 PASS, 1 FAIL, 2 BLOCKED, 3 REVIEW (something marginal or missing). Report REVIEW as unresolved, never as a pass. Parker's faceGas grooves are narrow and can overfill at worst-case tolerances; report it and check with Parker rather than hiding it.

Without Python, hand screen squeeze % as 100 x (1 - L/CS) at opposite tolerance limits, ID stretch % as 100 x (seat/ID - 1), and fill as ring volume pi^2/4 x (ID+CS) x CS^2 over the smallest cavity volume. Label the result a hand estimate.

Crush and boss print dimensions only; never apply rectangular formulas to them. Chemical compatibility, compression set, surface finish, assembly and housing strength stay manual checks.

Return one compact table of dimensions, limits, worst margins and source. Identify unresolved checks. Cross-check static cases before release with [Parker selector](https://corpapps.parker.com/eselectors/en/) using identical inputs. Record differences. Recommend measured gland inspection and a guarded hydrostatic leak test on a rated fixture against approved pressure, hold time, cycle and leakage requirements. Calculations alone cannot qualify a seal.
