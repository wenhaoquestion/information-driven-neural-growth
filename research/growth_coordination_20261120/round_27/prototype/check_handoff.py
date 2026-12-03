"""Authenticate the identical R27 executable in controlled and field locks."""
import ast
from release import HERE,ROOT,R26,doc,dump,sha

if __name__=='__main__':
    field=HERE.parent/'evaluation'; public=field/'implementation_lock.json';model=HERE/'model_lock.json'
    record=doc(public)['sha256']; frozen=doc(model)['sha256']; shared={}
    for p in (HERE/'allocator.py',R26/'transform.py'):
        name=p.relative_to(ROOT).as_posix(); shared[name]=sha(p)
        assert shared[name]==record[name]==frozen[name],name
    worker=field/'field_worker.py'
    assert sha(worker)==record[worker.relative_to(ROOT).as_posix()]
    ns={s.name for n in ast.walk(ast.parse(worker.read_bytes())) if isinstance(n,ast.ImportFrom) and n.module=='allocator' for s in n.names}
    assert {'allocate','menu'}<=ns and 'oracle' not in ns
    dump(HERE/'evaluator_handoff.json',dict(status='PASS',shared=shared,field_lock=sha(public),field_worker=sha(worker),
                                            model_lock=sha(model),package=sha(HERE/'shared_model.zip'),imported=sorted(ns)))
