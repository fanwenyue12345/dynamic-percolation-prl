import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1]/'analyze_t027.py'; s=importlib.util.spec_from_file_location('t027',P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class T027Contracts(unittest.TestCase):
 def test_anchored_and_full_window_differ(self):
  v=[[(1,0)],[(1,0)],[(0,1)]]; old=m.H; m.H=3
  self.assertNotEqual(m.b(v,0,0),m.s(v,0,0)); m.H=old
 def test_exhaustive_partition_balance(self):
  r=(None,None,2.,0.); d={'rows':[(None,None,3,0)]*4,'by':{'E':[r],'U':[r],'R':[r,r]},'em':{'0':{'E':[3.], 'U':[1.]}},'b':2.,'S':0.,'Sb':-2.}; f={'b':0.,'S':0.,'Sb':0.}; x=m.components(d,f,('0',)); self.assertAlmostEqual(x['Delta_b'],x['T']+x['U_background']+x['R_contribution'])
