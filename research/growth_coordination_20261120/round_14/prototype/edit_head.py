"""Delayed one-edit search with a four-release history and canonical sparse states."""
from collections import deque
from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"round_13/prototype"))
import anchor_head as previous
old=previous.old

MODES=("base","warm_anchor","warm_two","immediate","mixture","mutable_one","protected_two","mutable_two")
ADAPTIVE=("immediate","mutable_one","protected_two","mutable_two")
COMPONENTS=("protected_two","mutable_one")
HISTORY=4


@dataclass(frozen=True,slots=True)
class Panel:
    block_id:int
    probabilities:np.ndarray
    served_state:tuple|None
    challenger_state:tuple|None
    shadow_probabilities:np.ndarray|None
    pending_review_block:int|None
    anchor_id:int|None
    ranking:dict|None=None
    immediate_edit:dict|None=None
    components:dict|None=None


def _edit(before,after):
    gone=tuple(i for i in before if i not in after)
    new=tuple(i for i in after if i not in before)
    if len(gone)>1 or len(new)>1 or not (gone or new):
        raise ValueError("expected exactly one insertion, deletion or replacement")
    return dict(action="replace" if gone and new else "delete" if gone else "insert",
                removed_id=gone[0] if gone else None,added_id=new[0] if new else None,
                same_pair=bool(gone and new and (gone[0]-1)//4==(new[0]-1)//4))


def _state(stem,entry):
    if not entry:
        return stem
    return tuple(sorted((*stem,entry)))


COUNTERS=("window_appended_blocks","window_appended_rows","window_appended_bytes","window_evicted_blocks",
          "window_evicted_rows","window_evicted_bytes","window_reread_blocks","window_reread_rows",
          "window_reread_valid_rows","window_reread_bytes","neighborhood_searches","neighborhood_states",
          "neighborhood_state_valid_rows","historical_pair_products","historical_remainder_groups",
          "historical_base_losses","historical_offset_losses","historical_contraction_terms",
          "group_candidates_computed","served_model_products","trial_model_products","immediate_edits",
          "confirmed_inserts","confirmed_deletes","confirmed_replaces","same_pair_changes")


class _Adaptive(previous.AnchorHead):
    def __init__(self,width,mode,delay,warm_blocks,*,allowed_pairs=None):
        # The frozen warm-anchor selector has no residual training buffer or scored search of its own.
        super().__init__(width,"warm_anchor",delay,warm_blocks,allowed_pairs=allowed_pairs)
        self.edit_mode=mode
        self.state=()
        self._window=deque()
        self._window_bytes=self._peak_window_bytes=0
        self._warm.update(dict.fromkeys(COUNTERS,0))
        self._scored.update(dict.fromkeys(COUNTERS,0))

    @property
    def history_block_ids(self):
        return tuple(v[0] for v in self._window)

    def _numeric(self):
        return super()._numeric()+self._window_bytes

    def _groups(self,state):
        protected=self.anchor_id if self.edit_mode=="protected_two" else 0
        capacity=1 if self.edit_mode=="mutable_one" or (self.edit_mode=="protected_two" and not protected) else 2
        if (not isinstance(state,tuple) or any(not old._integer(i) or not 0<i<self._count for i in state)
                or state!=tuple(sorted(state)) or len(state)>capacity
                or len({(i-1)//4 for i in state})!=len(state) or (protected and protected not in state)):
            raise ValueError("invalid incumbent for this policy and warm anchor")
        # A group fixes zero or one retained term; its variable term ranges over
        # empty and all other coordinate pairs. Different groups overlap only at the incumbent.
        groups=[state] if len(state)<capacity else []
        groups.extend(state[:k]+state[k+1:] for k,idx in enumerate(state) if idx!=protected)
        return sorted(set(groups))

    def _rank_state(self,state,block,w=None,diagnostic=False):
        groups=self._groups(state)
        q=np.concatenate([v[1][v[3]>=0] for v in self._window]) if self._window else np.empty(0)
        z=np.concatenate([v[2][v[3]>=0] for v in self._window]) if self._window else np.empty((0,self.width),np.int8)
        y=np.concatenate([v[3][v[3]>=0] for v in self._window]) if self._window else np.empty(0,np.int8)
        sign=1.-2.*y
        eta=np.log(q)-np.log1p(-q)
        phi=self._product_for(z,self._pairs)
        n=len(q)
        all_ids=np.arange(self._count)
        incumbent_cost=None
        best_key=None
        best_state=()
        best_cost=0.
        count=0
        output={} if diagnostic else None
        for stem in groups:
            group_eta=eta
            eligible=np.ones(self._count,dtype=bool)
            if stem:
                slot=(stem[0]-1)//4
                group_eta=eta+self.entries[stem[0]][2]*phi[:,slot]
                eligible[1+4*slot:5+4*slot]=False
            base_loss=float(np.logaddexp(0.,sign*group_eta).sum())
            if self._pcount:
                loss4=np.logaddexp(0.,sign[:,None]*(group_eta[:,None]+old.OFFSETS))
                costs=old._totals(phi,loss4,base_loss)
            else:
                costs=np.array([base_loss])
            remainder=next((idx for idx in state if idx not in stem),0)
            if incumbent_cost is None:
                incumbent_cost=float(costs[remainder])
            else:
                eligible[remainder]=False
            ids=all_ids[eligible]
            count+=len(ids)
            if not len(ids):
                continue
            if diagnostic:
                output.update((_state(stem,int(i)),float(costs[i])) for i in ids)
            rounded=np.round(costs[ids],10)
            value=float(rounded.min())
            # Within a group, eligible IDs already order their states by cardinality
            # then canonical tuple. All nonempty extensions have the same cardinality.
            chosen=int(ids[np.argmax(rounded==value)])
            candidate=_state(stem,chosen)
            key=value,len(candidate),candidate
            if best_key is None or key<best_key:
                best_key,best_state,best_cost=key,candidate,float(costs[chosen])
        if diagnostic:
            return output
        old_round=float(np.round(incumbent_cost,10))
        if w is not None:
            w["neighborhood_searches"]+=1
            w["neighborhood_states"]+=count
            w["neighborhood_state_valid_rows"]+=count*n
            w["window_reread_blocks"]+=len(self._window)
            w["window_reread_rows"]+=sum(len(v[1]) for v in self._window)
            w["window_reread_valid_rows"]+=n
            w["window_reread_bytes"]+=self._window_bytes
            w["historical_pair_products"]+=self._pcount*n
            w["historical_remainder_groups"]+=len(groups)
            w["historical_base_losses"]+=n*len(groups)
            w["historical_offset_losses"]+=4*n*len(groups)*bool(self._pcount)
            w["historical_contraction_terms"]+=2*self._pcount*n*len(groups)
            w["group_candidates_computed"]+=self._count*len(groups)
        return dict(block_id=block,history_block_ids=self.history_block_ids,history_valid_rows=n,
                    incumbent_state=state,winner_state=best_state,incumbent_loss=incumbent_cost,
                    winner_loss=best_cost,incumbent_rounded_loss=old_round,winner_rounded_loss=best_key[0],
                    neighborhood_size=count,strict=bool(best_key[0]<old_round))

    def neighborhood_losses(self,state=None):
        if self.anchor_id is None:
            raise ValueError("commission the warm anchor first")
        return self._rank_state(self.state if state is None else tuple(state),self._next_issue,diagnostic=True)

    def _predict(self,q,z,state,eta):
        if not state:
            return q,eta
        correction=np.zeros(len(q))
        for idx in state:
            i,j,d=self.entries[idx]
            correction+=d*(z[:,i]*z[:,j])
        logits=eta+correction
        return np.where(correction==0.,q,old._sigmoid(logits)),logits

    def issue(self,block_id,base,signs):
        if old._integer(block_id) and block_id<self.warm_blocks:
            original=super().issue(block_id,base,signs)
            return Panel(original.block_id,original.probabilities,(),None,None,None,None)
        if (not old._integer(block_id) or block_id!=self._next_issue or self._terminal
                or self._next_release<=block_id-self.delay):
            raise ValueError("issue must be consecutive and follow its due release")
        q=np.asarray(base,dtype=float)
        z=np.asarray(signs)
        if q.ndim!=1 or z.shape!=(len(q),self.width) or np.any(~((q>0)&(q<1))) or np.any((z!=-1)&(z!=1)):
            raise ValueError("expected interior probabilities and matching signed feature rows")
        t=int(block_id)
        n=len(q)
        q=q.copy()
        z=z.astype(np.int8,copy=True)
        if t==self.warm_blocks:
            self._commission()
            self.state=(self.anchor_id,) if self.anchor_id else ()
        w=self._scored
        ranking=immediate=challenger=shadow=None
        if self.pending_review_block is None:
            ranking=self._rank_state(self.state,t,w)
            if ranking["strict"]:
                winner=ranking["winner_state"]
                if self.edit_mode=="immediate":
                    immediate=dict(block_id=t,old_state=self.state,new_state=winner,effective_issue_id=t,
                                   **_edit(self.state,winner))
                    self.state=winner
                    w["immediate_edits"]+=1
                else:
                    challenger=winner
                    self.pending_review_block=t
                    w["nominations"]+=1
        eta=np.log(q)-np.log1p(-q)
        p,e0=self._predict(q,z,self.state,eta)
        data=old._Pending(n,base=q,signs=z)
        if challenger is not None:
            shadow,e1=self._predict(q,z,challenger,eta)
            data.review=(self.state,challenger,e0,e1)
            old._frozen(shadow)
            w["trial_model_products"]+=n*len(challenger)
            w["shadow_rows"]+=n
        self._pending[t]=data
        self._pending_bytes+=data.nbytes()
        self._peak_pending_bytes=max(self._peak_pending_bytes,self._pending_bytes)
        self._peak_pending_rows=max(self._peak_pending_rows,sum(p.rows for p in self._pending.values()))
        self._peak_pending_blocks=max(self._peak_pending_blocks,len(self._pending))
        self._peak_now()
        w["issue_blocks"]+=1
        w["issued_rows"]+=n
        w["base_probability_reads"]+=n
        w["validated_input_signs"]+=n*self.width
        w["served_model_products"]+=n*len(self.state)
        w["served_nonempty_term_rows"]+=n*len(self.state)
        w["served_empty_rows"]+=n*int(not self.state)
        w["pending_rows_enqueued"]+=n
        w["pending_payload_bytes_written"]+=data.nbytes()
        self._next_issue+=1
        return Panel(t,old._frozen(p),self.state,challenger,shadow,self.pending_review_block,
                     self.anchor_id,ranking,immediate)

    def release(self,block_id,labels,*,terminal=False):
        if (not isinstance(terminal,(bool,np.bool_)) or not old._integer(block_id) or block_id!=self._next_release
                or block_id not in self._pending or (not terminal and (self._terminal or block_id!=self._next_issue-self.delay))):
            raise ValueError("release must consume the earliest due issue")
        t=int(block_id)
        data=self._pending[t]
        vals=np.asarray(labels,dtype=float)
        if vals.shape!=(data.rows,) or np.any((vals!=0)&(vals!=1)&(vals!=-1)&~np.isnan(vals)):
            raise ValueError("expected matching binary labels, with None, NaN or -1 for missing")
        mask=(vals==0)|(vals==1)
        y=np.where(mask,vals,-1).astype(np.int8)
        valid=int(mask.sum())
        w=self._work(t)
        review=None
        if data.review is not None:
            before,after,e0,e1=data.review
            s=1.-2.*y[mask]
            l0=float(np.logaddexp(0.,s*e0[mask]).sum())
            l1=float(np.logaddexp(0.,s*e1[mask]).sum())
            gain=l0-l1
            qualifies=bool(valid and gain>=old.THRESHOLD)
            installed=qualifies and not terminal
            edit=_edit(before,after)
            review=dict(block_id=t,incumbent_state=before,challenger_state=after,incumbent_loss=l0,challenger_loss=l1,
                gain=gain,threshold=old.THRESHOLD,valid_count=valid,terminal=bool(terminal),qualified=qualifies,
                installed=installed,effective_issue_id=self._next_issue if installed else None,anchor_id=self.anchor_id,
                **edit)
            review["proposed_action"]=edit["action"]
            if not installed:
                review["action"]=None
            if installed:
                self.state=after
                w[{"insert":"confirmed_inserts","delete":"confirmed_deletes","replace":"confirmed_replaces"}[edit["action"]]]+=1
                w["same_pair_changes"]+=int(edit["same_pair"])
                self.last_installation=review.copy()
            self.last_review=review.copy()
            self.pending_review_block=None
            w["reviews"]+=1
            w["qualified_reviews"]+=int(qualifies)
            w["installations"]+=int(installed)
            w["terminal_qualified_uninstalled"]+=int(qualifies and terminal)
            w["zero_valid_reviews"]+=int(valid==0)
            w["review_loss_rows"]+=2*valid
        if self.anchor_id is None:
            self._fit_scores(data.base,data.signs,y,0,self._pairs,self.original_scores,w,"raw")
            self._arrived.append(t)
            self._arrived_valid+=valid
        if len(self._window)==HISTORY:
            _,q0,z0,y0=self._window.popleft()
            drop=q0.nbytes+z0.nbytes+y0.nbytes
            self._window_bytes-=drop
            w["window_evicted_bytes"]+=drop
            w["window_evicted_blocks"]+=1
            w["window_evicted_rows"]+=len(y0)
        self._window.append((t,data.base,data.signs,y))
        added=data.base.nbytes+data.signs.nbytes+y.nbytes
        self._window_bytes+=added
        self._peak_window_bytes=max(self._peak_window_bytes,self._window_bytes)
        w["window_appended_blocks"]+=1
        w["window_appended_rows"]+=len(y)
        w["window_appended_bytes"]+=added
        self._pending_bytes-=data.nbytes()
        del self._pending[t]
        self._next_release+=1
        self._terminal=bool(terminal)
        self._peak_now()
        w["release_blocks"]+=1
        w["released_rows"]+=data.rows
        w["valid_rows"]+=valid
        w["missing_rows"]+=data.rows-valid
        w["terminal_releases"]+=int(terminal)
        w["pending_rows_released"]+=data.rows
        return dict(block_id=t,row_count=data.rows,valid_count=valid,terminal=bool(terminal),review=review)

    def accounting(self):
        out=super().accounting()
        out.update(mode=self.edit_mode,served_state=self.state,history_block_ids=self.history_block_ids,
                   history_numeric_bytes=self._window_bytes,peak_history_numeric_bytes=self._peak_window_bytes,
                   static_array_bytes=out["static_array_bytes"]-self._window_bytes)
        return out


class EditHead:
    def __init__(self,width,mode,delay,warm_blocks,*,allowed_pairs=None):
        if mode not in MODES:
            raise ValueError("unknown edit-head mode")
        self.mode=mode
        self._branches=None
        if mode=="mixture":
            pairs=None if allowed_pairs is None else tuple(allowed_pairs)
            self._branches={m:_Adaptive(width,m,delay,warm_blocks,allowed_pairs=pairs) for m in COMPONENTS}
            self._native=self._branches[COMPONENTS[0]]
            self._mix=[dict(issue_blocks=0,issued_rows=0,mixture_additions=0,mixture_multiplications=0) for _ in range(2)]
            self._peak_mixed_bytes=sum(h._numeric() for h in self._branches.values())
        elif mode in ADAPTIVE:
            self._native=_Adaptive(width,mode,delay,warm_blocks,allowed_pairs=allowed_pairs)
        else:
            self._native=previous.AnchorHead(width,mode,delay,warm_blocks,allowed_pairs=allowed_pairs)

    def __getattr__(self,key):
        return getattr(self._native,key)

    @property
    def history_block_ids(self):
        return getattr(self._native,"history_block_ids",())

    @property
    def commission_elapsed_ns(self):
        if self._branches:
            return sum(h.commission_elapsed_ns for h in self._branches.values())
        return self._native.commission_elapsed_ns

    def _mix_peak(self):
        self._peak_mixed_bytes=max(self._peak_mixed_bytes,sum(h._numeric() for h in self._branches.values()))

    def issue(self,block_id,base,signs):
        if self._branches:
            a,b=(h.issue(block_id,base,signs) for h in self._branches.values())
            p=old._frozen(.5*(a.probabilities+b.probabilities))
            w=self._mix[int(block_id>=self._native.warm_blocks)]
            w["issue_blocks"]+=1
            w["issued_rows"]+=len(p)
            w["mixture_additions"]+=len(p)
            w["mixture_multiplications"]+=len(p)
            self._mix_peak()
            return Panel(int(block_id),p,None,None,None,None,a.anchor_id,components=dict(zip(COMPONENTS,(a,b))))
        result=self._native.issue(block_id,base,signs)
        if self.mode in ADAPTIVE:
            return result
        return Panel(result.block_id,result.probabilities,tuple(sorted(result.served_ids)),None,None,None,result.anchor_id)

    def release(self,block_id,labels,*,terminal=False):
        if self._branches:
            rec={m:h.release(block_id,labels,terminal=terminal) for m,h in self._branches.items()}
            self._mix_peak()
            return {**rec[COMPONENTS[0]],"review":None,"components":rec}
        return self._native.release(block_id,labels,terminal=terminal)

    def accounting(self):
        if not self._branches:
            return self._native.accounting()
        parts={m:h.accounting() for m,h in self._branches.items()}
        a,b=parts.values()
        out=dict(mode="mixture",anchor_id=self.anchor_id,commission_receipt=self.commission_receipt,
                 components=parts,pending_blocks=a["pending_blocks"],pending_review_block=None,
                 peak_state_array_bytes=self._peak_mixed_bytes,mixture_warm=dict(self._mix[0]),mixture_scored=dict(self._mix[1]))
        for key in ("state_array_bytes","static_array_bytes","pending_payload_bytes","history_numeric_bytes",
                    "entry_metadata_bytes","residual_id_metadata_bytes","commission_receipt_metadata_bytes",
                    "snapshot_float_payload_bytes","pending_rows"):
            out[key]=a[key]+b[key]
        for phase in ("warm","scored","cut_work"):
            out[phase]={k:a[phase][k]+b[phase][k] for k in a[phase]}
        return out
