"""Confirm that the isolated public adapter and the controlled run price the same binary64 head."""
import ast
from release import HERE,ROOT,doc,dump,sha

if __name__=='__main__':
    field=HERE.parent/'evaluation'
    lock=doc(field/'transform_lock.json')['sha256']
    mod=HERE/'transform.py'
    assert lock[mod.relative_to(ROOT).as_posix()]==sha(mod)
    assert doc(HERE/'model_lock.json')['sha256'][mod.relative_to(ROOT).as_posix()]==sha(mod)
    src=field/'field_transform.py'
    assert lock[src.relative_to(ROOT).as_posix()]==sha(src)
    tree=ast.parse(src.read_bytes());defs=[n for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='MODES']
    names=ast.literal_eval(defs[0].value)
    assert names=={'uniform':'uniform','casewise':'casewise','hourly_common':'common_hour','subset_common':'common_subset'}
    assert any(isinstance(n,ast.ImportFrom) and n.module=='transform' and 'issue_arm' in [a.name for a in n.names] for n in tree.body)
    dump(HERE/'evaluator_handoff.json',dict(status='PASS',shared_source_sha256=sha(mod),field_lock_sha256=sha(field/'transform_lock.json'),
          field_adapter_sha256=sha(src),field_to_prototype_arm_ids=names,prototype_lock_sha256=sha(HERE/'model_lock.json'),
          portable_zip_sha256=sha(HERE/'shared_model.zip')))
