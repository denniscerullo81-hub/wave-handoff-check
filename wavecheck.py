"""Local 16-bit PCM WAVE handoff checker; report, never edit."""
import argparse, array, hashlib, json, pathlib, sys, wave
RULES={"FORMAT":"WAVEFORMATCHECK","INTEGRITY":"WAVEINTEGRITYCHECK","AMPLITUDE":"WAVEAMPLITUDECHECK","DURATION":"WAVEDURATIONCHECK"}
def inspect(path, *, rate=48000, channels=2, min_seconds=0.1, max_seconds=2.0):
    p=pathlib.Path(path); digest=hashlib.sha256(p.read_bytes()).hexdigest()
    r={"sha256":digest,"checks":{},"findings":[],"contract":{"rate":rate,"channels":channels,"min_seconds":min_seconds,"max_seconds":max_seconds,"sample_width":2}}
    def flag(kind,code): r['findings'].append({'code':code,'rule':RULES[kind]})
    try:
        with wave.open(str(p),'rb') as w:
            n=w.getnframes(); sr=w.getframerate(); ch=w.getnchannels(); width=w.getsampwidth()
            payload=w.readframes(n)
    except (wave.Error,EOFError,OSError) as exc:
        flag('FORMAT','UNREADABLE_OR_UNSUPPORTED'); r['decision']='HOLD'; return r
    r['checks'].update(rate=sr,channels=ch,sample_width=width,declared_frames=n,actual_pcm_bytes=len(payload),expected_pcm_bytes=n*ch*width,duration=n/sr)
    if (sr,ch,width)!=(rate,channels,2): flag('FORMAT','FORMAT_MISMATCH')
    if len(payload)!=n*ch*width: flag('INTEGRITY','PAYLOAD_LENGTH_MISMATCH')
    if not min_seconds<=n/sr<=max_seconds: flag('DURATION','DURATION_OUTSIDE_CONTRACT')
    if width==2 and len(payload)%2==0:
        a=array.array('h'); a.frombytes(payload)
        if sys.byteorder!='little': a.byteswap()
        full=sum(x in (-32768,32767) for x in a); nonzero=sum(x!=0 for x in a)
        r['checks'].update(full_scale_hits=full,nonzero_samples=nonzero)
        if full: flag('AMPLITUDE','FULL_SCALE_HITS')
        if not nonzero: flag('AMPLITUDE','DIGITAL_SILENCE')
    r['decision']='HOLD' if r['findings'] else 'CONTRACT_CHECKS_PASS'
    return r

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('file');a.add_argument('--rate',type=int,default=48000);a.add_argument('--channels',type=int,default=2);a.add_argument('--min-seconds',type=float,default=.1);a.add_argument('--max-seconds',type=float,default=2)
    x=a.parse_args()
    if x.rate<=0 or x.channels<=0 or not 0<=x.min_seconds<=x.max_seconds:a.error('Invalid contract')
    print(json.dumps(inspect(x.file,rate=x.rate,channels=x.channels,min_seconds=x.min_seconds,max_seconds=x.max_seconds),indent=2))
if __name__=='__main__':main()
