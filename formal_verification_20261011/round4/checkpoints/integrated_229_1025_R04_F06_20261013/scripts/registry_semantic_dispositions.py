"""Explicit scoped evidence dispositions; never infer child proof from closed parent."""
import json, hashlib
from pathlib import Path

def enrich(base, obligations, registry):
    claims={c['id']:c for c in registry['claims']}
    actual={d['declaration']:d for d in json.loads((base/'technical/verified_declarations.json').read_text())}
    fidelity=json.loads((base/'audit/declaration_fidelity_reviews.json').read_text())
    paper=json.loads((base/'paper_support/mappings.json').read_text())
    by_id={o['id']:o for o in obligations}
    staged_path=base/'round4/staged_declaration_joins.json'
    staged={j['id']:j for j in json.loads(staged_path.read_text())['joins']} if staged_path.exists() else {}
    direct={
      'SRC-F01-log-superunit': (['Project.LogMoment.auxiliary_nonnegative'],'scoped_component_verified','The actual auxiliary monotonicity inequality is proved; the whole original paragraph including zero extension is not marked separately complete.'),
      'SRC-HIST-main-kl-lower': (['Project.FiniteKLDistortion.scalar_hellinger','Project.LogMoment.entropy_gap_nonnegative'],'scoped_component_verified','The exact scalar lower inequality is proved on its continuous endpoint domain; no claim that the historical proof text is reproduced line for line.'),
      'SRC-HIST-main-kl-hellinger': (['Project.FiniteKLDistortion.kl_ge_hellinger'],'partial_source_statement','Only the lower KL/Hellinger comparison is established. Upper(2+logM), source dominated conversion and historical proof route remain open.'),
    }
    for o in obligations:
        c=claims.get(o['id']); parents=[claims[p] for p in o.get('parent_claim_ids',[]) if p in claims]
        closed=[p for p in parents if p['status']=='kernel_checked_faithful']
        o['lean_mapping']=[]
        o['lean_disposition']={'status':'no_direct_declaration_fidelity_join_yet','reason':'Source passage read; no declaration is credited solely from its parent theorem or equivalent conclusion.','closed_parent_context':[{'id':p['id'],'declarations':fidelity.get('complete_source_groups',{}).get(p['id'],[]),'scope':'Parent conclusion only; does not certify this source proof component.'} for p in closed]}
        if c and c['status']=='kernel_checked_faithful':
            names=fidelity.get('complete_source_groups',{}).get(c['id'],[]) or [c['lean']['declaration']]
            assert names and set(names)<=actual.keys(),c['id']
            o['lean_mapping']=names
            o['lean_disposition']={'status':'full_original_statement_verified','reason':'Direct exact original claim ID, independent complete source-group review and canonical compiler evidence; this does not close each proof paragraph.','evidence':'technical/verified_declarations.json'}
        elif o['id'] in direct:
            names,status,reason=direct[o['id']];assert set(names)<=actual.keys()
            o['lean_mapping']=names;o['lean_disposition']={'status':status,'reason':reason,'evidence':'technical/verified_declarations.json'}
        elif o['id'] in staged:
            j=staged[o['id']]
            assert all(o['source'][k]==v for k,v in j['source'].items()),o['id']
            review_path=base/j['review']
            assert hashlib.sha256(review_path.read_bytes()).hexdigest()==j['review_sha256']
            required=j['required_declarations']
            present=all(n in actual and actual[n]['compilation_status']=='passed' and actual[n]['axiom_audit']=='passed'
                and set(actual[n]['axioms'])<={'propext','Classical.choice','Quot.sound'}
                and actual[n]['source_sha256']==fidelity['modules'][actual[n]['module']]['source_sha256']
                for n in required)
            o['lean_disposition']={'status':'direct_scoped_components_verified' if present else 'independent_component_review_pending_unified_evidence',
                'reason':j['scope'], 'review':j['review'], 'review_sha256':j['review_sha256'],
                'required_declarations':required,'no_original_completion_credit':True,
                'evidence':'technical/verified_declarations.json' if present else 'Local audits are reviewed; canonical evidence has not yet integrated the entire group.'}
            if present:o['lean_mapping']=j['declarations']
        elif closed:o['lean_disposition']['status']='closed_parent_but_component_pending'
        if o['classification'] in ['scope_or_nonclaim','attribution_and_scope','document_metadata','historical_validation_report','empirical_or_computational_report','scope_and_open_questions']:
            o['lean_disposition']['status']='not_a_standalone_kernel_theorem'
            o['lean_disposition']['reason']='This annotation is provenance, empirical reporting or scope, not automatically a mathematical theorem. Any embedded consequential assertion still requires its own scoped join.'
        anchors=[]
        for item in paper['items']:
            locs=[l for l in item.get('source_locations',[]) if l['path']==o['source']['path'] and l['sha256']==o['source']['sha256'] and o['source']['line_start']<=l['line']<=o['source']['line_end']]
            if locs:anchors.append({'paper_label':item['paper_label'],'source_locations':locs,'scope':'Source anchor placement; not whole-passage proof certification.'})
        o['paper_mapping']=anchors
        o['paper_disposition']={'status':'direct_source_anchor_mapped' if anchors else 'no_direct_source_anchor_for_passage','reason':'Paper placement and source-proof verification are independent. Parent section labels do not certify this whole passage.','parent_context':[{'id':p['id'],'paper':p.get('paper',{})} for p in parents]}
        if o['id'] in direct and o['id'].startswith('SRC-HIST'):
            o['paper_disposition']['historical_argument_note']='The paper theorem may use the newer proof; a stronger-to-weaker implication is not placement or verification of the old Euclidean argument.'
    # Explicit exact/semantic duplicate relation. Retain a pending mapping if its target is a staged component.
    for o in obligations:
        target=o.get('duplicate_of') or o.get('semantic_duplicate_of')
        if target and target in by_id:
            t=by_id[target]
            o['lean_disposition']['duplicate_context']={'target':target,'target_status':t['lean_disposition']['status'],'scope':'Only the independently adjudicated duplicate passage is linked; no full-file alias or added completion count.'}
            o['paper_disposition']['duplicate_context']={'target':target,'target_status':t['paper_disposition']['status'],'scope':'Canonical target placement, not evidence that historical wording/proof is reproduced.'}
    report={'scope':'Explicit per-staged-passage Lean and paper dispositions. A closed parent does not prove its source proof fragments.','semantic_denominator_complete':False,'items':[{'id':o['id'],'source':o['source'],'lean_mapping':o['lean_mapping'],'lean_disposition':o['lean_disposition'],'paper_mapping':o['paper_mapping'],'paper_disposition':o['paper_disposition']} for o in obligations]}
    (base/'round4/staged_fidelity_dispositions.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
