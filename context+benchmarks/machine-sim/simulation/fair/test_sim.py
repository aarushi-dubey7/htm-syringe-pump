"""Run after sim.py with python -m unittest -v test_sim."""
import unittest
from unittest.mock import patch
import json
import sim as s
import numpy as np

class Zero(s.Samples):
    def draw(self,key,tag="",run=False):
        x=super().draw(key,tag,run)
        return x if key in ("printed_plastic_E_MPa","belt_EA_N") else x*0
    def smooth(self,*args,**kw):
        return super().smooth(*args,**kw)*0

class Physics(unittest.TestCase):
    def test_no_faults(self):
        saved=s.val
        def zero(k):
            if k=="smart_servo_resolution_deg": return 0.
            if k=="head_mass_kg": return dict.fromkeys(s.KEYS,0.)
            return saved(k)
        for k in s.KEYS:
            g=s.mechanics((k,'medium'))
            self.assertLess(max(g["errs"]),1e-7)
            with patch.object(s,"val",zero):
                S=Zero(2,42,None)
                for case,parts,diff in s.errors(g,S):
                    z=s.outcome(parts,g['w'],g['stroke'],g['names'],diff,False)
                    self.assertEqual([z[a] for a in ("median","p95","worst","repeat95","touch","over_2")],[0]*6)
                    self.assertEqual(z["within_half"],1.)
                self.assertEqual(s.paste(S)["start"]["p95"],0.)

    def test_play(self):
        # 0.2 mm slack: from 1 mm the output stays at 0.9 until demand drops below 0.8.
        u=np.array([0,1,1,.95,.85,.75])
        np.testing.assert_allclose(u+s.play(u,[.2])[0],[0,.9,.9,.9,.9,.85])
        np.testing.assert_array_equal(s.direction(u),[0,1,1,-1,-1,-1])

    def test_height_width_and_gap(self):
        # 45 degrees across a flat line: +0.4 mm height lands 0.4 mm to the left.
        n=np.array([[0.,0.,1.]])
        a,_=s.project(n,np.array([[1.,0.,1.]])/np.sqrt(2),np.array([[1.,0.,0.]]))
        self.assertAlmostEqual(float(a[0,2]*.4),-.4)
        # +0.2 mm width puts one edge 0.1 mm farther out.
        z=s.outcome({"width":(np.array([[.2/2]]),np.zeros((1,1)))},np.ones(1),[0],["x"],(0,0),False)
        self.assertAlmostEqual(z["p95"],.1)
        # Gap exactly zero touches, exactly two is allowed. Length shares 1/4 and 1/2.
        q=s.measure(np.zeros((1,3)),np.array([[0.,2.,2.1]]),np.array([1.,1.,2.]))
        self.assertEqual((q['touch'],q['over_2']),(.25,.5))

    def test_lag(self):
        # 10 mm/s x 0.5 s x 20% uncompensated = 1 mm, +1 sigma adds 0.75.
        self.assertAlmostEqual(s.lag(.5,0),1)
        self.assertAlmostEqual(s.lag(.5,1),1.75)

    def test_cantilever(self):
        # 1 N transverse, length 100, 12 x 10 section, I=1000; 10^6/(3*2000*1000)=1/6.
        x,y,z=np.eye(3)
        C=s.beam(0*x,100*x,100*x,y,12,10,2000)
        self.assertAlmostEqual(C[2,2],1/6)

    def test_roll(self):
        # Holding the nozzle fixed, roll about Y subtracts y-axis cross (10,0,20).
        m=s.mach.A(); q=m.ik(np.array([10.,0.,33.5]),np.array([0.,0.,1.]))[0]
        J=s.differential(m,q,['cradle'])[2]
        np.testing.assert_allclose(J[0,:,0],np.radians([-20,0,10]),atol=1e-8)

    def test_delta(self):
        # At the center, all three arms moving by 1 rad move the platform vertically.
        # z=330-110 sin(q)-sqrt(235²-(63+110 cos(q))²); one motor gives 1/3 of dz.
        m=s.mach.B(); q=m.ik(np.array([0.,34.,28.]),np.array([0.,0.,1.]))[0]
        a=np.radians(q['arm0']); r=63+110*np.cos(a)
        dz=-110*np.cos(a)-110*r*np.sin(a)/np.sqrt(235**2-r**2)
        J=s.differential(m,q,['arm0'])[2]
        self.assertAlmostEqual(J[0,2,0],np.radians(dz)/3,places=7)

    def test_hexapod(self):
        # Horizontal centered platform: equal horn angles. For one motor use 1/6 by symmetry.
        # Horizontal offsets to pad are 58cos46-97, b=58sin46-18-45cos(a).
        # z=274+45sin(a)-sqrt(184²-dx²-b²), dz/da=45cos(a)+45b sin(a)/sqrt(...).
        m=s.mach.F(); q=m.ik(np.array([0.,0.,28.]),np.array([0.,0.,1.]))[0]
        a=np.radians(q['horn0']); dx=58*np.cos(np.radians(46))-97
        b=58*np.sin(np.radians(46))-18-45*np.cos(a)
        dz=45*np.cos(a)+45*b*np.sin(a)/np.sqrt(184**2-dx**2-b**2)
        J=s.differential(m,q,["horn0","bridge"])[2]
        self.assertAlmostEqual(J[0,2,0],np.radians(dz)/6,places=7)
        np.testing.assert_allclose(J[0,:,1],[0,1,0],atol=1e-7)

    def test_single_rotary_joint(self):
        # A 1-degree error about a vertical base rotates by pi/180 times the horizontal lever.
        for key,pivot,joint in [('C',[185,30],'link1'),('E',[190,60],'pan')]:
            m=s.mach.ALL[key](); q=m.ik(np.array([0.,0.,28.]),np.array([0.,0.,1.]))[0]
            J=s.differential(m,q,[joint])[2]
            np.testing.assert_allclose(J[0,:,0],np.radians([pivot[1],-pivot[0],0]),atol=1e-7)
        # D swivel has 50 mm lever. Positive angle moves a straight tip towards -X.
        m=s.mach.D(); q=m.ik(np.array([0.,0.,28.]),np.array([0.,0.,1.]))[0]
        self.assertAlmostEqual(s.differential(m,q,["nozzle"])[2][0,0,0],-np.radians(50))

    def test_belt_and_stepper(self):
        # F X belt. Unit friction, nominal 138 and 151 mm spans plus and minus travel.
        # Motor torque 6.5 N mm. Error at 100 N mm = 1 degree, pulley radius 6.5.
        class Friction(Zero):
            def draw(self,key,tag='',run=False):
                x=super().draw(key,tag,run)
                if key in ('slide_friction_N','stepper_load_deg_at_quarter_holding'): return x+1
                return x
        g=s.mechanics(('F','medium'))
        saved=s.val
        with patch.object(s,'val',lambda k:{'F':0.} if k=='head_mass_kg' else saved(k)):
            fast,_,_=s.motor_faults(g,Friction(1,0,'low'))
        i=g["ix"][0]; x=g["Q"][i,1]
        # EA is calculated and keeps its triangular distribution, use this build's known EA.
        ea=Friction(1,0,'low').draw("belt_EA_N","Fcarriage0")[0,0]
        sign=np.sign(g["Q"][i,1]-g["Q"][i-1,1])
        self.assertNotEqual(sign,0.)
        self.assertAlmostEqual(fast["stretch"][0,0,0],-sign/(ea*(1/(138+x)+1/(151-x))),places=8)
        self.assertAlmostEqual(fast["stepper load"][0,0,0],-sign*6.5*np.radians(6.5/100),places=8)

class MonteCarlo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((s.ROOT/'results.json').read_text())['calculated']
    def test_coverage(self):
        for size in s.SIZES:
            for k in s.KEYS:
                r=self.data[size][k]
                self.assertFalse(r['geometry']['drawing_limit_violations'])
                self.assertLess(max(r['geometry']['nominal_errors']),1e-7)
                for mode in ('baseline','low','high'):
                    self.assertEqual(len(r[mode]),4)
                    for case,z in r[mode].items():
                        self.assertEqual(len(z['by_stroke']),5 if k=='D' else 4)
                        self.assertEqual(z['top_three'],sorted(z['p95_without'],key=z['p95_without'].get)[:3])
    def test_stability(self):
        for k,r in self.data['medium'].items():
            for trial in ('double','reseed'):
                for c,z in r['baseline'].items():
                    for metric in ('median','p95','repeat95','repeat95_with_vision'):
                        with self.subTest(machine=k,trial=trial,case=c,metric=metric):
                            self.assertAlmostEqual(z[metric],r[trial][c][metric],delta=.05*z[metric]+1e-10)

if __name__=="__main__": unittest.main(verbosity=2)
