"""Compare a natural surface boundary to a saved guide in the same 3DM."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import rhino3dm as r


def samples(g, count):
    t = np.linspace(g.Domain.T0, g.Domain.T1, count)
    return np.array([[p.X, p.Y, p.Z] for p in (g.PointAt(x) for x in t)])


def screen(a, b):
    # Closest sampled vertex and the segments on either side. This is a screening estimate.
    _, indices = cKDTree(b).query(a)
    def segment(j):
        j = np.clip(j, 0, len(b)-2)
        delta, rel = b[j+1]-b[j], a-b[j]
        t = np.clip((delta*rel).sum(1) / np.maximum((delta*delta).sum(1), 1e-29), 0, 1)
        return np.linalg.norm(rel - t[:, None]*delta, axis=1)
    ds = np.minimum(segment(indices), segment(indices-1))
    return dict(median=float(np.median(ds)), p95=float(np.percentile(ds, 95)),
                maximum=float(ds.max()), worst_sample=a[np.argmax(ds)].tolist())


def compare(doc, object_index, face_index, direction, side, guide_index, count=2001):
    if count < 101 or direction not in (0, 1) or side not in (0, 1):
        raise ValueError('Check sample count, varying direction and side')
    if not all(0 <= i < len(doc.Objects) for i in (object_index, guide_index)):
        raise IndexError('Object index out of range')
    b = doc.Objects[object_index].Geometry
    c = doc.Objects[guide_index].Geometry
    if isinstance(b, r.Surface) and b.IsValid:
        b = r.Brep.CreateFromSurface(b)
    if not isinstance(b, r.Brep) or not isinstance(c, r.Curve):
        raise TypeError('Expected a Brep and a guide curve')
    if not b.IsValid or not c.IsValid or not 0 <= face_index < len(b.Faces):
        raise ValueError('Invalid parent or face index')
    face = b.Faces[face_index]
    d = face.Domain(1-direction)
    edge = face.IsoCurve(direction, [d.T0, d.T1][side])
    if not edge or not edge.IsValid:
        raise ValueError('Singular or missing boundary')
    a, b = [samples(g, (count-1)*8+1) for g in (edge, c)]
    return dict(units=str(doc.Settings.ModelUnitSystem), sampled=count,
                boundary_to_guide=screen(a[::8], b), guide_to_boundary=screen(b[::8], a),
                scope='Natural iso boundary, uniform parameter sampling and local segment search. '
                      'Excludes trim testing and command history. Partial rails require interval masks.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source', type=Path)
    ap.add_argument('object', type=int)
    ap.add_argument('face', type=int)
    ap.add_argument('direction', type=int, help='varying U=0, V=1')
    ap.add_argument('side', type=int, help='opposite parameter min=0, max=1')
    ap.add_argument('guide', type=int)
    ap.add_argument('--count', type=int, default=2001)
    a = ap.parse_args()
    doc = r.File3dm.Read(str(a.source))
    if doc is None:
        raise ValueError('Could not open file')
    print(json.dumps(compare(doc, a.object, a.face, a.direction, a.side, a.guide, a.count),
                     allow_nan=False, indent=2))
