"""Build local proof bundles and demonstrate independent deterministic checks."""
import json,subprocess,pathlib,tempfile,hashlib,sys
from wavecheck import inspect,RULES
from test_wavecheck import fixture
ROOT=pathlib.Path(__file__).parent.resolve()
CLI=ROOT/'node_modules/@knolo/cli/bin/knolo.mjs'
BOX=ROOT/'node_modules/@knolo/box/bin/knolo-box.mjs'
MCP=ROOT/'node_modules/@knolo/mcp/bin/knolo-mcp.mjs'
E=ROOT/'evidence'
RULEPATH={'FORMAT':'wave-format','INTEGRITY':'wave-integrity','AMPLITUDE':'wave-amplitude','DURATION':'wave-duration'}
def run(tool,*args,ok=True,env=None):
    p=subprocess.run(['node',str(tool),*map(str,args)],capture_output=True,text=True,env=env,timeout=30)
    if ok and p.returncode:raise RuntimeError(p.stderr+'\n'+p.stdout)
    return p

def main():
    with tempfile.TemporaryDirectory(prefix='wave-handoff-') as td:
        t=pathlib.Path(td);(t/'audit').mkdir(); config=t/'mcp.json'; out=t/'bundles';out.mkdir()
        pins=json.loads((E/'pins.json').read_text())['scopes']['skills']; image=E/'skills.v5'
        assert hashlib.sha256(image.read_bytes()).hexdigest()==pins['sha256']
        run(CLI,'verify',image)
        run(CLI,'mount','add','sha256:'+pins['sha256'],'--path',image,'--policy',E/'policy.json','--config',config,'--id','skills','--agent','wavereceiver','--audit-dir',t/'audit')
        p=subprocess.Popen(['node',str(MCP),'--config',str(config)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        def send(a):p.stdin.write(json.dumps({'jsonrpc':'2.0',**a})+'\n');p.stdin.flush()
        def call(i,m,params=None):
            send(dict(id=i,method=m,params=params or {}))
            while True:
                l=p.stdout.readline()
                if not l:raise RuntimeError('MCP EOF')
                x=json.loads(l)
                if x.get('id')==i:
                    if 'error' in x:raise RuntimeError(str(x))
                    return x['result']
        results={}
        try:
            call(1,'initialize',dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='wavecheck',version='0.1.0')))
            send(dict(method='notifications/initialized'))
            for i,(category,query) in enumerate(RULES.items(),2):
                r=call(i,'tools/call',dict(name='knolo_search',arguments=dict(query=query.lower(),imageIds=['skills'],limit=1)))['structuredContent']
                assert len(r['hits'])==1
                hit=r['hits'][0];assert f'skills/{RULEPATH[category]}/SKILL.md' in hit['excerpt'] and query in hit['excerpt'] and hit['stateRoot']==pins['stateRoot']
                rid=r['receipts'][0]['receiptId'];assert rid==hit['receiptId']
                bundle=out/f'{category.lower()}.receipt.json'
                run(CLI,'receipt','export',rid,'--config',config,'--out',bundle,'--redact')
                verify=json.loads(run(CLI,'receipt','verify',bundle,'--pack',image).stdout)
                cite=json.loads(run(CLI,'receipt','cite',bundle,'--pack',image).stdout)
                assert verify['ok'] and verify['stateRoot']==pins['stateRoot'] and verify['byteSha256']==pins['sha256'] and verify['redactedCaller']
                results[category]={'query':query,'object_id':hit['objectId'],'receipt_id':rid,'verify':verify,'cite':cite,'source':f'skills/{RULEPATH[category]}/SKILL.md'}
                if '--write' in sys.argv:(E/bundle.name).write_bytes(bundle.read_bytes())
        finally:p.terminate();p.wait(timeout=5)
        # independently check synthetic non-musical fixtures
        demos={}
        for name,kwargs in [('clean',{}),('wrong_rate',{'rate':44100}),('silent',{'mode':'silent'}),('full_scale',{'mode':'full'}),('too_short',{'frames':100})]:
            f=t/(name+'.wav');fixture(f,**kwargs);r=inspect(f)
            for finding in r['findings']:
                matches=[v for v in results.values() if v['query']==finding['rule']];assert len(matches)==1;finding['rule_receipt']=matches[0]['receipt_id']
            demos[name]=r
        assert demos['clean']['decision']=='CONTRACT_CHECKS_PASS'
        assert all(demos[n]['decision']=='HOLD' for n in demos if n!='clean')
        corrupt=t/'corrupt.v5';b=bytearray(image.read_bytes());b[-1]^=1;corrupt.write_bytes(b)
        assert run(CLI,'receipt','verify',out/'format.receipt.json','--pack',corrupt,ok=False).returncode!=0
        report={'pin':pins,'rule_retrieval':results,'synthetic_demos':demos,'tampered_image_rejected':True,'note':'Receipt verifies retrieval integrity only. The checker independently evaluates file metadata and PCM samples.'}
        if '--write' in sys.argv:(E/'replay-report.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps({'ok':True,'verified_receipts':len(results),'synthetic_demos':len(demos),'tampered_image_rejected':True,'sha256':pins['sha256'],'stateRoot':pins['stateRoot']},indent=2))
if __name__=='__main__':main()
