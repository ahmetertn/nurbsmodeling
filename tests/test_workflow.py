"""Synthetic regression cases. Run with unittest discovery from repository root."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
import numpy as np
import rhino3dm as r
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'nurbsmodeling' / 'scripts'))
from audit import inspect
from build import build, prepare
from demo import run
from deviation import compare
from sections import chains, cut, load_scan
from railcheck import screen, compare as rail_compare


class Workflow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.demo = cls.root / 'test'
        cls.checks = run(cls.demo)
        cls.source = cls.demo / 'example.stl'

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def recipe(self):
        return json.loads((self.demo / 'recipe.json').read_text())

    def test_curve_checkpoint(self):
        curves = inspect(self.demo / 'model/templates.3dm')
        self.assertEqual(len(curves['objects']), 45)
        self.assertTrue(all(a['kind'] == 'NurbsCurve' for a in curves['objects']))
        self.assertEqual(curves['invalid'], [])

    def test_surfaces_and_guides(self):
        record = inspect(self.demo / 'model/supports.3dm')
        self.assertEqual(len(record['objects']), 47)
        self.assertFalse(record['invalid'])
        for v in self.checks['patches'].values():
            self.assertLess(v['max_sampled_guide_error_mm'], 1e-8)
            self.assertEqual(v['degree'], [3, 3])

    def test_standalone_supports(self):
        p = self.demo / 'model/supports.3dm'
        rec = inspect(p)['objects'][45]
        self.assertEqual(rec['faces'][0]['cv'], [9, 4])
        result = rail_compare(r.File3dm.Read(str(p)), 45, 0, 0, 0, 0)
        self.assertLess(result['guide_to_boundary']['maximum'], 1e-5)

    def test_intentional_corner(self):
        j = self.checks['joins'][0]
        self.assertLess(j['max_gap_mm'], 1e-8)
        self.assertGreater(j['max_plane_angle_deg'], 25)

    def test_unreviewed_input(self):
        with self.assertRaises(ValueError):
            prepare(dict(self.recipe(), reviewed=False))

    def test_gap_fails(self):
        data = self.recipe()
        data['patches'][0]['grid'][2][-1][1] += 0.4
        path = self.root / 'changed.json'
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'Declared joins'):
            build(path, self.root / 'failed')

    def test_bad_station_order(self):
        data = self.recipe()
        data['patches'][0]['grid'].reverse()
        with self.assertRaises(ValueError):
            prepare(data)

    def test_reflection(self):
        with self.assertRaises(ValueError):
            load_scan(self.source, 1, np.diag([-1, 1, 1, 1]))

    def test_keep_open_fragments(self):
        segments = np.array([[[1,2,3],[2,3,4]], [[2,3,4],[3,4,5]], [[5,6,7],[6,7,8]]])
        self.assertEqual(sorted(map(len, chains(segments))), [2,3])

    def test_missing_cut(self):
        result = cut(self.source, self.root/'slices', [-10, 5], 1, np.eye(4).tolist(), .001)
        self.assertEqual(result['issue_stations'], [-10])

    def test_reject_overwrite(self):
        with self.assertRaises(FileExistsError):
            build(self.demo/'recipe.json', self.demo/'model')

    def test_mesh_distance(self):
        a, b = self.root / 'a.stl', self.root / 'b.stl'
        m = trimesh.creation.box(extents=[2, 3, 4])
        m.export(a)
        m.apply_translation([.25, 0, 0])
        m.export(b)
        for k in ('scan_to_cad','cad_to_scan'):
            result = compare(a, b, 400, .1, .01)[k]
            self.assertAlmostEqual(result['maximum'], .25, places=6)
            self.assertGreater(result['over_limit'], 0)

    def test_parallel_lines(self):
        p = np.array([[0., 0, 0], [1., 0, 0]])
        self.assertAlmostEqual(screen(p, p+[0, .5, 0])['maximum'], .5)

    def test_closed_brep_audit(self):
        f = r.File3dm()
        bb = r.BoundingBox(r.Point3d(0,0,0), r.Point3d(2,3,4))
        f.Objects.AddBrep(r.Brep.CreateFromBoundingBox(bb))
        p = self.root / 'box.3dm'
        self.assertTrue(f.Write(str(p), 7))
        obj = inspect(p)['objects'][0]
        self.assertTrue(obj['solid'] and obj['manifold'] and obj['valid'])
        self.assertEqual(len(obj['faces']), 6)
        self.assertEqual(obj['edge_valences'], {2:12})


if __name__ == '__main__':
    unittest.main()
