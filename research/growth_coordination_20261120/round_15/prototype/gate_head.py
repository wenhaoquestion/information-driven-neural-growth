"""Delayed editable forecasts with separate evidence for removal and incremental addition."""
from dataclasses import dataclass, fields
from math import log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'round_14/prototype'))
import edit_head as prior

MODES=('base','warm_anchor','warm_two','immediate','mixture','mutable_one','protected_two',
       'joint','strict_joint','separate_no_fallback','separate')
SEPARATE=('separate_no_fallback','separate')
GATED=('mutable_one','protected_two','joint','strict_joint',*SEPARATE)
COMPONENTS=prior.COMPONENTS
TEN=prior.old.THRESHOLD
TWENTY=log(20.)
EXTRA=tuple(scope+'_cut_'+part for scope in ('decision','audit') for part in
            ('forecasts','rows','base_logit_rows','term_products','sigmoid_rows','pending_bytes','loss_rows'))+(
            'replacement_reviews','incremental_approvals','fallback_approvals','fallback_installs','cut_aliases')


def _thresholds(mode,action):
    if action!='replace' or mode in ('joint','protected_two','mutable_one'):
        return TEN,None,None
    return TWENTY,TEN if mode in SEPARATE else None,TWENTY if mode=='separate' else None


def gate_branch(mode,proposed_action,valid_count,gain_st,gain_sk,gain_kt):
    """Eligible state and reason, including on terminal settlement. Gains use original issue logits."""
    if mode not in GATED or proposed_action not in ('insert','delete','replace'):
        raise ValueError('expected a gated policy and a single edit')
    if not valid_count:
        return 'S','no_valid'
    joint,incremental,fallback=_thresholds(mode,proposed_action)
    if gain_st>=joint and (incremental is None or gain_kt>=incremental):
        cause='direct' if proposed_action!='replace' else 'incremental' if incremental is not None else 'joint'
        return 'T',cause
    if fallback is not None and gain_sk>=fallback:
        return 'K','fallback'
    return 'S','retain'


@dataclass(frozen=True,slots=True)
class Panel(prior.Panel):
    cut_state:tuple|None=None
    cut_probabilities:np.ndarray|None=None


PANEL_FIELDS=tuple(f.name for f in fields(prior.Panel))


def _panel(original,cut_state=None,cut_probabilities=None):
    return Panel(*(getattr(original,k) for k in PANEL_FIELDS),cut_state,cut_probabilities)


def _intersection(before,after):
    return tuple(i for i in before if i in after)


