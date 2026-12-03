"""Fixed warm anchor and delayed residual forecasts, indexed in the original catalog."""
from dataclasses import dataclass
from pathlib import Path
import sys
from time import perf_counter_ns

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"round_12/prototype"))
import panel_head as old

MODES=("base","warm_anchor","warm_two","immediate","bank","single","protected")
RESIDUAL=("warm_two","immediate","bank","protected")
GATED=("single","protected")


def _graph_bytes(value):
    """Reachable Python receipt containers and scalar objects, deduplicated by identity."""
    seen=set()
    def size(x):
        if x is None or id(x) in seen:
            return 0
        seen.add(id(x))
        total=sys.getsizeof(x)
        if isinstance(x,dict):
            return total+sum(size(k)+size(v) for k,v in x.items())
        if isinstance(x,(tuple,list)):
            return total+sum(map(size,x))
        return total
    return size(value)


@dataclass(frozen=True,slots=True)
class Panel(old.Panel):
    anchor_id: int | None
    residual_id: int | None
    served_ids: tuple | None


EXTRA=("raw_score_blocks","raw_score_valid_rows","residual_score_blocks","residual_score_valid_rows",
       "residual_bank_blocks","residual_bank_valid_rows","anchor_issue_pair_products","anchor_train_pair_products",
       "late_warm_assimilations","late_warm_assimilation_rows","warm_archive_blocks_added","warm_archive_rows_added",
       "warm_archive_label_bytes_written","warm_archive_payload_bytes_added","bank_expert_anchor_term_rows",
       "issued_anchor_term_rows","issued_residual_term_rows","mixture_issued_rows","alias_mask_tests",
       "candidate_views_rebuilt_for_late_warm_bank")


