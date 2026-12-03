# Exact call and field-lineage grammar

Scope: one complete successful four-seed cohort, one Journal and one typed pool, pinned E07 engine/numerics. The proposed epoch codec changes stream values only. Independent roots/trials/failed attempts do not share this bound or its dedup assumption. These formulas do not authorize running the reserved development path.

## Notation and exact recurrence

C is current state, B saved best, A the ordered alternative list. A full state F(h) has 18 array leaves: p/m/v/age × w,b,v,c, plus ids and born. `step` and `next_id` are Python integer atoms. Every array leaf becomes a typed reference; repeated aliases and equal contents still create repeated logical reference slots.

For call i let L_i^- and L_i^+ be the **multisets** of full-state appearances in the before and after contexts, and V_i the multiset in its returned value. Let Q_i be the multiset of all additional arrays/NumPy scalars in those two contexts and value. Then the exact recurrence along any specified admissible history is

    s_i = |L_i^-|+|L_i^+|+|V_i|
    r_i = 18 s_i + |Q_i|
    e_i = Σ_(F(h) in L_i^- ⊎ L_i^+ ⊎ V_i)(1392h+192)
          + Σ_(a in Q_i) nbytes(a).

Sum r_i for the whole-journal logical reference count, and e_i for `tobytes`/raw encode-hash traffic. Apply the exact Pool tagged-tree grammar to each context/value for exact metadata lengths. The scalar/width/branch history determines those lengths; unknown finite float atom text can be replaced by its maximum length for a sound bound. No physical dedup is applied to r_i or e_i.

The context transition rule is source order, not conceptual selection order: a selection call serializes its old current, old best and **all** alternatives; only after the call returns does the engine assign the selected current and clear alternatives. During shortlist/final evaluation, discarded alternatives remain in the context. Every non-winning checkpoint is returned and retained even though B is unchanged.

Let q=25 for old chunks, q=1 for the new whole-epoch record. Stream raw bytes are 8n=24,816 either way. Gate losses are `<f8>[662]` (5,296 bytes), gate correctness `|b1[662]` (662); development losses `<f8>[671]` (5,368), correctness `|b1[671]` (671). Width h state arrays use float64 except age/ids/born int64.

## Common fitting calls

Here k is the number of full states in the fit context immediately before a call. After the initial checkpoint, k=2+|A|; before initialization k=0 and between initialization/checkpoint0 k=1.

| Call category | Before states | After states | Value states | Extra typed values | Field/version effect |
|---|---:|---:|---:|---|---|
| initialization_input_validation | 0 | 1 | 1 | none | One initialized C; value and C share contents |
| checkpoint0 | 1 | 2 | 1 | gate loss + bool correctness | Clone C into B and value; all clone fields equal C |
| checkpoint at later 5-epoch boundary | 2 | 2 | 1 | same two witnesses | Clone retained even if not new best; B replaced only on strict CE improvement |
| epoch_stream | k | k | 0 | q int64 arrays, total8n | No state mutation; semantic key(seed,epoch) |
| train_* | k | k | 0 | none; two returned Python integers | Mutate one C/alternative in place; 16 trainable/age fields may acquire new contents |
| decision / opportunity_decision | 2 | 2 | 0 | none | Python metadata only; refusal still retained |
| proposal | k | k | 0 | one `<f8>[growth,6]` | Proposal directions returned; SVD singular values are a Python float list |
| all_row_deletion_norms | k | k | 0 | one `<f8>[h]` | No state change |
| growth/deletion/continuation_copy | k | k+1 | 1 | none | Appended state also returned; clone content or edited fields as below |
| gate | k | k | 0 | one loss array | Witness returned; not added to fit context |
| screening_sort | k | k | u | u−1 loss arrays | Only structural survivor has a midpoint loss; continuation has no midpoint gate |
| paired/full selector | k | k | 1 | one selected loss array | Selected row is an existing state/loss; metadata gains/SE/score are Python floats |
| restore_and_development | 2 | 2 | 1 | development loss + correctness | Clone B; identical state fields, fresh raw metrics |
| fit complete | 0 | 0 | 1 | development loss + correctness, plus R_s ranking tolerance scalars for screened | Reuses selected state/metrics; history/events/operations retained as metadata |

