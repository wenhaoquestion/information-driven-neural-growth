import json, pathlib, hashlib, os, ast, shlex, time
ROOT=pathlib.Path.cwd()
P=ROOT/"experiment_line_20261011/round4/administrative_receipt_retention_E23"
V=P.parent/"real_fair_execution_v8_candidate"
REV=ROOT/"research/continuous_20261012/reviews"
REC=P.parent/"real_fair_execution_v2/coordination/records"
TASK="RESUME08-HB17-E23-INTAKE01"
checks=[]; pins={}; observations={}
def chk(name, value, detail=None):
 checks.append({"name":name,"pass":bool(value),"detail":detail})
def read(q): return json.loads(pathlib.Path(q).read_text())
def sha(q): return hashlib.sha256(pathlib.Path(q).read_bytes()).hexdigest()
def pin(x, label):
 q=pathlib.Path(x["path"]); key=(str(q),x["sha256"])
 if key in pins:return
 if x.get("kind")=="symlink_not_followed":
  islink=q.is_symlink();chk(label+":preserved_link",islink)
  target=os.readlink(q) if islink else "";b=target.encode()
  chk(label+":link_target",target==x["link_target"]);chk(label+":link_sha256",hashlib.sha256(b).hexdigest()==x["sha256"]);chk(label+":link_bytes",len(b)==x["bytes"])
  pins[key]={"path":str(q),"sha256":x["sha256"],"bytes":len(b),"kind":"symlink_target_not_followed"};return
 exists=q.is_file() and not q.is_symlink(); chk(label+":regular",exists)
 if exists:
  b=q.read_bytes();chk(label+":sha256",hashlib.sha256(b).hexdigest()==x["sha256"])
  if "bytes" in x:chk(label+":bytes",len(b)==x["bytes"])
 pins[key]={"path":str(q),"sha256":x["sha256"],"bytes":q.stat().st_size if exists else None}
def walk(x,label):
 if isinstance(x,dict):
  if isinstance(x.get("path"),str) and isinstance(x.get("sha256"),str):pin(x,label)
  for k,v in x.items():walk(v,label+"/"+k)
 elif isinstance(x,list):
  for i,v in enumerate(x):walk(v,label+"/"+str(i))
