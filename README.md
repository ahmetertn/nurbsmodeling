# nurbsmodeling

A template-first Rhino workflow for reconstructing footwear from scans. Start with the seat and footprint, two-sided camber and transverse sections. Build editable master surfaces from measured guides, then add tread and sidewall detail on copies.

**Status** · A reusable Codex skill, an inspection toolkit and a B-spline panel builder. It requires modeler-selected correspondences. The example produces two open master panels. Closed mould production requires additional work in a CAD kernel and shop-specific checks.

## Start here

| Goal | Entry point |
| --- | --- |
| Use with an assistant | [Skill instructions](nurbsmodeling/SKILL.md) |
| Choose the physical guides and surface method | [Reconstruction](nurbsmodeling/references/reconstruction.md) |
| Inspect a 3DM or reconstruct a panel | [Commands and recipe format](nurbsmodeling/references/tools.md) |
| Review fit, topology and readiness | [Acceptance criteria](nurbsmodeling/references/acceptance.md) |

For a skill-aware client, import the **nurbsmodeling** subdirectory containing SKILL.md, agents, references and scripts. In a repository-aware session, open the project and ask the assistant to follow AGENTS.md. A public repository alone does not enable a skill in unrelated chats.

Example request in Turkish

> Bu taramayı nurbsmodeling yöntemiyle incele. Ölçek ve yönü kontrol et. Önce alt ve üst mastarı, iki tarafın kampresini ve ara kesitleri kaydet. Sonra ana yüzeyleri oluştur. Desenleri ayrı bir kopyada çalış. Ölçülen sapmaları ve doğrulanamayan noktaları bildir.

## Reproduce a synthetic example

Use CPython 3.12 in a clean environment. From the repository root run the following commands.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python nurbsmodeling/scripts/demo.py demo-output
python nurbsmodeling/scripts/audit.py demo-output/model/supports.3dm demo-output/inspection.json
python nurbsmodeling/scripts/railcheck.py demo-output/model/supports.3dm 45 0 0 0 0
```

Open the resulting archives in sequence.

1. `scan/sections.3dm` holds raw transverse slices from a synthetic STL.
2. `model/templates.3dm` holds 45 editable guide curves. The demonstration knows the synthetic landmarks. For a real part select corresponding features and check them on adjacent stations.
3. `model/supports.3dm` contains the guide network and two editable surfaces. `model/checks.json` logs the parent IDs, sampled guide error and shared edge checks.
4. Edit a copy of `recipe.json` and use `python nurbsmodeling/scripts/build.py modified.json revised` to regenerate. Use fresh folders. The recipe is the change source. Native live History is a separate Rhino workflow.

## Why keep separate stages?

A planar outline does not encode heel rise. A matching boundary can still meet its neighbor at a sharp angle. Different trims can share exactly the same NURBS support. Hidden references, pattern cutters and intermediate copies often coexist with release geometry. Inspect the right objects and preserve the design before optimizing the surface structure.

## Coverage

- Read all top-level object layers, curve metadata, face structure, support fingerprints, trim-loop counts, edge incidence, invalid geometry and meshes. Resolve nested instances separately.
- Screen candidate spatial guides against natural boundaries in both directions. Screens are estimates. Do not infer a particular Rhino command from matching geometry.
- Extract raw section chains in a documented frame and construct open spline panels from reviewed station networks. Use specialized sweeps, caps, local blends and matched surfaces where required.
- Compare aligned scan and tessellated CAD regions using reproducible area samples in both directions. Check extrema and narrow features separately.
- Inspect the actual saved result. Keep digital fit, design intent, topology and mould readiness distinct.

The regression suite covers open chains, missing cuts, invalid frame/ordering, guide retention, archive round trips, a declared join mismatch, intentional tangent breaks, a closed Brep, reference deviations and output protection. It uses only synthetic data. Desktop Rhino visual analysis, cutter access, material shrinkage and production approvals remain project-specific.

## Confidentiality

Keep working directories outside this repository. Never commit customer scans, geometry, reports, dimensions, URLs or object identifiers. The ignore file is a convenience, not an access control. Use generated fixtures for regression tests.

## License

This project's original code and documentation are available under the [MIT License](LICENSE). Third-party projects and dependencies retain their own licenses.
