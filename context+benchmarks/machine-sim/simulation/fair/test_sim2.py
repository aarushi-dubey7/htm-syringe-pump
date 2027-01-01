"""Run after sim2.py with python -m unittest -v test_sim2."""
import unittest
from unittest.mock import patch
import json
import sim2 as s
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

class Seating(unittest.TestCase):
    def test_force_moment_and_equality(self):
        # 2 N x 30 mm = 60 N mm, versus 0.2 N x 100 + 1 N x 20 = 40.
        # Exactly 60 = 1.5 x 40 does not hold. Reversing weight reverses seat.
        g=np.array([60.,-61.,0.,2.])
        loads=np.array([40.,40.,0.,1.])
        b,r=s.line_seat(g,loads,np.ones(4),.05)
        np.testing.assert_allclose(b,[0,-.05,0,.05])
        np.testing.assert_allclose(r,[.05,.005,.05,.005])

    def test_closeup_keeps_lever_change_and_scatter(self):
        # Total .10 mm across 20 mm gives .005 rad. Held tip at 100 mm
        # moves .50 mm, at 120 mm .60. Camera removes .50 at first pose.
        # Positive full scatter adds .05 and .06. Register again on line 2.
        b,r=s.line_seat(4.,1.,np.ones((1,3)),.1/20)
        H=np.array([[100.],[120.],[120.]])
        x=s.residual(b+np.zeros_like(r),r,H,[0,0,2])
        np.testing.assert_allclose(x.ravel(),[.05,.16,.06])

    def test_a_wheel_lever_and_moments(self):
        g=s.mechanics(('A','medium'))
        modes={(a,b):v for a,b,*v in s.bearing_modes(g)}
        # For head roll, tip is 66 mm ahead. At height z the hose arm is
        # 213-z. The X drive is parallel to roll, so no friction moment.
        z=g['Q'][g['ix'],3]
        _,span,h,_,arms,_=modes['head','roll X']
        self.assertEqual(span,38)
        np.testing.assert_allclose(h[:,1],213-z)
        np.testing.assert_allclose(h[:,2],-66)
        self.assertEqual(arms['rail2'],0)
        # 291.36 N mm gravity exceeds even 1.5 x .8 x 213 = 255.6.
        stats={}
        s.bearing_errors(g,s.Samples(1,4,'high'),'worn',stats)
        self.assertEqual(stats['head / roll X']['state'],'held')
        self.assertAlmostEqual(stats['head / roll X']['gravity_abs'][0],.45*9.81*66)
        # Pitch about Y has zero gravity arm and full 26 mm drive offset.
        # Maximum displacement for .10 clearance is .10(213-z)/28.
        _,span,h,_,arms,_=modes['head','pitch Y']
        self.assertEqual(arms['rail2'],26)
        np.testing.assert_allclose(h[:,0]*.1/span,-.1*(213-z)/28)
        self.assertEqual(stats['head / pitch Y']['state'],'loose')
        self.assertAlmostEqual(stats['head / pitch Y']['opposing'][1],.8*(213-min(z))+6*26)

    def test_line_reseat_and_preload(self):
        # Isolate a single loose Y clearance, .10 total. Its signed offset
        # stays in [-.05,.05] and is unchanged between points on a line.
        g=dict(s.mechanics(('A','medium')))
        g['modes']=[v for v in s.bearing_modes(g) if v[:2]==('head','shift Y')]
        def run(hw):
            return s.bearing_errors(g,s.Samples(2,31,'likely'),hw,None)['head wheels'][:,:,1]
        x=run('worn')
        self.assertLessEqual(abs(x).max(),.05)
        for j in range(4):
            np.testing.assert_allclose(np.ptp(x[:,g['stroke']==j],axis=1),0,atol=1e-15)
        self.assertEqual(len(np.unique(x[0,np.flatnonzero(np.r_[True,np.diff(g['stroke'])!=0])])),4)
        self.assertEqual(len(np.unique(x[:,0])),20)
        np.testing.assert_allclose(run('preloaded'),.3*x)

    def test_servo_and_rod_gains(self):
        # B's straight tip is 52 mm below tilt pivot. X wobble of
        # .1 degree shifts it 52*pi/1800 in Y. Magnets have zero play.
        g=s.mechanics(('B','medium'))
        mode=next(v for v in s.bearing_modes(g) if v[:2]==('tilt','X'))
        i=np.argmin(abs(g['Q'][g['ix'],-1]))
        self.assertAlmostEqual(g['Q'][g['ix'][i],-1],0.)
        self.assertAlmostEqual(mode[4][i,1]*np.radians(.1),52*np.pi/1800)
        self.assertEqual(s.val('play_magnetic'),0)
        # At centre, six identical leg extensions .05 give dz=.05/u_z.
        # By symmetry one M3 end supplies one sixth of that displacement.
        m=s.mach.F()
        p=np.array([[0.,0.,28.]]); d=np.array([[0.,0.,1.]])
        q=m.ik(p[0],d[0])[0]; M={a:T[None] for a,T in m.fk(q).items()}
        _,_,H,_=s.linkage(M,[f'leg{i}' for i in range(6)],184,p,d)
        uz=(28+58-274-45*np.sin(np.radians(q['horn0'])))/184
        self.assertAlmostEqual(.05*H[0,0,2],.05/(6*uz))
        np.testing.assert_allclose(.05*H.sum(1)[0],[0,0,.05/uz],atol=1e-12)

    def test_same_build_only(self):
        # Offset of 20 between builds cancels. Each pair is 1 to 9 apart,
        # with 1+2=3 pairs above 7 per 45. The 95th is therefore 8.
        x=np.zeros((20,1,3))
        x[:,0,0]=np.r_[np.arange(10),20+np.arange(10)]
        dist=s.pair_distances(x)
        self.assertEqual(dist.shape,(90,1))
        self.assertEqual(s.quant(dist,np.ones(1)),8)