h=read(P/"HANDOFF.json");m=read(P/"MANIFEST.json");c=read(P/"CLOSURE.json");s=read(V/"SOURCE_MANIFEST.json");l=read(P/"COMMAND_LEDGER.json")
for name,d in [("handoff",h),("closure",c),("source",s),("manifest",m)]:walk(d,name)
chk("payload_count",len(m["payloads"])==m["payload_count"]==94)
chk("payload_bytes",sum(x["bytes"] for x in m["payloads"])==m["payload_bytes"])
for x in m["preserved_fixture_symlinks"]:chk("preserved_fake_symlink",os.path.islink(x["path"]) and os.readlink(x["path"])==x["target"])
base=read(s["baseline_v7_manifest"]["path"])
for i,x in enumerate(base["files"]):pin(x,"unchanged_v7_payload/"+str(i))
for name in ["FIXTURE_RESULTS.json","review/FIXTURE_PRE_REVIEW_V1.json","review/FIXTURE_PRE_REVIEW_V2.json","review/INTERNAL_SOURCE_REVIEW.json","review/INTERNAL_REVIEW_QUALIFICATION.json","preparation/FIXTURE_PLAN_V1.json","preparation/FIXTURE_PLAN_V2.json","preparation/FIXTURE_COMMAND_V1.json","preparation/FIXTURE_COMMAND_V2.json","COMMANDS.json"]:walk(read(P/name),name)
files=s["files"]; mapping=s["source_files"]; bounds=s["source_bounds"]
chk("current_sources_123",len(files)==len(mapping)==bounds["current_source_count"]==123)
chk("source_map_exact",mapping=={x["path"]:x["sha256"] for x in files})
chk("current_source_bytes",sum(x["bytes"] for x in files)==bounds["current_source_bytes"]==2254812)
chk("max_source_bytes",max(x["bytes"] for x in files)==bounds["max_source_file_bytes"]==277194)
for k,q in s["future_documents_absent"].items():chk("future_absent/"+k,not os.path.lexists(q))
chk("future_5_combined_128",len(s["future_documents_absent"])==bounds["future_document_count"]==5 and bounds["combined_count"]==128 and len(files)+5==128)
chk("reserved_source_cap",bounds["combined_reserved_bytes"]==bounds["current_source_bytes"]+bounds["future_document_reserved_bytes"] and bounds["combined_reserved_bytes"]<=bounds["max_combined_bytes"]==16777216)
chk("map_size_cap",bounds["source_map_bytes"]==len(json.dumps(mapping,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()) and bounds["source_map_bytes"]<=65536)
changed=[]
for x in s["production_modules"]:
 a=pathlib.Path(x["baseline"]["path"]).read_bytes();b=pathlib.Path(x["current"]["path"]).read_bytes()
 chk("root_module/"+x["name"],(a==b)==x["byte_identical"])
 if a!=b:
  changed.append(x["name"])
  chk("exact_F25_to_F26/"+x["name"],(a.replace(b"R04-F25-RUNTIME-PARENTS-DELTA-REVIEW01",b"R04-F26-ADMIN-RETENTION-DELTA-REVIEW01") if x["name"]=="admission_policy.py" else a.replace(b"future F25/ENTRY",b"future F26/ENTRY"))==b)
chk("exact_2_changes",changed==["admission_policy.py","prepare_runtime_parents.py"] and len(s["production_modules"])==44)
for q in c["absence_checks"]:chk("absence/"+q,not os.path.lexists(q))
chk("live_STOP_absent",not (ROOT/"research/continuous_20261012/STOP.json").exists())
chk("historical_PHASE_unchanged",sha(REC.parent/"PHASE.json")=="c4985e0a6702f0e907ee143c4d1a21b02b93461f73328decd54260818ce79b91")
chk("zero_targets_no_admission",h["target_invocations"]==c["target_invocations"]==0 and h["execution_admission"] is False and c["target_allocation_seconds"]==0)
for name in ["retain_parent_receipts.py","preparation/receipt_fixture_v1.py","preparation/receipt_fixture_v2.py"]:ast.parse((P/name).read_text());chk("AST_parse_only/"+name,True)
cmd=read(P/"COMMANDS.json");text=(P/"PERSISTENCE_CONTRACT.md").read_text();recipe=(P/"COORDINATOR_RECIPE.js").read_text();writer=(P/"retain_parent_receipts.py").read_text();delta=read(P/"RESOURCE_DELTA_V2.json");envelope=read(V/"RESOURCE_ENVELOPE.json")
chk("final_transport_explicit",cmd["transport"]["mechanism"].startswith("one POSIX-shell-quoted payload argv") and "Frozen transport correction" in text and "sys.argv" in writer and "payload.replace" in recipe)
chk("no_stdin_actual_contract",delta["writer_upper"]["stdin_calls"]==0 and "no stdin, heredoc, pipe or temporary" in cmd["transport"]["mechanism"])
observations["superseded_text"]="COMMANDS.input and earlier PERSISTENCE_CONTRACT paragraphs still describe heredoc/stdin. Final named transport correction and COMMANDS.transport explicitly supersede them; actual recipe/writer use one JSON argv. No shell recipe run credited. F26 must review final semantics."
chk("provider_increment_once",delta["provider_calls"]["combined"]==envelope["combined_provider_calls"]==86 and delta["provider_calls"]["baseline_E22"]==85 and delta["provider_calls"]["increment"]==1 and envelope["H_module_calls"]==44 and envelope["IO_instances"]==45)
chk("declared_storage_arithmetic",delta["storage"]["combined_peak"]==delta["storage"]["pair_peak_including_partial"]+delta["storage"]["terminal_external_receipt"]==2228224 and delta["storage"]["remaining_in_E22_allowance"]==4194304-2228224)
pre1=read(P/"review/FIXTURE_PRE_REVIEW_V1.json");pre2=read(P/"review/FIXTURE_PRE_REVIEW_V2.json");fr=read(P/"FIXTURE_RESULTS.json");result=read(P/"fixtures/retention02/RESULTS.json");command=read(P/"preparation/FIXTURE_COMMAND_V2.json");provider=read(P/"receipts/FIXTURE_ACTUAL_PROVIDER_V2.json");fx=read(fr["canonical_receipt"]["path"])
chk("V1_HOLD_unexecuted",pre1["decision"]=="HOLD" and not (P/"fixtures/retention01").exists())
chk("V2_prereview_18",pre2["decision"]=="approve_only_this_fixture" and pre2["summary"]=={"passed":18,"total":18})
chk("six_actual_groups",len(result["groups"])==result["groups_passed"]==6 and all(x["pass"] is True for x in result["groups"]))
chk("fixture_exact_canonical_argv",fx["argv"]==command["argv"]==shlex.split(command["cmd"]))
chk("actual_provider_command",provider["request"]["cmd"].split(" -- ",1)[1]==command["cmd"] and provider["response"]["exit_code"]==0)
chk("fixture_return0_charge2",fx["returncode"]==0 and fx["conservative_command_charge_seconds"]==2 and fx["child_reaped"] and fx["child_cleanup_unknown"] is False)
for x in pre2["review_receipts"]:
 rr=read(x["path"]);chk("prereview_before_fixture/"+rr["id"],rr["end_unix"]<fx["start_unix"])
chk("fixture_writer_plan_pins",result["writer_sha256"]==sha(P/"retain_parent_receipts.py") and result["plan_sha256"]==sha(P/"preparation/FIXTURE_PLAN_V2.json"))
qual=read(P/"review/INTERNAL_REVIEW_QUALIFICATION.json");intr=read(P/"review/INTERNAL_SOURCE_REVIEW.json")
chk("review_qualification_not_rewrite",intr["decision"]=="needs_specific_review_attention" and qual["narrow_followup_conclusion"]=="accepted_internal_E23_source_delta_and_V2_fixture_scope" and qual["genuine_F26_review"] is False and qual["no_fixture_rerun"])
chk("review_failed_publication_preserved",all(read(x["path"])["returncode"]!=0 for x in qual["failed_review_publication_receipt"]))
walk(l,"E23_author_ledger")
walk(envelope,"resource_envelope")
receipts=[]
for q in REC.glob("*.json"):
 d=read(q)
 if d.get("task")=="R04-E23-ADMIN-RECEIPT-PERSISTENCE01":receipts.append(d)
receipts.sort(key=lambda d:d["start_unix"])
ids={x["id"] for x in receipts};expected={x["id"] for x in l["closed_commands"]}|{h["final_external_receipt"]["id"]}
chk("canonical_unique_25",len(receipts)==len(ids)==25 and ids==expected)
for d in receipts:
 chk("receipt_closed/"+d["id"],d.get("end_unix") is not None and d.get("child_reaped") is True and d.get("child_cleanup_unknown") is False)
 chk("receipt_nontraining/"+d["id"],d["phase"]=="closure" and not d["target_admission_granted_by_lease"])
for row in l["closed_commands"]:
 d=read(row["receipt"]["path"]);chk("author_ledger_exact/"+row["id"],all(row[k]==d[k] for k in ["id","returncode","start_unix","end_unix","elapsed_seconds"]) and row["charge_seconds"]==d["conservative_command_charge_seconds"])
for a,b in zip(receipts,receipts[1:]):chk("serial_receipts/"+a["id"],a["end_unix"]<=b["start_unix"])
final=read(h["final_external_receipt"]["path"])
charge=sum(x["conservative_command_charge_seconds"] for x in receipts)
chk("actual_author_budget_50_250",charge==50 and charge==l["closed_charge_seconds"]+final["conservative_command_charge_seconds"] and l["closed_charge_seconds"]==48)
chk("final_return0_reaped",final["returncode"]==0 and final["child_reaped"] and final["child_cleanup_unknown"] is False)
chk("one_fixture_canonical",sum(any("receipt_fixture_v2.py" in str(a) for a in d["argv"]) for d in receipts)==1 and not any(any("receipt_fixture_v1.py" in str(a) for a in d["argv"]) for d in receipts))
failed=[{"id":x["id"],"returncode":x["returncode"],"charge":x["conservative_command_charge_seconds"]} for x in receipts if x["returncode"]!=0]
chk("two_author_failed_commands_retained",len(failed)==l["failed_commands_count"]==2)
observations.update({"author_actual_charged":charge,"author_retired":300-charge,"author_remaining":0,"author_final_receipt":{"id":final["id"],"sha256":sha(h["final_external_receipt"]["path"]),"charge_seconds":final["conservative_command_charge_seconds"],"elapsed_seconds":final["elapsed_seconds"]},"author_actual_elapsed_sum":sum(x["elapsed_seconds"] for x in receipts),"author_failures":failed,"fixture_groups":6,"fixture_invocations":1,"fixture_charge_seconds":2,"fixture_prereview_v1_HOLD_unexecuted":True,"fixture_prereview_v2_checks":18,"current_sources":123,"future_absent":5,"source_effective_count":128,"source_map_claim_bytes":bounds["source_map_bytes"],"payloads":len(m["payloads"]),"unchanged_v7_payloads":len(base["files"]),"root_modules":44,"unchanged_root_modules":42,"final_transport":"single shell-quoted JSON argv; supersedes historic stdin prose","no_live_target":True,"intake_corrections_preserved":["v1 assumed baseline manifest.payloads, actual schema uses files; command failed KeyError before report publication.","v2 treated six explicitly typed historical fixture symlinks as regular files and assumed helper used full review task ID. v3 checks link target bytes without following links and exact informational future F25/ENTRY to F26/ENTRY replacement.","Map byte count uses frozen compact ensure_ascii=False; v1 unused ensure_ascii=True assumption corrected before completed pass."]})
report={"schema":"RESUME08-HB17-E23-independent-delivery-intake-v1","task":TASK,"generated_unix":time.time(),"decision":"PASS_SCOPED_SOURCE_FIXTURE_DELIVERY_ONLY" if all(x["pass"] for x in checks) else "REQUIRES_SPECIFIC_INTAKE_REVIEW","execution_admission":False,"genuine_F26_review":False,"checks":{"total":len(checks),"passed":sum(x["pass"] for x in checks),"failed":[x for x in checks if not x["pass"]]},"verification_rows":checks,"stable_pins":list(pins.values()),"unique_stable_pin_count":len(pins),"observations":observations,"limits":["No application import, fixture rerun, model, data or production invocation occurred during this intake.","Byte/source/receipt validation and declared arithmetic are not executable semantics or resource approval. Genuine F26 remains required.","Follow-up internal review is root-assembled from attributed reviewer message; no successfully published child replacement report is claimed.","Target remains unconsumed and all real future authority/receipt/parent/intent files absent; finite trusted host/OS limits remain."]}
(REV/"RESUME08_HB17_E23_INTAKE_DRAFT.json").write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
print(json.dumps({"checks":report["checks"],"unique_pins":len(pins),"observations":observations},ensure_ascii=False))
