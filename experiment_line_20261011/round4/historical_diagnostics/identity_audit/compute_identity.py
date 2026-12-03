"""HB01 identity audit: read archived NPZ arrays only, never forward/train/test."""
import os
for name in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[name]='1'
import hashlib,json,pathlib,sys,time
sys.dont_write_bytecode=True
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]
PROJECT=ROOT.parents[2]
CONTROL=PROJECT/'research/continuous_20261012'

def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def guard():
    assert not (CONTROL/'STOP.json').exists()
    assert json.loads((CONTROL/'CONTROL.json').read_text())['mode']=='active'
def main():
    guard();start=time.perf_counter();target=ROOT/'identity_audit/identity_audit_v2.json'
    assert not target.exists(),'Preserve completed identity evidence'
    freeze=json.loads((ROOT/'raw/freeze.json').read_text());rows=[];full_groups={};parameter_groups={};pairs=set()
    for row in freeze['cohort']:
        guard();path=pathlib.Path(row['model']);assert path.suffix=='.npz';assert sha(path)==row['model_sha256']
        with np.load(path,allow_pickle=False) as f:
            arrays={key:np.array(f[key],copy=True) for key in f.files}
        parameter_hash=hashlib.sha256(b''.join(np.ascontiguousarray(arrays['p_'+key]).tobytes() for key in ['b','c','v','w'])).hexdigest()
        assert parameter_hash==row['final_model_sha256']
        canonical=hashlib.sha256()
        for key,value in sorted(arrays.items()):
            header=json.dumps([key,value.dtype.str,list(value.shape)],separators=(',',':')).encode()
            canonical.update(len(header).to_bytes(8,'big'));canonical.update(header);canonical.update(np.ascontiguousarray(value).tobytes())
        full_hash=canonical.hexdigest();width=len(arrays['ids']);assert width==row['width']
        entry={'id':row['id'],'seed':row['seed'],'labels':row['labels'],'source_file':str(path),
               'source_file_sha256':row['model_sha256'],'parameter_sha256':parameter_hash,'full_state_sha256':full_hash,
               'width':width,'unit_ids':arrays['ids'].tolist(),'array_keys':sorted(arrays)}
        rows.append(entry);full_groups.setdefault(full_hash,[]).append(entry['id']);parameter_groups.setdefault(parameter_hash,[]).append(entry['id'])
        for index,unit_id in enumerate(arrays['ids']):pairs.add((full_hash,index,int(unit_id)))
    byid={r['id']:r for r in rows}
    full=[{'full_state_sha256':h,'checkpoint_ids':ids,'width':byid[ids[0]]['width'],
           'all_labels':sorted({label for ident in ids for label in byid[ident]['labels']}),
           'seed':byid[ids[0]]['seed']} for h,ids in sorted(full_groups.items())]
    distinct_width_sum=sum(g['width'] for g in full)
    assert len(rows)==48 and len(full)==40 and len(parameter_groups)==40
    assert sum(r['width'] for r in rows)==812 and len(pairs)==distinct_width_sum==694
    assert sum(len(r['labels']) for r in rows)==64
    expected={20112200:2,20112202:3,20112203:2,20112204:2,20112205:2,20112206:2,20112207:2}
    assert {g['seed']:len(g['checkpoint_ids']) for g in full if len(g['checkpoint_ids'])>1}==expected
    out={'schema_version':2,'reason':'Correct path uniqueness versus numerical state uniqueness without rewriting frozen evidence',
         'source_freeze_sha256':sha(ROOT/'raw/freeze.json'),'script_sha256':sha(__file__),
         'coordinator_audit_sha256':sha(CONTROL/'reviews/HB01_UNIT_UTILITY_AUDIT.md'),
         'counts':{'checkpoint_paths':len(rows),'method_labelled_records':sum(len(r['labels']) for r in rows),
                   'distinct_parameter_states':len(parameter_groups),'distinct_full_states':len(full),
                   'performed_single_unit_deletion_evaluations':sum(r['width'] for r in rows),
                   'distinct_full_state_unit_pairs':len(pairs),'duplicate_path_evaluations':812-694},
         'identity_definitions':{'parameter':'Legacy sorted b,c,v,w contiguous float parameter bytes; verified against original final_model_sha256',
              'full_state':'All saved array keys sorted; length-prefixed JSON key/dtype/shape header followed by contiguous bytes, including parameters, optimizer moments/variances/ages, IDs, birth indices, step and next_id',
              'unit_pair':'Canonical full-state hash, final tensor index, persistent unit ID'},
         'source_records':rows,'full_state_groups':full,'duplicate_full_state_groups':[g for g in full if len(g['checkpoint_ids'])>1],
         'parameter_groups':[{'parameter_sha256':h,'checkpoint_ids':ids} for h,ids in sorted(parameter_groups.items())],
         'no_forward_training_or_test_access':True,'numerical_results_and_charged_cost_unchanged':True,
         'seconds':time.perf_counter()-start}
    target.write_text(json.dumps(out,indent=2));print(json.dumps(out['counts'],indent=2))

if __name__=='__main__':main()
