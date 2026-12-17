"""Generate an original, asymmetric synthetic mesh and a reviewed two-patch exercise."""
import argparse
from pathlib import Path
import json
import numpy as np
import trimesh
from sections import cut, source_id
from build import build


def run(folder):
    folder.mkdir(parents=True, exist_ok=False)
    # Ring columns run from the floor to both shoulders and through the crown.
    rings = []
    for x in np.linspace(0, 180, 19):
        z = 0.0009*(x-80)**2
        w = 32+6*np.sin(x/20)
        rings.append([[x, y, z+h] for y, h in [
            [-w, 0], [-w-2, 6], [-w-1, 13], [-w+1, 18],
            [-w/2, 19], [0, 20], [w/2, 19], [w, 18], [w+2, 10], [w, 0]]])
    verts = np.array(rings).reshape(-1, 3)
    triangles = []
    for i in range(len(rings)-1):
        for j in range(10):
            a, b = i*10+j, i*10+(j+1)%10
            triangles.extend([[a, b, b+10], [a, b+10, a+10]])
    for j in range(1, 9):
        n = len(verts)-10
        triangles.extend([[0, j+1, j], [n, n+j, n+j+1]])
    m = trimesh.Trimesh(verts, triangles, process=False)
    assert m.is_watertight
    path = folder / 'example.stl'
    m.export(path)
    rows = cut(path, folder / 'scan', list(range(5, 180, 10)), 1.0, np.eye(4).tolist(), .001)
    if rows['issue_stations']:
        raise ValueError('Review demo contours')
    # Recover corresponding landmarks using the synthetic fixture's known geometry.
    grids = []
    for i, row in enumerate(rows['rows']):
        yz = np.array(row['loops'][0]['yz'])
        expect = (np.array(rings[i])+np.array(rings[i+1]))/2
        chosen = [yz[np.argmin(np.linalg.norm(yz-p[1:], axis=1))] for p in expect]
        points = np.column_stack((np.full(len(chosen), row['x']), chosen))
        if np.abs(points-expect).max() > .0001:
            raise ValueError('Synthetic landmark missing')
        grids.append(points)
    data = np.array(grids)[::2]
    spec = dict(units='mm', reviewed=True, datum='Synthetic X stations, Z up',
                source=source_id(path), tolerance=.001, joins=[['wall', 1, 'crown', 0]],
                patches=[dict(name='wall', grid=data[:, :4].tolist()),
                         dict(name='crown', grid=data[:, 3:8].tolist())])
    recipe = folder / 'recipe.json'
    recipe.write_text(json.dumps(spec, indent=2), encoding='utf8')
    return build(recipe, folder / 'model')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder', type=Path)
    print(run(ap.parse_args().folder)['joins'])
