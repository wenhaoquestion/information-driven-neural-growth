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
    previous = HERE.parents[1] / "round_19/prototype/delivery.json"
    manifests = [previous, HERE / "model_lock.json", HERE / "freeze.json", HERE / "delivery.json"]
    checked = {}
    for path in manifests:
        for name, expected in document(path)["sha256"].items():
            if name not in checked:
                checked[name] = digest(ROOT / name)
            assert checked[name] == expected, name

    public = HERE.parent / "evaluation/implementation_lock.json"
    handoff = document(HERE / "evaluator_handoff.json")
    assert digest(public) == handoff["public_implementation_lock_sha256"]
    for name, expected in handoff["model_files"].items():
        assert document(public)["sha256"][name] == checked[name] == expected, name
    original = digest(HERE / "results/controlled.json")
    for name in ["ledger_verification.json", "ledger_table_verification.json", "reproduction.json",
                 "work_verification.json", "complete_parity.json", "results/resource_verification.json"]:
        receipt = document(HERE / name)
        assert receipt["status"] == "PASS" and receipt["controlled_sha256"] == original, name
    for name in ["schedule_verification.json", "results/structure_verification.json", "evaluator_handoff.json",
                 "results/mechanism_verification.json", "results/mechanism_audit.json",
                 "results/stratum_truth_verification.json", "results/mechanism_display_verification.json",
                 "results/decision_costs.json", "package_verification.json"]:
        assert document(HERE / name)["status"] == "PASS", name
    print(f"Verified {len(delivery)} delivered files and {len(checked)} distinct pinned files.")
    print("Round 20 delivery SHA-256", digest(HERE / "delivery.json"))


if __name__ == "__main__":
    main()
