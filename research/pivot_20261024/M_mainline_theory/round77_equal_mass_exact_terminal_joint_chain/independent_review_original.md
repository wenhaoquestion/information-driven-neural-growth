# M77 唯一正式非作者独立复核

**PASS_full_frozen_M77_affirmative。** 对所有 \(d\ge4,\ q>2d\) 的等质量原输入、任意闭 \(d\) 标签后验，任意指定一份达到原非连续 at-most \(d\) 最优值的恰 \(d\) 胞分区 \(T\)，均有一条到达该 \(T\) 的实际合并链。对链上每个整数 \(d\le k\le q\) 同时有
\[
 H_k\le128\min\{I^{(k-d+1)/(q-d+1)}R^{(q-k)/(q-d+1)},\ \sqrt{IR[1+\ln(q/k)]}\},\qquad H_d=U_d .
\]
其中 \(128\) 是统一上界，幂指数使用原 \(q-d+1\)。对 \(T\) 的量词包括所有并列最优。比较分区给出的只是原 \(U_d\) 的上界，实际合并全部发生在已经指定的 \(T\) 内。

本人未参与 M77 推导。本轮正式非作者复核 1 次。科学阻断 0，正式科学、措辞、排版、形式修正各 0，待修 0。检查时 live STOP 缺席，RESUME14 与迁移均处于 activated 状态。仅作解析复算和本地字节核验，科学数值、实例评价、枚举、扫描、采样、模拟、训练、外部检索、安装、付费、上传均为 0。

## 1　完整风险、标量比较和零熵

原有限平坦最优存在；若某个最优的胞数少于 \(d\)，在胞内二分至 \(d\) 仍在原可行类内，故保持最优。任意固定这样的 \(T\)，其每一细化的风险均在 \([I,U_d]\) 内，亦至多为 \(R\)。M72 的定理确实覆盖本域；取其链的 \(d\) 胞状态作平坦竞争者即可推出 \(U_d\le32L_d\)。本轮没有指派 M72 的链去到特定终点。

对 \(0<I<R\)，置 \(t=q/d,\ \rho=R/I,\ S=\ln\rho,\ \ell_k=1+\ln(q/k),\ N=q-d+1,\ j=q-k\)。细半 \(j\le N/2\) 有 \(B_k=P_k=I\rho^{j/N}\ge I\)。粗半 \(a=1-j/N\le1/2\)，且 \(a\le k/q\) 由 \((d-1)(q-k)\ge0\) 得到。当 \(\rho\le\ell_k\)，有 \(R/P_k=\rho^a\le\ell_k^a\)；当 \(\rho\ge\ell_k\)，有 \(L_k/P_k=\sqrt{\ell_k}\rho^{a-1/2}\le\ell_k^a\)。写 \(z=k/q\)，则 \(a\ln\ell_k\le z\ln(1+\ln(1/z))\le z\ln(1/z)\le1/e\)。因此同时满足 \(H_k\le R,\ H_k\le C L_k\) 的同一实际状态满足 \(H_k\le 2C B_k\)（\(C\ge1\)）。

\(R=0\) 时所有行同纯标签，沿指定终点内部合并即全零。\(I=0<R\) 时每行纯，按同标签分组可达零风险，所以 \(U_d=0\)。任意指定的最优 \(T\) 每胞只能含同一纯标签，分别在其胞内合并便在全部层取零。\(I=R>0\) 时每层完整风险均等于 \(I\)，任意到指定 \(T\) 的链都满足双界。以上均不除以零。

## 2　等权混合费和平坦比较分区

固定每行一个 MAP 标签，错误质量 \(e_i=(1-p_i(g_i))/q\)，则 \(E=\sum e_i\le I\)。对至多 \(b\) 人的同 MAP 胞，\(c_B(y)\ge p_i(y)/|B|\) 给非 MAP 坐标的 KL 贡献至多 \(\ln b\sum_B e_i\)。在锚坐标删去各行非正的 \(p_i(h)\ln p_i(h)\) 项，用 \(-c\ln c\le1-c\) 得锚费用至多 \(\sum_B e_i\)。所以完整混合增量至多 \((1+\ln b)\sum_B e_i\)。无共同 MAP 的胞用原指标熵得增量至多 \((|B|/q)\ln b\)。两当前胞另行合并只加入二值胞编号，其增量至多两胞总质量乘 \(\ln2\)。所有零父坐标的相应行项也为零。

