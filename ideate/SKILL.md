---
name: ideate
description: "Turn a text idea, sketch, photo or screenshot into a researched concept and a scaled A3 concept-sheet PDF (views, dimensions, balloons, parts, checks, open points) for approval before CAD. Use for \"ideate\", \"conceptualise\", \"concept for\", \"layout sheet\". Not for finished CAD."
---

# ideate

Input: words, an image, or both. Output: one drawn concept the person can approve or change, as a PDF. Stop there: no CAD, orders or requirement changes until they approve, because a sheet is far cheaper to redo than a model.

## 1. Read the input

- Text: pull out the function, location, named parts and limits.
- Image: open it and list what it shows, the dimensions written on it, and what you are inferring. Take scale only from a written dimension or a part of known size; otherwise call sizes guesses. A sketch shows intent, so keep its arrangement unless it cannot work, and say so if you change it.
- Ask first only if different answers would give a different concept and the files cannot settle it. Otherwise assume, and list the assumption for the person to correct.

## 2. Ground it in the real project

Run independent lookups together.

- Read the project notes, requirements, earlier drawings and any handover for the area. Copy an existing sheet's style and numbering if there is one.
- Measure the space and its neighbours from the current CAD instead of estimating. Check that the file is the current version: in exported assemblies the positions can be out of date.
- Look up bought parts on the maker's page or datasheet: size, thread, rating, mating part, and the clearance to fit and remove it. Keep the links.

Skills to load when the concept needs them:

| Need | Skill |
|---|---|
| Measure or section `.sc`, STEP or STL; model the part after approval | `solidcraft-cad` |
| Existing `.FCStd` files | `freecad` |
| Flat or bent sheet parts | `sendcutsend` |
| Board size, connectors or part choice | `kicad-pcb`, `kicad-bom` |

Work read-only. Do not open another design over the one in the person's CAD window; use `viewer_render` or measure a copy.

## 3. Ideate

- Think through two or three genuinely different arrangements. Pick one using the constraints that matter here: sealing, access, assembly order, cable path, strength, mass and balance, cost.
- Draw the pick. Give each rejected option one line saying why, on the sheet or in the reply. Draw options side by side only if the person asks for options or the choice is really theirs.
- Follow the idea through: how it is fitted and removed, where every cable goes, what it hits, what fails first. Say what it changes in other subsystems.
- Do the few hand calculations that could kill the concept, and label them as estimates.

## 4. Draw the sheet

Read `references/drawing.md` for the helpers and a minimal example. Name the output `<TOPIC>_LAYOUT_1` and put it in the project's drawings folder, or `Drawings/` if there is none. Never overwrite an approved sheet: raise the revision for changes to the same concept, and use a new number for a different one.

A sheet has:

- two to five views, only those that explain the concept: usually a section, a cross-section and a view from above, then a route or wiring diagram if it matters
- real geometry to scale, with the scale in each view title and surroundings dashed
- only the dimensions that drive the concept, and numbered balloons matching the parts list
- a notes column: PARTS, WHY this arrangement, CHECKS, OPEN POINTS
- a title block with the date, the revision and PRELIMINARY

Mark values as proposed, measured or from a datasheet. For an idea that is not a physical object, use the same sheet with block diagrams in place of sections.

## 5. Check and deliver

1. Fix every `CHECK:` line the script prints, or confirm in the image that it is harmless.
2. Open the PNG and look: covered titles, labels on dimensions, parts drawn through each other, views that disagree. Fix and render again until clean.
3. Show the PDF, and the PNG as a preview. Reply briefly with the concept, the main risks, and at most three questions that would change it, ending with whether to go on to CAD. Link the sources.
4. Follow the project's own rules on logging. If the person asks for changes, edit the sheet script and raise the revision.
