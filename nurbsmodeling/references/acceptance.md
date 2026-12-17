# Inspection and release

## Freeze scope before fitting

Document source, real size evidence, frame and units, reference grade, requested part(s), intentional changes, missing zones and the required output type. Obtain or infer only what the design supports. Distinguish each of the following quantities.

- Document absolute tolerance for geometric operations.
- Scanner accuracy, registration error and local noise.
- Feature-specific shape allowances and controlled dimensions.
- Edge gap, tangent angle and curvature targets.
- Tessellation error for an inspection mesh.
- Separate shrinkage and tooling allowances if expressly supplied.

Do not automatically apply a previous project's numbers. If any are absent, use provisional settings for exploration and report measured values without a blanket pass. For each gate record **pass, fail, unverified or not applicable** with location, evidence, threshold source, worst case and action. A provisional result may be useful. Retain failed revisions separately from the release.

## Gates

1. **Input.** Validate units, scale witness, left/right, length, widths, toe spring, heel height and reference position. Inventory invalid items, open borders and outliers. Work on duplicates. Hold out independent cuts. Record noise, repairs and uncertainty zones.
2. **Templates.** Check curve validity, seam/direction, self-crossings, duplicates, tiny segments, unintended kinks, curvature comb, branch identity and section-to-rail errors. Recheck actual intersections after simplification. Overlay XY, XZ and physical sections on the reference. Keep revisions in a curve-only checkpoint.
3. **Supports.** Inspect native degrees, control counts, knot spacing, weights, curvature combs, parameter stretch, naked seams, collapsed end rows, singularities, trim loops, normal orientation and folds. On the uncut body check held-out cuts, extrema and fit. Zebra and environment reflections should be inspected in multiple directions with a fine display mesh. Record the regions checked. Never describe an unperformed visual check.
4. **Junctions.** For each edge designate intentional corner (G0), smooth blend (G1) or curvature-sensitive highlight (G2). Check distances before joining. Compare at corresponding 3D locations, including near both ends, knot neighborhoods, extrema and seams. Report maximum gap and tangent-plane angle. Check oriented normals separately as an absolute dot product hides flips. For G2 inspect curvature across the junction in the correct direction and sign with native EdgeContinuity and section curvature. A matching normal, small gap or good-looking zebra alone cannot establish G2. Do not smooth out a functional shoulder.
5. **Detail.** Check contour count, placement, edge clearances, groove depth, rib width, minimum wall, local root radius, pattern phase, intersections and seam continuity per region. Compare pre- and post-detail separately. Keep planar master contours. Avoid joining overlapping revision bodies.
6. **Distance.** Use an independently tessellated final part and the fixed, calibrated reference with equal intended coverage. Compute both directions. Report median, RMS, p95, p99, maximum, fraction beyond limit, seeds, worst coordinates and a regional map. Add feature-specific probes and omitted-area masks. Resample more densely and refine tessellation to check convergence. At creases or close parallel layers, verify branch correspondence and true CAD closest points. Sample maxima are lower bounds on the continuous worst case for the compared meshes. A successful landmark fit does not measure independent scan fit.
7. **Topology.** On the final selection only, Check, SelBadObjects, ShowEdges (naked and non-manifold), duplicate and self-intersection checks, sliver inspection, solid count, outward orientation and positive volumes for intended closed pieces. Verify actual closure and meaningful topology. Never hide defects with JoinEdge, excessive join tolerance, arbitrary caps or a mesh conversion. Repair the parent geometry and repeat dependent gates.
8. **Reopen.** Reopen the saved revision in its target Rhino version when available. Recheck units, IDs or persistent names, visibility, quantities, geometry, bounding dimensions, gaps, validity, export integrity and a test parent edit. Verify History or regenerate from the supplied recipe. Test STEP only if requested. Report actual reader/version. A parser reopen does not establish success inside desktop Rhino.
9. **Tooling only when requested.** Isolate positive/negative, parting surfaces, pull direction, slide actions, draft minima, reverse draft, stock, radii, cutter reach, offsets and shrinkage by process and material. Require the corresponding shop inputs before claiming readiness. Keep print checks separate.

## Decision rules

- Reject the affected stage on invalid faces, unresolved twists, destructive filtering, missing intended parts or failed mandatory thresholds. Give a reproducible fix and rerun.
- Open masters and reference meshes can be intentional. Mark them explicitly. Never count all solids in a construction file as one delivered sole.
- Deliver a useful partial reconstruction if necessary, identifying unconfirmed regions. Never invent a manufacturing approval or a command history.
- In a private inspection include object UUIDs and zero-based face IDs so a modeler can isolate them. Keep private measures, photos, geometry, source paths and logs out of public repositories.

[EdgeContinuity reference](https://docs.mcneel.com/rhino/8/help/en-us/commands/edgecontinuity.htm)
