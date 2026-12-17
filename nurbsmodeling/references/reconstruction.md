# From scan to editable footwear geometry

## Identify the model

Use the technical brief and actual contact surfaces. Find the last seat, flange, upper and lower breaks of the wall, rolling edge, contact islands, waist, toe spring, heel seat and any parting line. Define each landmark in words and by an ID. A perimeter measured on the upper seat and the widest projected footprint can differ greatly. A mould boundary can be a third curve. Do not infer left or right solely from width. Confirm where X starts, which side is medial and whether the geometry is a positive sole, negative insert or tooling aid.

Keep separate source, alignment, design, process compensation and export transforms. Use known dimensions or a calibrated witness. Save the rigid 4×4 matrix and its inverse after scaling, plus the sign of the determinant. Use at least two independent distances when available. Mark scale provisional if the mesh is unitless. Use a robust plane on intended contact islands, a heel-to-forefoot line and a side witness. Preserve deliberate heel rise, rocker and local asymmetry. Do not flatten every low point. Register a last and outsole on known datums before refining locally. Keep the reference fixed during final error evaluation.

## Evidence ledger for existing Rhino files

1. Inventory visibility, layer paths, groups, instances, object IDs, mesh components, surface supports, trims and edge uses. Follow block transforms explicitly. Never execute embedded scripts. Keep the original immutable.
2. Separate flat XY gauges, longitudinal XZ profiles, transverse YZ sections, 3D rails, master surfaces, patterned copies, cutters, negative tooling, finishing solids and mesh references. Check geometry even when names suggest a role. User terminology may include MASTAR (plan template), KAMPRE (longitudinal profile), DESEN (pattern) and YUZEY (surface). Unnamed layers often contain several revisions.
3. Project candidate 3D rails to each applicable view. Compare against each corresponding branch, excluding unrelated extensions only with documented masks. Compare both ways, first with dense point-to-segment samples, then refine closest parameters at peaks. Never mistake 2D agreement for a 3D fit. Test a translated duplicate before rebuilding.
4. Compare each surface's natural boundaries, actual trimmed edges and guide curves separately. Inspect U/V degree, control counts, knot multiplicities, rational weights, periodicity, seam and singularities. An identical support fingerprint plus different trims indicates reuse of the same mathematical support. It cannot establish chronology. Excessive parameter density in a reference is a diagnostic, never a target.
5. Sample short-direction isocurves. Measure their orthogonal departures from the line through endpoints, flag coincident endpoints, and inspect variation along the length. A straight family suggests a ruled span. A changing belly requires section control. Narrow connecting bands, broad crowned panels and closed perimeter walls deserve different constructions. Test tangent planes at common boundaries. Tiny gaps can coexist with steep intentional changes of slope.
6. Match flat motif outlines to inner loops by location and shape, checking uniqueness, height, intersection, actual depth and both projection directions. A one-to-one pairing cannot identify Project, Pull, FlowAlongSrf or a Boolean by itself. Report confirmed geometry, plausible recipes and unknowns separately. Treat object order, names and density as weak evidence. Only attribute commands from explicit records.

## Plan the cuts and guides

