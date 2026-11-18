from pathlib import Path
import unittest, tempfile, subprocess, sys, json
ROOT=Path(__file__).resolve().parents[1]
class Boundaries(unittest.TestCase):
 def run_registry(self,src,out):
  return subprocess.run([sys.executable,'-B',str(ROOT/'statement_registry.py'),'--input',str(src),'--output',str(out)],capture_output=True,timeout=60)
 def test_existing_output_is_preserved(self):
  with tempfile.TemporaryDirectory() as t:
   src=Path(t)/'input.json';src.write_text(json.dumps({'text':'An invented long statement used only for software tests.'}))
   out=Path(t)/'out';out.mkdir();sentinel=out/'sentinel';sentinel.write_text('preserve')
   self.assertNotEqual(self.run_registry(src,out).returncode,0);self.assertEqual(sentinel.read_text(),'preserve')
 def test_invalid_json_fails_without_success_report(self):
  with tempfile.TemporaryDirectory() as t:
   src=Path(t)/'input.json';src.write_text('{');out=Path(t)/'out'
   self.assertNotEqual(self.run_registry(src,out).returncode,0)
   self.assertFalse((out/'council_v10_report.json').exists())
 def test_duplicate_strings_remain_unverified(self):
  with tempfile.TemporaryDirectory() as t:
   text='An invented long statement used only for software tests.'
   src=Path(t)/'input.json';src.write_text(json.dumps({'one':text,'two':text,'short':'ignore'}));out=Path(t)/'out'
   self.assertEqual(self.run_registry(src,out).returncode,0)
   r=json.loads((out/'evidence_registry.json').read_text());self.assertEqual(len(r['claims']),1)
   self.assertEqual(r['claims'][0]['verification_status'],'UNVERIFIED');self.assertFalse(r['scientific_approval'])
if __name__=='__main__':unittest.main()
