"""Chronological bank, native calendar policies and certified-domain residuals on one visible tape."""
import argparse
from collections import Counter
from contextlib import ExitStack
import csv
import gc
import gzip
from itertools import combinations
import json
from pathlib import Path
import resource
from statistics import median
import sys
import tracemalloc
import numpy as np

HERE=Path(__file__).resolve().parent
SERIES=HERE.parents[1]
sys.path.insert(0,str(SERIES/'round_24/evaluation'))
from field_worker import (Calendar, GateHead, ReleaseTape, ResidualHead, Meter, WARM, BLOCKS, CLOCKS, STATES,
    array_sha, compressed, issue, jsonline, metadata, packed, panel, sha, stream_hash, write_json)
from worker import metadata as native_metadata
from direct_calendar import month_index
from field_domain import domain
sys.path.insert(0,str(HERE.parent/'prototype'))
from domain_head import DomainHead, audit_opening

ARMS=('domain_direct','direct','domain_staged','staged','domain_fixed_pair','fixed_pair','band','fixed_stump',
      'global','bank','guarded','unguarded','root','immediate','base','pooled','month','rolling')
RESIDUAL=ARMS[:9]
NATIVES=ARMS[10:14]
CALENDARS=ARMS[14:]
SITES={'broadway':(2015,'nb','sb',17540,17516),'fremont':(2013,'fremont_bridge_sb','fremont_bridge_nb',17516,17540)}
BANDS=tuple(combinations(range(23),2))
DOMAIN=np.array(domain(),dtype='u1')
DETERMINISTIC=('bases.csv.gz','panels.csv.gz','issues.jsonl.gz','confirmations.csv.gz','commitments.jsonl.gz','work.json')

class Tape(ReleaseTape):
    def __init__(self,stream,site):
        self.fields=SITES[site][1:3];self.rows=csv.DictReader(stream);self.next=0
        if self.rows.fieldnames!=['timestamp',*self.fields]:raise ValueError('Unexpected feedback fields')

class Grid:
    def __init__(self,site):
        start=month_index(SITES[site][0],1)
        self.blocks=[panel(start+t) for t in range(BLOCKS)]
        self.stamps=[[dt.isoformat() for dt in x.stamps] for x in self.blocks]
        self.warm=sum(map(len,self.stamps[:WARM]));self.scored=sum(map(len,self.stamps[WARM:]))
        assert (self.warm,self.scored)==SITES[site][-2:]
        rows=set(map(tuple,DOMAIN))
        for b in self.blocks:
            if not set(map(tuple,b.bits)).issubset(rows):raise ValueError('Field calendar violates the domain certificate')

def head(arm,delay):
    modes={'fixed_pair':'immediate_pair','fixed_stump':'immediate_stump','domain_fixed_pair':'immediate_pair',
           'domain_direct':'direct','domain_staged':'staged','band':'immediate_band'}
    mode=modes.get(arm,arm)
    if arm.startswith('domain_') or arm=='band':
        return DomainHead(26,mode,delay,WARM,domain=DOMAIN,band_pairs=BANDS if arm=='band' else ())
    return ResidualHead(26,mode,delay,WARM)

