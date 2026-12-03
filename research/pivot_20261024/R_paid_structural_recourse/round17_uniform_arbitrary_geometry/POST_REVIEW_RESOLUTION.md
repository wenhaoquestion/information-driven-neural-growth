# R17 response to the sole formal review

Completed 2026-10-28T14:20:54.820511+00:00. Original verdict: **PASS_WITH_CORRECTIONS for STRICT PARTIAL scope**. The frozen positive and negative endpoints remain unresolved. No second formal review was sought or performed.

Immutable original report SHA-256: `c5b8e8961457896f14ee335ef220a9e96ba296539fdba2dc2a5a28d105340150`.
Actual 16-file pre-review archive SHA-256: `adf176d00ec8496ed03a8afe8690f094dd1eb7af7e2455f60bb6a1127db9b53b`. All Base64 preimages were captured before review dispatch. All four actual author first writes remain preserved; three current author files are unchanged.

## Disposition of original findings

- **C1, formula/scope — implemented.** AUTHOR_FINITE_TRANSFER Section5 now specifies the optimizing allowance vector and requires one compatible global construction, original-risk comparison and actual certificates to be available at precisely that vector. It separates the algebraic infimum from a fixed-allocation actual-cost certificate and covers zero coefficients without inferring a new construction. THEORY Section2.2 carries the same condition. No arbitrary-source local construction is asserted.
- **C2, editorial — implemented.** AUTHOR_FINITE_TRANSFER Section3 stops the original physical suffix at N-1. The optional mathematical singleton refinement is explicitly outside the frozen complete history. The original actual paths already used N-3 S operations.

Scientific proof defects requiring new derivation:0. Formula/scope findings:1. Editorial findings:1. Metadata findings:0. These are author implementations of the original findings, not a new reviewer verdict.

10 reviewed inputs remain byte-identical. Six files changed: two contain exactly the specified C1/C2 corrections; four contain administrative completion. Frozen inputs, source bindings, both archives and the original report remain unchanged.

## Exact changes and hashes

### AUTHOR_FINITE_TRANSFER.md

Reviewed SHA-256: `b7ede4b2efeb5c5afb714dfc2a69e8dc8a5b5cdb60ad7a99286847c85f2c6572`. Final SHA-256: `57706fdeaf5b79a08173d65e452489bfba2a2b876f0c573d2eba99f23ffd9c10`.

