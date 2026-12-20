import importlib.util
import math
import pathlib
import sys
import unittest

HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
def load(name):
 spec=importlib.util.spec_from_file_location(name,HERE/(name+'.py'));module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
project=load('projekt_trendu'); sim=load('symulacja_syntetyczna'); shadow=load('cien_offline'); many=load('wiele_cieni')

class TrendTests(unittest.TestCase):
 def test_flat_and_linear(self):
  self.assertAlmostEqual(project.slope_ols([50]*11),0)
  self.assertAlmostEqual(project.slope_ols([50+i*.1 for i in range(11)]),6)
 def test_limit_and_scale(self):
  cur={'zd_tf':51.,'zd_u':100,'zd_v':0,'zd_pred':51.}
  self.assertAlmostEqual(project.proposals([40+i for i in range(11)],cur)['trend_10_W5_limit2'],53)
  cur['zd_u']=0
  self.assertAlmostEqual(project.proposals([40+i for i in range(11)],cur)['trend_10_W5_limit2'],51)
 def test_five_minute_ramp_and_sign(self):
  cur={'zd_tf':51.,'zd_u':50,'zd_v':0,'zd_pred':51.}
  self.assertAlmostEqual(project.proposals([50+i*.1 for i in range(11)],cur)['trend_10_W5_limit2'],51.5)
  self.assertAlmostEqual(project.proposals([52-i*.1 for i in range(11)],cur)['trend_10_W5_limit2'],50.5)
 def test_many_shadows_fixed_and_bounded(self):
  row={'zd_tf':51.,'zd_u':50,'zd_v':2,'zd_pred':51.1}
  values=many.variants([40+i for i in range(11)],row)
  self.assertEqual(len(values),8)
  for key,value in values.items():
   if key.startswith('okno_'):self.assertLessEqual(abs(value-row['zd_tf']),2.)
  self.assertEqual(values['PI_zapisany'],51.1)
 def test_geometry_bounds_and_inverse(self):
  self.assertAlmostEqual(sim.servo_u(0,0),.0375)
  self.assertAlmostEqual(sim.servo_u(0,90),.3)
  self.assertAlmostEqual(sim.servo_u(81,90),sim.umax(81))
  for u in (.05,.2,.3,.5,.8,.99):
   k=min(sim.to_k(u),81);s=sim.to_s(u)
   self.assertLess(abs(sim.servo_u(k,s)-u),.02)
 def test_shadow_pi_step_sign_and_bounds(self):
  self.assertGreater(shadow.pi_step(.5,52,51),.5)
  self.assertLess(shadow.pi_step(.5,52,53),.5)
  self.assertLessEqual(shadow.pi_step(.99,55,45),sim.umax(81))
  self.assertGreaterEqual(shadow.pi_step(.04,45,60),.0375)
 def test_shadow_independent_of_future_and_skips_gaps(self):
  def point(i):
   row={'ts':1797400000+i*60,'mono':1000+i*60000,'zd_tf':50+i*.1,'zd_v':6,'zd_u':70,'zd_pred':50+i*.1,'k':40,'s':90}
   return (row,50+i*.1,True)
  a=[point(i) for i in range(14)]
  initial=shadow.calculate(a[:12])[0]
  self.assertEqual(initial,shadow.calculate(a)[0])
  a[7][0]['mono']=0
  self.assertEqual(shadow.calculate(a),[])
 def test_sim_deterministic_bounded(self):
  for variant in ('old','short'):
   r=sim.run(variant,10,35,16,1.5,0)
   self.assertTrue(0<=r['moves']<=132)
   self.assertTrue(all(math.isfinite(v) for v in r.values()))
   self.assertLess(r['min'],r['max'])
   self.assertEqual(r,sim.run(variant,10,35,16,1.5,0))

if __name__=='__main__':unittest.main()
