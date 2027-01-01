"""Use the supplied interpreter: python -m unittest -v test_afix."""
import unittest
import json
import numpy as np
import afix as a
from test_adeep import Geometry as InheritedMechanics

class Fixes(unittest.TestCase):
    def test_exact_tip_and_limits(self):
        # No faults: moving the rail cannot move the nominal tip in hand space.
        for s in a.SIZES:
            a.core.setsize(s)
            for t,h in zip(a.SPANS,(112,122,154)):
                m=a.modified_A(h,t)
                for p,n,_,_ in a.check.path_(m):
                    q=m.ik(p,n)[0]
                    self.assertFalse(m.limits(q))
                    M=m.fk(q)
                    world=a.core.ap(M['nozzle'],m.tip[1])
                    np.testing.assert_allclose(a.core.ap(np.linalg.inv(M['hand']),world),p,atol=1e-11)
                self.assertEqual(m.by['head']['shapes'][1][1][2]-
                                 m.by['head']['shapes'][3][1][2],t)
                self.assertEqual(m.by['frame']['shapes'][4][1][2],h-38)
        self.assertEqual(a.mach.A().by['beam']['shapes'][0][1][2],203)

    def test_zero(self):
        # With all faults explicitly disabled both paired and edge errors vanish.
        m=a.Trial('medium',2,4)
        for v in [m.clear,m.bclear,m.w,m.seat,m.weight,m.pull,m.nut,m.slack,
                  m.cal,m.width,m.slip,*m.means,*m.lag,*m.friction,*m.tooth,*m.load,*m.ripple]:
            v.fill(0)
        for v in m.ea:v.fill(np.inf)
        for v in m.vision['on']:v.fill(0)
        d=m.components(mass=0)
        m.drift.fill(0)
        m.tremor.fill(0)
        for t,h in zip(a.SPANS,(112,122,154)):
            v=sum(a.groups(m,d))+m.wheels_at(h,t)[0]+m.bearings()+m.flow(.1)
            np.testing.assert_equal(v,0)
            np.testing.assert_equal(a.paired(v),0)
            np.testing.assert_equal(a.old.edge(v,m.width),0)

    def test_threshold_and_axis(self):
        # 0.45*9.81*39=172.1655 N mm. With Z=30 tube moment is
        # .8*(232-94)=110.4, threshold 165.6. At Z=20 it is 177.6.
        p=a.moments(0,30,3,3)
        np.testing.assert_allclose(p['head pitch'],[172.1655,110.4])
        self.assertTrue(a.held(*p['head pitch']))
        self.assertFalse(a.held(*a.moments(0,20,3,3)['head pitch']))
        # Rear belt line 56 above rails, plus 91 mm feed arm.
        self.assertAlmostEqual(p['beam pitch'][1],3*56+.8*91)
        self.assertFalse(a.held(*p['beam pitch']))
        for name in ('head roll','head yaw','beam roll'):
            self.assertFalse(a.held(*p[name]))
        self.assertFalse(a.held(3,2))  # equality does not hold
        self.assertTrue(a.held(-3.01,2))

    def test_contact_and_spacing(self):
        # 0.04 reseating under load -> 0.004 scatter with .05 stop.
        np.testing.assert_allclose(a.contact(.04,.05,True),(.004,.05))
        np.testing.assert_allclose(a.contact(.04,.05,False),(.04,0))
        # A .048 lower offset across 48 gives .001 rad. Lever 150 by 66.
        v=a.modes([0]*8+[.048])
        np.testing.assert_allclose(a.move(0,103,150,48,28,*v),[0,.15,-.066])
        # Across 80, pitch is .0006 rad.
        np.testing.assert_allclose(a.move(0,103,150,80,28,*v),[0,.09,-.0396])
        # Opposed +/- .014 on a 28 mm pair -> .001 tilt; lowering 101
        # shortens the 200 lever to 99. Preload leaves 30% in either case.
        v=a.modes([0]*4+[.014,-.014,0,0,0])
        np.testing.assert_allclose(a.move(0,153,200,38,28,*v),[-.2,0,0])
        np.testing.assert_allclose(a.move(0,52,99,38,28,*np.multiply(.3,v)),[-.0297,0,0])
        # .1 play seated on the same face over a 20 mm lever change
        # leaves 20*(.1/80)=.025 after subtracting the first pose.
        vals=a.move(0,0,np.array([100,120]),80,28,0,0,0,0,0,0,.1,0)
        self.assertAlmostEqual(np.diff(vals[1])[0],.025)

    def test_bearings(self):
        # .012 rear near-plane offset extrapolates 14/12 further -> .026.
        np.testing.assert_allclose(a.bearing_delta(152,0,0,.012,0,0,0),[-.026,0])
        # Equal .01 cos(25) front normal motions give .01 vertical.
        r=.01*np.cos(25*a.RAD)
        np.testing.assert_allclose(a.bearing_delta(-118,r,r,0,0,0,0),[0,-.01])

    def test_spring_flow_and_strap(self):
        m=a.Trial('medium',2,4)
        d=m.components()
        for x in d.values():x.fill(0)
        d['XY teeth'][...,0]=.04
        d['XY stretch'][...,0]=.03
        # Spring takes 0.04 tooth play out. The .03 friction stretch remains.
        np.testing.assert_allclose(a.mechanical(d,True)[...,0],.03)
        np.testing.assert_allclose(a.mechanical(d,False)[...,0],.07)
        # .5 s x 10 mm/s at 20%,10% -> 1,.5 mm; +1 sigma adds .75.
        for rem,expected in ((.2,1),(.1,.5)):
            self.assertAlmostEqual(a.lag_error(.5,0,rem),expected)
            self.assertAlmostEqual(a.lag_error(.5,1,rem),expected+.75)
        for lag in m.means:lag.fill(.5)
        m.noise.fill(0)
        self.assertEqual(sum(m.start|m.end),8)
        np.testing.assert_equal(m.flow(.1)[:,m.start|m.end,1],.5)
        np.testing.assert_equal(m.flow(.1)[:,~(m.start|m.end)],0)
        # Strap reduces a 0.3 mm drift to .18.
        m.drift.fill(1)
        m.tremor.fill(0)
        np.testing.assert_allclose(m.assemble(d,changes=('strap',))['Motion'],.18)

    def test_geometric_bound(self):
        # 18 mm wheel mesh has circumradius 9/cos(pi/16). Lowest point
        # for the stock layout is H-19-9.176. Large thumb peaks at 83.179.
        for s,h in zip(a.SIZES,(92,104,112)):
            for span in a.SPANS:
                r=a.clearance(s,span)
                self.assertEqual(r['min_center_integer_mm'],h+span-38)
                self.assertTrue(r['camera_all_roll_gap_bound_mm']>2)
                self.assertAlmostEqual(r['contact_center_mm'],r['peak_z_mm']['hand']+span-19+
                                       9/np.cos(np.pi/16))
                self.assertEqual(r['hits_by_center_mm'][str(h+span-39)][0],['hand',1,'head',3])
                self.assertFalse(r['hits_by_center_mm'][str(h+span-38)])

    def test_build_threshold(self):
        # Pooled P95 would be zero, but one of 32 builds has .6 throughout.
        a0=np.zeros((32,128))
        a0[-1]=.6
        self.assertEqual(a.old.p95(a0),0)
        self.assertEqual(sum(a.pbuild(a0,32)<=.5),31)

