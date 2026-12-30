---
name: fea
description: "Run and report a stress analysis (FEA): hand calculation, mesh approval, three-mesh convergence and a results page. Use for a new or changed stress case, bolt or contact model, mesh refinement, convergence check or FEA report."
---
# FEA

Order: hand calculation, model, mesh, **user approves the mesh**, solve, convergence, report, record.

Use the project's own solver and meshing scripts if it has them; read their instructions first. This skill is the method around them and ships no solver code. Solver details below are for Ansys Mechanical APDL.

## Rules

- Only the user approves a mesh. Until then, call every result a trial.
- Every report shows: supports, loads and contacts with their surfaces and sizes; yield strengths and stress areas; solve time and cores; a picture for every part or place it names.
- Refine every place that has not converged. List what still fails.
- Never edit the requirements or loosen a check to pass.
- Each new question gets its own case. Do not change shared code or other cases to make one case run.
- A change to the geometry, mesh settings or model code cancels the mesh approval.
- Keep what the user decided apart from what you assumed (material, temper, bolt grade, friction, nut factor).
- Check the licence limits before meshing. Ansys Student stops at 128,000 nodes or elements and one solve at a time.

## Steps

1. **Hand calculation.** Work out every force and the main stresses first, so each key solver number has something to be compared with.
2. **Model.** State the loads and where they come from. Choose supports that stand for the neighbouring part; a hard hold close to a result makes a false peak.
3. **Mesh.** Three meshes, each about 1.41 times finer.
   - **Test element shapes before any solve.** Load every mesh into the solver without solving (in APDL, end the input deck before `/SOLU` with `/EXIT,NOSAVE`). Each must show 0 errors; if not, fix the geometry or mesh settings, mesh again and repeat.
   - **Write a handoff note** beside the results: case files, mesh sizes, loads, hand values, what was decided and what is open. It must be enough to continue without the earlier conversation.
   - Show the user the meshes, ask them to compact the conversation (`/compact` in Claude Code) before approving, and stop. You cannot compact it yourself. On a trial run, carry on.
4. **Solve**, in the background. A tightened bolt does not scale with load: raise the load in steps.
   - **Do not sit idle past the prompt cache lifetime**, or the whole conversation is paid for again. With a 1 hour cache, start a 50-minute background timer beside each solve and wait on both. If the timer ends first, start another and end the turn with one line. When the solve ends, stop the timer.
5. **Convergence.** Pass is under 3% change between the two finest meshes, with no zig-zag. A zig-zag is a value that changes direction (up then down, or down then up) with both steps over 1%: the small last change may be chance. Add a finer fourth mesh and judge the last three. For a place that fails:
   - no radius in the CAD, or a hole rim: mark "sharp corner: do not use" and read the stress a stated distance away
   - next to a support: check whether the support causes it
   - otherwise refine there. At the node limit, solve the same model again with fine elements only at those places. Fix the list of places before solving.
6. **Report.** See below.
7. **Record.** Update the project's design notes.

### Bolts and contact

- Preload = torque / (nut factor x diameter). State the nut factor and whether it is assumed.
- Report stress on the thread's tensile stress area (M5: 14.2 mm²): section average, and outer fibre with bending. The highest single surface point is not a yield criterion.
- Report the load where the joint slips, and the share carried by friction and by the shank.
- If contact does not converge past slip, soften it, then solve once with the default stiffness at a load that works and state the difference.

## Report structure

Short plain sentences, answer first, one idea per bullet. A reader must get the result from the first screen. Leave out a section only if it does not apply. In this order:

| # | Section | Must contain |
|---|---|---|
| 1 | Title | The answer as a sentence: does it reach the needed load, and what does the best version reach |
| 2 | Trial note | Coloured box while the mesh is not approved. Say what is not in the main assembly |
| 3 | Key results | One bullet per option: bold verdict and first yield load, then the reason in one sentence. State how the request was read, if it could be read in two ways |
| 4 | Bar chart | First yield of each option against the needed load (a line), all measured the same way. Blue reaches it, red does not |
| 5 | What it means | The requirement in its own terms (drop height, pressure, duty), worst case included. Say whether the limit is this part alone or the whole assembly |
| 6 | Not counted | What the limit ignores, such as local yielding at a hole edge: when it starts and how far it reaches |
| 7 | Against the other options | One table: weight, first yield, stress, fasteners. Then one picture of all options side by side, outside and cut open |
| 8 | Design questions | Each question in bold with a short answer: lighter, loosening, play, edge distance, material |
| 9 | Parts and key properties | Per part: material, yield, basis, ASSUMED where it is. Then stress areas, contact areas, preload, friction |
| 10 | Stress against yield, one section per option | Table with a small picture in each row: place, stress, yield, share, first yield, change between the two finest meshes. Highest share first. No yield load for a place that has not settled. Below it, one large picture: every part at two loads |
| 11 | What the joint does | Table over the load steps: forces, bending, shear; tension, slip and friction if bolted. Then what it means in two sentences |
| 12 | How it is held and loaded | Picture with lettered surfaces, table by letter: surface, type, value, solved reaction |
| 13 | Mesh check | Table: hand value, three meshes, last change. Then nodes, minutes, cores and memory per mesh |
| 14 | Checks that failed or are not clean | Failed first, then each doubt with its size, then what passed |
| 15 | Hand calculation | Table, and how close the solver comes to it |
| 16 | Left out or uncertain | Assumptions, loads and effects not covered |

### Pictures

- Every table row that names a place carries a small picture of that part. The large picture is in the same section.
- If a place is hidden or too small to see in the large picture, add a close-up: where it is on the model, the value, a ring at the highest point. Cut the part open if needed.
- Take the place from the same node selection as the number, so the two cannot disagree.
- Colour by share of yield in steps: pale to dark blue below yield. Red means past yield and nothing else.
- Lettered surfaces must be visible: draw each contact surface with nothing in front of it.
- Look at every picture and at the finished page before giving it to the user.

### Message to the user

Same order, shorter: the answer in bold, trial note, options table, short bullets on why, the side-by-side picture, checks (passed, not clean, not checked, assumed), numbered questions with a recommendation, links to the report and each mesh.

## Before reporting

- Supports balance the loads.
- The headline, tables, pictures and design notes give the same numbers.
- Every yield load comes from a converged value.
- Large gaps between hand and solver are explained.
- The report says what was left out: impact, threads, tightening, friction, fatigue, whichever apply.
- Mesh approvals still match after any edit. No solver process is left running.
