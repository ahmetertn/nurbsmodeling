"""Construct editable, open patches through an aligned station grid. No mesh conversion."""
import argparse
import json
from pathlib import Path
import re
import numpy as np
from scipy.interpolate import make_interp_spline
import rhino3dm as r
from sections import attrs, document, layer, source_id, write_new


def set_knots(knots, t):
    # Rhino omits two superfluous end knots from a clamped B-spline.
    if len(knots) != len(t)-2:
        raise ValueError('Knot count mismatch')
    for i, x in enumerate(t[1:-1]):
        knots[i] = float(x)


def curve(c, t, k):
    g = r.NurbsCurve(3, False, k+1, len(c))
    set_knots(g.Knots, t)
    for i, p in enumerate(c):
        g.Points[i] = r.Point4d(*p, 1)
    if not g.IsValid:
        raise ValueError(g.IsValidWithLog)
    return g


def interpolate(grid, u, v):
    # One common spline basis per direction. Each section is interpolated as a curve.
    a = make_interp_spline(u, grid, k=3, axis=0)
    b = make_interp_spline(v, a.c.transpose(1, 0, 2), k=min(3, len(v)-1), axis=0)
    net = b.c.transpose(1, 0, 2)
    s = r.NurbsSurface.Create(3, False, 4, b.k+1, len(net), len(net[0]))
    set_knots(s.KnotsU, a.t)
    set_knots(s.KnotsV, b.t)
    for i, row in enumerate(net):
        for j, p in enumerate(row):
            s.Points[i, j] = r.Point4d(*p, 1)
    if not s.IsValid:
        raise ValueError(s.IsValidWithLog)
    return s


def xyz(pt):
    return np.array([pt.X, pt.Y, pt.Z])


def check_patch(s, u, v, grid, tol):
    errors = [np.linalg.norm(xyz(s.PointAt(x, y))-grid[i, j])
              for i, x in enumerate(u) for j, y in enumerate(v)]
    if not np.isfinite(errors).all() or max(errors) > tol:
        raise ValueError('Landmark interpolation failed')
    # A sampled normal screen cannot certify absence of folds or intersections.
    normals = np.array([[xyz(s.NormalAt(x, y)) for y in np.linspace(0, 1, 33)]
                        for x in np.linspace(0, 1, max(65, 4*len(u)))])
    if not np.isfinite(normals).all() or (np.linalg.norm(normals, axis=2) < .99).any():
        raise ValueError('Undefined normals')
    for axis in [0, 1]:
        n = np.moveaxis(normals, axis, 0)
        if np.any((n[:-1]*n[1:]).sum(-1) <= 0):
            raise ValueError('Abrupt normal reversal. Check landmark order, bends or split patch')
    return float(max(errors))


def prepare(spec):
    if spec.get('units') != 'mm' or not spec.get('datum') or not spec.get('source'):
        raise ValueError('Specify units=mm, source and datum')
    if spec.get('reviewed') is not True:
        raise ValueError('Review every correspondence before surface creation')
    if not spec.get('patches'):
        raise ValueError('No patches')
    jobs = {}
    for item in spec['patches']:
        name = item['name']
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,47}', name) or name in jobs:
            raise ValueError('Each patch needs a unique ASCII identifier')
        p = np.array(item['grid'], dtype=float)
        if p.ndim != 3 or p.shape[-1] != 3 or len(p)<4 or p.shape[1]<2 or not np.isfinite(p).all():
            raise ValueError('Expected >=4 stations, >=2 ordered XYZ points per section')
        x = p[:, 0, 0]
        if np.ptp(p[:, :, 0], axis=1).max() > 1e-8 or np.any(np.diff(x) <= 0):
            raise ValueError('Use increasing X and a single X per station')
        spans = np.linalg.norm(np.diff(p, axis=1), axis=2)
        if np.min(spans) <= spec['tolerance']:
            raise ValueError('Collapsed transverse span. Split off end caps')
        u = (x-x[0])/(x[-1]-x[0])
        v = np.array(item.get('v', np.linspace(0, 1, p.shape[1])), dtype=float)
        if v.shape != (p.shape[1],) or not np.isfinite(v).all() or v[0]!=0 or v[-1]!=1 or (np.diff(v)<=0).any():
            raise ValueError('Supply strictly increasing v in [0,1]')
        jobs[name] = p, u, v
    return jobs


