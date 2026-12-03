# Theory line — second research milestone

The user has reviewed the two first milestones and explicitly authorized continuing the recommendations in the parent conversation. Continue substantive research in this SAME conversation. The objective remains a small initial neural model that learns when to grow, retain, remove, or replace capacity and achieves a useful quality/size/total-training-cost tradeoff. Write technical outputs in English and explain progress and final decisions to the user in Chinese.

## Starting point and scientific decision

The parent review accepts your first milestone as real, mathematically substantive work. It found no material error in the main replacement-threshold and atomic-path proofs. It also confirmed the limitation: with the complete dictionary available from the start, good forward selection avoids your trap. Fixed features plus exact coefficient refitting do not describe the experiment line's trainable tanh/Adam network. The specific formula's external novelty remains unresolved, and the broad local-versus-global compactness observation has clear predecessors.

Preserve that result as a separate diagnostic contribution. For this milestone, prioritize a condition or impossibility statement for an actual finite-step structural decision. A collection of further fixed-dictionary variants alone will not satisfy the next milestone.

Read your existing CLAIMS.md, DECISION_ZH.md, manuscript/structural_recourse.tex, research/PRIOR_ART.md, and review/RESOLUTION.md as needed. Read experiment_line_20261011/PROTOCOL.md, INTERFACE.md, code/adaptive.py, and REPORT.md for the real decision interface. The new experimental dispatch is research/dispatch_20261011/EXPERIMENT_ROUND2_PROMPT_EN.md. The original scope and resource boundaries in THEORY_PROMPT_EN.md still apply where compatible.

## Work boundary and coordination

Put new research under theory_line_20261011/round2/. Preserve all first-milestone manuscripts, proofs, raw checks, and hash manifests. You may add theory_line_20261011/ROUND2.md as an entry pointer; record the stale first-interface heading in round2 rather than silently rewriting hashed history. Maintain round2/STATUS.md and round2/INTERFACE.md. Read the counterpart experiment_line_20261011/round2/INTERFACE.md when available; its absence is not a blocker. Neither line should edit the other's outputs. Do not send messages to other user-owned chats; use the file interface and internal subagents.

## Research sequence

1. **Define one executable question.** Specify the current network, available fit/selection data, candidate structural action, common continuation baseline, actual finite refit procedure, and quantity to predict or bound. The experiment currently compares branches after two common epochs of all-parameter Adam. Distinguish immediate ablation, output-only reoptimization, finite all-parameter refit, and global optimal replacement. Select a tractable model only when its relationship to this operation is explicit.

   Good candidate directions include: a cheap bound or screening rule on the realized candidate-versus-continuation loss difference after K steps; a quantified condition distinguishing immediate deletion from recoverable deletion; or a precise obstruction to such prediction with the observables actually retained. You may choose a better question supported by evidence. Completion means one central statement with quantifiers, assumptions, computational inputs, and a falsifiable consequence, not several disconnected possible projects.

2. **Derive and attack the result.** Perform the actual proof/counterexample work and small reproducible computations. Account for hidden-feature motion and finite fitting error if they enter the claim. If using a local Taylor/stability approximation, state the domain where it is valid and how its residual is controlled or measured. Empirical-loss descent, population generalization, and total compute are different claims. A deterministic training-loss bound may be useful without being a statistical confidence certificate.

   Generic smoothness, influence-function, Hessian/Schur-complement, union-bound, or gradient-descent facts are inherited tools. Identify exactly what is new, if anything, after applying them to the chosen structural decision. An honest useful reduction or a counterexample is preferable to an inflated novelty claim. If the first candidate fails, save the smallest counterexample and make one substantive alternative attempt before closing.

3. **Supply an executable interface.** Implement at least one quantity or diagnostic from the selected question and compare it to the corresponding realized finite-step behavior on controlled synthetic examples or the existing fit/structure data and saved models. These checks diagnose the mathematical assumptions; they are not fresh benchmark confirmation. Keep test outcomes out of theorem/hyperparameter tuning. State its computation and data costs so the experimental line can assess whether it saves work rather than moving work into an oracle.

   The experiment line is first implementing the exact algebraic identity Z_minus_j = Z - H[:, j] V[j, :] for immediate deletion in its single-hidden-layer network. This identity is an engineering optimization, not an original theoretical result. Its second stage will investigate spending less on candidate refits. Your research should add a useful statement beyond repeating the caching identity or a standard fresh-holdout bound.

4. **Bound any continuation of the old barrier.** If examining whether hidden-feature movement destroys the fixed-dictionary barrier, define the movement norm, parameterization, and permitted action first. Prove persistence or give an explicit escape within that model. Small perturbation continuity alone is a limited observation. If ordinary movement removes the barrier, retain the negative boundary and return to the finite-step decision question rather than adding increasingly artificial restrictions. This branch is optional, not a second mandatory paper.

5. **Independent criticism and prior art.** Ask an independent subagent to attack the central proof and a separate reader, where useful, to compare the exact claim with its closest primary sources. Reuse the existing literature map and read targeted additional papers rather than restarting a broad survey. In particular, do not redescribe OBS/FoBa/GECO or TINY's residualized growth as a new principle. Record unresolved priority explicitly.

## Statistical interface

The current repeated 571-row structure split and empirical SE gate are heuristic. Your classical fresh-audit appendix is valid under its assumptions but does not certify the present controller. If pursuing statistical guarantees, explicitly include candidate-generation dependence, adaptive reuse, loss range/tails, and the amount of new data required. A guarantee that consumes impractical amounts of data or compute must be reported with that limitation. Do not claim a population guarantee solely from a deterministic finite-fit result.

## Completion criteria

Deliver a focused English note containing the completed central proof or counterexample, the exact link and limitations relative to the actual learner, primary-source comparison, and an independently checked executable diagnostic with saved outputs. Maintain compact CLAIMS.md, STATUS.md, INTERFACE.md, reproduction instructions, and a Chinese decision inside round2. Use the built-in LaTeX editor/compiler if producing a standalone .tex manuscript.

The final explanation must answer: what structural decision is better understood; what remains assumed or unproved; whether the result can change the experiment's decision rule or evaluation now; and whether the next justified action is adoption, further development, or abandonment. Do actual research now, without waiting for the other line or asking the user to select routine details.