* 若非空 MAP 类数 \(g\le d/2\)，取 \(b=\lceil2t\rceil\)。将每个 \(n_h\) 人类恰切为 \(\lceil n_h/b\rceil\) 个非空块，总数至多 \(g+q/b\le d\)，且 \(b\le3t\)。原 \(I\) 在不交块上只付一次，从而 \(U_d\le I(2+\ln b)\)。
* 若 \(g>d/2\)，设 \(l=\lfloor d/(16\rho)\rfloor\)。\(l=0\) 蕴含 \(d<16\rho\)。原 MAP 分区在容量内，取 \(b=q\) 得 \(U_d/I\le2+\ln q<2+\ln16+S+\ln t\)。
* 若 \(l\ge1\)，从非空 MAP 类中排除父最大标签（若该类存在）。余 \(v\ge\lfloor d/2\rfloor\ge d/3\) 类。其正确标签质量至多 \(1-\max\theta\le R\)，错误质量至多 \(E\le I\)，故类总质量至多 \(2R\)。取其中最轻 \(2l\) 类，\(2l\le d/8\le v\)，其质量至多 \(4lR/v\le12lR/d\le3I/4\)。排序第 \(2l\) 位之后含该位置在内有 \(v-2l+1\ge l\) 类至少同重，故每个选中类质量至多 \(1/l\)，等权给每类不超过 \(q/l\) 人。取 \(b=\lceil q/l\rceil\)，将其余类各按 \(\lceil n_h/b\rceil\) 块装满，选中类各留一块。两两合并这 \(2l\) 块后，总数至多 \(g-2l+q/b+l\le g\le d\)。合并前全体同 MAP 块共付 \(I(2+\ln b)\)，合并增量总计至多 \((3I/4)\ln2\)。\(l\ge d/(32\rho)\) 给 \(b\le33\rho t\)，且 \(2+\ln33+(3/4)\ln2<7\)。

三种情形都给 \(U_d\le I[7+S+\ln t]\)，只要求比较分区可行，无需它与 \(T\) 相容。

## 3　两种参数范围的完整链

**\(t\le256\) 或 \(t\le\rho\)。** 分别用 \(\ln t<6\) 或 \(\ln t\le S\)，有 \(U_d\le13I(1+S)\)。指定 \(T\) 的胞内共有至少 \((q-d)/2\) 对不交原行可以匹配，取 \(m=\lfloor(N-1)/2\rfloor\) 对，\(m\ge N/3,\ m+1\ge N/2\)。全并后仍细于 \(T\)，不交对真实增量之和至多 \(U_d-I\)，顺序执行时这些单对增量不变。升序前 \(j\le m\) 项至多为总和的 \(j/m\)，取 \(u=j/N\)，得 \(H_{q-j}/I\le1+39u(1+S)\le40e^{uS}\)。这段 \(P_k=B_k\)。从该状态继续合并同终胞内的当前胞，余下每个 \(j\ge m+1\) 都有 \(P_k,L_k\ge\sqrt{IR}\)，且 \(H_k\le U_d\le26\sqrt{IR}\)。这复得 M74 定理 A 的适用条件和本轮常数 40，包括奇偶交界。

**\(t>256\) 且 \(t>\rho\)。** 固定 \(T\) 后逐个父胞 \(z\) 计算其真实后验 \(c_z\)。同时满足 \(p_i(g_i)\ge1/2,\ c_z(g_i)\ge t^{-1/2}\) 的原行在本父内按 \(g_i\) 分组，其余行在本父内统一分组。阈值并列有明确定义。删空后每父至多 \(\sqrt t\) 个好组和一个剩余组，所得中间分区有 \(d\le s\le d(\sqrt t+1)\)，且 \(2s\le3d\sqrt t\le dt^{3/4}<q/2\)。

第一类剩余行的 MAP 概率小于一半，实际质量至多 \(I/\ln2\)。其余剩余行在父胞给其 MAP 坐标的概率小于 \(t^{-1/2}\)，而该行在此坐标上至少有一半概率。\(U_d\) 准确等于所有原行对其真实终胞均值的交叉熵之和，每一这种行每单位质量贡献至少 \((\ln t)/4\)。父坐标在相应行坐标为正时严格正。于是这些行质量至多 \(4U_d/\ln t\)。由平坦估计 \(U_d\le I(7+2\ln t)\le(7/2)I\ln t\)，两类剩余行总质量 \(\mu\le16I\)。

