"""Bidirectional, area-sampled unsigned distances between two aligned mm triangle meshes."""
import argparse
import json
from pathlib import Path
import numpy as np
import trimesh
from sections import load_scan, source_id


def measure(src, dst, count, seed, limit):
    if count < 100 or not np.isfinite(limit) or limit <= 0:
        raise ValueError("Supply >=100 samples and a positive finite tolerance")
    if (src.area_faces <= 0).any() or (dst.area_faces <= 0).any():
        raise ValueError("Isolate degenerate triangles before measurement")
    pts, _ = trimesh.sample.sample_surface(src, count, seed=seed)
    distances, near = [], []
    # Chunk the query so dense scans do not build one enormous candidate list.
    for offset in range(0, count, 256):
        q, d, _ = trimesh.proximity.closest_point(dst, pts[offset:offset+256])
        distances.append(d)
        near.append(q)
    ds = np.concatenate(distances)
    q = np.concatenate(near)
    if not np.isfinite(ds).all():
        raise ArithmeticError('Nonfinite result')
    worst = np.argsort(-ds)[:10]
    return dict(seed=seed, samples=count, median=float(np.median(ds)),
                rms=float(np.sqrt(np.mean(ds**2))), p95=float(np.percentile(ds, 95)),
                p99=float(np.percentile(ds, 99)), maximum=float(ds.max()),
                over_limit=int((ds > limit).sum()),
                worst=[dict(xyz=pts[i].tolist(), nearest=q[i].tolist(), distance=float(ds[i])) for i in worst])


def compare(scan, cad, count, limit, chord):
    if not np.isfinite(chord) or chord <= 0 or chord >= limit:
        raise ValueError('Specify the export chord target in mm, below the comparison limit')
    m, n = [load_scan(path, 1, np.eye(4)) for path in (scan, cad)]
    return dict(units='mm', limit=limit, requested_chord=chord,
                source=source_id(scan), tessellation=source_id(cad),
                scan_to_cad=measure(m, n, count, 17, limit),
                cad_to_scan=measure(n, m, count, 29, limit),
                scope='Sampled point-to-triangle only. Verify frame, masks, mesh quality, '
                      'tessellation and local design features separately. No continuous bound.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('scan', type=Path)
    ap.add_argument('cad', type=Path)
    ap.add_argument('report', type=Path)
    ap.add_argument('--samples', type=int, default=20000)
    ap.add_argument('--limit', type=float, required=True)
    ap.add_argument('--chord', type=float, required=True)
    a = ap.parse_args()
    data = compare(a.scan, a.cad, a.samples, a.limit, a.chord)
    with a.report.open('x', encoding='utf8') as out:
        json.dump(data, out, allow_nan=False, indent=2)
    if data['scan_to_cad']['over_limit'] or data['cad_to_scan']['over_limit']:
        raise SystemExit('Samples exceed limit. Inspect the report')
