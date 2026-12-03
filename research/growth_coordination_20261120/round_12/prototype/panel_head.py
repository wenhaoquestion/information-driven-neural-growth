"""Single-clock issue/release policies for delayed binary-outcome panels."""
from dataclasses import dataclass
from itertools import combinations
import math
from numbers import Integral
import sys

import numpy as np


MODES = ("base", "warm_fixed", "immediate", "bank", "permanent", "replaceable")
SEARCH = ("permanent", "replaceable")
OFFSETS = np.array([-1., -.5, .5, 1.])
RETAIN = 2. ** (-.25)
THRESHOLD = math.log(10.)
SHARE = .05


def _integer(x):
    return isinstance(x, Integral) and not isinstance(x, (bool, np.bool_))


def _frozen(a):
    a.setflags(write=False)
    return a


def _sigmoid(eta):
    e = np.exp(-np.abs(eta))
    return np.where(eta >= 0, 1./(1.+e), e/(1.+e))


def _totals(products, plus, base):
    """Sum each candidate's row quantity using its positive and negative signed-product values.

    Opposite offsets share an even component. Two antisymmetric coordinates suffice for all four.
    """
    even = .5 * (plus[:, :2] + plus[:, 3:1:-1]).sum(axis=0)
    odd = .5 * (plus[:, :2] - plus[:, 3:1:-1])
    projected = np.einsum("np,nk->pk", products, odd, optimize=False)
    totals = np.empty((products.shape[1], 4))
    totals[:, :2] = even + projected
    totals[:, 3:1:-1] = even - projected
    return np.concatenate(([base], totals.ravel()))


@dataclass(frozen=True, slots=True)
class Panel:
    block_id: int
    probabilities: np.ndarray
    incumbent_id: int | None
    nominee_id: int | None
    shadow_probabilities: np.ndarray | None
    pending_review_block: int | None
    incumbent_score: float | None
    nominee_score: float | None


@dataclass(slots=True)
class _Pending:
    rows: int
    base: np.ndarray | None = None
    signs: np.ndarray | None = None
    products: np.ndarray | None = None
    bank_logits: np.ndarray | None = None
    bank_base_logits: np.ndarray | None = None
    review: tuple | None = None

    def nbytes(self):
        arrays = [self.base, self.signs, self.products, self.bank_logits, self.bank_base_logits]
        if self.review is not None:
            arrays.extend(self.review[-2:])
        return sum(x.nbytes for x in arrays if x is not None)


WORK = (
    "issue_blocks","issued_rows","release_blocks","released_rows","valid_rows","missing_rows",
    "terminal_releases","validated_input_signs","base_probability_reads","served_empty_rows",
    "served_pair_products","served_nonempty_term_rows","shadow_pair_products","shadow_rows",
    "score_release_blocks","score_decay_entries","score_valid_expert_rows","score_pair_products",
    "score_offset_log_losses","score_base_log_losses","score_projection_terms","score_entry_additions",
    "rank_calls","rank_entries","nominations","reviews","qualified_reviews","installations","fills","swaps",
    "deletions","terminal_qualified_uninstalled","zero_valid_reviews","warm_choice_freezes",
    "bank_issued_expert_rows","bank_issue_pair_products","bank_issue_distinct_offset_probabilities",
    "bank_mixture_weight_terms","bank_weight_updates","bank_fixed_share_entries","bank_valid_expert_rows",
    "bank_offset_log_losses","bank_base_log_losses","bank_loss_projection_terms","bank_empty_skips",
    "pending_rows_enqueued","pending_rows_released","pending_payload_bytes_written","review_loss_rows",
)


