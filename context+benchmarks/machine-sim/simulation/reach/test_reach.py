"""Run with python -m unittest -v test_reach. Rebuild numerical audits via reach.py."""
import json
import unittest
import reach as r
import cost
import core
import numpy as np
from scipy.spatial import ConvexHull


class Geometry(unittest.TestCase):
    def test_back_and_palm(self):
        for k in r.ALL:
            with self.subTest(machine=k):
                m = r.machine(k)
                self.assertGreaterEqual(r.classify(m,*core.skin(0,0)), 4)
                self.assertEqual(r.classify(m,*core.skin(0,0,-1))>=4, k=='D')
                if k!='D':
                    m = r.machine(k,flip=True)
                    p,n = core.skin(0,0,-1)
                    self.assertGreaterEqual(r.classify(m,p*r.FLIP+m.offset,n*r.FLIP),4)

    def test_ideal_tip_and_single_faults(self):
        for k in r.ALL:
            m = r.machine(k)
            p, n = core.skin(0,0)
            target = p+n
            q, _ = m.ik(target,n)
            _, err, _ = r.tip_check(m,m.fk(q),target,n)
            self.assertLess(err,1e-8,k)
        m = r.machine('A')
        # At x=0 and z=28, axis z=13.5, radius is 14.5 mm.
        q = dict(cradle=0,head=0,nozzle=28,beam=66)
        def measure(**perturb):
            return r.tip_check(m,m.fk(q|perturb),target,n)[1:]
        # Single 0.06 mm slide slack displaces the tip by exactly that much.
        self.assertAlmostEqual(measure(head=.06)[0], .06)
        # A roll belt error of 0.42 degrees gives chord 2R sin(angle/2).
        err,cosine = measure(cradle=.42)
        self.assertAlmostEqual(err,29*np.sin(np.radians(.21)))
        self.assertAlmostEqual(np.degrees(np.arccos(cosine)),.42)

    def test_exposed_area(self):
        for size,count in r.COUNTS.items():
            p,n,g = r.sample(size,count)
            np.testing.assert_allclose(np.linalg.norm(n,axis=1),1)
            self.assertEqual(set(g),set(range(8)))
            _,_,a,t = r.surface(size)
            np.testing.assert_allclose(np.bincount(g),np.bincount(t,a)*count/a.sum(),atol=1)
            outside = []
            for shape in core.HAND + core.ARM:
                planes = ConvexHull(core.verts(shape)).equations
                outside.append((p @ planes[:,:3].T + planes[:,3]).max(1))
            np.testing.assert_allclose(np.min(outside,axis=0),0,atol=1e-7)

    def test_all_arm_candidates(self):
        m = r.machine('E')
        for p in ([0,0,28],[-40,120,5],[72,-20,14]):
            p = np.array(p)
            choices = m.cands(p,np.array([0,0,1]))
            d, pose = r.arm_grid(p)
            self.assertEqual(len(choices),len(d))
            np.testing.assert_allclose(d,[x[2] for x in choices],atol=1e-12)
            for j,(_,q,_) in enumerate(choices):
                self.assertLess(max(abs(q[i]-pose(j)[i]) for i in q),1e-9)

    def test_full_roll_and_neighbour(self):
        m = r.machine('A')
        p,n = core.skin(0,0)
        d,pose = r.rolls(m,p+n,n)
        self.assertEqual([pose(i)['cradle'] for i in range(len(d))],list(range(-48,49)))
        for i in (0,25,48,96):
            _,err,c = r.tip_check(m,m.fk(pose(i)),p+n,n)
            self.assertLess(err,1e-8)
            self.assertAlmostEqual(c,d[i]@n)
        # Deliberately place the tip inside the middle finger to check the pair.
        m = r.machine('B')
        a,b,_,_ = core.FI['middle']
        tip = (np.array(a)+b)/2
        M = m.fk(m.ik(tip,n)[0])
        self.assertTrue(any((a,i,b)==('hand',3,'nozzle') for a,i,b,j,_ in m.hits(M)))
        self.assertTrue(r.blocked(m,M))

    def test_boxes(self):
        for k,factory in r.ALL.items():
            dims = r.box(factory())
            outside,with_phone = dims.values()
            self.assertTrue(outside['fits'] and with_phone['fits'])
            np.testing.assert_allclose(np.subtract(with_phone['mm'],outside['mm']), [0,0,37])


class Results(unittest.TestCase):
    def test_counts_and_whole_hand_stability(self):
        result = json.loads((r.HERE/'results.json').read_text())
        for trial in ('double','reseed'):
            for name,metric in result['checks']['reach'][trial].items():
                if name.startswith('whole_'):
                    self.assertLessEqual(metric['max_pp'],5,(trial,name))
        for item in result['reach'].values():
            for k,data in item['machines'].items():
                for session,table in data.items():
                    self.assertEqual(sum(table[tag]['points'] for tag in r.REGIONS), item['points'])
                    for tag,row in table.items():
                        self.assertLessEqual(row['visible'],row['reached'])
                        self.assertAlmostEqual(sum(row[col+'_pct'] for col in r.STATUS[:5]),100,places=3)
                        if session=='both':
                            self.assertGreaterEqual(row['reached'],data['down'][tag]['reached'])


class Costs(unittest.TestCase):
    def test_likely(self):
        for k,expected in zip('ABCDEF',[151,187,149,178,131,186]):
            self.assertLessEqual(abs(cost.likely(k)-expected),1,k)

    def test_cost_stability(self):
        a = cost.simulate()
        self.assertEqual(a['E']['reuse'],a['E']['replacement_risk'])
        for comparison in cost.audit(a).values():
            self.assertTrue(comparison['passed'],comparison)


if __name__=='__main__':
    unittest.main()