The complete call uses an empty state provider. History, event records and the operations list are not present in every fit context. Counting them there would greatly overstate storage. Conversely the final screened event list does repeat each rank tolerance scalar, so it cannot be treated as entirely Python atoms.

## Candidate opportunity, including refusal

There are six decisions, ending20,40,60,80,100,120. Only the first, third and fifth propose growth (≤4 units); the other three propose one deletion. A refusal executes its decision plus the two ordinary streams/training epochs. An admission starts with C,B, then adds challenger and continuation, bringing the context to four states. It makes two streams, trains both branches for two epochs, evaluates both final gates and returns a selected row.

| Admitted event component | State appearances |
|---|---:|
| decision | 4 |
| proposal or norms | 4 |
| challenger copy | 2+3+1=6 |
| continuation copy | 3+4+1=8 |
| two streams | 16 |
| four training calls | 32 |
| two final gates | 16 |
| selector | 4+4+1=9 |
| Total | 95 |

Two ordinary epochs contribute16 state appearances. The event's decision was separately counted whether admitted or refused, so admission adds75 beyond the baseline-plus-decision. With A_s admitted opportunities:

    N_c=274+8A_s; S_c=1116+75A_s;
    Q_c=120q+54+4A_s; T_c=120+2A_s.

The four extra auxiliary occurrences are proposal/norm, two final losses and selected loss. Selected loss is a repeat, not a new physical metric object. Since only three growth events exist, selected/visited candidate width≤20 and selected width≥5 (8−three one-unit deletions). Admitting a branch is distinct from accepting its outcome. Candidate proxy reservations can reduce the reachable set; our upper bounds do not assert they admit every count-maximizing history.

## Screened event

Let g_e,d_e be distinct legal growth/deletion alternatives, m=g+d, P=1[g>0], R=1[h>4], u=1+1[m>0]. Start with k=2. Copy continuation first (k=3), form proposal if P, append g growth alternatives, rank if R, and append d deletion alternatives. Final context size is k=3+m. Rank executes even if no deletion is eligible.

| Component | State appearances | Extra typed occurrences |
|---|---:|---:|
| decision | 4 | 0 |
| continuation copy | 6 | 0 |
| growth/deletion copies together | m²+7m | 0 |
| proposal | 6P | P |
| ranking after growth copies | 2(3+g)R | 2R |
| two streams | 4(3+m) | 2q |
| first-epoch training of all1+m branches | 2(1+m)(3+m) | 0 |
| m structural midpoint gates | 2m(3+m) | m |
| shortlist | 2(3+m)+u | u−1 |
| survivor training and final gates | 4u(3+m) | u |
| full selector | 2(3+m)+1 | 1 |

Thus

    S_event=41+29m+5m²+(13+4m)u+6P+2(3+g)R
    N_event=7+P+R+3m+2u
    Q_event=2q+P+2R+m+2u.

At fit completion every rank tolerance is serialized again; add ΣR to the whole-fit auxiliary count. Each event replaces16 baseline state appearances, four calls and2q stream occurrences:

    S_s=1092+Σ_24(S_event−16)
    N_s=268+Σ_24(3+P+R+3m+2u)
    Q_s=120q+54+Σ_24(P+3R+m+2u).

At the first event, clock1 and all initial births0 imply **zero eligible deletions**. Width8 gives growth amounts4,5, hence(g,d,P,R,u)=(2,0,1,1,2): S_event=177. Later relaxed maxima(g,d,P,R,u)=(2,2,1,1,2) give311. The local integer enumeration in the helper exhausts the small relaxed set, not exponential histories. This yields S_s≤8038, N_s≤766, Q_s≤120q+340, T_s≤238 and gate calls≤167.

The maximum later branch counts can coexist structurally with staying at width8 by always selecting continuation; this does not establish that real metric comparisons or proxy budgets choose that history. Conversely width48 cannot simultaneously have two growth alternatives. We deliberately combine separate width/count maxima only as a conservative inequality, never call them an attained global maximum. Birth ages, exact deletion IDs, best checkpoint, numerical tie/fallback decisions and candidate reservations remain the dimensions required for exact physical-byte maximization.

