---
name: nurbsmodeling
description: Reconstruct scanned footwear and shoe soles as editable, template-first Rhino NURBS models. Use for STL, OBJ, PLY and 3DM inspection, scan-to-CAD, outsole and midsole surfaces, profile and pattern reconstruction, geometric QA and revisions. Trigger for Turkish requests such as tabanı modelle, taramadan taban, mastar, kampre, üst ve alt şablon, taban kalıbı, yanak ve alt desen.
---

# NURBS modeling for scanned footwear

Work in the user's language. Distinguish inspection, reconstruction, design change and tooling. Respect the requested scope. Preserve original assets. Keep raw and derived geometry private unless explicitly authorized for release.

1. Read [reconstruction](references/reconstruction.md) before modeling or reverse engineering. Inspect the actual files, including hidden objects. Separate facts from plausible methods and unverified history. For a 3DM, run the read-only audit first. Map parent curves, supports, trims, duplicates and alternative bodies. An inspection request alone does not authorize modifying the part.
2. Establish scale, axes, handedness, landmarks and target part count. Treat mesh units and unmeasured process values as provisional. Record transforms and preserve an untouched reference. Use measured evidence before asking for missing facts. Continue unaffected work.
3. Build and save a **curve-only checkpoint first**. Keep upper seat and lower contact templates independent. Include plan branches, two-sided height profiles, ordered 3D rails and transverse, toe and heel sections. Preserve natural asymmetry. Check fit, fairness, direction, seams, joins and independent check sections. Never use a faceted MeshToNurb conversion as a reconstructed master.
4. Build editable, untrimmed supports from the checked network. Choose the method per region. Use native Rhino operations where available. For aligned open panels use [tools and recipe](references/tools.md). Preserve dependency IDs and a tested regeneration path. If only static geometry survives, disclose it. Never label a script as a native Rhino command or a live History relationship.
5. Preserve uncut surfaces. Add motif outlines, cuts, relief, bands and blends on derived copies. Respect intentional sharp lines. Join only the requested design parts. Maintain separate source, guides, masters, cutters, details, release and inspection layers. Keep intermediate geometry off in release views.
6. Apply [acceptance](references/acceptance.md) before each handoff. Run available checks, reopen, fix failures and retest. Keep untested gates visible. Avoid claims of certification. If an engine is unavailable, produce the strongest verified intermediate and clearly label it.
7. Return the requested artifacts with a short account of what is editable, measured deviations, issue locations, assumptions and outstanding decisions. Do not silently publish client designs or automatically change the installed procedure.

## Local entry points

Use Python 3.12 with the dependencies listed in the tools reference. Run in an isolated project directory, with the script paths resolved relative to this skill. Always use fresh output names.

- `scripts/audit.py input.3dm report.json` inventories the CAD file without executing embedded content.
- `scripts/railcheck.py` screens natural boundaries against saved guides in both directions.
- `scripts/sections.py` cuts a source mesh in the chosen frame.
- `scripts/build.py` constructs template and support archives from reviewed station landmarks.
- `scripts/deviation.py` compares aligned triangle meshes in both directions.
- `scripts/demo.py` exercises the workflow on an original synthetic example.

Keep mesh quality checks, NURBS validity, reference fit and tooling readiness separate. No utility replaces engineering review.