在 \(T\) 内逐次二分，先抵达指定的 \(s\) 个组，再反复将当前人数最多的胞尽量等分至全部原单点。倒序逐层合并前向分出的两个非空胞，恰有 \(q-d\) 次操作，覆盖全部整数 \(k\)。\(k\ge2s\) 时各胞均细于一个指定组。除至多 \(s\) 个未分初始胞外，其他每胞出生时的父基数至少为此刻最大原基数 \(b_k\)，故各含至少 \((b_k-1)/2\) 人。据此 \(b_k\le1+2q/(k-s)\le5q/k\)。好组的子胞按共同 MAP 支付，剩余组的子胞按原基数和 \(\mu\) 支付，完整 \(I_B\) 在不交子胞上合计为 \(I\)。因此 \(H_k\le2I+17I\ln b_k\)。

* \(j\le N/2\) 时 \(k\ge(q+d-1)/2\ge q/2>2s\)，故 \(b_k\le10\) 且 \(H_k\le(2+17\ln10)I<42 B_k\)。
* \(j\ge N/2,\ k\ge2s\) 时用 \(\ln(5q/k)\le2\ell_k\) 和同层原父帽，得 \(H_k\le\min(R,36I\ell_k)\le6L_k\)。
* \(k<2s\) 时已在粗半，\(q/k>t^{1/4}\) 给 \(\ell_d\le4\ell_k\)。该实际分区细于指定 \(T\)，故 \(H_k\le U_d\le32L_d\le64L_k\)。

最后两种情形均可用第 1 节同状态的标量比较得到 \(128 B_k\)。在严格边界 \(t=256\) 或 \(t=\rho\)，第一参数分支已覆盖。两种构造各自在指定 \(T\) 内给出完整链。

## 4　附录、成本与文件

两份作者附录的常数和整数分组相容。核算稿用较宽的 \(18I\) 控制剩余质量，细层和中间层相应系数仍小于最终常数。边界稿的辅助比较选 \(0<\eta\le1/4\)，分块后 \(n\le d+\lfloor\eta d\rfloor\)，故需要时可选 \(2(n-d)\le n\) 块；最轻这些块总质量至多 \(2(n-d)/n\le2\eta\)。其未配高置信行在同一父内的 MAP 标签互异，\(n_z\) 行的平均后验在各该标签上至少有 \(1/(2n_z)\)，由凹性可得其熵至少 \((\ln n_z)/2\)。这两个辅助估计均未用来代替整链的中段证明。

核验三份冻结文件、主稿、两附录、摘要、失败与成本记录、来源、三份实际首稿以及边界稿送审前的改前字节和差异。用实际文件名及时间戳重新生成差异，与提交字节相同。作者预基线科学 0、措辞 1（在零内部熵时显式到达指定精确终点）、排版 0；不计入正式修正。15 项当前文件逐一与 15 份原件作字节比较，与原、当前及副本摘要字段均吻合；基线后无修订。8 项轮外来源只核版本与所用适用域，11 项来源中其余三项是本轮冻结输入。证明以给定精确 \(T\) 为起点；发现和认证 \(T\)、精确比较概率、保存原指标及实际执行合并均有成本。G8、工程质量与总成本和外部原创性各自另行核验。

### 31 项本地文件

