"""Run python -m unittest -v test_prec2 from this folder after python prec2.py."""
import unittest
import json
import numpy as np
import prec2 as m

class Mechanics(unittest.TestCase):
    def test_zero_faults(self):
        for front in (False,True):
            for new in (False,True):
                p=m.Path('medium',front,new)
                b=m.Batch(p,m.build_bank(3),0,3,6,4,zero=True)
                pool=m.Pool()
                m.evaluate(b,pool,True)
                # Only bin zero occupied, including endpoint and repeat distances.
                for k,h in pool.hist.items():
                    self.assertEqual(len(h),1,k)
                for x in pool.passes.values(): np.testing.assert_equal(x,[0]*3)

    def test_geometry_and_flip(self):
        for size in m.SIZES:
            for front in (False,True):
                for new in (False,True):
                    p=m.Path(size,front,new)
                    self.assertEqual(len(p.q),145)
                    self.assertEqual(p.ends.sum(),10)
                    self.assertTrue(((p.n*p.d).sum(1)>=np.sqrt(3)/2).all())
                    for row,skin,gap in zip(p.q,p.skin,p.gap):
                        x,y,z,r,t=row
                        # Independent FK. Pivot at head X, beam -66 and lift +62.
                        # Rotate the full tip-to-skin arm, undo the hand rotation.
                        pivot=np.array([x,y-66,z+62])
                        foot=m.core.ap(m.core.turn(pivot,[0,1,0],np.degrees(t)),pivot-[0,0,62+gap])
                        recovered=m.core.ap(m.core.turn((0,0,13.5),(0,1,0),-np.degrees(r)),foot)
                        np.testing.assert_allclose(recovered,skin,atol=1e-10)
                    if new:
                        self.assertEqual(p.info['edge']['lean_deg'],50 if front else -50)
                        self.assertEqual(p.info['index_side']['lean_deg'],-50 if front else 50)
                        lo,hi=(-15,50) if front else (-50,15)
                        self.assertTrue(np.all((p.r>=lo*m.RAD)&(p.r<=hi*m.RAD)))

    def test_rail_pitch(self):
        # 0.08 difference / 80 span = .001 rad, drop 155, tip Y = -66.
        np.testing.assert_allclose(m.move(True,0,0,30,0,.08,0,0,0,0,0,0),[0,.155,-.066])

    def test_head_roll(self):
        # .068 / 68 = .001 about Y. Tip 202 down and 47.495 left of head.
        dx=-62*np.sin(50*m.RAD)
        v=m.move(True,10,dx,30,0,0,0,0,.068,0,0,0)
        np.testing.assert_allclose(v,[-.202,0,.04749475547],atol=1e-9)
        np.testing.assert_allclose(m.move(False,10,0,30,0,0,0,0,.028,0,0,0),[-.202,0,0])

    def test_pitch_and_yaw(self):
        # Separate 1 mrad rotations. Yaw moves the offset nozzle in Y too.
        np.testing.assert_allclose(m.move(True,5,-40,32,0,0,0,0,0,0,.038,0),[0,.2,-.066])
        np.testing.assert_allclose(m.move(True,5,-40,32,0,0,0,0,0,0,0,.068),[.066,-.04,0])

    def test_lean_stop(self):
        # .035 / 35 rad moves a 62 mm arm .062 mm, split at 50 degrees.
        v=m.stop_delta(50*m.RAD,.035/35)
        np.testing.assert_allclose(v,[-.0398528318,0,.0474947555],atol=1e-9)
        self.assertAlmostEqual(np.linalg.norm(v),.062)

    def test_ray_height(self):
        # 0.2 mm vertical over flat plane, 30 deg lean -> -0.2 tan(30).
        n=np.array([[0,0,1.]])
        d=np.array([[.5,0,np.sqrt(3)/2]])
        x=np.array([[1.,0,0]])
        b,=m.landing_basis(n,d,x)
        self.assertAlmostEqual(b[0,2]*.2,-.2/np.sqrt(3))
        b,=m.landing_basis(n,n,x)
        self.assertEqual(b[0,2],0)
        # Square to a 50 degree slope: vertical shift projects to -.153209 mm.
        n=np.array([[np.sin(50*m.RAD),0,np.cos(50*m.RAD)]])
        x=np.array([[n[0,2],0,-n[0,0]]])
        b,=m.landing_basis(n,n,x)
        self.assertAlmostEqual(.2*b[0,2],-.1532088886)

    def test_seating(self):
        p=m.Path('medium',False,True)
        pairs=m.moments(p,3,3)
        j=np.flatnonzero(p.line==2)[0]
        # Feed at tip +84. Weight moment .45*9.81*39=172.1655.
        self.assertAlmostEqual(pairs[3][0],172.1655)
        self.assertAlmostEqual(pairs[3][1][j],.8*(148-p.wz[j]))
        self.assertAlmostEqual(pairs[0][1][j],168+.8*(101-p.wz[j]))
        self.assertFalse(m.F.held(3,2))
        self.assertTrue(m.F.held(-3.01,2))
        np.testing.assert_allclose(m.F.contact(.03,.02,True),(.003,.02))
        np.testing.assert_allclose(m.F.contact(.03,.02,False),(.03,0))

    def test_rollers(self):
        # At front plane, +/- .01 mm along opposing 16 degree roller normals.
        np.testing.assert_allclose(m.bearing(-118,True,.01,-.01,0,0,0,0),
                                   [-.01/np.sin(16*m.RAD),0,0])
        # At rear plane .012 mm near-bearing offset extrapolates 14 mm over 12.
        np.testing.assert_allclose(m.bearing(152,True,0,0,.012,0,0,0),[-.026,0,0])

    def test_flow_and_edges(self):
        # 0.10 mean, one standard deviation late, 6 mm/s -> .21 mm.
        self.assertAlmostEqual(m.lag(.1,1,6),.21)
        self.assertAlmostEqual(m.lag(.1,0,10),.2)
        self.assertAlmostEqual(m.edge(-.2,.4,-.1),.5)
        # Endpoint-only outliers count in pooled P95 when 10 of 145 points.
        p=m.Path('medium',False,True)
        b=m.Batch(p,m.build_bank(11),0,2,6,2)
        b.pinch.fill(.1)
        b.lag_noise.fill(0)
        flow=b.flow(6,True)
        np.testing.assert_allclose(flow[:,p.ends],.12)
        np.testing.assert_equal(flow[:,~p.ends],0)
        self.assertAlmostEqual(np.percentile(flow,95),.12)

    def test_tracking(self):
        # Samples at 0.4, .5, .6, .7, .8 when time is 1.09. Mean .6.
        t=np.array([0.,1.09,1.1])
        samples=np.arange(-6,20)[None,:]/10
        np.testing.assert_allclose(m.filtered_noise(samples,t),[[-.4,.6,.7]],atol=1e-12)
        raw,res=m.smooth_drift(t,10.,1.,0.)
        self.assertAlmostEqual(raw[1],np.cos(1.09*np.pi/5))
        self.assertAlmostEqual(raw[1]-res[1],np.mean(np.cos(np.arange(4,9)*np.pi/50)))
        # 5 independent equal-weight samples reduce variance by a factor of 5.
        z=np.eye(11)
        self.assertAlmostEqual(np.sum(m.filtered_noise(z,np.array([0.]))**2),.2)

    def test_repeat_and_threshold(self):
        # A constant build offset cancels. Only second build differs by .6 mm.
        x=np.array([[3.],[3.],[1.],[1.6]])
        pool=m.Pool()
        pool.repeat('sample',[(x,x*0,x*0)],2)
        self.assertEqual(pool.summary()['repeat']['sample']['passing'],1)

