"""Forecast demand, inspect the path, or learn from the completed hour."""
import argparse
from datetime import datetime
import json
from pathlib import Path

from features import FEATURE_NAMES, feature_bits
from model import GrowingBernoulliTree

HERE = Path(__file__).resolve().parent
TARGET = 200


def hour(value):
    try:
        stamp = datetime.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError("use a local hour such as 2013-01-02T08:00")
    if "T" not in value or stamp.tzinfo or stamp.minute or stamp.second or stamp.microsecond:
        raise argparse.ArgumentTypeError("supply a whole, timezone-naive local hour with T")
    return stamp


def count(value):
    n = int(value)
    if n < 0:
        raise argparse.ArgumentTypeError("rental count must be nonnegative")
    return n


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    new = commands.add_parser("init", help="create an untrained one-leaf bike model")
    new.add_argument("--out", required=True, type=Path)
    for action in ("predict","learn"):
        cmd = commands.add_parser(action)
        cmd.add_argument("--model", type=Path, default=HERE/"bike_tree.json")
        cmd.add_argument("--at", type=hour, required=True)
        cmd.add_argument("--working-day", type=int, choices=(0,1), required=True)
        cmd.add_argument("--previous-count", type=count, help="omit when the previous hour is missing")
        if action == "learn":
            cmd.add_argument("--actual-count", type=count, required=True)
            cmd.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "init":
        tree = GrowingBernoulliTree(len(FEATURE_NAMES))
        tree.save(args.out, {"feature_names":list(FEATURE_NAMES),"target_rentals":TARGET,
                             "last_observation":None})
        print(json.dumps({"leaves":1, "model":str(args.out)}))
        return
    tree = GrowingBernoulliTree.load(args.model)
    if (tree.n_features != len(FEATURE_NAMES) or tree.metadata.get("feature_names") != list(FEATURE_NAMES)
            or tree.metadata.get("target_rentals") != TARGET):
        parser.error("the saved model does not match this feature schema and demand target")
    last = tree.metadata.get("last_observation")
    if last and args.at <= datetime.fromisoformat(last):
        parser.error(f"the model already includes observations through {last}")
    bits = feature_bits(args.at, bool(args.working_day), args.previous_count)
    info = tree.explain(bits)
    out = {"hour": args.at.isoformat(), "event": f"at least {TARGET} system-wide rentals",
           "probability":info["probability"], "leaf_id":info["leaf"],
           "leaf_training_hours":info["observations"], "trained_through":last,
           "path":[{"predicate":FEATURE_NAMES[j],"value":bool(v)} for j,v in info["path"]],
           "leaves":tree.leaf_count}
    if args.action == "learn":
        tree.update(bits,int(args.actual_count >= TARGET))
        tree.metadata["last_observation"] = args.at.isoformat()
        tree.save(args.out)
        out.update({"observed_count":args.actual_count, "leaves_after_update":tree.leaf_count,
                    "saved_model":str(args.out)})
    print(json.dumps(out,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
