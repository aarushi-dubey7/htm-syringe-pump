"""Run with python -m unittest -v test_adeep. No network or external data."""
import unittest
import numpy as np
import adeep as a
import core, mach

class Geometry(unittest.TestCase):
    def test_fault_free_full_paths(self):
        # Perfect joints: inverse hand pose times FK tip equals target, 0 mm.
        for size in a.SIZES:
            for sweep in (False,True):
                pts,_ = a.path(size,sweep)
                machine = mach.A()
                for target,n,_,_ in pts:
                    q,_ = machine.ik(target,n)
                    M = machine.fk(q)
                    tip = core.ap(M['nozzle'],machine.tip[1])
                    hand = core.ap(np.linalg.inv(M['hand']),tip)
                    np.testing.assert_allclose(hand,target,rtol=0,atol=1e-12)
                    self.assertFalse(machine.limits(q))

    def test_zero_fault_statistics(self):
        # No compliance, slack, motion, flow or registration error.
        m = a.Model('medium',2,2)
        m.w.fill(0)
        m.seat.fill(0)
        m.weight.fill(0)
        m.pull.fill(0)
        m.nut.fill(0)
        m.slack.fill(0)
        m.cal.fill(0)
        m.width.fill(0)
        m.slip.fill(0)
        for v in m.lag+m.friction+m.tooth+m.ripple+m.load:
            v.fill(0)
        for v in m.ea:
            v.fill(np.inf)
        for xyh in m.vision.values():
            for v in xyh:
                v.fill(0)
        d = m.components(mass=0)
        m.drift.fill(0)
        m.tremor.fill(0)
        for mode in ('off','on'):
            e = sum(m.assemble(d,cam=mode).values())
            np.testing.assert_equal(e,0)
            self.assertTrue(all(x==0 for x in a.stats(e,m.width,m.gap).values()))
        np.testing.assert_equal(m.repeat(d),0)

    def test_motor_coupling(self):
        # X=3 needs (3,3); Y=3 needs (3,-3). One 0.12 mm motor
        # fault leaks 0.06 mm into each Cartesian axis.
        self.assertEqual(a.coupled(3,3),(3,0))
        self.assertEqual(a.coupled(3,-3),(0,3))
        self.assertEqual(a.coupled(.12,0),(.06,.06))
        # 4 N pure Y -> +2 and -2 N, conserves work.
        self.assertEqual(a.coupled(0,4),(2,-2))

    def test_belt_stretch(self):
        # 9000 (1/300+1/600) = 45 N/mm. 2.25 N makes 0.05 mm.
        self.assertAlmostEqual(2.25/a.stiffness(9000,300,600),.05)

    def test_pitch(self):
        # Rear pair 0.14 mm higher over 28 -> .005 rad around X.
        # 135 below moves +.675 Y, 66 forward drops .330 plus .070 rise.
        np.testing.assert_allclose(a.wheel_tip([0,.14,0,.14,0,0,0,0,0],0,135,135),
                                   (0,.675,-.260),atol=1e-14)

    def test_roll_and_axial(self):
        # Left/right at +/-.07 -> .005 rad around Y -> -.675 X.
        np.testing.assert_allclose(a.wheel_tip([0]*4+[.07,-.07,0,0,0],0,135,135),
                                   (-.675,0,0))
        # Bottom axial +.038 over 38 gives .001 rad. Top is 154 above tip.
        np.testing.assert_allclose(a.wheel_tip([0]*8+[.038],0,135,135),
                                   (0,.154,-.066))

    def test_roll_inverse_and_screw(self):
        # +.001 rad actual hand rotation at x=40,z=23.5 gives first-order
        # hand-relative change (-10,0,40)*.001; radial distance is sqrt(1700).
        p = np.array([[40,0,23.5]])
        np.testing.assert_allclose(np.stack(a.roll_delta(p,np.array([.001])),1),
                                   [[-.01,0,.04]])
        # 0.1 total slack x 10% under gravity, half each side.
        self.assertAlmostEqual(a.screw_slack(.1,-1),.005)

    def test_print_twist(self):
        # J=94*5.7^3/3*(1-.63*5.7/94) = 5581.038 mm^4 (rounded below).
        # Torque 5 N x 8 mm, length 100, G=2700/2.7=1000 MPa.
        self.assertAlmostEqual(a.torsion(40,100,2700),4000/(1000*5581.038),delta=1e-10)
        np.testing.assert_allclose(a.bend(np.array([-118,152])),0,atol=1e-12)

    def test_project_world_to_hand(self):
        # At +48 deg world +X maps to (.66913,0,.74314) in hand XYZ.
        m = a.Model('medium',2,2,sweep=True)
        v = m.project(1,0,0,world=True)[-1]
        xyz = v @ np.array([m.cross[-1],m.along[-1],m.n[-1]])
        np.testing.assert_allclose(xyz,[.669130606,0,.743144825],atol=1e-8)

    def test_edge_and_gap(self):
        # .2 cross-track + .1 half-width and .4 along -> .5 via 3-4-5.
        self.assertAlmostEqual(a.edge(np.array([.2,.4,0]),-.1),.5)
        err = np.zeros((4,3))
        err[:,2] = [-1,0,1,1.1]
        row = a.stats(err,0)
        self.assertEqual((row['touch_pct'],row['far_pct']),(25,25))

    def test_lag_and_pairing(self):
        m = a.Model('medium',2,2)
        m.lag = [.1,.2]
        d = m.components(speed=10)
        # Residual delays .1 and .2 at 10 mm/s make 1 and 2 mm.
        np.testing.assert_equal(d['Lag'][:,m.start,1],1)
        np.testing.assert_equal(d['Lag'][:,m.end,1],2)
        np.testing.assert_equal(d['Lag'][:,~(m.start|m.end),:],0)
        # Same fixed error in both trials of each build cancels exactly.
        m.seat.fill(0)
        d['Tube'].fill(0)
        d['Wheels'][:2] = 1
        d['Wheels'][2:] = -1
        np.testing.assert_equal(m.repeat(d),0)

    def test_time_and_paste(self):
        # 4000*.6=2400 mm^3. 200*(20/10 + 10/200)=410 seconds.
        t = a.timing(10)
        self.assertEqual(t['refills'],0)
        self.assertAlmostEqual(t['paste_ml'],2.4)
        self.assertAlmostEqual(t['draw_s'],410)
        self.assertAlmostEqual(t['roll_s'],120)

class Stability(unittest.TestCase):
    def test_reruns(self):
        base = {s:a.study(s) for s in a.SIZES}
        checks = a.stability(base)
        for label,run in checks.items():
            with self.subTest(label=label):
                print(label,'worst or gap metrics outside 5%:',[k for k in run['failed']
                      if not run['values'][k]['primary']])
                self.assertEqual(run['primary_failed'],[])
                self.assertEqual(sum(v['primary'] for v in run['values'].values()),39)

if __name__=='__main__':
    unittest.main(verbosity=2)