class AnchorHead(old.PanelHead):
    def __init__(self,width,mode,delay,warm_blocks,*,allowed_pairs=None):
        if mode not in MODES:
            raise ValueError("unknown anchor policy")
        super().__init__(width,"base" if mode=="base" else "immediate",delay,warm_blocks,allowed_pairs=allowed_pairs)
        self.mode=mode
        self.original_scores=self.scores
        self.residual_scores=None
        self._compact_weights=self._compact_prior=self._res_pairs=None
        self.anchor_id=None
        self.residual_ids=()
        self._history=[]
        self._arrived=[]
        self._arrived_valid=0
        self._archive_bytes=self._peak_archive_bytes=0
        self._peak_numeric=self._static_bytes
        self._peak_cut_numeric=0
        self._snapshot_bytes=0
        self._receipt_bytes=self._residual_id_bytes=0
        self._warm.update(dict.fromkeys(EXTRA,0))
        self._scored.update(dict.fromkeys(EXTRA,0))
        self._cut=dict.fromkeys((*old.WORK,*EXTRA,"archive_reread_blocks","archive_reread_rows","archive_reread_valid",
                                 "archive_reread_payload_bytes","archive_released_bytes","original_ranking_entries",
                                 "excluded_original_ids","cut_recorded_snapshot_values"),0)
        self.commission_receipt=None
        self.commission_elapsed_ns=0

    @property
    def weights(self):
        if getattr(self,"_compact_weights",None) is None:
            return None
        weights=np.zeros(self._count)
        weights[list(self.residual_ids)]=self._compact_weights
        return old._frozen(weights)

    @weights.setter
    def weights(self,value):
        # The Round 12 catalog initializer assigns None on both modes used above.
        if value is not None:
            raise ValueError("bank weights are initialized at the commissioning cut")

    def _numeric(self):
        return self._static_bytes+self._archive_bytes+self._pending_bytes+sum(a.nbytes for a in
            (self._res_pairs,self.residual_scores,self._compact_weights,self._compact_prior) if a is not None)

    def _peak_now(self):
        self._peak_numeric=max(self._peak_numeric,self._numeric())

    def _product_for(self,z,pairs):
        return z[:,pairs[:,0]]*z[:,pairs[:,1]]

    def _anchor_eta(self,q,z,anchor,w,key):
        eta=np.log(q)-np.log1p(-q)
        if anchor:
            i,j,d=self.entries[anchor]
            eta+=d*(z[:,i]*z[:,j])
            w[key]+=len(q)
        return eta

    def _fit_scores(self,q,z,y,anchor,pairs,scores,w,kind):
        mask=y>=0
        n=int(mask.sum())
        scores*=old.RETAIN
        w["score_release_blocks"]+=1
        w["score_decay_entries"]+=len(scores)
        w["score_valid_expert_rows"]+=n*len(scores)
        w[kind+"_score_blocks"]+=1
        w[kind+"_score_valid_rows"]+=n
        if not n or not len(pairs):
            return
        x=z[mask]
        eta=self._anchor_eta(q[mask],x,anchor,w,"anchor_train_pair_products")
        s=1.-2.*y[mask]
        base_loss=np.logaddexp(0.,s*eta)
        loss=np.logaddexp(0.,s[:,None]*(eta[:,None]+old.OFFSETS))
        scores+=old._totals(self._product_for(x,pairs),base_loss[:,None]-loss,0.)
        w["score_pair_products"]+=n*len(pairs)
        w["score_offset_log_losses"]+=4*n
        w["score_base_log_losses"]+=n
        w["score_projection_terms"]+=2*n*len(pairs)
        w["score_entry_additions"]+=len(scores)

    def _bank_update(self,eta,shifted,phi,y,w):
        mask=y>=0
        n=int(mask.sum())
        w["residual_bank_blocks"]+=1
        w["residual_bank_valid_rows"]+=n
        if not n:
            w["bank_empty_skips"]+=1
            return
        s=1.-2.*y[mask]
        baseline=float(np.logaddexp(0.,s*eta[mask]).sum())
        P=len(self._res_pairs)
        if P:
            loss=np.logaddexp(0.,s[:,None]*shifted[mask])
            totals=old._totals(phi[mask],loss,baseline)
            w["bank_offset_log_losses"]+=4*n
        else:
            totals=np.array([baseline])
        logw=np.log(self._compact_weights)-totals/n
        posterior=np.exp(logw-np.logaddexp.reduce(logw))
        self._compact_weights[:]=(1.-old.SHARE)*posterior+old.SHARE*self._compact_prior
        w["bank_base_log_losses"]+=n
        w["bank_valid_expert_rows"]+=n*len(totals)
        w["bank_loss_projection_terms"]+=2*n*P
        w["bank_weight_updates"]+=len(totals)
        w["bank_fixed_share_entries"]+=len(totals)

    def _assimilate(self,q,z,y,w):
        if self.mode=="bank":
            # No scored forecast preceded this warm training update. Rebuild the exact
            # retrospective experts from the originally issued q and features.
            ok=y>=0
            x,labels=z[ok],y[ok]
            eta=self._anchor_eta(q[ok],x,self.anchor_id,w,"anchor_train_pair_products")
            shifted=eta[:,None]+old.OFFSETS if len(self._res_pairs) else None
            phi=self._product_for(x,self._res_pairs) if len(self._res_pairs) else None
            w["candidate_views_rebuilt_for_late_warm_bank"]+=len(labels)*len(self.residual_ids)
            w["bank_issue_pair_products"]+=len(labels)*len(self._res_pairs)
            self._bank_update(eta,shifted,phi,labels,w)
        else:
            self._fit_scores(q,z,y,self.anchor_id,self._res_pairs,self.residual_scores,w,"residual")

    def _commission(self):
        start=perf_counter_ns()
        w=self._cut
        self.anchor_id=int(np.argmax(np.round(self.original_scores,12)))
        w["original_ranking_entries"]=self._count
        mask=np.ones(self._pcount,dtype=bool)
        if self.anchor_id:
            mask[(self.anchor_id-1)//4]=False
        legal=(0,*(4*i+1+k for i,a in enumerate(mask) if a for k in range(4)))
        self.residual_ids=legal
        self._residual_id_bytes=_graph_bytes(legal)
        w["alias_mask_tests"]=self._pcount
        w["excluded_original_ids"]=self._count-len(legal)
        if self.mode in RESIDUAL:
            self._res_pairs=self._pairs[mask]
            if self.mode=="bank":
                self._compact_prior=np.ones(len(legal))
                if len(legal)>1:
                    self._compact_prior[0]=.5
                    self._compact_prior[1:]=.5/(len(legal)-1)
                self._compact_weights=self._compact_prior.copy()
            else:
                self.residual_scores=np.zeros(len(legal))
            self._peak_now()
            self._peak_cut_numeric=self._numeric()
            for q,x,y in self._history:
                w["archive_reread_blocks"]+=1
                w["archive_reread_rows"]+=len(q)
                w["archive_reread_valid"]+=int((y>=0).sum())
                w["archive_reread_payload_bytes"]+=q.nbytes+x.nbytes+y.nbytes
                self._assimilate(q,x,y,w)
            w["archive_released_bytes"]=self._archive_bytes
            self._history.clear()
            self._archive_bytes=0
        else:
            self._peak_cut_numeric=self._numeric()
        self.incumbent_id=self.anchor_id if self.mode in ("single","warm_anchor") else 0
        winner=None
        if self.mode=="warm_two":
            self.incumbent_id=winner=legal[int(np.argmax(np.round(self.residual_scores,12)))]
            w["rank_calls"]+=1
            w["rank_entries"]+=len(legal)
        self.commission_receipt=dict(anchor_id=self.anchor_id,eligible_residual_ids=list(legal),
            arrived_warm_block_ids=list(self._arrived),pending_warm_block_ids=list(self._pending),
            arrived_warm_valid_rows=self._arrived_valid,selected_residual_id=winner,
            original_scores_at_cut=self.original_scores.tolist(),
            residual_scores_at_cut=None if self.residual_scores is None else self.residual_scores.tolist(),
            bank_weights_at_cut=None if self._compact_weights is None else self._compact_weights.tolist())
        snapshots=[self.original_scores,self.residual_scores,self._compact_weights]
        w["cut_recorded_snapshot_values"]=sum(len(s) for s in snapshots if s is not None)
        self._snapshot_bytes=8*w["cut_recorded_snapshot_values"]
        self._receipt_bytes=_graph_bytes(self.commission_receipt)
        self.commission_elapsed_ns=perf_counter_ns()-start

    def _served_ids(self,idx):
        if idx is None:
            return None
        if self.mode in RESIDUAL:
            return tuple(k for k in (self.anchor_id,idx) if k)
        return (idx,) if idx else ()

    def _complete(self,base,anchor_eta,z,idx,has_anchor):
        if not idx:
            return old._sigmoid(anchor_eta) if has_anchor else base,anchor_eta
        i,j,d=self.entries[idx]
        shifted=anchor_eta+d*(z[:,i]*z[:,j])
        return old._sigmoid(shifted),shifted

    def issue(self,block_id,base,signs):
        if (not old._integer(block_id) or block_id!=self._next_issue or self._terminal or self._next_release<=block_id-self.delay):
            raise ValueError("issue must be consecutive, nonterminal and follow its due release")
        q=np.asarray(base,dtype=float)
        z=np.asarray(signs)
        if q.ndim!=1 or z.shape!=(len(q),self.width) or np.any(~((q>0)&(q<1))) or np.any((z!=-1)&(z!=1)):
            raise ValueError("expected interior probabilities and matching signed feature rows")
        q=q.copy()
        z=z.astype(np.int8,copy=False)
        t=int(block_id)
        w=self._work(t)
        n=len(q)
        warm=t<self.warm_blocks
        if t==self.warm_blocks and self.mode!="base":
            self._commission()
        idx=0 if warm else self.incumbent_id
        nominee=score=nscore=shadow=None
        data=old._Pending(n)
        if warm or self.mode=="base":
            p=q
            if self.mode!="base":
                data.base,data.signs=q,z.copy()
        else:
            if (self.mode in GATED and self.pending_review_block is None) or self.mode=="immediate":
                single=self.mode=="single"
                table=self.original_scores if single else self.residual_scores
                ranked=np.round(table,12)
                best=int(np.argmax(ranked))
                candidate=best if single else self.residual_ids[best]
                w["rank_calls"]+=1
                w["rank_entries"]+=len(table)
                if self.mode=="immediate":
                    idx=self.incumbent_id=candidate
                else:
                    # Masking removes either no IDs or one contiguous group of four.
                    after_mask=not single and self.anchor_id and idx>4*((self.anchor_id-1)//4+1)
                    at=idx-4 if after_mask else idx
                    score=float(ranked[at])
                    if ranked[best]>score:
                        nominee=candidate
                        nscore=float(ranked[best])
                        self.pending_review_block=t
                        w["nominations"]+=1
            anchor=self.anchor_id if self.mode in RESIDUAL else 0
            eta=self._anchor_eta(q,z,anchor,w,"anchor_issue_pair_products")
            if self.mode=="bank":
                idx=None
                P=len(self._res_pairs)
                data.bank_base_logits=eta
                p=self._compact_weights[0]*(old._sigmoid(eta) if anchor else q)
                if P:
                    data.bank_logits=eta[:,None]+old.OFFSETS
                    data.products=self._product_for(z,self._res_pairs)
                    ps=old._sigmoid(data.bank_logits)
                    m=self._compact_weights[1:].reshape(-1,4)
                    plus=np.einsum("np,pk->nk",data.products>0,m,optimize=False)
                    minus=np.einsum("np,pk->nk",data.products<0,m,optimize=False)
                    p+=(plus*ps+minus*ps[:,::-1]).sum(axis=1)
                    np.clip(p,0.,1.,out=p)
                w["bank_issue_pair_products"]+=n*P
                w["bank_issue_distinct_offset_probabilities"]+=4*n*bool(P)
                w["bank_mixture_weight_terms"]+=8*n*P
                w["bank_issued_expert_rows"]+=n*len(self.residual_ids)
                w["bank_expert_anchor_term_rows"]+=n*len(self.residual_ids)*bool(anchor)
                w["issued_residual_term_rows"]+=n*4*P
                w["mixture_issued_rows"]+=n
            else:
                p,parent_eta=self._complete(q,eta,z,idx,anchor)
                if self.mode in ("single","immediate","protected"):
                    data.base,data.signs=q,z.copy()
                if nominee is not None:
                    shadow,alt_eta=self._complete(q,eta,z,nominee,anchor)
                    data.review=(idx,nominee,score,nscore,parent_eta,alt_eta)
                    old._frozen(shadow)
                    w["shadow_pair_products"]+=n*bool(nominee)
                    w["shadow_rows"]+=n
                if self.mode in RESIDUAL:
                    w["issued_residual_term_rows"]+=n*bool(idx)
                w["served_pair_products"]+=n*bool(idx)
            w["issued_anchor_term_rows"]+=n*bool(anchor or (self.mode=="warm_anchor" and idx))
        served=self._served_ids(idx) if not warm else ()
        if served is not None:
            w["served_nonempty_term_rows"]+=n*len(served)
            w["served_empty_rows"]+=n*int(not served)
        else:
            w["served_nonempty_term_rows"]+=n*((len(self.residual_ids)-1)+int(bool(self.anchor_id))*len(self.residual_ids))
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
        w["pending_rows_enqueued"]+=n
        w["pending_payload_bytes_written"]+=data.nbytes()
        self._next_issue+=1
        return Panel(t,old._frozen(p),idx,nominee,shadow,self.pending_review_block,score,nscore,
                     self.anchor_id,idx if not warm and self.mode in ("warm_two","immediate","protected") else None,served)

    def release(self,block_id,labels,*,terminal=False):
        if (not isinstance(terminal,(bool,np.bool_)) or not old._integer(block_id) or block_id!=self._next_release
                or block_id not in self._pending or (not terminal and (self._terminal or block_id!=self._next_issue-self.delay))):
            raise ValueError("release must consume the earliest pending issue at its due time or terminal settlement")
        t=int(block_id)
        data=self._pending[t]
        vals=np.asarray(labels,dtype=float)
        if vals.shape!=(data.rows,) or np.any((vals!=0)&(vals!=1)&(vals!=-1)&~np.isnan(vals)):
            raise ValueError("expected matching binary labels, with None, NaN or -1 for missing")
        ok=(vals==0)|(vals==1)
        y=np.where(ok,vals,-1).astype(np.int8)
        n=int(ok.sum())
        w=self._work(t)
        review=None
        if data.review is not None:
            review=self._finish(t,data.review,ok,1.-2.*y[ok],terminal,w)
            review.update(anchor_id=self.anchor_id,incumbent_served_ids=self._served_ids(review["incumbent_id"]),
                          nominee_served_ids=self._served_ids(review["nominee_id"]))
            self.last_review=review.copy()
            if review["installed"]:
                self.last_installation=review.copy()
        if self.mode!="base" and (self.anchor_id is None or self.mode=="single"):
            self._fit_scores(data.base,data.signs,y,0,self._pairs,self.original_scores,w,"raw")
        if self.mode!="base" and self.anchor_id is None:
            self._arrived.append(t)
            self._arrived_valid+=n
            if self.mode in RESIDUAL:
                self._history.append((data.base,data.signs,y))
                added=data.base.nbytes+data.signs.nbytes+y.nbytes
                self._archive_bytes+=added
                self._peak_archive_bytes=max(self._peak_archive_bytes,self._archive_bytes)
                w["warm_archive_blocks_added"]+=1
                w["warm_archive_rows_added"]+=len(y)
                w["warm_archive_label_bytes_written"]+=y.nbytes
                w["warm_archive_payload_bytes_added"]+=added
        elif self.anchor_id is not None and self.mode in ("immediate","protected","bank"):
            if self.mode=="bank" and t>=self.warm_blocks:
                self._bank_update(data.bank_base_logits,data.bank_logits,data.products,y,w)
            else:
                self._assimilate(data.base,data.signs,y,w)
            if t<self.warm_blocks:
                w["late_warm_assimilations"]+=1
                w["late_warm_assimilation_rows"]+=n
        if self.mode=="single" and self.anchor_id is not None and t<self.warm_blocks:
            w["late_warm_assimilations"]+=1
            w["late_warm_assimilation_rows"]+=n
        self._pending_bytes-=data.nbytes()
        del self._pending[t]
        self._next_release+=1
        self._terminal=bool(terminal)
        self._peak_now()
        w["release_blocks"]+=1
        w["released_rows"]+=data.rows
        w["valid_rows"]+=n
        w["missing_rows"]+=data.rows-n
        w["terminal_releases"]+=int(terminal)
        w["pending_rows_released"]+=data.rows
        return dict(block_id=t,row_count=data.rows,valid_count=n,terminal=bool(terminal),review=review)

    def accounting(self):
        out=super().accounting()
        out.update(mode=self.mode,anchor_id=self.anchor_id,eligible_residual_ids=list(self.residual_ids),
            state_array_bytes=self._numeric(),peak_state_array_bytes=self._peak_numeric,
            static_array_bytes=self._numeric()-self._pending_bytes-self._archive_bytes,
            original_score_entries=0 if self.original_scores is None else len(self.original_scores),
            residual_score_entries=0 if self.residual_scores is None else len(self.residual_scores),
            score_table_entries=(0 if self.original_scores is None else len(self.original_scores))+
                                (0 if self.residual_scores is None else len(self.residual_scores)),
            weight_table_entries=0 if self._compact_weights is None else len(self._compact_weights),
            archive_bytes=self._archive_bytes,peak_archive_bytes=self._peak_archive_bytes,
            peak_cut_numeric_bytes=self._peak_cut_numeric,snapshot_float_payload_bytes=self._snapshot_bytes,
            commission_receipt_metadata_bytes=self._receipt_bytes,residual_id_metadata_bytes=self._residual_id_bytes,
            cut_work=dict(self._cut),commission_receipt=self.commission_receipt)
        return out