class PanelHead:
    def __init__(self, width, mode, delay, warm_blocks, *, allowed_pairs=None):
        if not _integer(width) or width < 2 or mode not in MODES:
            raise ValueError("expected integer width >=2 and a registered panel mode")
        if not _integer(delay) or delay not in (1,2) or not _integer(warm_blocks) or warm_blocks < 0:
            raise ValueError("expected delay one or two and a nonnegative warm block count")
        self.width, self.mode, self.delay, self.warm_blocks = int(width),mode,int(delay),int(warm_blocks)
        seq = combinations(range(width),2) if allowed_pairs is None else allowed_pairs
        pairs = []
        for p in seq:
            i,j = p
            if (not _integer(i) or not _integer(j) or not 0<=i<j<width
                    or (pairs and (i,j)<=pairs[-1])):
                raise ValueError("expected distinct lexicographic pairs with 0 <= i < j < width")
            pairs.append((int(i),int(j)))
        self.entries = (None, *((i,j,float(d)) for i,j in pairs for d in OFFSETS))
        # Account for the actual ID lookup catalog separately from numerical arrays. Endpoint
        # integer objects can be shared across entries, including objects interned by Python.
        objects = {id(self.entries):self.entries}
        for entry in self.entries[1:]:
            objects[id(entry)] = entry
            for value in entry:
                objects[id(value)] = value
        self._metadata_bytes = sum(sys.getsizeof(obj) for obj in objects.values())
        self._pairs = (_frozen(np.asarray(pairs,dtype=np.intp).reshape(-1,2)) if mode!="base" else None)
        self._pcount, self._count = len(pairs), len(self.entries)
        self.scores = np.zeros(self._count) if mode in ("warm_fixed","immediate",*SEARCH) else None
        self.prior = self.weights = None
        if mode=="bank":
            self.prior = np.ones(self._count)
            if len(pairs):
                self.prior[0] = .5
                self.prior[1:] = .5/(self._count-1)
            self.prior = _frozen(self.prior)
            self.weights = self.prior.copy()
        self.incumbent_id = None if mode=="bank" else 0
        self.pending_review_block = None
        self.last_review = self.last_installation = None
        self._fixed = self._stopped = self._terminal = False
        self._next_issue = self._next_release = 0
        self._pending = {}
        self._warm = dict.fromkeys(WORK,0)
        self._scored = dict.fromkeys(WORK,0)
        self._static_bytes = sum(a.nbytes for a in (self._pairs,self.scores,self.weights,self.prior) if a is not None)
        self._pending_bytes = self._peak_pending_bytes = self._peak_pending_rows = self._peak_pending_blocks = 0

    def _work(self, block):
        return self._warm if block<self.warm_blocks else self._scored

    def _score_live(self):
        return self.scores is not None and not self._fixed and not self._stopped

    def _rank(self, w):
        w["rank_calls"] += 1
        w["rank_entries"] += self._count
        return np.round(self.scores, 12)

    def _product(self, z):
        return z[:,self._pairs[:,0]] * z[:,self._pairs[:,1]]

    def _one(self, idx, base, eta, z):
        if idx==0:
            return base, eta
        i,j,d = self.entries[idx]
        shifted = eta + d*(z[:,i]*z[:,j])
        return _sigmoid(shifted), shifted

    def issue(self, block_id, base, signs):
        if (not _integer(block_id) or block_id!=self._next_issue or self._terminal
                or self._next_release<=block_id-self.delay):
            raise ValueError("issue must be consecutive, nonterminal, and follow its due release")
        b = np.asarray(base, dtype=float)
        z = np.asarray(signs)
        if (b.ndim!=1 or z.shape!=(len(b),self.width) or np.any(~((b>0.) & (b<1.)))
                or np.any((z!=-1) & (z!=1))):
            raise ValueError("expected a vector of interior base probabilities and matching signed rows")
        b = b.copy()
        z = z.astype(np.int8,copy=False)
        n, w = len(b), self._work(block_id)
        eta = None
        data = _Pending(n)
        nominee = shadow = incumbent_score = nominee_score = None
        if self.mode=="warm_fixed" and block_id==self.warm_blocks:
            ranked = self._rank(w)
            self.incumbent_id = int(np.argmax(ranked))
            self._fixed = True
            w["warm_choice_freezes"] += 1
        elif self.mode=="immediate":
            self.incumbent_id = int(np.argmax(self._rank(w)))
        elif (self.mode in SEARCH and block_id>=self.warm_blocks and not self._stopped
                and self.pending_review_block is None):
            ranked = self._rank(w)
            best = int(np.argmax(ranked))
            incumbent_score = float(ranked[self.incumbent_id])
            if ranked[best]>incumbent_score:
                nominee = best
                nominee_score = float(ranked[best])
                self.pending_review_block = int(block_id)
                w["nominations"] += 1
        if self.mode=="bank":
            eta = np.log(b)-np.log1p(-b)
            data.bank_base_logits = eta
            p = self.weights[0]*b
            if self._pcount:
                data.bank_logits = eta[:,None]+OFFSETS
                data.products = self._product(z)
                # Each row has at most four distinct nonempty expert predictions. Sum positive
                # and negative product masses separately to keep the convex combination nonnegative.
                ps = _sigmoid(data.bank_logits)
                weights = self.weights[1:].reshape(-1,4)
                pos = np.einsum("np,pk->nk", data.products>0, weights, optimize=False)
                neg = np.einsum("np,pk->nk", data.products<0, weights, optimize=False)
                p += (pos*ps+neg*ps[:,::-1]).sum(axis=1)
                np.clip(p,0.,1.,out=p)
                w["bank_issue_distinct_offset_probabilities"] += 4*n
                w["bank_mixture_weight_terms"] += 8*n*self._pcount
            w["bank_issued_expert_rows"] += n*self._count
            w["bank_issue_pair_products"] += n*self._pcount
            w["served_nonempty_term_rows"] += n*(self._count-1)
        else:
            idx = self.incumbent_id
            if idx or nominee is not None:
                eta = np.log(b)-np.log1p(-b)
            p, incumbent_eta = self._one(idx,b,eta,z)
            if idx:
                w["served_pair_products"] += n
                w["served_nonempty_term_rows"] += n
            else:
                w["served_empty_rows"] += n
            if nominee is not None:
                shadow, nominee_eta = self._one(nominee,b,eta,z)
                data.review = (idx,nominee,incumbent_score,nominee_score,incumbent_eta,nominee_eta)
                w["shadow_pair_products"] += n*int(nominee!=0)
                w["shadow_rows"] += n
                _frozen(shadow)
            if self._score_live():
                data.base = b
                data.signs = z.copy() if self._pcount else None
        _frozen(p)
        self._pending[int(block_id)] = data
        payload = data.nbytes()
        self._pending_bytes += payload
        self._peak_pending_bytes = max(self._peak_pending_bytes,self._pending_bytes)
        self._peak_pending_rows = max(self._peak_pending_rows,sum(v.rows for v in self._pending.values()))
        self._peak_pending_blocks = max(self._peak_pending_blocks,len(self._pending))
        w["issue_blocks"] += 1
        w["issued_rows"] += n
        w["base_probability_reads"] += n
        w["validated_input_signs"] += n*self.width
        w["pending_rows_enqueued"] += n
        w["pending_payload_bytes_written"] += payload
        self._next_issue += 1
        return Panel(int(block_id),p, self.incumbent_id, nominee, shadow, self.pending_review_block,
                     incumbent_score,nominee_score)

    def _finish(self, block, review, mask, label_sign, terminal, w):
        incumbent, nominee, incumbent_score, nominee_score, incumbent_eta, nominee_eta = review
        loss1 = float(np.logaddexp(0.,label_sign*incumbent_eta[mask]).sum())
        loss2 = float(np.logaddexp(0.,label_sign*nominee_eta[mask]).sum())
        gain = loss1-loss2
        n = len(label_sign)
        qualifies = bool(n and gain>=THRESHOLD)
        installed = qualifies and not terminal
        action = None
        if installed:
            action = "fill" if incumbent==0 else "delete" if nominee==0 else "swap"
            w[{"fill":"fills","delete":"deletions","swap":"swaps"}[action]] += 1
            self.incumbent_id = nominee
            self._stopped = self.mode=="permanent"
        result = dict(block_id=int(block),incumbent_id=incumbent,nominee_id=nominee,
            incumbent_score=incumbent_score,nominee_score=nominee_score,valid_count=n,
            incumbent_loss=loss1,nominee_loss=loss2,gain=gain,threshold=THRESHOLD,qualified=qualifies,
            terminal=bool(terminal),installed=installed,action=action,effective_issue_id=self._next_issue if installed else None)
        self.last_review = result.copy()
        if installed:
            self.last_installation = result.copy()
        self.pending_review_block = None
        w["reviews"] += 1
        w["qualified_reviews"] += int(qualifies)
        w["installations"] += int(installed)
        w["terminal_qualified_uninstalled"] += int(qualifies and terminal)
        w["zero_valid_reviews"] += int(n==0)
        w["review_loss_rows"] += 2*n
        return result

    def release(self, block_id, labels, *, terminal=False):
        if (not isinstance(terminal,(bool,np.bool_)) or not _integer(block_id) or block_id!=self._next_release
                or block_id not in self._pending or (not terminal and (self._terminal or block_id!=self._next_issue-self.delay))):
            raise ValueError("release must consume the earliest pending block at its scheduled issue or terminal settlement")
        data = self._pending[block_id]
        y = np.asarray(labels,dtype=float)
        if y.shape!=(data.rows,) or np.any((y!=0.)&(y!=1.)&(y!=-1.)&~np.isnan(y)):
            raise ValueError("expected matching binary labels, with None, NaN or -1 for missing")
        mask = (y==0.) | (y==1.)
        sign = 1.-2.*y[mask]
        n, w = len(sign), self._work(block_id)
        review = None
        if data.review is not None:
            review = self._finish(block_id,data.review,mask,sign,terminal,w)
        if self._score_live():
            self.scores *= RETAIN
            if n and self._pcount:
                base = data.base[mask]
                eta = np.log(base)-np.log1p(-base)
                parent_loss = np.logaddexp(0.,sign*eta)
                alternative_loss = np.logaddexp(0.,sign[:,None]*(eta[:,None]+OFFSETS))
                products = self._product(data.signs[mask])
                self.scores += _totals(products,parent_loss[:,None]-alternative_loss,0.)
                w["score_pair_products"] += n*self._pcount
                w["score_offset_log_losses"] += 4*n
                w["score_base_log_losses"] += n
                w["score_projection_terms"] += 2*n*self._pcount
                w["score_entry_additions"] += self._count
            w["score_valid_expert_rows"] += n*self._count
            w["score_release_blocks"] += 1
            w["score_decay_entries"] += self._count
        elif self.mode=="bank":
            if n:
                base_loss = float(np.logaddexp(0.,sign*data.bank_base_logits[mask]).sum())
                if self._pcount:
                    loss4 = np.logaddexp(0.,sign[:,None]*data.bank_logits[mask])
                    losses = _totals(data.products[mask],loss4,base_loss)
                    w["bank_offset_log_losses"] += 4*n
                else:
                    losses = np.array([base_loss])
                logw = np.log(self.weights)-losses/n
                posterior = np.exp(logw - np.logaddexp.reduce(logw))
                self.weights[:] = (1.-SHARE)*posterior + SHARE*self.prior
                w["bank_valid_expert_rows"] += n*self._count
                w["bank_base_log_losses"] += n
                w["bank_loss_projection_terms"] += 2*n*self._pcount
                w["bank_weight_updates"] += self._count
                w["bank_fixed_share_entries"] += self._count
            else:
                w["bank_empty_skips"] += 1
        self._pending_bytes -= data.nbytes()
        del self._pending[block_id]
        self._next_release += 1
        self._terminal = bool(terminal)
        w["release_blocks"] += 1
        w["released_rows"] += data.rows
        w["valid_rows"] += n
        w["missing_rows"] += data.rows-n
        w["terminal_releases"] += int(terminal)
        w["pending_rows_released"] += data.rows
        return dict(block_id=int(block_id),row_count=data.rows,valid_count=n,terminal=bool(terminal),review=review)

    def accounting(self):
        return dict(mode=self.mode,width=self.width,delay=self.delay,warm_blocks=self.warm_blocks,
            entries=self._count,pairs=self._pcount,score_table_entries=0 if self.scores is None else self._count,
            weight_table_entries=0 if self.weights is None else self._count,static_array_bytes=self._static_bytes,
            entry_metadata_bytes=self._metadata_bytes,
            commission=dict(validated_pairs=self._pcount,python_entry_records=self._count,
                pair_index_writes=0 if self._pairs is None else self._pairs.size,
                initialized_score_entries=0 if self.scores is None else self._count,
                initialized_bank_prior_weight_entries=0 if self.weights is None else 2*self._count),
            dictionary_array_bytes=0 if self._pairs is None else self._pairs.nbytes,
            state_array_bytes=self._static_bytes+self._pending_bytes,peak_state_array_bytes=self._static_bytes+self._peak_pending_bytes,
            pending_payload_bytes=self._pending_bytes,peak_pending_payload_bytes=self._peak_pending_bytes,
            pending_blocks=list(self._pending),pending_rows=sum(x.rows for x in self._pending.values()),
            peak_pending_rows=self._peak_pending_rows,peak_pending_blocks=self._peak_pending_blocks,
            pending_review_block=self.pending_review_block,incumbent_id=self.incumbent_id,
            next_issue_id=self._next_issue,next_release_id=self._next_release,terminal=self._terminal,
            warm=dict(self._warm),scored=dict(self._scored))
