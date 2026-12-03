"""Forecast system-wide high rental demand or learn from a completed hour."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(HERE.parent))
from bike import count,hour
from state import DemandModel


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    commands = ap.add_subparsers(dest="action",required=True)
    new = commands.add_parser("init")
    new.add_argument("--out",type=Path,required=True)
    for action in ("predict","learn"):
        cmd = commands.add_parser(action)
        cmd.add_argument("--model",type=Path,default=HERE/"washington.json")
        cmd.add_argument("--at",type=hour,required=True)
        cmd.add_argument("--working-day",choices=(0,1),type=int,required=True)
        cmd.add_argument("--previous-count",type=count)
        if action=="learn":
            cmd.add_argument("--actual-count",type=count,required=True)
            cmd.add_argument("--out",type=Path,required=True)
    args = ap.parse_args()
    if args.action=="init":
        DemandModel().save(args.out)
        print(json.dumps({"model":str(args.out),"leaves":1}))
        return
    model = DemandModel.load(args.model)
    try:
        if args.action=="predict":
            result = model.predict(args.at,bool(args.working_day),args.previous_count,explain=True)
        else:
            result = model.learn(args.at,bool(args.working_day),args.actual_count,args.previous_count)
            model.save(args.out)
            result.update(saved_model=str(args.out),leaves_after_update=len(model.tree.events)+1)
    except ValueError as exc:
        ap.error(str(exc))
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