- Take sparse cuts where curvature is stable. Add stations at heel flare, toe roll, waist turn, width extrema, contact transitions, flange splits and every intentional slope break. Reserve interleaved stations for validation. Near a tip use a fan of rotated sections or a dedicated cap. Never collapse an entire grid row into one tip.
- Keep all loops in raw cuts. Trace each feature along neighboring stations. Split islands or ambiguous branches before picking landmarks. Preserve defects on the observation layer. Use paired views and neighboring cuts to infer damaged intervals. Label inferred sections and uncertainty. Never force tread noise or scan spikes into the base.
- Draw independent plan curves for the seat, wall breaks, contact and lip. Split at stable features. Use fair cubic curves initially, increasing complexity only where held-out error and a curvature comb support it. Preserve designed corners and exact arcs. Compare old/new maxima and extrema after Rebuild or Fair. A short curve below document tolerance is a review item.
- Draft independent lateral and medial height profiles. With single-valued branches create a spatial rail from (x, y_plan(x), z_profile(x)). In Rhino try Crv2View for compatible views. Split at turning points and isolate the correct projected intersection. Recheck the resulting rail in both views. A shared X does not decide the branch near toe or heel.
- For each rail keep direction, seam, start landmark, branch and correspondence marks. Put closed seams on stable, accessible sections. Use Dir, CrvSeam and explicit alignment marks. Use the same physical landmarks across rails rather than equal control vertex indices. Check short sections actually land on both rails. Establish a common point at every intended crossing. Keep transverse sections for concavity, flare, undercuts, draft breaks and local radii.
- Build a dependency table with patch ID, parents, revision, operation, settings, target continuity per boundary and residuals. Preserve the actual editable curves on separate layers. Record History on compatible native operations and test one reversible edit on a copy. Otherwise provide a reproducible source recipe. A list of guide IDs alone is static.

## Choose the simplest method that survives checks

| Region | Initial method | Escalate when |
| --- | --- | --- |
| Nearly straight cross-band | Ruled span or two compatible sections in Loft | Mid-span departure or prescribed tangent fails |
| Variable perimeter wall | Sweep2 with ordered profiles on upper and lower 3D rails | Rail correspondence twists or a local shoulder changes sharply. Split at a physical break |
| Smooth width-varying floor or seat | Loft through transverse sections. Include centre and flanking rails in validation | Cross-rail error requires a coherent two-way network |
| Four-sided constrained zone | NetworkSrf after checking all opposite-family intersections | A kink, missing intersection, singular tip or high control count calls for smaller patches |
| Heel and toe return | Short local sweep, fan sections and a separate rounded cap | Pole compression, seam shading or draft reversal appears |
| Transition band | MatchSrf or BlendSrf against stable adjoining supports | Matching moves a protected edge or erodes a feature. Refit adjacent sections |
| Groove, lug, logo, fine texture | Independent mapped contours plus controlled depth, radii and local walls | Mapping distorts pitch, crosses seams, or changes depth. Subdivide and remap |

First construct broad, slightly oversize masters. Protect contact and seat geometry. Use shared rails for exterior edges. Split a perimeter where ranges or curvature demand it. Avoid an enormous single fitted sheet for a branched surface. Keep planar regions analytic where intended. Minimize needless knot multiplicity, short spans and repeated trims. Test both the natural support and the actual trimmed boundary.

## Pattern and revision

Keep a clean master and make a working copy. Decide whether direction is vertical, local normal, along a tool axis, or controlled by UV. Test one motif at heel, waist and toe before distributing. Compare pitch in physical length, width, normal depth, root radius and land thickness. For arc-length placement solve spacing on the 3D rail and transport the local frame continuously. For tip-to-tip patterns share endpoints and conform each base to the actual curve. Rigid tangent triangles do not lie on a curved rail. Preserve closed wires, clip at intentional boundaries, avoid slivers, and inspect the Boolean after each family. Keep cutters separately. Do not invent a stock pattern or repeat a reference-specific motif.

Archive milestones for alignment, accepted templates, untrimmed masters, detailed parts and inspected deliverables. For a revision, change the parent and regenerate descendants only. Overlay the previous release on protected zones. Record the correction as a general rule with a regression case, never as a fixed shoe size or copied design.

## Native references

- [Crv2View](https://docs.mcneel.com/rhino/8/help/en-us/commands/crv2view.htm)
- [Sweep2](https://docs.mcneel.com/rhino/8/help/en-us/commands/sweep2.htm)
- [NetworkSrf](https://docs.mcneel.com/rhino/8/help/en-us/commands/networksrf.htm)
- [History](https://docs.mcneel.com/rhino/8/help/en-us/commands/history.htm)
- [MatchSrf](https://docs.mcneel.com/rhino/8/help/en-us/commands/matchsrf.htm)
