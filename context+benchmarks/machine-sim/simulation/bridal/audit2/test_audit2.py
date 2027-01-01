"""Run with python -m unittest -v test_audit2 (after python audit2.py)."""
import unittest
import json
import numpy as np
import audit2 as a
import core

class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = a.Model('medium',False)

    def tip(self,q):
        T = self.m.m.fk(dict(zip(a.JOINTS,q)))
        return core.ap(np.linalg.inv(T['hand'])@T['nozzle'],self.m.m.tip[1])

    def test_zero_fault_and_machine_transforms(self):
        for size in a.SIZES:
            for flip in (False,True):
                m = a.Model(size,flip)
                for r,t in zip((*m.m.roll,0.),(-50.,50.,0.)):
                    p = np.array([21.,-7.,28.])
                    q = a.solve(p,r,t)
                    np.testing.assert_allclose(self.tip(q),p,atol=1e-10)
                    ref = m.m.fk(dict(zip(a.JOINTS,q)))
                    W,B = a.place(q,m.geo)
                    for i,(link,_) in enumerate(m.keys):
                        np.testing.assert_allclose(m.view(W,i),core.ap(ref[link],m.v[i]),atol=1e-10)

    def test_one_fault_at_a_time(self):
        p = np.array([25.,0.,13.5])
        q = a.solve(p,0.,0.)
        def delta(j,x):
            bad = q.copy()
            bad[j] += x
            return self.tip(bad)-self.tip(q)
        # A +0.8 mm height bias translates the upright tip +0.8 mm.
        np.testing.assert_allclose(delta(3,.8),[0,0,.8],atol=1e-11)
        # +0.42 degrees roll slack rotates the measured point back around
        # the cradle: radius 25, projected coordinates 25 cos and 25 sin.
        r = np.deg2rad(.42)
        np.testing.assert_allclose(delta(0,.42),[25*(np.cos(r)-1),0,25*np.sin(r)],atol=1e-11)
        # A 1 degree stop error swings a 62 mm lever toward -X.
        r = np.deg2rad(1.)
        np.testing.assert_allclose(delta(4,1.),[-62*np.sin(r),0,62*(1-np.cos(r))],atol=1e-11)

    def test_gap_and_sweep(self):
        A = core.verts(core.bx(0,0,0,1,1,1))
        B = A+[0,4,0]
        self.assertAlmostEqual(a.gap(A,B),3,places=5)
        self.assertTrue(a.near(A,A+1,a.TOL))
        self.assertFalse(a.near(A,B,a.TOL))
        self.assertFalse(a.near(A,B-[0,8,0],a.TOL))
        self.assertTrue(a.near(A,np.vstack((B,B-[0,8,0])),a.TOL))
        self.assertFalse(a.near(A,np.vstack((B,B-[0,8,0]))+[1.01,0,0],a.TOL))

    def test_self_shadow_and_header(self):
        m = self.m
        self.assertEqual(a.camera(m,*a.place(m.park,m.geo),m.park),['nozzle.0'])
        hi,lo = a.assembly(m)['ray_taper_distances_from_tip']
        self.assertTrue(1<hi<1.1 and .15<lo<.16)
        self.assertIn('nozcam.0/front.2',m.hits(np.array([0.,-30,0,82,0])))

    def test_no_home_exemption_for_skin(self):
        self.assertIn('hand.6/nozzle.0',self.m.hits(np.zeros(5)))

    def test_thumb_caught_with_tool_already_up(self):
        tests = a.trap(a.Model('large',True))
        self.assertFalse(tests[1]['initial'])
        self.assertIn('hand.1/nozzle.0',tests[1]['withdraw'])
        self.assertIn('hand.1/head.6',tests[1]['withdraw'])
        self.assertFalse(tests[-1]['withdraw'])

    def test_full_patterns(self):
        for size in a.SIZES:
            for flip in (False,True):
                m = a.Model(size,flip)
                legs = a.pattern(m)
                np.testing.assert_allclose(legs[0][1],m.park)
                np.testing.assert_allclose(legs[-1][2],m.park)
                strokes = [s for _,_,_,s in legs if s]
                for j in range(2,6):
                    self.assertEqual(sum(s[1]==j for s in strokes),3)
                self.assertLessEqual(max(s[-1] for s in strokes),30)
                for kind,q,t,s in legs:
                    if kind in ('flip','roll'):
                        self.assertEqual(q[3],82)
                    else:
                        self.assertFalse(a.segment(m,q,t))
                    self.assertTrue(a.all_limits(t,m.limits))

    def test_recorded_results_and_convergence(self):
        data = json.loads((a.HERE/'results.json').read_text())
        self.assertEqual(len(data['sessions']),6)
        for session in data['sessions'].values():
            path = session['path']
            self.assertGreaterEqual(path['pulls'],(path['poses']+9)//10)
            self.assertLess(path['max_surface_error'],1.e-8)
            self.assertFalse(set(path['counts'])-{'outside','ray_other'})
            self.assertEqual(path['camera_blocks']['nozzle.0'],path['poses'])
            self.assertLess(session['max_relative_change_pct'],5)
            reach = session['reach']
            for row in reach.values():
                for deg in ('20','30'):
                    self.assertAlmostEqual(sum(row[deg].values()),100,delta=.02)
                self.assertLessEqual(row['20'].get('reached',0),row['30'].get('reached',0))
            self.assertEqual(reach['flat slab ends']['30']['angle'],100)

if __name__=='__main__':
    unittest.main()
