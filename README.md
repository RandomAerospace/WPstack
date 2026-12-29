# WPstack
Engineering Skills that i have made from on going projects

| Skill | What it does |
|---|---|
| [ideate](ideate/SKILL.md) | Turns an idea, sketch or photo into a researched concept and a scaled A3 concept sheet, for approval before CAD |
| [ecadcheck](ecadcheck/SKILL.md) | Checks the parts on a KiCad board, gets missing footprints and 3D models in a fixed sourcing order, and files and logs datasheets |
| [seal](seal/SKILL.md) | Sizes Parker O-rings, picks glands and checks tolerances for flange, piston, rod, shaft, crush and boss seals |
| [fea](fea/SKILL.md) | Runs a stress analysis from hand calculation through mesh approval and convergence to a results page |

## Install

Copy the skill's whole folder into your agent's skills folder. For Claude Code that is `~/.claude/skills/`, giving `~/.claude/skills/ideate/SKILL.md`.

`ideate` also needs Perl (included with Git for Windows) and Edge or Chrome to draw the sheet.

`seal` needs Python 3.8 or newer for its calculator, with no extra packages. See [its install notes](seal/INSTALL.md).

## How to use ideate

1. **Ask for a concept.** Describe it in words, attach a sketch, photo or screenshot, or do both. Say what it must do, where it goes, and any parts you have already chosen.
2. **Review the sheet.** You get a scaled A3 PDF with a PNG preview, plus a short reply with the concept, the main risks and up to three questions.
3. **Answer the questions or ask for changes.** The sheet is redrawn as a new revision.
4. **Approve it.** No CAD is made until you do.

### Example: aft service panel for an underwater vehicle

An example request:

> ideate a service panel at the aft of the vehicle with a power switch and an Ethernet connector

The sheet:

![A3 concept sheet of the aft service panel with section, top, cable route and wiring views, a parts list, checks and open points](docs/ideate-example.png)

The reply that came with it, shortened:

> I've drawn a first concept for the aft panel as a scaled A3 layout sheet. I haven't made any CAD, because your project notes say to approve the layout first. All dimensions are proposals.
>
> **Concept**
> - **Location:** top of bay B5, the empty 153 mm section between the aft vertical thruster and the tail cone.
> - **Sealed pod:** the bay floods, so a bare plate in the shell would let water reach the back of the switch and connector. Both mount on the lid of a small aluminium pod (100 × 70 mm), reached through an 84 × 44 mm slot in the shell.
> - **Switch:** the Blue Robotics M10 rotary, clockwise for on. It is rated 5 A, so it can't carry battery current. It would replace the reed switch on J7 of the battery board.
> - **Ethernet:** the Blue Trail Cobalt 8-pin (COB-1180). The panel sits 37 mm below the skin so the connector's blanking plug stays about 2 mm under it.
> - **Cable to the hull:** one 8-core cable runs past the left side of the thruster to a second Cobalt connector on the aft end cap. It carries Ethernet, the switch and a leak probe.
>
> **Watch out for**
> - **Weight aft:** the pod is about 0.11 kg heavy in water and sits 0.51 m behind the tube centre. It needs about 0.12 L of foam nearby.
> - **Tight fits:** the 8 mm cable has only a 12 mm gap beside the thruster. The 2 mm plug clearance could be off by 3 mm, so check both with real parts.
> - **End cap:** the cable needs another hole there. The modelled 3 mm cap was already flagged as too thin.
>
> **Questions for you**
> 1. Is 100 Mbit Ethernet enough? I assumed yes, which keeps it to one cable. Gigabit needs all four pairs, so the switch and leak probe would need a second cable and another hull hole.
> 2. Will Ethernet only be used on the bench or at the surface? I assumed so. A tether plugged in while diving would stick out of the slot and need strain relief.
> 3. Are you happy with this layout? If so, I'll model the pod, brackets and shell cut-out, then check the fit in the 500 mm assembly.

A reply such as "100 Mbit is fine, surface use only, go ahead" approves the layout and moves on to CAD.

## How to use ecadcheck

Point it at a KiCad project or a part number:

> ecadcheck the boards that changed since the last run

> ecadcheck: get the footprint and 3D model for LMR51430YDDCR

It looks for each part's files in this order, and stops at the first match that agrees with the datasheet:

1. KiCad's own libraries
2. SamacSys / Component Search Engine
3. The manufacturer's product page
4. EasyEDA / LCSC

It then files datasheets by category for the parts KiCad's libraries don't cover, logs where everything came from, and lists anything you need to download yourself.

## How to use seal

For a quick lookup, name the ring and the type of seal:

> seal: gland for a 2-214 O-ring in a flange face, liquid

| 2-214, flange face, liquid | inch | mm |
|---|---|---|
| Ring inside diameter | 0.984 ± 0.010 | 24.99 ± 0.25 |
| Ring section | 0.139 ± 0.004 | 3.53 ± 0.10 |
| Gland depth | 0.101 to 0.107 | 2.57 to 2.72 |
| Groove width | 0.177 to 0.187 | 4.50 to 4.75 |
| Groove radius | 0.010 to 0.025 | 0.25 to 0.64 |
| Squeeze, before stretch correction | 20.7% to 29.4% | |

To choose or check a seal, describe the joint:

> seal: check the O-ring on this end cap. 45 m of water outside, static, 6061 housing, drawing attached

It asks for anything missing, such as pressure, temperature, material or motion. You then get a table of dimensions, limits, worst-case margins and sources, plus the checks still open.

The numbers come from a calculator you can also run yourself, from inside the `seal` folder (lengths in mm, pressure in bar):

```powershell
python scripts/seal_check.py --use faceLiquid --ring 2-041 --L 1.27:1.37 --G 2.57:2.72 --seat 76.11 --pressure 4.5 --gap 0.05 --hardness 70 --material nitrile --housing aluminium --temp 5:40 --swell=0:5
```

It checks worst-case squeeze, stretch, gland fill and extrusion gap, including temperature and swell, and ends with one result:

| Result | Meaning |
|---|---|
| PASS | Every check it covers is within limits |
| REVIEW | Something is marginal or an input is missing. Not a pass |
| FAIL | A limit is broken |
| BLOCKED | It cannot calculate, for example because the ring size is not in the tables |

The example above gives REVIEW, because its worst-case squeeze and gland fill are slightly over the targets.

- **Seal types:** flange face (liquid or gas), static piston or rod, sliding hydraulic piston or rod, rotating shaft, triangular crush, and straight-thread boss (ring sizes only).
- **Data:** `rings.csv` and `glands.csv` hold dimensions from the Parker O-Ring Handbook (ORD 5700, 2007), for standard-shrinkage sizes only. Check them against the current handbook and your supplier's data before manufacture.
- **Testing:** a calculation does not qualify a seal. Measure the gland and do a hydrostatic leak test.

## How to use fea

Point it at a part and a load:

> fea: does this bracket yield at 1,300 N?

It works the numbers by hand, builds three meshes, and stops for you to approve them. Then it solves, checks that the stress has settled between the two finest meshes, and writes a report with the answer first. Until you approve the mesh, every result is marked as a trial.

It is a method, not a solver. You need your own solver and meshing setup; the details in it are written for Ansys.