## Scratch, cohort and all utilities

Scratch begins only after loading its candidate's complete selected state and verifying the exact matched width. Its own initialization uses that selected width, then follows120 ordinary epochs and all25 checkpoints:

    N_f=268; S_f=2+4+120×8+24×5+5+1=1092;
    Q_f=120q+54.

Loads create detached runtime arrays but do not append Journal snapshot references. The cohort completion call has empty contexts and scalar/list metadata only: zero state/array references. It is still one call and one stage.

For each of eight utility models, context is selected, continuation, deleted and a list of scalar endpoint pairs. Every deletion starts afresh from selected; recovery uses absolute streams120 and121. Let h be selected width:

| Component | State appearances | Extra typed occurrences |
|---|---:|---:|
| two streams with only selected present | 4 | 2q |
| continuation copy | 1+2+1=4 | 0 |
| two continuation train calls | 8 | 0 |
| continuation development gate | 4 | 1 |
| first unit remove | 2+3+1=6 | 0 |
| each later unit remove | 3+3+1=7 | 0 |
| each unit immediate, two recoveries, recovered gate | 4×6=24 | 2 |
| endpoint bookkeeping | 6 | 0 |
| utility complete | 6 | 0 |

Therefore N_u(h)=8+5h, S_u(h)=31h+31, Q_u(h)=2q+1+2h. Endpoint vectors are retained in their own outputs; only Python CE scalars are appended to the context after each recovered call. The previous deleted state remains in the next remove call's before context, which explains the first/later difference.

Set H=Σ_8 h=2Σ_4 h_candidate, so40≤H≤160. All eight models and every selected unit are mandatory even when scientific feasibility gates are unfavorable, provided the fitting cohort is failure-free. There is no retained-unit sampling or survivor reselection.

## Field-content equivalence and physical union

Assign each array leaf a symbolic typed-content token `(dtype,shape,version)`. A content-version token can be reused only when source semantics prove equality. Equal tokens imply equal typed hash absent a cryptographic collision. Different tokens mean **potentially distinct**, not necessarily unequal. The exact physical object count is the cardinality of actual typed-content equivalence classes; actual bytes are the sum of one raw payload per class.

| Operation | Guaranteed reused contents | Potential fresh published fields |
|---|---|---|
| clone / checkpoint / restore | all18 fields | 0 |
| full successful epoch update | ids,born | at most16 p/m/v/age arrays |
| grow/delete | all four output-bias `c` blocks | at most12 w/b/v blocks plus ids,born =14 |
| selection / returning a row | every state field and its existing loss | 0 |
| successful rank fallback internals | not a new Journal state | temporary deleted states/losses are internal allocation/model work; only returned base/tolerance persist |

For initialization, two random matrices, four shapes of float-zero arrays, four shapes of int-zero arrays and IDs give at most11 objects; born shares age[b]. Their raw union is≤1032h+96. Candidate and screened initializations for the same seed/width8 are identical, because the RNG key is(seed,1,h), so distinct initialization keys I≤8. Scratch can add a different-width key; if its selected width is8, it shares that key as well.

With T successful epoch updates and J structural edit outputs, a first upper is11I+16T+14J. Moreover age[c] is uniform at global step25k, with0≤k≤122 throughout fitting and recovery; edits leave it unchanged. Replace its I+T hypothetical versions by at most123 distinct typed arrays:

    U_state≤10I+15T+14J+123.

Corresponding raw field-version upper before that refinement is

    B_state≤Σ_initial keys(1032h+96)
       +Σ_epoch updates(1376h+192)+Σ_edits1392h_target.

Subtract48(I+T) and add123×48 for age[c]. This uses published epoch endpoints, not all25 intermediate minibatches. The current success grammar does not snapshot every internal minibatch. A failed partially updated state is a separate reserve, not a successful endpoint.

No data-dependent equality of trained float arrays, zero gradients, identical metrics or unrelated permutations is assumed. Initial zero fields, cloned states, untouched output-bias blocks, selected losses and rank-tolerance repeats are explicitly reused. Cross-category coincidences only lower the physical union further. Signed zero and different shapes/dtypes remain distinct byte identities even when numerical values compare equal.
