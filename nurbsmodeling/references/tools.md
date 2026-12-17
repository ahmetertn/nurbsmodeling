# Tools and recipe

Use CPython 3.12 and rhino3dm 8.35+, NumPy 2, SciPy, trimesh 5 and rtree. The audit alone needs Python 3.11+ and rhino3dm. Install dependencies only in an appropriate environment. Use local trusted assets. Resolve paths to the script directory. Commands below assume the skill root and clean output paths.

## Run

```sh
python scripts/audit.py input.3dm private-audit.json
python scripts/demo.py trial
python scripts/railcheck.py trial/model/supports.3dm 45 0 0 0 0
python scripts/sections.py sole.stl cuts --scale 1 --tol 0.001 --x 5 20 35 50 65 80
python scripts/build.py trial/recipe.json revision
python scripts/deviation.py scan-mm.stl final-mm.stl fit.json --limit 0.2 --chord 0.02 --samples 20000
```

These numbers illustrate syntax. Set them per project. Avoid shared folders for confidential jobs. An audit returning successfully means inspection completed. Inspect the invalid array and per-face diagnostics.

## Boundary checks

railcheck.py takes source, zero-based object, face, varying direction (U=0, V=1), side (other parameter minimum=0, maximum=1) and guide object index. Compare values again at higher --count. It samples natural iso boundaries in both directions with a local closest-segment search. It does not analyze a trim, certify a maximum or identify a construction command. For a standalone surface the audit and boundary screen use a temporary untrimmed Brep for inspection.

## Cutting

Supply one aligned STL, OBJ or PLY triangle mesh. Split scenes and intentional separate parts first. Specify millimetres per input unit and optionally --frame matrix.json with a right-handed rigid 4×4 matrix (translation in mm after scaling). X is length, Y width and Z height. No automatic anatomical guess. The output contains raw sections. Open chains, branches, extra islands and missing cuts need interpretation. The endpoint graph rounds coordinates to 8 decimal places in mm. Do not treat it as topology repair. Repeat cuts at adjacent stations near coincident triangles.

## Rebuild

Use cuts.json to trace homologous landmarks. Keep source triangles, station X and each loop's ordered YZ points available for review. Trace the left and right breaks and evaluate the intervening section. Reserve separate validation stations. Create a recipe as shown below or edit a copy of the demo recipe.

```json
{
  "units": "mm",
  "source": "synthetic example",
  "datum": "X along length, Z up",
  "reviewed": true,
  "tolerance": 0.001,
  "patches": [{
    "name": "outer",
    "grid": [
      [[0, 23, 3], [0, 24, 9], [0, 22, 15]],
      [[10, 25, 2], [10, 26, 8], [10, 23, 14]],
      [[20, 26, 1], [20, 27, 7], [20, 24, 13]],
      [[30, 24, 0], [30, 25, 6], [30, 22, 12]]
    ]
  }],
  "joins": []
}
```

Each row is a transverse section. Use at least four strictly increasing X stations and a constant number of corresponding XYZ landmarks per patch. Order columns consistently. Two points define a straight section, three a quadratic and four or more a cubic. Optional v is a strictly increasing common parameter list from 0 to 1. Use a physically sensible distribution for unequal feature spacing. The longitudinal parameter is normalized X. A join like ["outer",1,"crown",0] compares the long edges at v=1 and v=0 over identical X ranges, sampled at 501 positions. Declare every required join. Duplicate the shared landmark exactly in both grids. A gap failure exits with an error. Missing joins give no assessment. The unsigned angle is informational. Test continuity separately.

The solver uses tensor-product B-spline interpolation through reviewed landmarks, without smoothing. It first writes templates.3dm with plan, camber, spatial profiles and transverse curves. It reopens those curves, checks their intersections and uses their sampled grid and common spline bases to produce supports.3dm and checks sampled isocurves after reopening. checks.json records dependencies, guide errors, index data and boundary comparisons. Retain the source recipe. Edit the recipe and rebuild into a new folder for revisions. Editing a saved curve alone does not update the surfaces. Use Rhino History separately where supported.

Only use this solver for smooth, increasing-X open panels. Resolve folded branches, perimeter seams, end caps, trimming, joining, designed fillets and pattern placement separately. Interpolation may overshoot between sections. Do not use every scan vertex as a control point. Review the shape on withheld sections and via surface normals and reflections. A failed command may leave inspection files. Never promote a failed revision.

## Compare

Use only two already aligned, consistently masked mesh exports in mm, with the CAD chord target documented. The script does not tessellate the CAD file, check actual chord error or run alignment. It measures unsigned nearest triangle distances from random area-weighted samples and records the ten worst per direction. A sample above limit exits nonzero after writing the report. A complete pass needs independent local checks and native topology review. For large files use matched regions with a margin, scoring inside the region to avoid artificial boundary errors.