```diff
--- reviewed/AUTHOR_FINITE_TRANSFER.md
+++ final/AUTHOR_FINITE_TRANSFER.md
@@ -142,7 +142,7 @@
     sum_(C in P) w_C (theta_max(C)-theta_min(C))^2
        <= epsilon H0                                  (8)
 
-has R(P) <= (1+epsilon)H0 <= (1+epsilon)U_|P|. If this partition has already been physically reached, any sequence of one actual S per subsequent stage is a valid zero-E-cost suffix: refinement decreases the exact TOTAL risk and eventually reaches all singleton atoms. This gives a rigorous terminal certificate, but no bound on the cost or capacity needed to reach it.
+has R(P) <= (1+epsilon)H0 <= (1+epsilon)U_|P|. If this partition has already been physically reached at a required output capacity at most N-1, one actual S per subsequent required stage gives a valid zero-E-cost suffix through N-1: refinement decreases the exact TOTAL risk. The additional mathematical refinement to N singleton cells is outside the frozen complete history and is not executed by this suffix. This gives a rigorous terminal certificate, but no bound on the cost or capacity needed to reach it.
 
 The range in (6) cannot in general be replaced by a constant times the within-cell angular variance. For one posterior near a positive fixed b and many posteriors tending to zero, the Jensen gap contains the rare-event factor p log(1/p), while the angular variance is only of order p. This is another reason a finite cell cannot automatically inherit a smooth Fisher quadratic approximation. This observation is asymptotic algebra, not a numerical source evaluation.
 
@@ -199,29 +199,32 @@
 
 ## 5. What the finite inequalities would close in a block budget
 
-Here is an exact conditional consequence, stated to isolate the remaining theorem. Suppose a single legal global construction has already provided all of the following for one frontier F:
-
-* simultaneous local histories in its actual blocks, with all initial access and all changes of block system paid;
-* a common schedule of global capacities and exactly one S per stage;
-* an original TOTAL-risk comparison that permits positive absolute local allowances delta_B with sum delta_B <= epsilon H0;
-* actual cost certificates, for the same histories, of the form
-
-      M_B <= C0 w_B (w_B a_B/delta_B)^(1/4),           (14)
-
-  where a_B=(ell_B/w_B)^2 as above; a_B=0 blocks need no allocation in this algebra.
-
-Then minimizing the sum of the right sides of (14), with a single global budget delta=epsilon H0, gives
+Here is an exact conditional consequence, stated to isolate the remaining theorem. Fix one frontier F and put delta=epsilon H0 and S_F=sum_B w_B a_B^(1/5). If S_F>0, define the particular optimized allowance vector on its positive-a_B blocks by
+
+    delta_B^* = delta w_B a_B^(1/5) / S_F.             (14a)
+
+Its entries are positive and sum to delta. Assume that **one compatible global construction, with its original-risk comparison and actual cost certificates, is available at this very vector**. Specifically it must supply simultaneous local histories in the actual blocks, account for initial access and changes of block system, schedule global capacities with exactly one S per stage, permit these absolute allowances in the original TOTAL-risk comparison, and certify for those same histories
+
+    M_B <= C0 w_B (w_B a_B/delta_B^*)^(1/4).           (14)
+
+Blocks with a_B=0 are assumed to have zero M_B in this conditional cost certificate and need no allowance. The premise is not supplied by certificates for some different fixed allocation. Under the stated availability premise, direct substitution of (14a) gives
 
     sum_B M_B
       <= C0 delta^(-1/4) S_F^(5/4)
       <= C0 2^(5/4) sqrt(pi) epsilon^(-1/4).           (15)
 
-The first equality is the finite Hölder budget optimization: the minimizing positive allowances are proportional to w_B a_B^(1/5). The constant in the second line follows from
+The algebraic minimization identity behind that choice, for S_F>0, is
+
+    min_{delta_B>0, sum delta_B=delta}
+      sum_B w_B^(5/4) a_B^(1/4) delta_B^(-1/4)
+       = delta^(-1/4) S_F^(5/4),
+
+where the sum and minimization use only positive-a_B blocks. Holder proves the lower bound and (14a) attains it. This identity alone does not turn an upper certificate at one allocation into a certificate at its infimum. If S_F=0, the algebraic sum is zero; a zero actual-cost conclusion still requires the zero-cost premise, not merely that scalar identity. The constant in (15) follows from
 
     [2*4^(1/5)(pi/2)^(2/5)]^(5/4)
        = 2^(5/4) sqrt(pi).
 
-If a stronger local certificate uses ell_B^2 in place of a_B, the same conclusion follows since 0<w_B<=1 implies ell_B^2<=a_B. Thus neither endpoint concentration nor arbitrarily many occupied bands forces a logarithm in **this conditional sum**.
+If a stronger local certificate uses ell_B^2 in place of a_B and is available at the same vector (14a), (15) still follows since 0<w_B<=1 implies ell_B^2<=a_B. Thus neither endpoint concentration nor arbitrarily many occupied bands forces a logarithm in this conditional sum. Costs outside the supplied M_B certificates are not bounded by minimizing their right sides.
 
 This is not a physical theorem. In particular:
 
```

### FAILED.md

Reviewed SHA-256: `409f33f691f726f8ec85a3d8c530e3fb65f358a2e4e497de8df32f072aebca4c`. Final SHA-256: `e6a3cf0d3aee9248feac1bb35a4a5f348c2c6b97dbf22f8acd9e63213b5db671`.

```diff
--- reviewed/FAILED.md
+++ final/FAILED.md
@@ -15,4 +15,4 @@
 
 No scientific numerical/source/candidate evaluation, enumeration, scan, simulation, training, external search, installation, payment or upload occurred. Administrative byte/hash/JSON checks are separate. All original source-reading, optimum/candidate evaluation and rejection, precision, selection, routing, risk-reporting, token/log and storage obligations remain separately listed.
 
-At this stable-draft boundary formal review has not yet occurred. The actual first writes and all review-input bytes will be preserved; the single original report will remain immutable, and any post-review changes will be recorded exactly.
+The sole non-author formal review returned PASS_WITH_CORRECTIONS for strict partial scope: scientific proof defects 0, formula/scope C1 and editorial C2, metadata defects 0. C1 now explicitly requires one compatible construction and certificates at the optimizing allowance vector; a bound at another fixed allocation cannot be minimized into an actual-cost guarantee. C2 makes the original physical S-only suffix stop at N-1. Both are implemented without a second formal review. The four actual first writes, all 16 actual review inputs, and the immutable original report are retained; exact changes and version hashes are in POST_REVIEW_RESOLUTION.md.
```

### RESOURCE_LEDGER.json

Reviewed SHA-256: `f90bdbb69ad34292b9921612195bab17c439d097bd18ef576fed8ea1b2b94928`. Final SHA-256: `55ec11b9d606aa1016717aceb67bb546de990136917a967672b0ed699cbe184a`.

