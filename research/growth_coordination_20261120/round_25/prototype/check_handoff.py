"""Verify that the public worker stages the same residual and native bank sources."""
import ast
import hashlib
import json
from zipfile import ZipFile

from release import HERE, ROOT, COORD, doc, sha


def main():
    field = HERE.parent / "evaluation"
    public_lock = field / "implementation_lock.json"
    public = doc(public_lock)
    public_zip = field / "execution_files.zip"
    assert sha(public_zip) == public["package_sha256"]
    frozen = doc(HERE / "freeze.json")["sha256"]
    modules = [
        HERE / "domain_head.py",
        COORD / "round_24/prototype/residual_head.py",
        COORD / "round_22/prototype/gate_head.py",
        COORD / "round_21/prototype/a_head.py",
        COORD / "round_19/prototype/tree_head.py",
    ]
    files = {}
    with ZipFile(public_zip) as package:
        for path in modules:
            name = str(path.relative_to(ROOT))
            assert name in public["runtime_modules"], name
            content_hash = hashlib.sha256(package.read(name)).hexdigest()
            assert content_hash == public["sha256"][name] == frozen[name] == sha(path), name
            files[name] = content_hash
        worker = str((field / "public_worker.py").relative_to(ROOT))
        assert worker in public["runtime_modules"]
        source = package.read(worker)
        assert hashlib.sha256(source).hexdigest() == public["sha256"][worker]
        imports = {node.module: {alias.name for alias in node.names}
                   for node in ast.walk(ast.parse(source)) if isinstance(node, ast.ImportFrom)}
        assert "DomainHead" in imports["domain_head"]
        assert {"GateHead", "ResidualHead"} <= imports["field_worker"]
    result = dict(status="PASS", shared_source_sha256=files,
                  prototype_model_lock_sha256=sha(HERE / "model_lock.json"),
                  prototype_package_sha256=sha(HERE / "shared_model.zip"),
                  public_implementation_lock_sha256=sha(public_lock),
                  public_package_sha256=sha(public_zip),
                  scope="Read-only comparison of the controlled freeze and the public worker's sealed runtime files, including its entry-point imports and the three native bank dependencies.")
    (HERE / "evaluator_handoff.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Verified shared field and controlled runtime modules", len(files))


if __name__ == "__main__":
    main()
