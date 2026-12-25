import tempfile, pathlib, struct, unittest, wave
from wavecheck import inspect

def fixture(p,rate=48000,channels=2,width=2,frames=4800,mode='normal'):
    vals={'normal':123,'silent':0,'full':32767}
    data=struct.pack('<h',vals[mode])*frames*channels if width==2 else bytes([135])*frames*channels
    with wave.open(str(p),'wb') as w:w.setparams((channels,width,rate,0,'NONE','not compressed'));w.writeframes(data)
    return p
class Check(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.p=pathlib.Path(self.tmp.name)/'synthetic.wav'
    def tearDown(self):self.tmp.cleanup()
    def result(self,**kw):return inspect(fixture(self.p,**kw))
    def codes(self,r):return {f['code'] for f in r['findings']}
    def test_good(self):self.assertEqual(self.result()['decision'],'CONTRACT_CHECKS_PASS')
    def test_rate(self):self.assertIn('FORMAT_MISMATCH',self.codes(self.result(rate=44100)))
    def test_channels(self):self.assertIn('FORMAT_MISMATCH',self.codes(self.result(channels=1)))
    def test_width(self):self.assertIn('FORMAT_MISMATCH',self.codes(self.result(width=1)))
    def test_silence(self):self.assertIn('DIGITAL_SILENCE',self.codes(self.result(mode='silent')))
    def test_full(self):self.assertEqual(self.result(mode='full')['checks']['full_scale_hits'],9600)
    def test_duration(self):self.assertIn('DURATION_OUTSIDE_CONTRACT',self.codes(self.result(frames=100)))
    def test_truncate(self):
        fixture(self.p);self.p.write_bytes(self.p.read_bytes()[:-3]);self.assertIn('PAYLOAD_LENGTH_MISMATCH',self.codes(inspect(self.p)))
    def test_invalid(self):self.p.write_bytes(b'wrong format');self.assertIn('UNREADABLE_OR_UNSUPPORTED',self.codes(inspect(self.p)))
    def test_hash_changes(self):
        a=self.result()['sha256'];b=self.result(mode='silent')['sha256'];self.assertNotEqual(a,b)
if __name__=='__main__':unittest.main()
