from pathlib import Path
import gzip, tempfile, io,csv,sys,hashlib,json
from contextlib import ExitStack
e=Path(__file__).resolve().parent;r=e.parents[1];sys.path.insert(0,str(e))
import worker as w
data={}
for site in w.SITES:
 blocks=[w.panel(w.month_start(site)+t) for t in range(w.BLOCKS)]
 sio=io.StringIO();out=csv.writer(sio);out.writerow(('timestamp',*w.SITES[site][1:]))
 for t,block in enumerate(blocks):
  for i,st in enumerate(block.stamps):
   out.writerow((st.isoformat(), '' if i%7==1 or (t>=24 and st.day%3==0) else int((st.hour+t)%7==0),'' if t>=24 or i%11==0 else int((st.hour+st.day)%5==0)))
 with tempfile.TemporaryDirectory() as tmp:
  with ExitStack() as stack:
   led=w.Ledgers(stack,Path(tmp),'permanent')
   data[site]={}
   for c in w.CLOCKS:
    tape=w.ReleaseTape(io.StringIO(sio.getvalue()),site)
    dg,ck,cut,bank,elapsed=w.replay('permanent',c,blocks,tape,w.MODES,led)
    assert len(bank)==2871
    data[site][c]=dg
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
registered=json.loads((e/'execution_fixture.json').read_bytes())
assert data==registered['forecast_fingerprints'],data
print("Verified four artificial site/clock deployments.")