class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.data=json.loads((m.HERE/'results.json').read_text())

    def test_control(self):
        for k,v in self.data['sourced']['legacy_reference_mm'].items():
            self.assertAlmostEqual(self.data['legacy_rerun_mm'][k+'_mm'],v,delta=.05*v)

    def test_coverage(self):
        for key in ('nominal','high'):
            self.assertEqual(len(self.data[key]),6)
            for scene in self.data[key].values():
                self.assertEqual(set(scene['cases']),set(m.CASES))
                for c,v in scene['cases'].items():
                    self.assertEqual(set(v),set(m.MOTION))
                    row=scene['repeat'][m.rep_key(c)]
                    self.assertEqual(len(row['per_build_mm']),200)
                    self.assertEqual(sum(x<=.5 for x in row['per_build_mm']),row['passing'])
                    self.assertEqual(row['pass_pct'],row['passing']/2)
                self.assertEqual(scene['cases']['spring'],scene['cases']['without_slow'])

    def test_convergence(self):
        for k,r in self.data['stability'].items():
            vals=r['values_base_rerun_change_pct']
            failures=[key for key,(a,b,_) in vals.items() if abs(a-b)>.05*a+1e-12]
            self.assertEqual(failures,r['failed'])
            print(k,len(failures),'unstable of',len(vals),'(all recorded in results.json)')
            with self.subTest(run=k):
                self.assertFalse([x for x in failures if not x.endswith('pass_pct')])

if __name__=='__main__': unittest.main(verbosity=2)
