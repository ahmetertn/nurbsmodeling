"""Cut independent X sections of a sole mesh in an explicit, right-handed frame."""
import argparse
from pathlib import Path
import hashlib
import json
import numpy as np
import rhino3dm as r
import trimesh


def write_new(doc, path):
    # Exclusive create protects user files, even with case aliases or symlinks.
    with path.open('xb') as stream:
        import base64
        stream.write(base64.b64decode(doc.Encode()))
    reopened = r.File3dm.Read(str(path))
    if not reopened or len(doc.Objects) != len(reopened.Objects):
        raise ValueError('Archive count mismatch')
    if any(not obj.Geometry.IsValid for obj in reopened.Objects):
        raise ValueError('Invalid geometry after reopen')
    return reopened


def document(tol):
    if not np.isfinite(tol) or tol <= 0:
        raise ValueError('Positive model tolerance required')
    doc = r.File3dm()
    doc.Settings.ModelUnitSystem = r.UnitSystem.Millimeters
    doc.Settings.ModelAbsoluteTolerance = tol
    return doc


def layer(doc, name, color):
    return doc.Layers.AddLayer(name, color + (255,))


def attrs(idx, name):
    a = r.ObjectAttributes()
    a.LayerIndex, a.Name = idx, name
    return a


def source_id(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def load_scan(path, scale, frame):
    if path.suffix.lower() not in ('.obj', '.stl', '.ply'):
        raise ValueError('Expected one triangle mesh in OBJ, STL or PLY')
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError('Supply millimetres per source unit')
    t = np.asarray(frame, float)
    if t.shape != (4, 4) or not np.isfinite(t).all() or not np.allclose(t[3], [0, 0, 0, 1]):
        raise ValueError('Expected a 4x4 transform')
    rot = t[:3, :3]
    if not np.allclose(rot.T @ rot, np.eye(3), atol=1e-8, rtol=0) or np.linalg.det(rot) <= 0:
        raise ValueError('Only a rigid, right-handed frame is allowed')
    # Do not load OBJ materials or silently simplify, heal or rescale the source.
    mesh = trimesh.load(path, process=False, skip_materials=True, allow_remote=False)
    if not isinstance(mesh, trimesh.Trimesh) or not len(mesh.faces):
        raise ValueError('Separate scenes and disconnected input roles first')
    if not np.isfinite(mesh.vertices).all() or mesh.faces.min() < 0 or mesh.faces.max() >= len(mesh.vertices):
        raise ValueError('Bad coordinates or triangle indices')
    mesh.apply_scale(scale)
    mesh.apply_transform(t)
    return mesh


def chains(segments):
    """Split at branches. Merge coincident endpoints only at 1e-8 mm rounding."""
    from collections import defaultdict
    adjacency = defaultdict(list)
    ends, points = [], {}
    for edge, line in enumerate(segments):
        a, b = (tuple(np.round(q, 8)) for q in line)
        if a == b:
            raise ValueError('Degenerate cut. Shift the station slightly and record it')
        ends.append((a, b))
        for key, q in zip((a, b), line):
            adjacency[key].append(edge)
            points[key] = q
    visited = set()
    for start in sorted(adjacency, key=lambda t: len(adjacency[t]) == 2):
        for e in adjacency[start]:
            if e in visited:
                continue
            current, path = start, [points[start]]
            while e not in visited:
                visited.add(e)
                a, b = ends[e]
                current = b if a == current else a
                path.append(points[current])
                links = adjacency[current]
                if len(links) != 2 or current == start:
                    break
                e = links[0] if links[1] == e else links[1]
            yield np.array(path)


def cut(source, folder, stations, scale, frame, tol):
    m = load_scan(source, scale, frame)
    xs = np.asarray(stations, float)
    if xs.ndim != 1 or not len(xs) or not np.isfinite(xs).all() or np.any(np.diff(xs) <= 0):
        raise ValueError('Supply strictly increasing X locations in mm')
    doc = document(tol)
    li = layer(doc, '01_RAW_SECTIONS', (104, 139, 173))
    rows = []
    # Preserve every contour. Multiple loops, holes and missing slices require review.
    for i, x in enumerate(xs):
        segments = trimesh.intersections.mesh_plane(m, plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
        loops = []
        for j, p in enumerate(chains(segments)):
            p = np.asarray(p)
            if len(p) < 2:
                raise ValueError('Degenerate profile')
            a = attrs(li, f'S{i:03d}_{j:02d}')
            a.SetUserString('station_mm', str(x))
            pl = r.PolylineCurve([r.Point3d(*pt) for pt in p])
            if not pl.IsValid:
                raise ValueError('Invalid polyline at ' + str(x))
            doc.Objects.AddCurve(pl, a)
            loops.append(dict(name=a.Name, closed=pl.IsClosed, yz=p[:, 1:].tolist()))
        rows.append(dict(x=float(x), loops=loops, needs_review=len(loops) != 1 or not loops[0]['closed']))
    if not len(doc.Objects):
        raise ValueError('No intersections. Check scale, frame and station positions')
    folder.mkdir(parents=True, exist_ok=False)
    write_new(doc, folder / 'sections.3dm')
    result = dict(source_sha256=source_id(source), mm_per_unit=scale, frame_after_scale=frame,
                  units='mm', tolerance=tol, rows=rows, bounds=m.bounds.tolist(),
                  issue_stations=[a['x'] for a in rows if a['needs_review']])
    with (folder / 'cuts.json').open('x', encoding='utf8') as stream:
        json.dump(result, stream, allow_nan=False)
    return result


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mesh', type=Path)
    ap.add_argument('folder', type=Path)
    ap.add_argument('--x', type=float, nargs='+', required=True)
    ap.add_argument('--scale', type=float, required=True, help='mm per input unit')
    ap.add_argument('--frame', type=Path, help='JSON matrix, applied after scale. Default identity')
    ap.add_argument('--tol', type=float, required=True, help='Document tolerance in mm')
    a = ap.parse_args()
    matrix = json.loads(a.frame.read_text('utf8')) if a.frame else np.eye(4).tolist()
    print('Review X:', cut(a.mesh, a.folder, a.x, a.scale, matrix, a.tol)['issue_stations'])