class Ledgers:
    def __init__(self,stack,out):
        def target(n):return stack.enter_context(compressed(out/n))
        def table(n,columns):
            writer=csv.writer(target(n),lineterminator='\n');writer.writerow(columns);return writer
        self.panels=table('panels.csv.gz',('scenario','clock','phase','block','month','issue_time','timestamp','cell',
                         *(f'p_{a}_{k}' for a in ARMS for k in STATES),*(f'm_{a}' for a in ARMS)))
        self.bases=table('bases.csv.gz',('scenario','clock','block','timestamp','q00','q10','q01','q11','m','b',*('p_bank_'+s for s in STATES)))
        self.shadows=table('confirmations.csv.gz',('clock','block','timestamp','arm','review_origin','role','m'))
        self.issues=target('issues.jsonl.gz');self.commits=target('commitments.jsonl.gz')
    def issue(self,c,t,grid,arrs,outputs,native,base,sig,audits):
        block=grid.blocks[t];stamps=grid.stamps[t];phase='warm' if t<WARM else 'scored'
        combined=np.column_stack([*(arrs[a][0] for a in ARMS),*(arrs[a][1] for a in ARMS)]).tolist()
        for stamp,cell,values in zip(stamps,block.cells,combined,strict=True):
            self.panels.writerow(('permanent',c,phase,t,stamps[0][:7],stamps[0],stamp,int(cell),*values))
        b=arrs['bank']
        values=np.column_stack((base.auxiliary,base.marginal,b[1],b[0])).tolist()
        for stamp,vals in zip(stamps,values,strict=True):self.bases.writerow(('permanent',c,t,stamp,*vals))
        for arm,v in outputs.items():
            if v.shadow_index is None:continue
            for role,vector in v.role_a_probabilities.items():
                for stamp,prob in zip(stamps,vector,strict=True):self.shadows.writerow((c,t,stamp,arm,v.review_origin,role,prob))
        jsonline(self.issues,dict(clock=c,kind='issue',block=t,month=stamps[0][:7],phase=phase,
            audit_openings=audits,arms={a:metadata(p) for a,p in outputs.items()},native={a:native_metadata(p) for a,p in native.items()}))
        jsonline(self.commits,dict(clock=c,kind='issue',block=t,rows=len(stamps),sha256=sig,
            original_m_sha256=array_sha(base.marginal,'>f8'),original_q_sha256=array_sha(base.auxiliary,'>f8'),features_sha256=array_sha(block.bits,'i1')))
    def release(self,c,t,y,terminal,cal,native,residual):
        jsonline(self.issues,dict(clock=c,kind='release',block=t,terminal=terminal,bank=dict(calendar=cal['base'],bank=native['bank']),
                 native={a:x for a,x in native.items() if a!='bank'},calendars=cal,arms=residual))
        jsonline(self.commits,dict(clock=c,kind='release',block=t,terminal=terminal,rows=len(y),known_A=int((y[:,0]>=0).sum()),
                 known_B=int((y[:,1]>=0).sum()),feedback_sha256=array_sha(y,'i1')))

def replay(site,c,source,grid,selected,ledgers=None,expected=None,trace=False):
    delay=CLOCKS[c];meter=Meter(trace)
    use_bank='bank' in selected or any(a in RESIDUAL for a in selected)
    native_names=[a for a in NATIVES if a in selected]+(['bank'] if use_bank else [])
    calendar_names=[a for a in CALENDARS if a in selected or a=='base' and native_names]
    calendars={a:meter.call('calendar','construct',Calendar,a) for a in calendar_names}
    native={a:meter.call('bank' if a=='bank' else 'native','construct',GateHead,26,a,delay,WARM) for a in native_names}
    heads={a:meter.call('residual','construct',head,a,delay) for a in selected if a in RESIDUAL}
    with gzip.open(source,'rt',newline='') as f:
        tape=Tape(f,site)
        def release(t,terminal):
            y=tape.release(t,grid.blocks[t])
            ph='terminal_release' if terminal else 'warm_release' if t<WARM else 'scored_release'
            ns={a:meter.call('bank' if a=='bank' else 'native',ph,h.release,t,y,terminal=terminal) for a,h in native.items()}
            cs={a:meter.call('calendar',ph,h.release,t,y) for a,h in calendars.items()}
            rs={a:meter.call('residual',ph,h.release,t,y,terminal=terminal) for a,h in heads.items()}
            if ledgers:ledgers.release(c,t,y,terminal,cs,ns,rs)
        for t,block in enumerate(grid.blocks):
            if t>=delay:release(t-delay,False)
            ph='warm_issue' if t<WARM else 'cut_issue' if t==WARM else 'scored_issue'
            tables={a:meter.call('calendar',ph,cal.issue,t,block) for a,cal in calendars.items()}
            base=tables.get('base')
            issued={a:meter.call('bank' if a=='bank' else 'native',ph,h.issue,t,base.auxiliary,block.bits,m=base.marginal) for a,h in native.items()}
            audits={}
            if ledgers and t>=WARM and (t-WARM)%(3+delay)==0:
                for orig,cert in [('direct','domain_direct'),('staged','domain_staged'),('fixed_pair','domain_fixed_pair')]:
                    audits[orig]=meter.call('diagnostic','audit_opening',audit_opening,heads[orig],heads[cert])
            outputs={a:meter.call('residual',ph,issue,h,t,issued['bank'],block.bits) for a,h in heads.items()}
            arrs={a:(v.probabilities,v.marginal) for a,v in tables.items()}
            arrs.update({a:(v.probabilities,v.a_probabilities) for a,v in (issued|outputs).items()})
            sig={a:stream_hash(*arrs[a]) for a in selected}
            if expected:
                for a in selected:assert sig[a]==expected['issued'][c][t][a],(site,c,t,a)
            if ledgers:ledgers.issue(c,t,grid,arrs,outputs,issued,base,sig,audits)
        for t in range(BLOCKS-delay,BLOCKS):release(t,True)
        tape.exhausted()
    work=dict(calendars={a:cal.accounting() for a,cal in calendars.items()},
              native={a:h.accounting() for a,h in native.items() if a!='bank'},
              arms={a:h.accounting() for a,h in heads.items()})
    if use_bank:work['shared_bank']=dict(calendar=work['calendars']['base'],bank=native['bank'].accounting())
    if expected:
        complete=expected['work'][c]
        for section,val in work.items():
            if section=='shared_bank':assert packed(val)==packed(complete[section])
            else:
                for a,counts in val.items():assert packed(counts)==packed(complete[section][a]),(c,section,a)
    return work,meter

