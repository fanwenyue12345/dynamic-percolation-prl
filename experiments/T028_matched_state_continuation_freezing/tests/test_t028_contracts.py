import hashlib, json, pathlib, shutil, subprocess, sys, tempfile, unittest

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

 def test_reduce_materializes_verified_raw_archive_in_checkout_like_copy(self):
  with tempfile.TemporaryDirectory(prefix='t028-checkout-') as tmp:
   checkout=pathlib.Path(tmp)/'repo'
   shutil.copytree(ROOT,checkout,ignore=shutil.ignore_patterns('.git','.venv','work','__pycache__'))
   task=checkout/'experiments/T028_matched_state_continuation_freezing'
   for raw_dir in (task/'data/parents_v2',task/'data/forks_v2'):
    if raw_dir.exists(): shutil.rmtree(raw_dir)
   subprocess.run([sys.executable,str(task/'run_t028.py'),'reduce','--execute-authorized-t028-reduction'],check=True,cwd=checkout)
   provenance=json.loads((task/'RAW_PACKET_PROVENANCE.json').read_text())
   for name,expected in provenance['result_artifacts'].items():
    self.assertEqual(hashlib.sha256((task/'results'/name).read_bytes()).hexdigest(),expected)
