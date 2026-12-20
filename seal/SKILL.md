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

For rectangular glands screen squeeze % at extremes as 100 × (1 - Lmax/CSmin) through 100 × (1 - Lmin/CSmax) using installed section after stretch correction. Report free-section estimates separately if correction unknown. For ID stretch bound 100 × (seat OD/free ID - 1) using opposite tolerance limits. Check maximum fill using swollen torus volume pi²/4 × (ID+CS) × CS² divided by minimum available cavity volume accounting for radii and backups. Include thermal effects once. Check extrusion against pressure, loaded gap and hardness, compatibility, assembly and surface finish. Use case-specific limits with sources. Do not apply rectangular formulas to crush or boss.

Return one compact table of dimensions, limits, worst margins and source. Identify unresolved checks. Cross-check supported static cases with [Parker selector](https://corpapps.parker.com/eselectors/en/) using identical inputs. Record differences. Recommend measured gland inspection and a guarded hydrostatic leak test on a rated fixture against approved pressure, hold time, cycle and leakage requirements. Calculations alone cannot qualify a seal.