def build(spec_path, folder):
    spec = json.loads(spec_path.read_text('utf8'))
    tol = spec['tolerance']
    doc = document(tol)
    jobs = prepare(spec)
    layers = {n: layer(doc, n, col) for n, col in [
        ('02_PLAN_XY', (28, 125, 168)), ('03_CAMBER_XZ', (208, 124, 27)),
        ('04_RAILS_3D', (51, 159, 127)), ('05_TRANSVERSE', (121, 85, 170))]}
    report = dict(stage='open_supports', specification=source_id(spec_path), source=spec['source'],
                  datum=spec['datum'], units='mm', patches={}, joins=[],
                  limits='No caps, native History, scan clearance, draft or global continuity claim')
    # Phase one creates and saves all templates before generating any surface.
    for name, (p, u, v) in jobs.items():
        recipes = []
        def add(which, suffix, coords, params):
            a = make_interp_spline(params, coords, k=min(3, len(params)-1))
            g = curve(a.c, a.t, a.k)
            label = name+'_'+suffix
            guid = doc.Objects.AddCurve(g, attrs(layers[which], label))
            recipes.append(dict(layer=which, name=label, id=str(guid)))
        for j in range(len(v)):
            rail = p[:, j]
            add('04_RAILS_3D', f'rail_{j}', rail, u)
            add('02_PLAN_XY', f'plan_{j}', rail*[1, 1, 0], u)
            add('03_CAMBER_XZ', f'camber_{j}', rail*[1, 0, 1], u)
        for i, row in enumerate(p):
            add('05_TRANSVERSE', f'section_{i}', row, v)
        report['patches'][name] = dict(templates=recipes)
    folder.mkdir(parents=True, exist_ok=False)
    doc = write_new(doc, folder / 'templates.3dm')
    saved = {str(o.Attributes.Id): o.Geometry for o in doc.Objects}
    base = layer(doc, '06_MASTER_UNTRIMMED', (56, 141, 173))
    for name, (p, u, v) in jobs.items():
        parents = report['patches'][name]['templates']
        rails = [saved[t['id']] for t in parents if t['layer']=='04_RAILS_3D']
        sections = [saved[t['id']] for t in parents if t['layer']=='05_TRANSVERSE']
        # Reconstruct the grid from the saved curve network before building.
        grid = np.array([[xyz(g.PointAt(x)) for g in rails] for x in u])
        transverse = np.array([[xyz(g.PointAt(y)) for y in v] for g in sections])
        if np.max(np.linalg.norm(grid-transverse, axis=2)) > tol:
            raise ValueError('Rail/section intersection mismatch')
        s = interpolate(grid, u, v)
        check_patch(s, u, v, p, tol)
        a = attrs(base, name)
        a.SetUserString('recipe_sha256', report['specification'])
        a.SetUserString('stage', 'open master')
        a.SetUserString('guide_ids', ','.join(t['id'] for t in report['patches'][name]['templates']))
        guid = doc.Objects.AddSurface(s, a)
        report['patches'][name].update(id=str(guid), cv=[s.Points.CountU, s.Points.CountV],
                                       degree=[s.Degree(0), s.Degree(1)])
    doc = write_new(doc, folder / 'supports.3dm')
    by_id = {str(o.Attributes.Id): o.Geometry for o in doc.Objects}
    surfaces = {}
    for name, (p, u, v) in jobs.items():
        row = report['patches'][name]
        s = by_id[row['id']]
        if isinstance(s, r.Brep):
            s = s.Faces[0]
        surfaces[name] = s
        row['max_landmark_error_mm'] = check_patch(s, u, v, p, tol)
        guide_error = []
        for t in row['templates']:
            g = by_id[t['id']]
            level = t['layer']
            if level not in ('04_RAILS_3D', '05_TRANSVERSE'):
                continue
            j = int(t['name'].split('_')[-1])
            for w in np.linspace(0, 1, 101):
                xy = (w, v[j]) if level == '04_RAILS_3D' else (u[j], w)
                guide_error.append(s.PointAt(*xy).DistanceTo(g.PointAt(w)))
        row['max_sampled_guide_error_mm'] = max(guide_error)
        if max(guide_error) > tol:
            raise ValueError('Archived guides drifted')
    for name_a, side_a, name_b, side_b in spec.get('joins', []):
        if side_a not in (0, 1) or side_b not in (0, 1) or name_a == name_b:
            raise ValueError('A join is two different patches with v=0 or v=1')
        a, b = surfaces[name_a], surfaces[name_b]
        if not np.allclose(jobs[name_a][0][[0,-1],0,0], jobs[name_b][0][[0,-1],0,0], atol=1e-8, rtol=0):
            raise ValueError('Unmatched station extents')
        gap, angle = [], []
        for u in np.linspace(0, 1, 501):
            gap.append(a.PointAt(u, side_a).DistanceTo(b.PointAt(u, side_b)))
            na, nb = xyz(a.NormalAt(u, side_a)), xyz(b.NormalAt(u, side_b))
            angle.append(float(np.rad2deg(np.arccos(np.clip(abs(na @ nb), 0, 1)))))
        report['joins'].append(dict(pair=[name_a, side_a, name_b, side_b],
                                    max_gap_mm=max(gap), max_plane_angle_deg=max(angle),
                                    within_sampled_gap=max(gap) <= tol))
    report['sampled_gaps_ok'] = all(j['within_sampled_gap'] for j in report['joins']) if report['joins'] else None
    with (folder / 'checks.json').open('x', encoding='utf8') as out:
        json.dump(report, out, indent=2, allow_nan=False)
    if report['sampled_gaps_ok'] is False:
        raise ValueError('Declared joins exceed tolerance. Quarantine this revision')
    return report


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('recipe', type=Path)
    ap.add_argument('folder', type=Path)
    args = ap.parse_args()
    print('Open patches:', list(build(args.recipe, args.folder)['patches']))