class _Gate(prior._Adaptive):
    def __init__(self,width,mode,delay,warm_blocks,*,allowed_pairs=None):
        super().__init__(width,mode,delay,warm_blocks,allowed_pairs=allowed_pairs)
        self._cut_scope='decision_cut_' if mode in SEPARATE else 'audit_cut_'
        self._warm.update(dict.fromkeys(EXTRA,0))
        self._scored.update(dict.fromkeys(EXTRA,0))

    def issue(self,block_id,base,signs):
        original=super().issue(block_id,base,signs)
        before,after=original.served_state,original.challenger_state
        if after is None:
            return _panel(original)
        shared=_intersection(before,after)
        if shared==before or shared==after:
            self._scored['cut_aliases']+=1
            return _panel(original,shared,original.probabilities if shared==before else original.shadow_probabilities)
        data=self._pending[block_id]
        eta=np.log(data.base)-np.log1p(-data.base)
        cut,logits=self._predict(data.base,data.signs,shared,eta)
        # The otherwise unused optional product buffer is counted by the inherited FIFO's nbytes().
        data.products=logits
        self._pending_bytes+=logits.nbytes
        self._peak_pending_bytes=max(self._peak_pending_bytes,self._pending_bytes)
        self._peak_now()
        rows=data.rows
        w=self._scored
        prefix=self._cut_scope
        w[prefix+'forecasts']+=1
        w[prefix+'rows']+=rows
        w[prefix+'base_logit_rows']+=rows
        w[prefix+'term_products']+=rows*len(shared)
        w[prefix+'sigmoid_rows']+=rows*int(bool(shared))
        w[prefix+'pending_bytes']+=logits.nbytes
        w['pending_payload_bytes_written']+=logits.nbytes
        return _panel(original,shared,prior.old._frozen(cut))

    def release(self,block_id,labels,*,terminal=False):
        if not prior.old._integer(block_id):
            raise ValueError('expected integer issue ID')
        data=self._pending.get(block_id)
        if data is None or data.review is None:
            return super().release(block_id,labels,terminal=terminal)
        before,after,es,et=data.review
        shared=_intersection(before,after)
        values=np.asarray(labels,dtype=float)
        # Delegate the ordinary FIFO validation, missing-label handling and four-block history append.
        # Detach just the inherited S/T decision so the new gate makes the sole installation.
        original=data.review
        data.review=None
        self._pending_bytes-=es.nbytes+et.nbytes
        try:
            rec=super().release(block_id,values,terminal=terminal)
        finally:
            if block_id in self._pending:
                data.review=original
                self._pending_bytes+=es.nbytes+et.nbytes
        mask=(values==0)|(values==1)
        sign=1.-2.*values[mask]
        def loss(eta):
            return float(np.logaddexp(0.,sign*eta[mask]).sum())
        ls,lt=loss(es),loss(et)
        lk=ls if shared==before else lt if shared==after else loss(data.products)
        st,sk,kt=ls-lt,ls-lk,lk-lt
        valid=rec['valid_count']
        proposed=prior._edit(before,after)
        action=proposed['action']
        joint,incr,fallback=_thresholds(self.edit_mode,action)
        branch,cause=gate_branch(self.edit_mode,action,valid,st,sk,kt)
        choice={'S':before,'K':shared,'T':after}[branch]
        qualified=branch!='S'
        installed=qualified and not terminal
        actual=prior._edit(before,choice)['action'] if installed else None
        if installed:
            self.state=choice
        review=dict(block_id=int(block_id),incumbent_state=before,cut_state=shared,challenger_state=after,
            incumbent_loss=ls,cut_loss=lk,challenger_loss=lt,gain=st,gain_st=st,gain_sk=sk,gain_kt=kt,
            valid_count=valid,threshold=joint,incremental_threshold=incr,fallback_threshold=fallback,
            terminal=bool(terminal),qualified=qualified,installed=installed,anchor_id=self.anchor_id,
            decision_branch=branch,cause=cause,decision_state=choice,result_state=self.state,
            installed_state=choice if installed else None,effective_issue_id=self._next_issue if installed else None,
            proposed_action=action,action=actual,added_id=proposed['added_id'],removed_id=proposed['removed_id'],
            same_pair=proposed['same_pair'])
        self.last_review=review.copy()
        self.pending_review_block=None
        w=self._scored
        w['reviews']+=1
        w['replacement_reviews']+=int(action=='replace')
        w['review_loss_rows']+=2*valid
        w[self._cut_scope+'loss_rows']+=valid*int(action=='replace')
        w['zero_valid_reviews']+=int(not valid)
        w['qualified_reviews']+=int(qualified)
        w['terminal_qualified_uninstalled']+=int(qualified and terminal)
        w['incremental_approvals']+=int(cause=='incremental')
        w['fallback_approvals']+=int(cause=='fallback')
        if installed:
            self.last_installation=review.copy()
            w['installations']+=1
            w['confirmed_'+actual+'s']+=1
            w['same_pair_changes']+=int(actual=='replace' and proposed['same_pair'])
            w['fallback_installs']+=int(cause=='fallback')
        rec['review']=review
        return rec


class GateHead(prior.EditHead):
    def __init__(self,width,mode,delay,warm_blocks,*,allowed_pairs=None):
        if mode not in MODES:
            raise ValueError('unknown gate-head mode')
        if mode not in GATED and mode!='mixture':
            super().__init__(width,mode,delay,warm_blocks,allowed_pairs=allowed_pairs)
            return
        self.mode=mode
        self._branches=None
        if mode=='mixture':
            pairs=None if allowed_pairs is None else tuple(allowed_pairs)
            self._branches={m:_Gate(width,m,delay,warm_blocks,allowed_pairs=pairs) for m in COMPONENTS}
            self._native=self._branches[COMPONENTS[0]]
            self._mix=[dict(issue_blocks=0,issued_rows=0,mixture_additions=0,mixture_multiplications=0) for _ in range(2)]
            self._peak_mixed_bytes=sum(h._numeric() for h in self._branches.values())
        else:
            self._native=_Gate(width,mode,delay,warm_blocks,allowed_pairs=allowed_pairs)

    def issue(self,block_id,base,signs):
        if self.mode in GATED:
            return self._native.issue(block_id,base,signs)
        return _panel(super().issue(block_id,base,signs))