```diff
--- reviewed/RESOURCE_LEDGER.json
+++ final/RESOURCE_LEDGER.json
@@ -1,6 +1,6 @@
 {
   "task_id": "P09-R17-UNIFORM-ARBITRARY-GEOMETRY",
-  "updated_at_utc": "2026-10-28T14:07:13.297023+00:00",
+  "updated_at_utc": "2026-10-28T14:20:54.820511+00:00",
   "mode": "pure_analytic",
   "scientific_numerical_risk_evaluations": 0,
   "source_instance_evaluations": 0,
@@ -14,7 +14,7 @@
   "installs": 0,
   "paid_operations": 0,
   "uploads": 0,
-  "formal_independent_reviews": 0,
+  "formal_independent_reviews": 1,
   "participating_authors": 4,
   "delegated_author_agents": 3,
   "author_first_write_preimages": 4,
@@ -56,5 +56,19 @@
   ],
   "baseline_policy": "Actual first-write bytes retained; every stable review input will be captured before the sole non-author formal review; original report immutable; exact post-review changes recorded.",
   "M67_interference": false,
-  "successor_opened": false
+  "successor_opened": false,
+  "formal_review_result": "PASS_WITH_CORRECTIONS for STRICT PARTIAL scope",
+  "formal_review_sha256": "c5b8e8961457896f14ee335ef220a9e96ba296539fdba2dc2a5a28d105340150",
+  "reviewed_actual_preimages": 16,
+  "review_input_baseline_sha256": "adf176d00ec8496ed03a8afe8690f094dd1eb7af7e2455f60bb6a1127db9b53b",
+  "formal_review_scientific_proof_defects": 0,
+  "formal_review_formula_scope_corrections": 1,
+  "formal_review_editorial_corrections": 1,
+  "formal_review_metadata_corrections": 0,
+  "corrections_implemented": [
+    "C1 optimized allocation construction availability premise",
+    "C2 original physical suffix stops at N-1"
+  ],
+  "second_formal_review": false,
+  "post_review_activity": "Only specified C1/C2 changes, administrative completion and integrity checks; no scientific computation or new endpoint claimed."
 }
```

### RESULT_ZH.md

Reviewed SHA-256: `ece76c4538725fdf4cd4feeb5bd5ff250fd3526ca5d5976a11b85e8adafe976a`. Final SHA-256: `62a425db028e95050c7e669d00f9128de5285165b1f30f2525a6da880d53e921`.

```diff
--- reviewed/RESULT_ZH.md
+++ final/RESULT_ZH.md
@@ -8,6 +8,6 @@
 
 所有原 TOTAL 风险、非连续 at-most \(U_k\)、原 \(H_0\)、免费一次合格 P2、全部输出、永久 token、真实缓冲、原新阶段分母及重复收费均保留。不新增瞬态上限或 J 限制。连续密度、森林和条件预算仅按明确条件使用，未作为可免费执行的物理动作。
 
-当前为稳定作者稿，正式复核尚未开始。四份作者实际首稿已保存；唯一非作者正式复核前将保存全部稳定输入的实际字节，随后保留原报告和精确版本差异。
+唯一非作者正式复核已完成，结论为 PASS_WITH_CORRECTIONS（严格部分范围）。科学证明缺陷 0、公式/范围修正 1（C1：必须有适用于最优预算分配的同一合法构造）、编辑修正 1（C2：原物理尾段止于 N−1）、元数据修正 0。两项已落实，未进行第二次正式复核。四份作者实际首稿、16 份复核输入和原始报告完整保留；最终清单绑定 20 项文件、8 项来源，原件与全部精确差异见 POST_REVIEW_RESOLUTION.md。
 
 科学数值、源实例评价、枚举扫描、模拟、训练、外搜、安装、付费、上传均为 0。读取、评价/拒绝、精度、选路、路由、报告、token、日志和存储另计。仅写 R17，冻结文件、旧交付和全局控制不改，未干涉 M67，未开后继。等待协调有界接收。
```

### STATUS.json

Reviewed SHA-256: `8f7a0b215fbbd3779989908c3c059ae031ebc498461de40ac9c1649231b6a062`. Final SHA-256: `6b2b9b3e9c13147e4ba0ca9e8be5454517ba335bc2eea572ae2875c116aa333f`.

