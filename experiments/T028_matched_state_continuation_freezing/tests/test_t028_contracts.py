import json, pathlib, shutil, subprocess, tempfile, unittest

ROOT=pathlib.Path(__file__).resolve().parents[3]
TASK=ROOT/'experiments/T028_matched_state_continuation_freezing'
SOURCE=TASK/'matched_state_pilot.cpp'

class T028Contracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.work=pathlib.Path(tempfile.mkdtemp(prefix='t028-contract-'));cls.bin=cls.work/'pilot'
  subprocess.run(['g++','-std=c++11','-O2','-Wall','-Wextra','-pedantic',str(SOURCE),'-o',str(cls.bin)],check=True)
 @classmethod
 def tearDownClass(cls): shutil.rmtree(cls.work)
 def test_checkpoint_replays_and_branches_share_first_displacement(self):
  parent=self.work/'parent';parent.mkdir()
  cmd=[str(self.bin),'--phase','lock','--out',str(parent),'--run','1','--m','10','--p','0.45','--tau','50','--gamma','1','--walkers','16','--burn-in','8','--record-length','256','--seed-base','20260908']
  subprocess.run(cmd,check=True); meta=json.loads((parent/'parent.json').read_text());self.assertEqual(set(meta['selected_masks']),set(range(16)))
  checkpoint=parent/'mask_0.bin';subprocess.run([str(self.bin),'--phase','replay','--checkpoint',str(checkpoint)],check=True)
  out=self.work/'fork.json';subprocess.run([str(self.bin),'--phase','fork','--checkpoint',str(checkpoint),'--out',str(out)],check=True);fork=json.loads(out.read_text());self.assertIn('v0',fork);self.assertEqual(set(fork),{'run','mask','step','walker','v0','A','B'})
  for branch in ('A','B'): self.assertAlmostEqual(fork[branch]['S'],fork[branch]['direct_msd']-fork[branch]['instant'])