def operational(site,source,out):
    grid=Grid(site);clocks={};runtime={}
    with ExitStack() as stack:
        ledgers=Ledgers(stack,out)
        for c in CLOCKS:
            clocks[c],meter=replay(site,c,source/'feedback.csv.gz',grid,ARMS,ledgers)
            runtime[c]=dict(measured_wall_ns=meter.elapsed,measured_cpu_ns=meter.cpu)
    write_json(out/'work.json',json.loads(packed(dict(site=site,clocks=clocks))))
    runtime['process_peak_rss_bytes']=int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024))
    write_json(out/'timing.json',runtime)
    write_json(out/'worker_receipt.json',dict(site=site,sha256={n:sha(out/n) for n in DETERMINISTIC}))

def prices(site,source,out,expected):
    grid=Grid(site);result={}
    for c in CLOCKS:
        records={a:dict(passes_ns=[],passes_cpu_ns=[]) for a in ARMS}
        for rep in range(4):
            for arm in ARMS[rep*4:]+ARMS[:rep*4]:
                if rep==3:gc.collect();tracemalloc.start()
                try:work,meter=replay(site,c,source/'feedback.csv.gz',grid,[arm],expected=expected,trace=rep==3)
                finally:
                    if rep==3:tracemalloc.stop()
                rec=records[arm]
                def total(table):
                    summed=Counter()
                    for phase in table.values():summed.update(phase)
                    return dict(**table,standalone=summed)
                if rep<3:
                    rec['passes_ns'].append(total(meter.elapsed));rec['passes_cpu_ns'].append(total(meter.cpu))
                else:
                    rec['trace']=dict(meter.peaks)
                    rec['medians']={comp:{phase:median(r[comp][phase] for r in rec['passes_ns']) for phase in vals}
                                    for comp,vals in rec['passes_ns'][0].items()}
                    def per(comp,stages):return median(sum(r.get(comp,{}).get(s,0) for s in stages) for r in rec['passes_ns'])/(grid.scored*1000)
                    for comp,prefix in (('standalone','median_scored'),('residual','incremental')):
                        rec[prefix+'_issue_us_per_hour']=per(comp,('cut_issue','scored_issue'))
                        rec[prefix+'_release_us_per_hour']=per(comp,('scored_release','terminal_release'))
                    cal=next(iter(work['calendars'].values()))
                    rec['calendar_peak_numeric_bytes']=cal['peak_numeric_bytes']
                    account=work.get('shared_bank',{}).get('bank',work['native'].get(arm,{}))
                    rec['head_peak_numeric_bytes']=account.get('peak_state_array_bytes',0)
                    rec['residual_peak_numeric_bytes']=work['arms'].get(arm,{}).get('peak_state_array_bytes',0)
        result[c]=records
    write_json(out/'standalone_costs.json',dict(site=site,clocks=result,scope='Three reordered measured standalone replays and one independent Python allocation trace on the original site, clock and indicated arm. Calendar and bank subcalls remain separately priced. All issue hashes and terminal accounting are checked. Input parsing, archival writes and validation are excluded from measured policy call time.'))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--site',required=True,choices=SITES);p.add_argument('--source',type=Path,required=True)
    p.add_argument('--output-dir',type=Path,required=True);p.add_argument('--expectations',type=Path);a=p.parse_args()
    try:
        if a.expectations:prices(a.site,a.source,a.output_dir,json.loads(a.expectations.read_bytes()))
        else:operational(a.site,a.source,a.output_dir)
    except ValueError as error:
        print(f'Worker failed for {a.site}: {error}',file=sys.stderr,flush=True)
        raise
