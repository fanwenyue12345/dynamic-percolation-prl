import math, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from analyze import green_kubo_msd, pred, fit

class T021ConventionTests(unittest.TestCase):
 def test_fixed_lag_zero_boundary(self): self.assertEqual(pred([.4]*257,.7,1.,1.)[0],.7)
 def test_parity_fit_partition(self):
  f=[1.]+[math.exp(-k/30) for k in range(1,257)];d=[1.]+[math.exp(-(2 if k%2 else 4)*k/100)*f[k] for k in range(1,257)]
  self.assertAlmostEqual(fit(f,d,1),2.,places=6);self.assertAlmostEqual(fit(f,d,0),4.,places=6)
 def test_finite_discrete_green_kubo(self): self.assertEqual(green_kubo_msd([1.,-1.,1.]),[0.,1.,0.])
if __name__=='__main__':unittest.main(verbosity=2)