class Evidence(unittest.TestCase):
    def setUp(self):
        self.r=json.loads((a.HERE/'results.json').read_text())

    def test_collision_runs(self):
        for rows in self.r['geometry'].values():
            for r in rows.values():
                for k in ('hits','missed','limits','park_hits','loose','outside_or_blocked'):
                    self.assertFalse(r[k])
                self.assertEqual(r['webcam'],[66,66])
                self.assertEqual(r['phone'],[66,66])

    def test_convergence(self):
        self.assertEqual(self.r['qualifying_single_changes'],['stock_pre'])
        self.assertEqual(a.common_pass(self.r['results']),self.r['all_sizes'])
        for name,r in self.r['stability'].items():
            with self.subTest(rerun=name):
                failed=[]
                for key,x in r['values'].items():
                    if abs(x['rerun']-x['base'])>.05*x['base']+1e-12:
                        failed.append(key)
                self.assertEqual(failed,r['failed'])
                print(name,len(failed),'unstable comparisons; paths and values in results.json')
                self.assertFalse([k for k in failed if k.endswith('_mm') or '/stock_pre/' in k])
                self.assertGreaterEqual(r['values']['all_sizes/stock_pre/pass_pct']['rerun'],95)

if __name__=='__main__':
    unittest.main(verbosity=2)
