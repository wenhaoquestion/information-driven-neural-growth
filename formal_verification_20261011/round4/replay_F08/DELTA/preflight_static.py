import datetime,hashlib,json,shutil
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
    return h.hexdigest()
old=B/'round4/resume_F07/replay_policy_review/DURING_REPLAY_ARTIFACT_OBSERVATION.json'
d=read(old);bindings=[]
for name,h in d['project_sources'].items():
    p=B/name;assert p.is_file() and sha(p)==h,name
    bindings.append({'path':name,'sha256':h,'bytes':p.stat().st_size,'kind':'project_source'})
for row in d['project_artifacts']:
    p=B/row['path'];assert p.is_file() and p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],row['path']
    bindings.append({**row,'kind':'prior_bound_project_object_or_trace'})
copies={x['path'] for x in bindings}
optional=[]
for row in d['project_artifacts']:
    if not row['path'].endswith('.olean'):continue
    for suffix in ['.server','.private']:
        p=B/(row['path']+suffix);optional.append({'path':str(p.relative_to(B)),'exists':p.exists()})
        if p.is_file():copies.add(str(p.relative_to(B)));bindings.append({'path':str(p.relative_to(B)),'sha256':sha(p),'bytes':p.stat().st_size,'kind':'present_optional_part'})
for name,h in [('round4/checkpoints/partial_229_1025_B3_strict1113_R04_F07_20261014/MANIFEST.json','f7809d2899a49d7eb1671a9bc009bea4f1d348ac2c6991fa90026b956ec2228f'),('round4/checkpoints/integrated_229_1025_R04_F06_20261013/MANIFEST.json','18d4c235a16ea53b5ac12451ef1edb62fdfbae08f217812b6c5410f5764273bc')]:assert sha(B/name)==h
runtime=[]
for p in [B/'toolchain/lean-4.34.1-darwin_aarch64/bin'/n for n in ['lean','lake','leanchecker']]+[B/'lean'/n for n in ['lean-toolchain','lakefile.toml','lake-manifest.json']]:
    runtime.append({'path':str(p.relative_to(B)),'sha256':sha(p),'bytes':p.stat().st_size})
planned=[{'source':n,'destination':'binary_bundle/'+n,'bytes':(B/n).stat().st_size,'allocated_bytes':(B/n).stat().st_blocks*512} for n in sorted(copies)]
forecast={'enumerated_copy_files':len(planned),'enumerated_logical_bytes':sum(x['bytes'] for x in planned),'enumerated_allocated_bytes':sum(x['allocated_bytes'] for x in planned),'metadata_manifests_and_logs_reserve_bytes':32*1024**2,'overhead_reserve_bytes':16*1024**2,'max_new_bytes':256*1024**2,'no_recursive_checkpoint_copy':True,'physical_volume_delta_certified':False}
forecast['forecast_bytes']=max(forecast['enumerated_logical_bytes'],forecast['enumerated_allocated_bytes'])+48*1024**2
assert forecast['forecast_bytes']<forecast['max_new_bytes']
record={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prior_observation_sha256':sha(old),'bindings':bindings,'runtime':runtime,'optional_parts':optional,'planned_copies':planned,'storage_forecast':forecast,'source_to_object_provenance':'Same exact source and45 object/trace hashes retained from F07 strict build and post-exit observation; runtime resolution still pending.'}
(W/'STATIC_PREFLIGHT.json').write_text(json.dumps(record,indent=2)+'\n')
# Cache inventory allows later accounting for any unexpected new or changed artifact.
cache=[]
for root in [B/'lean/.lake/build',B/'lean/.lake/packages']:
    for p in root.rglob('*'):
        if p.is_file():
            s=p.stat();cache.append({'path':str(p.relative_to(B)),'size':s.st_size,'mtime_ns':s.st_mtime_ns,'allocated_bytes':s.st_blocks*512})
(W/'CACHE_BASELINE.json').write_text(json.dumps(cache,separators=(',',':'))+'\n')
print(json.dumps({'verified_prior_artifacts':len(d['project_artifacts']),'source_files':len(d['project_sources']),'forecast':forecast,'cache_inventory_files':len(cache)}))
