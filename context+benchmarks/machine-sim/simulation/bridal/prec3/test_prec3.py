"""Run python prec3.py first, then python -m unittest -v test_prec3."""
import json
import unittest
import prec3 as m
import numpy as np

class Mechanics(unittest.TestCase):
    def test_zero_faults(self):
        for front in (False, True):
            p = m.path('medium',front)
            b = m.Batch(p,m.bank(4),0,3,6,4,zero=True)
            pool = m.Pool()
            m.evaluate(b,pool)
            for k,h in pool.hist.items():
                self.assertEqual(len(h),1,k)
            for s in pool.passes.values(): np.testing.assert_array_equal(s,[0]*3)
            for v in pool.pairs.values(): np.testing.assert_array_equal(v[1:],0)

    def test_hand_frame(self):
        for size,front in m.SCENES:
            p = m.path(size,front)
            self.assertEqual((len(p.q),sum(p.ends)),(145,10))
            self.assertTrue(np.all((p.d*p.n).sum(1)>=np.sqrt(3)/2))
            # Rotate a 62+gap lever around the stop, then undo hand roll.
            for (x,y,z,r,t),g,skin in zip(p.q,p.gap,p.skin):
                pivot = np.array([x,y-66,z+62])
                w = m.a2.core.ap(m.a2.core.turn(pivot,[0,1,0],t/m.RAD),pivot-[0,0,62+g])
                foot = m.a2.core.ap(m.a2.core.turn([0,0,13.5],[0,1,0],-r/m.RAD),w)
                np.testing.assert_allclose(foot,skin,atol=1e-9)

    def test_rail_and_head_pitch(self):
        # 0.08/80 = .001 rad around X, 155 down and 66 forward.
        np.testing.assert_allclose(m.wheel_move(0,0,30,0,.08,0,0,0,0,0,0),[0,.155,-.066])
        # Bottom contacts 40.8 um further out, 200 mm drop.
        np.testing.assert_allclose(m.wheel_move(0,0,33.4,0,0,0,0,0,0,.0408,0),[0,.2,-.066])
        # Head roll .068/68, tip 40 mm left.
        np.testing.assert_allclose(m.wheel_move(0,-40,33.4,0,0,0,0,.068,0,0,0),[-.2,0,.04])

    def test_opposed_wheels(self):
        # Half the opposing shift at one station, then half across rails.
        a = np.zeros(12)
        a[2] = .08
        modes = m.wheel_modes(a,np.array([0,.04,0,.04]),np.zeros(8))
        self.assertAlmostEqual(modes[0],.01)
        self.assertAlmostEqual(modes[1],.02)
        self.assertAlmostEqual(modes[6],.04)
        a[3] = -.08
        np.testing.assert_allclose(m.wheel_modes(a,np.zeros(4),np.zeros(8)),0)

    def test_seating(self):
        p = m.path('medium',False)
        moments = m.moments(p,.9,3,3)
        # .90*9.81*45 N mm compared to hose pull at the feed.
        self.assertAlmostEqual(moments[3][0],397.305)
        self.assertAlmostEqual(moments[3][1][0],.8*(233.4-84-p.wz[0]))
        self.assertTrue(m.F.held(*moments[3]).all())
        self.assertFalse(m.F.held(3,2))
        self.assertTrue(m.F.held(-3.001,2))

    def test_slide(self):
        # Opposite 7.5 um offsets, angle .015/35 at 105 down and 35 left.
        np.testing.assert_allclose(m.slide_move(105,-35,.0075,-.0075,0,0),[.045,0,-.015])
        np.testing.assert_allclose(m.slide_move(150,0,0,0,.005,.005),[0,.005,0])

    def test_pivot_and_stop(self):
        # 12 um differential over 12 mm gives 1 mrad rocking about X.
        np.testing.assert_allclose(m.pivot_move(62,0,0,0,-.006,.006),[0,.062,0])
        np.testing.assert_allclose(m.stop_delta(0,.035/35),[-.062,0,0],atol=1e-12)

    def test_plate_series(self):
        p = m.path('medium',False)
        b = m.Batch(p,m.bank(1),0,1,2,1)
        # 1 N in Y gives an extra 1/27 mm. Hand rotation leaves Y unchanged.
        a = m.deflect(p,b,0,1,True)
        c = m.deflect(p,b,0,1,False)
        np.testing.assert_allclose(a[1]-c[1],1/27)
        # Equal branches of 20 N/mm -> 40 N/mm in X before the plate.
        f,k = m.modes(.9,20/(1/441+1/1227),0,0,0)
        self.assertAlmostEqual(k,1/(1/40+1/27))
        self.assertAlmostEqual(f,np.sqrt(k*1000/1.5)/(2*np.pi))

    def test_roll_ratio(self):
        p = m.path('medium',False)
        b = m.Batch(p,m.bank(2),0,1,2,2,zero=True)
        b.ripple[3].fill(.003)
        b.phase[3].fill(np.pi/2)
        # At zero hand angle, .003/3 - .003/2 = -.0005 radians.
        idx = 0
        p.r[idx] = 0.  # Explicit synthetic flat pose. No sampled pose is exactly flat.
        a,c = [m.roll_correction(b,k) for k in (3,2)]
        expect = p.project(m.roll(p.skin,-.0005))
        for i in range(2): np.testing.assert_allclose((a[i]-c[i])[:,idx],expect[i][idx],atol=1e-12)

    def test_lag(self):
        p = m.path('small',False)
        b = m.Batch(p,m.bank(1),0,1,4,1)
        b.pinch.fill(.1)
        b.delay50.fill(.2)
        b.lag_noise.fill(0)
        # Six mm/s times 20% of 0.30 s, or 20% of actuator plus full fluid lag.
        np.testing.assert_allclose(b.lag(50)[:,p.ends],.36)
        np.testing.assert_allclose(b.lag(50,False)[:,p.ends],1.32)
        np.testing.assert_equal(b.lag(50)[:,~p.ends],0)
        self.assertAlmostEqual(m.old.edge(-.2,.4,-.1),.5)

    def test_torque_and_resonance(self):
        # At zero acceleration two 3 N loads add to one 3 N belt force.
        self.assertAlmostEqual(m.torque(.90,3,0,0),.0195)
        # Half a cycle of acceleration, 2a/w^2. Whole cycle cancels.
        self.assertAlmostEqual(m.ring(10,10),400/(20*np.pi)**2)
        self.assertAlmostEqual(m.ring(10,20),0)

    def test_timing(self):
        # 24 s motion period: +60 s reverses the sign. Scan cancels at its instant.
        a = m.drift_at(0,24,1,0)
        b = m.drift_at(60,24,1,0)
        self.assertAlmostEqual(b-a,-2)
        np.testing.assert_array_equal(m.old.camera_frames(np.array([1.09])),[[8,7,6,5,4]])
        # One-minute separation preserves 10 s periodic motion exactly.
        self.assertAlmostEqual(m.drift_at(3,10,1,2),m.drift_at(63,10,1,2))
        np.testing.assert_array_equal(m.swap(np.arange(4)),[1,0,3,2])