class MonteCarlo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.file=json.loads((s.ROOT/'results.json').read_text())
        cls.data=cls.file['calculated']

    def test_coverage(self):
        for size in s.SIZES:
            for k in s.KEYS:
                r=self.data[size][k]
                self.assertFalse(r['geometry']['drawing_limit_violations'])
                self.assertLess(max(r['geometry']['nominal_errors']),1e-7)
                if k in 'BE': self.assertEqual(r['worn'],r['preloaded'])
                for hw,mode in s.itertools.product(s.HARDWARE,s.LEVELS):
                    row=r[hw]
                    seating=row['seating'][mode]
                    self.assertTrue(len(seating))
                    self.assertEqual(any(v['family']==hw for v in seating.values()),k in 'ACDF')
                    self.assertEqual(sum(v['family']=='rod' for v in seating.values()),12 if k=='F' else 0)
                    self.assertEqual(set(row[mode]),{'on_normal','on_bad'})
                    for case,z in row[mode].items():
                        self.assertEqual(len(z['by_stroke']),5 if k=='D' else 4)
                        self.assertEqual(z['top_three'],sorted(z['p95_without'],key=z['p95_without'].get)[:3])
                        self.assertEqual(z['passes_repeat'],z['repeat95']<=.5)
                        self.assertEqual(z['repeat95'],row[mode]['on_normal']['repeat95'])
                        self.assertTrue(0<=z['within_half']<=1)
                        order=''.join(sorted(s.KEYS,key=lambda a:self.data[size][a][hw][mode][case]['p95']))
                        self.assertEqual(order,self.file['order_by_p95'][size][hw][case][mode])

    def test_without_play_reproduces_previous_run(self):
        # Values from the supplied results.json before this rerun.
        old=[(.4423602352,1.0461188220),(.6791611715,1.2095869128),(.7047241196,1.2387556072),
             (.8828647146,2.0876855504),(1.5200469392,1.9633060798),(.9944562312,1.4197964771)]
        for k,values in zip(s.KEYS,old):
            for hw in s.HARDWARE:
                for c,v in zip(('on_normal','on_bad'),values):
                    z=self.data['medium'][k][hw]['baseline'][c]
                    self.assertAlmostEqual(z['p95']-z['p95_drop_mm']['Play'],v,places=8)

    def test_lag_stability(self):
        for trial in ('double','reseed'):
            for end in ('start','stop'):
                for key in ('median','p95'):
                    v=self.file['lag_mm']['baseline'][end][key]
                    self.assertAlmostEqual(v,self.file['lag_mm'][trial][end][key],delta=.05*v)

    def test_stability(self):
        for k,r in self.data['medium'].items():
            for hw,trial in s.itertools.product(s.HARDWARE,('double','reseed')):
                for c,z in r[hw]['baseline'].items():
                    for metric in s.METRICS:
                        with self.subTest(machine=k,hardware=hw,trial=trial,case=c,metric=metric):
                            self.assertAlmostEqual(z[metric],r[hw][trial][c][metric],delta=.05*z[metric]+1e-10)

if __name__=="__main__": unittest.main(verbosity=2)
