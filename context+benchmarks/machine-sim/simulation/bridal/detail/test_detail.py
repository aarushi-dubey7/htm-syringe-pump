"""Run with python -m unittest -v test_detail or as part of detail.py."""
from math import exp, log, pi, sqrt
import unittest
from itertools import product
import numpy as np
import detail as d

class DetailTests(unittest.TestCase):
    def test_zero_faults(self):
        stats = d.simulate_detail(0,.5,.4,0,0)
        self.assertTrue(stats.pop("passed"))
        self.assertEqual(sum(stats.values()),0.)
        no_storage = d.transient(.5,6,d.HB[1],ctube=0,ctip=0)[0]
        for kind in ('no_valve','primed_valve'):
            self.assertEqual(sum(no_storage[kind].values()),0)

    def test_position_alone(self):
        # Gap = one SD. Start closed with probability .15865525. A further
        # exp(-1/2) of radii span threshold, over a 1/(2 pi) phase interval.
        expected = .15865525393145707+exp(-.5)/(2*pi)
        self.assertAlmostEqual(d.simulate_detail(.4,.5,.4,0,0)['merge_per_10mm'],expected)
        # 0.5 mm lateral error SD, 0.7 mm round line + .3 -> two-sigma tail.
        self.assertAlmostEqual(d.joins(.5,.7,0,0)[0],.04550026389636)

    def test_width_alone(self):
        # Two independent radii, SD .05 each. Combined SD .05*sqrt(2).
        expected = .15865525393145707+exp(-.5)/(2*pi)
        self.assertAlmostEqual(d.merge_probability(0,1,.05*sqrt(2),.1),expected)

    def test_end_alone(self):
        # .7 mm line plus .3 clearance -> 2 SD short. .5 overrun = 1 SD.
        op,ov,bad = d.joins(0,.7,0,.5)
        self.assertAlmostEqual(op,.02275013194818)
        self.assertAlmostEqual(ov,.15865525393146)
        self.assertAlmostEqual(bad,op+ov)

    def test_dot_contact_alone(self):
        # Zero gap, width variation only. Ends touch half the time. Interior
        # misses both if its negated width noise is largest of 3 iid values.
        self.assertAlmostEqual(d.dots(0,1,0,.08),(1+9*2/3)/11)

    def test_newtonian_limit(self):
        # Poiseuille: mu=2 Pa s, R=1 mm, Q=pi uL/s -> wall stress 8 Pa.
        self.assertAlmostEqual(float(d.wall(pi,1.,(0.,2.,1.))),8.)
        # Integrated 8 mu Q / (pi r^4) along 30 mm taper from .25 to 1.25
        self.assertAlmostEqual(d.hydraulics(.5,pi,(0.,2.,1.))['tip'],
                               16*10*(.25**-3-1.25**-3),places=6)

    def test_yield_only(self):
        # 2*y*L/R for tube, 2*y*30*log(1.25/.25)/(1.25-.25) for cone.
        h = d.hydraulics(.5,0,d.HB[1])
        self.assertAlmostEqual(h['tube'],9600)
        self.assertAlmostEqual(h['tip'],4800*log(5))

    def test_hb_plug(self):
        # Bingham y=1, K=1, wall=2 Pa. Integrate (2x-1)x^2 from .5 to 1.
        self.assertAlmostEqual(float(d.wall(pi*17/96,1.,(1.,1.,1.))),2.)

    def test_air_and_tube(self):
        # One atmosphere gauge halves a 50 uL bubble. Tube PV=2e6 Pa uL,
        # so fractional expansion .10/MPa stores .20 uL.
        h = dict(total=d.ATM,tube_pv=2e6,tip_pv=0,distal_pv=0)
        self.assertAlmostEqual(d.storage(h,.05)['gas'],25.)
        self.assertAlmostEqual(d.storage(h,0)['tube'],.2)

    def test_pump_and_pinch(self):
        rows = d.transient(.5,6,d.HB[1])
        self.assertAlmostEqual(d.rate(.5,6),.375*pi)
        self.assertAlmostEqual(d.THRUST,40*pi)
        for a,b in zip(rows,rows[1:]):
            self.assertEqual(a['primed_valve'],b['primed_valve'])
            self.assertGreater(b['no_valve']['stop_to_10_s'],a['no_valve']['stop_to_10_s'])
        self.assertLess(rows[0]['primed_valve']['tail_uL'],rows[0]['no_valve']['tail_uL'])

    def test_integration_resolution(self):
        for diameter,hb in product(d.TIPS,d.HB):
            p = d.hydraulics(diameter,d.rate(diameter,10),hb,16)
            fine = d.hydraulics(diameter,d.rate(diameter,10),hb,32)
            np.testing.assert_allclose(list(p.values()),list(fine.values()),rtol=1e-7)
        for hb in d.HB:
            for a,b in zip(d.transient(.5,6,hb),d.transient(.5,6,hb,240)):
                for key in ('no_valve','primed_valve'):
                    np.testing.assert_allclose(list(a[key].values()),list(b[key].values()),rtol=.001)

    def test_pass_and_grid(self):
        rows,limits = d.sweep()
        self.assertEqual(len(rows),3*5*2*7*len(d.ENDS))
        self.assertEqual(len(limits)*7,len(rows))
        for row in rows:
            self.assertTrue(0<=row['merge_per_10mm']<=1 and 0<=row['dots_touching']<=1)
            self.assertTrue(max(row['join_open'],row['overshoot'])<=row['bad_join']<=1)
            self.assertEqual(row['passed'],row['merge_per_10mm']<.02 and row['bad_join']<.05)
        self.assertTrue(d.simulate_detail(.15,.6,.4,.08,.15)['passed'])
        self.assertFalse(d.simulate_detail(.2,.6,.4,.08,.15)['passed'])
        self.assertFalse(d.simulate_detail(.05,.8,1.5,.08,.4)['passed'])

    def test_coupons(self):
        for w,g in product(d.WIDTHS,d.GAPS):
            p = d.test_patterns(w,g)
            self.assertAlmostEqual(p['pair'][1][0][1]-w,g)
            self.assertAlmostEqual(p['nested_petals'][1][32][1]-p['nested_petals'][0][32][1]-w,g)
            self.assertAlmostEqual(p['outline'][32][1]-p['solid_inlay_boundary'][32][1]-w/2,g)
            self.assertEqual(len(p['dot_centers']),11)
        paths = np.vstack([xy for xy,w in d.motif()])
        self.assertLessEqual(np.max(np.linalg.norm(paths,axis=1)),15.)

    def test_doubled_and_reseeded(self):
        checks,_ = d.stability()
        self.assertTrue(checks['within_5_percent'],checks['max_relative_changes'])

if __name__ == '__main__':
    unittest.main(verbosity=2)
