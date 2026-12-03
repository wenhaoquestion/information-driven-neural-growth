"""Pool the two saved development stages; never overwrite a prior selection."""
import argparse,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
def select(stages):
    rows=[]
    for stage in stages:rows+=json.loads((ROOT/'results'/stage/'summary.json').read_text())
    result={}
    for method in sorted(set(r['method'] for r in rows)):
        scores=[]
        for lr in sorted(set(r['lr'] for r in rows)):
            group=[r['ce'] for r in rows if r['method']==method and r['lr']==lr]
            if len(group)!=2:raise ValueError('expected exactly two development seeds for each method/rate')
            scores.append((sum(group)/2,lr))
        score,lr=min(scores);result[method]={'lr':lr,'mean_development_ce':score,'grid':[{'lr':l,'mean_ce':v} for v,l in scores]}
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--stages',nargs='+',default=['development','development_low']);p.add_argument('--output');args=p.parse_args();result=select(args.stages)
    if args.output:
        with pathlib.Path(args.output).open('x') as f:json.dump(result,f,indent=2)
    else:
        expected=json.loads((ROOT/'configs/selected_learning_rates.json').read_text());assert result==expected;print('All seven pooled learning-rate selections exactly reproduced.')