class Hydraulics(unittest.TestCase):
    def test_pressure_and_storage(self):
        # At yield, dP/ds=2y/r, taper integral 2*80*30*ln(5).
        # Tube mean is tip pressure plus half the 50 mm tube drop.
        a = m.hydraulic((80,30,.4),(0,50))
        pressure = 4800*np.log(5)+4000
        self.assertAlmostEqual(a[50]['yield_stored_uL']-a[0]['yield_stored_uL'],
                               np.pi*50*.1*pressure/1e6,places=10)
        self.assertAlmostEqual(m.Q,6*np.pi/16)
        self.assertAlmostEqual(a[50]['tail_mm'],a[50]['tail_uL']*16/np.pi)

    def test_reference_and_quadrature(self):
        a = m.hydraulic(m.flow.HB[1],steps=120)
        ref = m.flow.transient(.5,6,m.flow.HB[1])[0]['no_valve']
        for key,k in [('start90_s','restart_yield_to_90_s'),('stop10_s','stop_to_10_s'),
                      ('cold90_s','cold_to_90_s'),('tail_uL','tail_uL')]:
            self.assertAlmostEqual(a[60][key],ref[k],places=10)
        for hb in m.flow.HB:
            low,high = [m.hydraulic(hb,steps=n) for n in (60,240)]
            for length in low:
                for key in ('start90_s','stop10_s','tail_mm'):
                    self.assertLess(abs(low[length][key]/high[length][key]-1),.002)
            for key in ('start90_s','stop10_s','tail_mm'):
                self.assertTrue(np.all(np.diff([v[key] for v in high.values()])>0))

class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((m.HERE/'results.json').read_text())

    def test_original_run(self):
        chosen = self.data['scenes']['medium_back']
        row = chosen['control']['normal']
        self.assertAlmostEqual(row['edge_p95_mm'],.572,delta=.00051)
        self.assertAlmostEqual(row['ends_p95_mm'],.664,delta=.00051)
        self.assertAlmostEqual(chosen['repeat']['before']['p95_mm'],.292,delta=.00051)

    def test_coverage_and_outcomes(self):
        self.assertEqual(len(self.data['scenes']),6)
        for v in self.data['scenes'].values():
            for rev in ('before','after'):
                rep = v['repeat'][rev]
                self.assertEqual(len(rep['per_build_mm']),200)
                self.assertEqual(sum(x<=.5 for x in rep['per_build_mm']),rep['passing'])
                for mode in ('normal','bad'):
                    for camera in ('live','scan60'):
                        row = v['cases'][rev][camera][mode]
                        for gap,limit in m.LIMITS.items():
                            n = row['neighbors'][gap]
                            self.assertEqual(n['passes'],n['sigma_mm']<=limit)
                            self.assertEqual(n['samples'],200*145*m.RUNS)

    def test_deliberate_failure(self):
        # First build has a common bias. Second build moves .6 mm and must fail.
        x = np.array([[1.],[1.],[0.],[.6]])
        p = m.Pool()
        p.repeat('control',[(x,0*x,0*x)],2)
        self.assertEqual(p.summary()['repeat']['control']['passing'],1)

    def test_stability(self):
        for name in ('double','reseed'):
            row = self.data['stability'][name]
            v = row['values_base_rerun_pct']
            self.assertEqual(set(v),set(dict(m.flat(self.data['scenes']))))
            failed = [k for k,(x,y,_) in v.items() if abs(y-x)>.05*x]
            self.assertEqual(row['failed'],failed)
            self.assertEqual(failed,[])

if __name__ == '__main__':
    unittest.main(verbosity=2)