| 路径 | SHA256 |
|---|---|
| `QUESTION.md` | `d435a6a708e173dcf86bec9948ad8f1660adcda0c95274d4e84e6283fd55cd89` |
| `DISPATCH.json` | `6000dade2d8d8242515c58dc1db809a707d715e92ba2ff0e968c8a7de4af7c2f` |
| `DISPATCH_MESSAGE.md` | `a8936dcf7e9ca912c2ce26d1ab54187c17eb35d18ab6f7ca5dbae36a2c19bde9` |
| `THEORY.md` | `4cf51d48fb2e8879a9ddf17b536979d619327eca30d3d25da4922520d0017c30` |
| `kernel_note.md` | `4e8486f910f0f3f202931abed1eaa0122094e9831a8b27af0e426bad26996503` |
| `obstruction_note.md` | `8d20c7d40f462b118c83c1b9f80278b3be6b9bb96ebfec4e7ae00d5a1ee437e0` |
| `RESULT_ZH.md` | `89e17cef622fa97619cac83f347f4c7a5f5c0c079b37331cacd5c3fc5bc56352` |
| `FAILED.md` | `c227b7b7905fc907e4e64d4c36d31c4ca69255c605e1cd245e80cc179e133eed` |
| `COSTS.md` | `3e8cfae89722546b389f1f0a6c0206ae835fabb3e0fd2187972d6a0a35776a4a` |
| `SOURCE_BINDINGS.json` | `18e6302618669391b3c1415c4c797b2a48bc9a9c0fc3f18295084e5955ee34af` |
| `THEORY_first_draft.md` | `51792b15f83ac66a8a4e39f0eab0c9d5d66b6c3263ab58ba9298e49377db4ec2` |
| `kernel_first_draft.md` | `99b23dfb3831ca3789e2a9cfdd3f239f161bf455f48c17ccbd752fe0b94a9c10` |
| `obstruction_first_draft.md` | `354ca6e9ece76c4b056f1b2402537540dfd44241bbc2bb3f0f830f497f5507b1` |
| `obstruction_before_endpoint_clarification.md` | `80a096b3d8b3e7d03d587e85e7ca283fb9e265a33e21692b870209af36f235b3` |
| `obstruction_endpoint_clarification.diff` | `8e60024bb8566d3a4eee3e7e8552e65f122fdfbb41b8f29068a4f17ab270eb09` |
| `original_baseline/QUESTION.md` | `d435a6a708e173dcf86bec9948ad8f1660adcda0c95274d4e84e6283fd55cd89` |
| `original_baseline/DISPATCH.json` | `6000dade2d8d8242515c58dc1db809a707d715e92ba2ff0e968c8a7de4af7c2f` |
| `original_baseline/DISPATCH_MESSAGE.md` | `a8936dcf7e9ca912c2ce26d1ab54187c17eb35d18ab6f7ca5dbae36a2c19bde9` |
| `original_baseline/THEORY.md` | `4cf51d48fb2e8879a9ddf17b536979d619327eca30d3d25da4922520d0017c30` |
| `original_baseline/kernel_note.md` | `4e8486f910f0f3f202931abed1eaa0122094e9831a8b27af0e426bad26996503` |
| `original_baseline/obstruction_note.md` | `8d20c7d40f462b118c83c1b9f80278b3be6b9bb96ebfec4e7ae00d5a1ee437e0` |
| `original_baseline/RESULT_ZH.md` | `89e17cef622fa97619cac83f347f4c7a5f5c0c079b37331cacd5c3fc5bc56352` |
| `original_baseline/FAILED.md` | `c227b7b7905fc907e4e64d4c36d31c4ca69255c605e1cd245e80cc179e133eed` |
| `original_baseline/COSTS.md` | `3e8cfae89722546b389f1f0a6c0206ae835fabb3e0fd2187972d6a0a35776a4a` |
| `original_baseline/SOURCE_BINDINGS.json` | `18e6302618669391b3c1415c4c797b2a48bc9a9c0fc3f18295084e5955ee34af` |
| `original_baseline/THEORY_first_draft.md` | `51792b15f83ac66a8a4e39f0eab0c9d5d66b6c3263ab58ba9298e49377db4ec2` |
| `original_baseline/kernel_first_draft.md` | `99b23dfb3831ca3789e2a9cfdd3f239f161bf455f48c17ccbd752fe0b94a9c10` |
| `original_baseline/obstruction_first_draft.md` | `354ca6e9ece76c4b056f1b2402537540dfd44241bbc2bb3f0f830f497f5507b1` |
| `original_baseline/obstruction_before_endpoint_clarification.md` | `80a096b3d8b3e7d03d587e85e7ca283fb9e265a33e21692b870209af36f235b3` |
| `original_baseline/obstruction_endpoint_clarification.diff` | `8e60024bb8566d3a4eee3e7e8552e65f122fdfbb41b8f29068a4f17ab270eb09` |
| `review_baseline.json` | `0212c572ee7743c4726e63feed50701c1d34a618c6060ffe24939ad88cb1f6ac` |

### 8 项轮外来源

| 路径 | SHA256 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../round72_same_chain_log_ratio_curve/THEORY.md` | `7d917c888dbaa91487c3ad5da233eb17a950d7cba199135f86d2550e6eb9d25f` |
| `../round73_joint_power_log_chain/THEORY.md` | `d21b36eb1266ed3ff37a654815f50a766fadd96708912598395c39cce8584a73` |
| `../round74_exact_terminal_joint_chain/THEORY.md` | `71af0372ea55a9df1950a3808076c2145afa15f2c35e3606ed5fbb8b65d506b9` |
| `../round75_binary_exact_terminal_joint_chain/COORDINATOR_ACCEPTANCE.json` | `740154ded1c667ba3ca29f9121446a99deaf0991f5d37a70b474973aa2993193` |
| `../round76_exact_terminal_shifted_power_chain/COORDINATOR_ACCEPTANCE.json` | `da0c6c735a5065ef063739240c8652e8b02243d46d418f07f0d4b34320c651bd` |
| `../round76_exact_terminal_shifted_power_chain/THEORY.md` | `7d7e30cbc130a039f4fc22234096a1a8dfa82204749ecf8faf3c6e4f56eae674` |