```diff
--- reviewed/STATUS.json
+++ final/STATUS.json
@@ -1,7 +1,7 @@
 {
   "task_id": "P09-R17-UNIFORM-ARBITRARY-GEOMETRY",
-  "status": "stable_author_package_ready_for_sole_review",
-  "updated_at_utc": "2026-10-28T14:07:13.297023+00:00",
+  "status": "complete_partial_ready_for_coordinator_acceptance",
+  "updated_at_utc": "2026-10-28T14:20:54.820511+00:00",
   "resume": "RESUME13_AFTER_PAUSE",
   "frozen_input_sha256": {
     "QUESTION.md": "19a5ab3b2ebe10626c52e68e7a289392452e4a2889dcd4fa000488cfbceede20",
@@ -20,7 +20,7 @@
   "simulations": 0,
   "training_runs": 0,
   "external_searches": 0,
-  "formal_reviews": 0,
+  "formal_reviews": 1,
   "author_routes": [
     "general discrete joint path and fixed-block module",
     "geometry-driven allhistory lower",
@@ -41,9 +41,49 @@
     "Universal adjacent-pair tail cost bound; conditional symmetric-convex singleton/pair actual suffix M<5 epsilon^(-1/4), earlier prefix unbounded."
   ],
   "author_stage_corrections": [],
-  "formal_review_status": "not_yet_started",
+  "formal_review_status": "PASS_WITH_CORRECTIONS",
   "formal_review_scope": "All new THEORY and four author-appendix results including conditional algebra and suffix; no complete arbitrary-geometry endpoint claimed.",
   "author_first_write_payloads": 4,
   "prior_source_binding_count": 8,
-  "frozen_input_count": 5
+  "frozen_input_count": 5,
+  "formal_review_scientific_proof_defects": 0,
+  "formal_review_formula_scope_corrections": 1,
+  "formal_review_editorial_corrections": 1,
+  "formal_review_metadata_corrections": 0,
+  "formal_review_corrections": [
+    {
+      "id": "C1",
+      "class": "formula_scope",
+      "status": "implemented_by_author_without_second_review",
+      "files": [
+        "AUTHOR_FINITE_TRANSFER.md",
+        "THEORY.md"
+      ],
+      "change": "Require one compatible construction and certificates available at explicitly optimizing allowance vector; separate algebraic minimum from fixed-history upper bound."
+    },
+    {
+      "id": "C2",
+      "class": "editorial",
+      "status": "implemented_by_author_without_second_review",
+      "files": [
+        "AUTHOR_FINITE_TRANSFER.md"
+      ],
+      "change": "Original physical S-only suffix ends at N-1; mathematical singleton refinement is outside the frozen history."
+    }
+  ],
+  "formal_review_sha256": "c5b8e8961457896f14ee335ef220a9e96ba296539fdba2dc2a5a28d105340150",
+  "review_input_baseline_sha256": "adf176d00ec8496ed03a8afe8690f094dd1eb7af7e2455f60bb6a1127db9b53b",
+  "reviewed_input_count": 16,
+  "main_theory_changes_after_review": [
+    "C1 only"
+  ],
+  "author_proof_changes_after_review": {
+    "AUTHOR_FINITE_TRANSFER.md": [
+      "C1",
+      "C2"
+    ]
+  },
+  "unchanged_author_first_write_count": 3,
+  "post_review_changes": "C1/C2 in two scientific files; administrative completion in RESULT_ZH, FAILED, STATUS and RESOURCE_LEDGER. All actual preimages and exact diffs retained.",
+  "live_stop_absent_at_completion": true
 }
```

### THEORY.md

Reviewed SHA-256: `f873f6ccbd8b1e827f1a2b010552e9ee19971a2f11538ce7704c446fdb361d1f`. Final SHA-256: `b08ac1d98cd789750579ef0209eb4aaba3d8d42049d07e911a4ce73ff06a39e5`.

```diff
--- reviewed/THEORY.md
+++ final/THEORY.md
@@ -94,13 +94,14 @@
  \tag{6}
 \]
 
-If a *previously proved common physical construction* supplies local cost certificates
-\(M_B\le C_0w_B(w_Ba_B/\delta_B)^{1/4}\), and a valid original-risk budget \(\sum\delta_B\le\varepsilon H_0\), Hölder allocation would give
+Put \(\delta=\varepsilon H_0\), \(S=\sum_Bw_Ba_B^{1/5}\), and, when S>0, choose
+\(\delta_B^*=\delta w_Ba_B^{1/5}/S\) on positive-a_B blocks. **If one compatible physical construction and its original-risk comparison are available at this particular allowance vector**, with actual certificates
+\(M_B\le C_0w_B(w_Ba_B/\delta_B^*)^{1/4}\) and zero cost on zero-a_B blocks, direct substitution gives
 \[
  \sum_B M_B\le C_0\,2^{5/4}\sqrt\pi\,\varepsilon^{-1/4}.
  \tag{7}
 \]
-Those construction and risk-budget premises are unproved here. The forest's roots are analytic blocks, not free permanent cuts. Independently applying (7) to many frontiers does not pay a whole chronological history or avoid reusing the global error budget.
+The optimized right side is the minimum of a family of algebraic certificates; certificates at an arbitrary different fixed allocation do not imply (7). If S=0, the algebraic sum is zero, but any actual zero-cost conclusion still requires its construction premise. Those construction and risk-budget premises are unproved here. The forest's roots are analytic blocks, not free permanent cuts. Independently applying (7) to many frontiers does not pay a whole chronological history or avoid reusing the global error budget.
 
 ## 3. Actual arbitrary-geometry local allocation and execution
 
```

