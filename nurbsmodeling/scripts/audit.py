"""Read-only 3DM inspection. All indices are zero based. Requires rhino3dm 8.35+."""
import argparse
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import rhino3dm as r


def point(p):
    return [p.X, p.Y, p.Z]


def box(g):
    b = g.GetTightBoundingBox()
    return [point(b.Min), point(b.Max)] if b.IsValid else None


def signature(s):
    # Exact representation equality only. No tolerance, reversal or trim normalization.
    h = hashlib.sha256()
    for v in (s.Degree(0), s.Degree(1), s.Points.CountU, s.Points.CountV,
              s.IsRational, list(s.KnotsU), list(s.KnotsV)):
        h.update(repr(v).encode() + b'|')
    h.update(memoryview(s.Points).tobytes())
    return h.hexdigest()


def face_data(face, i, adjacency, tol):
    s = face.ToNurbsSurface()
    edges = []
    loops = Counter()
    for loop in face.Loops:
        loops[str(loop.LoopType).split('.')[-1]] += 1
        for trim in loop.Trims:
            j = trim.EdgeIndex
            if j >= 0:
                adjacency[j].append(i)
                edges.append(j)
    data = dict(face=i, loops=dict(loops), edge_uses=edges, reversed=face.OrientationIsReversed)
    if s is None:
        return dict(data, conversion_failed=True)
    return dict(data, degree=[s.Degree(k) for k in (0, 1)],
                spans=[s.SpanCount(k) for k in (0, 1)],
                cv=[s.Points.CountU, s.Points.CountV], rational=s.IsRational,
                closed=[s.IsClosed(k) for k in (0, 1)],
                periodic=[s.IsPeriodic(k) for k in (0, 1)],
                planar=s.IsPlanar(tol), support_sha256=signature(s))


def inspect(path):
    f = r.File3dm.Read(str(path))
    if not f:
        raise ValueError("Cannot read 3DM")
    tol = f.Settings.ModelAbsoluteTolerance
    if not math.isfinite(tol) or tol <= 0:
        raise ValueError("Review document tolerance")
    layers = {l.Index: dict(name=l.FullPath, visible=l.Visible, locked=l.Locked,
                            parent=str(l.ParentLayerId), id=str(l.Id)) for l in f.Layers}
    records = []
    for idx, obj in enumerate(f.Objects):
        a, g = obj.Attributes, obj.Geometry
        valid, log = g.IsValidWithLog
        row = dict(index=idx, id=str(a.Id), layer=a.LayerIndex, kind=type(g).__name__,
                   object_visible=a.Visible, name=a.Name, groups=list(a.GetGroupList()),
                   valid=valid, log=log.strip(), bounds=box(g))
        if isinstance(g, r.Surface) and valid:
            # Explicitly mark constructed topology. The archive holds a standalone surface.
            wrapped = r.Brep.CreateFromSurface(g)
            if wrapped is not None:
                row['topology_origin'] = 'temporary untrimmed Brep from standalone surface'
                g = wrapped
        if isinstance(g, r.Brep):
            adj = defaultdict(list)
            faces = [face_data(v, i, adj, tol) for i, v in enumerate(g.Faces)]
            edges = [adj[k] for k in range(len(g.Edges))]
            row.update(solid=g.IsSolid, manifold=g.IsManifold, faces=faces, edge_faces=edges,
                       edge_valences=dict(Counter(map(len, edges))),
                       seam_edges=sum(len(x) == 2 and x[0] == x[1] for x in edges))
        elif isinstance(g, r.Curve):
            n = g.ToNurbsCurve()
            row.update(closed=g.IsClosed, planar=g.IsPlanar(tol), degree=g.Degree,
                       segments=getattr(g, 'SegmentCount', 1), cv=len(n.Points) if n else None,
                       start=point(g.PointAtStart), end=point(g.PointAtEnd),
                       rational=n.IsRational if n else None)
        elif isinstance(g, r.Mesh):
            row.update(vertices=len(g.Vertices), mesh_faces=len(g.Faces), closed=g.IsClosed)
        records.append(row)
    with open(path, 'rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    return dict(source_sha256=digest, archive=f.ArchiveVersion, units=str(f.Settings.ModelUnitSystem),
                tolerance=tol, angle_degrees=f.Settings.ModelAngleToleranceDegrees,
                layers=layers, objects=records, instance_definitions=len(f.InstanceDefinitions),
                invalid=[x['index'] for x in records if not x['valid']],
                scope="Top-level object table. Resolve block transforms separately. "
                      "Degrees, CV counts and hashes describe the NURBS representation of supports. "
                      "A repeated hash says nothing about trim equality, design history or continuity.")


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source', type=Path)
    ap.add_argument('report', type=Path)
    args = ap.parse_args()
    report = inspect(args.source)
    with args.report.open('x', encoding='utf-8') as out:
        json.dump(report, out, ensure_ascii=False, allow_nan=False)
    print(len(report['objects']), 'objects. Invalid indices:', report['invalid'])
