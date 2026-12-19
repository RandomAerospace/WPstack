---
name: ecadcheck
description: "ECADcheck runs GEO-10 Elec-mech-assy in PROJECT_DIVE/Hardware. Use to check or sync KiCad STEP exports for SolidWorks, propagate PDB/BMS changes through the stack and hull, or retry deferred links. Exclude PCB design edits, ERC/DRC and unrelated CAD exports."
user-invocable: true
---
# ECADcheck

Run one GEO-10 sync per invocation. The existing Elec-mech-assy routine runs at 08:00 and 20:00 Asia/Singapore. Leave scheduling unchanged. For audit-only requests, inspect and report without publishing or writing status. For tests use only the supplied isolated fixture.

## Establish the baseline
- Resolve PROJECT_DIVE/Hardware through Backplane project_list and verify the root. Work in that project. If ambiguous, stop before writing. Read applicable AGENTS.md, pinned KiStack kicad-export and bundled solidcraft-cad skills completely. Check local sync notes, concurrent workers and .backplane/step-sync-status.json. Keep a single writer.
- Never edit PCB designs or schematics, overwrite native SolidWorks files, or upload anything. Use an isolated SolidCraft session away from the person's viewer. Defer locked or actively edited files and dependent updates. Check project locks on other machines too. Never clear uncertain locks. Retry pending work next run even if source hashes match.
- Scan saved boards, local 3D models and STEP exports under Electrical/Schematics. Exclude backups, historical studies and vendor references from export targets. Resolve actual model paths and assembly links, including external dependencies. Hash inputs and outputs with SHA-256. Compare to the last successful baseline and inspect link state and timestamps. Treat missing history as unknown. Reuse verified current exports and skip unchanged files.

## Refresh in dependency order
1. Stage stale exports with Backplane's selected kicad-cli pcb export step. Check supported flags and existing export settings. Preserve origin, mm units, orientation and component inclusion. Locate PDB.step and battery_bms.step in their respective board mech folders and UREX_PDB.step in Mechanical/CAD/ELECTRONICS_HULL/mech. Verify source mapping from links before exporting. Avoid duplicate copies.
2. Refresh affected linked part STEP files first, including the battery pack and Pi adaptor when applicable. Compare geometry to avoid replacing equivalent exports. Mirror relative paths in staging and ensure saved links resolve to canonical files after publication.
3. Refresh only changed links in PDB_Battery_Stack.sc, then 00_ELECTRONICS_HULL.sc. Save each changed assembly and export its matching sibling .step. Check for stale sibling exports independently. Preserve the 500 mm hull, battery beneath electronics, straight connectors, hierarchy, transforms, visibility and user edits. Flag conflicts without repositioning parts. Independent changes may proceed using last good locked dependencies if clearly reported as partial.

## Validate and publish
- Compare staged and prior geometry, board outlines, mounting holes, connectors, body changes, envelopes, link targets, feature errors, missing models and open surfaces. Check for hidden boards, placeholder plates and simplified models. Document existing limitations. Hold affected outputs on broken links, unexplained geometry changes, new missing models or open surfaces, or failed checks.
- Compare clearances in mm for spacers, terminals, BMS to PDB, battery to electronics, XT90 to aft insert and J5 plug/wire access. Distinguish bounding-box warnings from solid interference. Identify unmodelled mating and service space. Report fit risks without changing placement.
- Before replacement recheck hashes and locks. Back up originals under a unique timestamp in .backplane/step-sync-rollback/. Publish validated dependency groups with recoverable replacements. Reopen in isolation and verify final links and matching exports. Roll back failed groups without overwriting intervening edits.
- Atomically update .backplane/step-sync-status.json preserving existing schema, last good hashes and pending dependencies. Record Singapore start/end time, duration, input/output hashes, outcomes, validation limits and fit deltas. Never mark deferred inputs as published. Report updated, unchanged, deferred, failed and pending items, backup location and fit changes. Use absolute project paths in reports.