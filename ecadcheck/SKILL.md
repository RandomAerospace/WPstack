---
name: ecadcheck
description: "Check the parts on a KiCad board, get missing symbols, footprints and 3D STEP models in a fixed sourcing order, and file and log datasheets for parts not covered by KiCad's own libraries. Use for \"ecadcheck\", \"get the footprint/3D model for <MPN>\", \"which datasheets are missing\". Not for layout, ERC/DRC or drawing footprints from scratch."
---

# ecadcheck

Input: a KiCad project, or one or more part numbers. Output: verified ECAD files in the project's libraries, datasheets filed by category, a log of both, and a short list of what a person must still fetch.

## 1. Set the scope

- Find the project's libraries, its datasheet folder, and the log (section 6). Use the project's existing folders and names. If there is no datasheet folder, use `Datasheets/` beside the KiCad project.
- With a log, check only boards whose `.kicad_sch` or `.kicad_pcb` hash differs from the last run. Without one, check every board and say it is a first run. File dates alone are not proof, because sync tools change them.
- Skip parts the person has said they will add by hand.
- A `~*.lck` file means someone has the board open, possibly on another computer. Reading is fine. Do not edit that project's files or library tables, and never delete the lock.

## 2. List the parts

Read every symbol's reference, value, MPN, supplier number, footprint and datasheet link. Group them by exact MPN, including the package suffix, since the suffix sets the package. If there is only a family name, ask which orderable part is meant.

For each part record:

| Check | Missing when |
|---|---|
| Symbol, footprint | the library entry does not resolve |
| 3D model | the footprint has no model, or its file does not exist |
| Datasheet | no PDF for the MPN or its series is filed |

Solder jumpers, net ties, mounting holes and bare pads need none of these. Generic resistors and capacitors need no datasheet unless their rating matters, such as shunts, power resistors, bulk capacitors and thermistors. One series datasheet covers every part in the series.

Also report a schematic and board that disagree, and a datasheet link that points to a different part.

## 3. Source the files in this order

Stop at the first source that has both the footprint and the STEP for the exact package. Otherwise take each file from the first source that has it.

1. **KiCad's own libraries.** If the land pattern matches the datasheet, use the part in place and copy nothing. If it needs a small change, copy it to the project library and note the change.
2. **SamacSys / Component Search Engine.** Keep these as delivered, in their own `SamacSys` library.
3. **The manufacturer's product page.** Look for ECAD, CAD, models or package sections. A maker's STEP can also replace a missing or approximate model from sources 1 or 2.
4. **EasyEDA / LCSC.** Last choice. Check every dimension.

Accept only KiCad footprints and symbols, and STEP models. Do not convert from other ECAD formats. If nothing is found, report the gap. Do not draw a substitute or use a similar part's file without saying so.

If a source needs a login, shows a CAPTCHA or refuses the download, do not work around it. Try the next source, then add the part and its link to the by-hand list.

## 4. Check, then install

- Download each part into its own new folder outside the project. Never run anything from a download.
- Compare the footprint with the datasheet's package drawing: pad count and numbering, pin 1, pitch, pad size, exposed pad. Pad numbers must match the symbol's pins.
- Compare the STEP body size with the datasheet, then render it on the footprint to check its position and rotation. Correct it with the footprint's model offset and rotation, not by editing the STEP.
- Install into the project's `SamacSys` or `<Project>_Lib` library, with `${KIPRJMOD}` paths so it moves with the project. Never write to KiCad's stock libraries.
- If a check fails, try the next source. If none passes, report the mismatch with its numbers and leave the part uninstalled.

Do not change the schematic or board, or assign footprints, unless asked.

## 5. File the datasheets

File a datasheet for every part not fully covered by KiCad's own libraries, plus any part whose ratings matter to the design.

1. Search the datasheet folder by MPN and series first. Never download again, move, rename or overwrite a PDF that is already there.
2. Get it from the manufacturer, then from an authorised distributor, then from LCSC.
3. Before filing, check that the file is a real PDF and that its text names the exact MPN or series. Web pages saved as `.pdf` are common.
4. Save it as `<Category>/<MPN or series>.pdf`, using the existing categories: for example `Connectors`, `Interface`, `Power_Regulators`, `Protection`, `Sensors`.

## 6. Keep the log

Keep `ECAD_LOG.csv` in the datasheet folder, or use the project's existing log. One row per part:

```csv
mpn,manufacturer,boards,ecad_source,ecad_url,datasheet_file,datasheet_url,fetched,status,notes
```

- `ecad_source`: `kicad`, `samacsys`, `manufacturer`, `easyeda` or `none`
- `status`: `ok`, `mismatch`, `by-hand` or `missing`
- Update a part's row instead of adding a second one. Leave a value empty if it is unknown.

Keep each board's file hashes and check date in `ecad_state.json` beside the log. Update a board's entry only after its check finishes, so an interrupted run is repeated.

## 7. Report

Keep it short:

- boards checked, and boards skipped because they had not changed
- files added, with their source
- mismatches, with the numbers
- the by-hand list, with a link for each part

Vendor ECAD files and datasheets can usually be used in your own designs but not republished. Say so before they go into a public repository.
