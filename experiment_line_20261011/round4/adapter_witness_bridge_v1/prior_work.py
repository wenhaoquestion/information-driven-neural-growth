"""Read-only quarantine of failed/unknown prior attempts; never evidence repair.

A sealed census is retained even when a call cannot be parsed. Unknown estimates
are not converted into zero work; no complete cohort result is returned here.
"""
from journal_reader import FrozenFiles, Rejected, parse, sha, canonical, journal_canonical, integer, need


def quarantine(root, inventory, *, max_bytes=32*1024**2):
    files=FrozenFiles(root,inventory,max_bytes=max_bytes)
    records=[];unresolved=[];known_completed=0;reserved_upper=0;names=set()
    paths=sorted(p for p in inventory if p.startswith('calls/') and p.endswith('/intent.json'))
    for path in paths:
        try:
            intent=parse(files.raw[path]);need(type(intent)is dict,'intent container');core=intent['core'];need(type(core)is dict,'core container');name=core['name']
            need(type(name) is str and name not in names,'duplicate attempt call');names.add(name)
            need(intent['core_sha256']==sha(journal_canonical(core)),'intent core hash')
            reserved=integer(core['reserved']);lower=integer(intent['completed_lower_bound'])
            need(lower<=reserved,'progress exceeds reservation')
            receipt_path=path[:-len('intent.json')]+'receipt.json'
            status='unknown';completed=0
            if intent.get('phase')=='closed' and receipt_path in files.raw:
                raw=files.raw[receipt_path];receipt=parse(raw);need(type(receipt)is dict,'receipt container')
                need(sha(raw)==intent['receipt_sha256'] and receipt['core_sha256']==intent['core_sha256'] and receipt['name']==name,'quarantine receipt binding')
                completed=integer(receipt['actual_charge']);need(lower<=completed<=reserved,'receipt bound');status='complete'
            else:
                # Lower bound remains reported evidence, never certified work.
                status='failed' if any(p.startswith(path[:-len('intent.json')]) and '/failure' in p for p in inventory) else 'unknown'
            records.append(dict(receipt_id=path,call=name,status=status,completed_proxy=completed,reserved_proxy=reserved,reported_lower_bound=lower))
            known_completed+=completed;reserved_upper+=reserved
        except (KeyError,TypeError,ValueError,OverflowError) as e:
            unresolved.append(dict(path=path,reason=type(e).__name__,all_bytes_retained_sha256=inventory[path]))
    return dict(kind='quarantined-prior-work',root=str(files.root),inventory=inventory,
                receipts=records,known_completed_proxy=known_completed,reservation_sum_upper=reserved_upper,
                unbounded_unknown=bool(unresolved) or not paths,unparsed=unresolved,
                accounting_complete=False,authority=False,scientific_acceptance=False,validated_trial_roots=[])
