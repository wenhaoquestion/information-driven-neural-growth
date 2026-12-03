"""Verify the original controlled release, its dependencies and its audit receipts."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def digest(path):
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest()


def document(path):
    return json.loads(path.read_text())


def main():
    delivery = document(HERE / "delivery.json")["sha256"]
    files = {path.relative_to(ROOT).as_posix() for path in HERE.rglob("*")
             if path.is_file() and not path.name.startswith(".")
             and "__pycache__" not in path.parts and path != HERE / "delivery.json"}
    assert files == set(delivery), files.symmetric_difference(delivery)
    previous = HERE.parents[1] / "round_21/prototype/delivery.json"
    manifests = [previous, HERE / "model_lock.json", HERE / "freeze.json", HERE / "delivery.json"]
    checked = {}
    def check(path, expected):
        name=path.relative_to(ROOT).as_posix()
        if name not in checked:
            checked[name]=digest(path)
        assert checked[name]==expected, name

    for path in manifests:
        for name, expected in document(path)["sha256"].items():
            check(ROOT/name,expected)

    public = HERE.parent / "evaluation/implementation_lock.json"
    handoff = document(HERE / "evaluator_handoff.json")
    assert digest(public) == handoff["public_implementation_lock_sha256"]
    for name, expected in handoff["model_files"].items():
        assert document(public)["sha256"][name] == checked[name] == expected, name
    results=HERE/"results"
    original=digest(results/"controlled.json")
    ledger=document(HERE/"ledger_verification.json")
    schedules=document(HERE/"schedule_verification.json")
    structure=document(results/"structure_verification.json")
    for base,pins in ((ROOT,ledger["sources"]),(results,ledger["archives"]),(results,ledger["events"]),
                      (results,schedules["source_sha256"]),(HERE,structure["sources"]),(results,structure["exports"]),
                      (results,document(results/"resource_verification.json")["files"])):
        for name,expected in pins.items():
            check(base/name,expected)
    check(HERE/"check_schedules.py",schedules["checker_sha256"])
    check(HERE.parents[1]/"round_19/prototype/check_schedules.py",schedules["independent_sorter_sha256"])
    for name in ["ledger_verification.json", "reproduction.json", "results/resource_verification.json",
                 "results/structure_verification.json","results/archive_storage.json"]:
        receipt=document(HERE/name)
        assert receipt["status"]=="PASS" and receipt["controlled_sha256"]==original, name
    for name in ["schedule_verification.json", "evaluator_handoff.json", "results/decision_costs.json",
                 "package_verification.json", "timing.json", "results/gate_costs.json"]:
        assert document(HERE/name)["status"]=="PASS", name
    print(f"Verified {len(delivery)} delivered files and {len(checked)} distinct pinned files.")
    print("Round 22 delivery SHA-256", digest(HERE / "delivery.json"))


if __name__ == "__main__":
    main()
