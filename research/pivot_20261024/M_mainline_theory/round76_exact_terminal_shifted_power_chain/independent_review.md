# M76 唯一正式非作者独立复核

**PASS_full_frozen_M76_negative。** 即使把幂指数的分母改为实际合并次数 \(q-d\)，对全部多标签闭后验源仍然不存在冻结问题要求的普遍有限常数。主稿的十六个不可分原输入合计使用五个标签。对其全部精确五胞终点及全部可达链，我核得
\[
\inf_{\mathcal C:\,H_5=U_5}\max_{5\le k\le16}\frac{H_k}{B'_k}
\sim\frac{\lambda^{1/11}}{12^{10/11}(128\cdot16^3)^{1/11}}\longrightarrow\infty .
\]
下界已在纯幂预算等于联合预算的 \(k=15\) 成立。等价式的领先常数针对主稿这一个归一化源族。全源共用一对标签时，可取某个精确最优终点，在同一实际链取得联合常数 4。

本人未参与 M76 作者推导。本轮正式独立复核 1 次，科学阻断 0，正式科学、措辞、排版、形式修正各 0，待修 0。已先查 live STOP，检查时该文件不存在；RESUME14 与迁移记录均为 activated。复核只做解析推导和本地字节复验，科学数值、实例评价、分区枚举、参数扫描、采样、模拟、训练和外检均为 0。

## 1　原归一化、内部熵和父熵

统一写末阶梯尺度 \(t_{12}=A\lambda\)，纯行质量 \(s=Bw\lambda\)。主稿与核算稿取 \((A,B)=(32,1)\)，边界作者另有 \((1,16)\)；每个版本的 \(w\) 由该版本十六行共同确定。八个 \(\lambda\) 间隙和三个固定比 16 给 \(t_1=16^3 A\lambda^9\)。十六个质量严格正且总和为 1，\(q=16>2d=10\)。纯行使用标签 1 到 4，阶梯行使用标签 0 和 1，共享标签 1 只在原父的同一坐标累加。

对任意非空阶梯下标集 \(D\)，令 \(a=\min D,\ b=\max D,\ u=\sum_D1/t_i,\ v=\sum_D e^{t_i}/t_i\)。原胞的总质量 \(wv\)，标签 1 质量 \(wu\)，故 \(G(D)/(wu)=\ln(v/u)+e\)，其中 \(0\le e\le1\)。\(v/u\) 为 \(e^{t_i}\) 的加权平均，同时 \(v/u\ge e^{t_a}t_b/(12t_a)\)。相对 \(t_a\) 的误差上界 \([1+\ln(12t_1/t_{12})]/t_{12}=o(1)\) 同时覆盖所有阶梯子集。特别地每个阶梯单行付 \((1+o(1))w\)，纯行内部熵为 0，原 \(I\sim12w\)。

设 \(Z=w\sum_i1/t_i\)，因 \(t_{11}=\lambda t_{12}\)，有 \(Z\sim w/(A\lambda)\)。五标签父的非零编号坐标质量依次为 \(s+Z,s,s,s\)，总和 \(\beta=4s+Z\sim4Bw\lambda\)。归一化给 \(\ln(1/w)=t_1-\ln t_1+O(1)\)，故 \(\ln(1/\beta)\sim t_1,\ \beta\to0\)。按零／其他标签分解，完整 \(R=h(\beta)+\beta H(\nu)\)，余项在 \([0,\beta\ln4]\)。所以 \(R\sim4AB\,16^3w\lambda^{10}\)，主稿的系数即 \(128\cdot16^3\)。每个有限参数都有 \(0<I<R\)，且二者趋零。此处对数来自整个原父；仅在阶梯子源计算父熵会漏掉四个纯行的贡献。

## 2　两个严格排除与全部原最优

候选 \(T\) 的四个阶梯胞依序各收三行，故各付 \((1+o(1))w(1+\lambda+\lambda^2)\)；第五胞恰付 \(4s\ln4\)。于是其完整风险 \((4+o(1))w\lambda^2\)。

* 任意阶梯行与任意纯行组成一对，投影到零／其他可给原聚合熵的下界。零质量 \(X_i=w(e^{t_i}-1)/t_i\)，其他质量至少 \(s\)。二元齐次熵两坐标单调，故原对风险至少为 \(s\ln(1+X_i/s)\)。函数 \((e^t-1)/t=\int_0^1 e^{ut}\,du\) 递增，用 \(t_{12}\) 代入即得下界 \((AB+o(1))w\lambda^2\)。此论证在纯行的标签恰为 1 时仍成立，投影只用于下界，原指标和原纯行合并费都保留。
* 两阶梯下标相差至少三时，连续前三个间隙的比之积为 \(16\lambda^2\)，额外各因子大于一。统一子集估计给二行完整风险至少 \((16-o(1))w\lambda^2\)。

齐次熵超可加，其他胞风险非负，因此任一同胞禁对都下界整个竞争分区。两套参数都有 \(\min(16,AB)>4\)，所以对充分大的同一 \(\lambda\) 上述排除均严格。余下每个阶梯胞最多三行，四纯行至少独占一胞。至多五胞覆盖十六行，强制恰有四个阶梯胞且每胞三行，纯行则全部同胞。三个不同整数直径至多二时必须连续，从最小未覆盖指标依次得到 \(123,456,789,(10,11,12)\)。由此在原全体确定 at-most 五胞分区中，\(T\) 是唯一最优，忽略胞名。起点处所有非连续竞争者、少于五胞者及纯行等质量可能产生的并列都已纳入比较。

## 3　所有精确链及最佳领先常数

合并不可撤销，任何抵达 \(T\) 的链上的胞均须细于 \(T\)。首并若为阶梯对，两个指标来自同一三元组，比例至少 \(\lambda\)，二行完整风险至少 \((1-o(1))w\lambda\)。首并若为两纯行，原标签互异，准确风险 \(2B(\ln2)w\lambda>w\lambda\)。其他十四行仍付各自的内部熵，故全体合法精确链均有 \(H_{15}\ge(1-o(1))w\lambda\)。在 \(q-d=11,\ j=1\) 处，\(B'_{15}=I^{10/11}R^{1/11}\)，因 \(I(R/I)^{1/11}\le\sqrt{IR}\le L_{15}\)。代入前述原熵尺度得主稿式 (1) 的下界。边界附录的另一套参数在该式分母中使用自己的 \(4AB\,16^3\)。

对匹配上界，依次并 \(1,2\) 与 \(4,5\)，之后给两胞分别添入 3 与 6，再在余下两个阶梯三元组内各做两并，最后将四个纯行用三次实际合并收为一胞。十二阶梯用了八并，纯行用了三并，十一轮逐一经过容量 16 到 5 并抵达 \(T\)。前二层操作后完整风险分别渐近于 \(w\lambda,2w\lambda\)。\(B'_{14}=I(R/I)^{2/11}=\Theta(w\lambda^{20/11})\)，第二步归一比趋零。从 \(k=13\) 到 5，实际链始终细于 \(T\)，所以 \(H_k\le U_5=O(w\lambda^2)\)；两个预算沿合并方向非降，\(B'_k\ge B'_{13}=I(R/I)^{3/11}=\Theta(w\lambda^{30/11})\)。所有这些归一比都趋零。叶端比等于 1。充分大的参数下，最大值在首步达到，恰好给出全体精确链下确界的领先常数。

## 4　共同二元对照和闭端点

固定共同二元坐标后，在原 at-most \(d\) 最优胞的均值处计算行交叉熵，当前分派的总代价正好是原分区风险。将各行改派至交叉熵最小的中心，再取新的各胞均值，费用逐次不增，且原问题的最优值给相反方向的界。内点中心的仿射交叉熵斜率随其概率递减，最小包络可按中心顺序取到，各中心所取行为区间。纯中心只容相应端点，重复中心可合并，并列切点可固定指派。删空后按区间二分至恰 \(d\) 胞仍在可行类，保持最优。

在该固定终点 \(T\) 内合并排序邻胞，当前父均值仍有序。每个终胞内有“当前子胞数减一”条邻边，合计恰为 \(n-d\)。M53 对当前全部聚合胞使用实际 \(H_n>0\)；删去跨父的因子（每个至少 1）后，内边的乘积仍至多 \(R/H_n\)。故有可执行内边给 \(H_{n-1}\le H_n^{1-1/(n-d)}R^{1/(n-d)}\)。由 \(H_q=I\) 递推，各层的原 \(I\) 指数恰为 \((k-d)/(q-d)\)，最后一轮上界为 \(R\)。同链每一层的完整风险又至多 \(U_d\le U_2\le4\sqrt{IR}\le4L_k\)，从而 \(H_k\le4B'_k\)。所用二元乘积与两胞平坦界都允许闭坐标、正质量和并列。全源共同支撑为五时，各行分别至多使用两个标签仍容许本轮的反例。

\(R=0\) 时所有行共享纯标签，所有层为零。\(I=0<R\) 时每行纯，胞数超过声明 \(d\) 时总有同标签纯胞可并，至 \(d\) 维持零风险并达精确最优；两端按冻结定义直接取值。\(I=R>0\) 时细化单调性的两端相等，全部层都达到同一风险。全域负向由正且不等的原风险源给出。M75 的旧分母和 M73 的自由终点均按原范围保留；G8、外部原创性、实际路由和训练收益还需各自证据。

## 5　实际送审文件与来源

核验三份冻结文件、主稿、两附录、结果、失败与成本、三份实际首稿、三套改前字节与差异、来源和基线。19 项当前文件与 19 份原件逐一比较字节，且与原／当前／原件三套哈希字段相符。重建的三个统一差异逐字匹配提交文件，边界稿的一份保留了两条系统时间戳。送审前作者科学 0、措辞 3（主稿 2，边界稿 1）、排版 0，另有一次成本台账更新。送审前的只读差异核验因起初遗漏时间戳重试 1 次。上述均与正式计数分列，送审后修改记录为空。

### 39 项本地文件

| 路径 | SHA256 |
|---|---|
| `QUESTION.md` | `66d95bffc8272ba83855973ec3f26f323cdc666b858d19ba7ec7116b15b3459e` |
| `DISPATCH.json` | `e3583e61752eb312521b0df3e92979a39dc6ab761117addeb091e65ed8fe4c9d` |
| `DISPATCH_MESSAGE.md` | `5e7210169cf242e07f3aeddee75af0d36beca6484a7716e7549ef2338d6223a3` |
| `THEORY.md` | `7d7e30cbc130a039f4fc22234096a1a8dfa82204749ecf8faf3c6e4f56eae674` |
| `kernel_note.md` | `305efda62986d620c4cd481d44f760f618d0397f53fee18b6f7f00fecee9a411` |
| `obstruction_note.md` | `ba0c72a61e70373132efea9dfec9a75db6df54a94b1af516c302f8a27d7b78a0` |
| `RESULT_ZH.md` | `902dea907300d3ee2220b5480484d1f0b59316776b0e8ead53ee39c51d2fa44f` |
| `FAILED.md` | `b73e35180201936bbec0e57d2170dcccfed9e1bafdc1fdebfb036a54ac6fc555` |
| `COSTS.md` | `20d180001255a7a7c41f2487cedb9aec602d7897c4a3665fd0c4171259803e22` |
| `SOURCE_BINDINGS.json` | `c647d1a64553e1918a5f30ef7eada958ae2285f8a0494406e42aa3d2ecc38e55` |
| `THEORY_first_draft.md` | `be4fca4d5e56dc9de1990f38e109e813902b44686018d7e15d511eb972f85ee5` |
| `kernel_first_draft.md` | `268de95bb89c01a1de54ce1c472331c87cfda771e43dbb1fb09899d16811b108` |
| `obstruction_first_draft.md` | `6c641b725bc59f339d0c54bb2cc2b4e31b48df1bcbe6ab540447a625a3426525` |
| `THEORY_before_notation_clarification.md` | `5865c896aab3d16f4da14f45a0b72c065474bc1b05e534037a32f2708fa2db63` |
| `THEORY_notation_clarification.diff` | `d1657bac7419bda3b5ca274f8e3416016cd6a5245d0b9772472a0cdd6f982c37` |
| `obstruction_before_denominator_wording.md` | `7937f7713e3cbc2c0ad2470b2446a581ae715ce19d086d6ffee4e62509629cf8` |
| `obstruction_denominator_wording.diff` | `61ec51526b92ec184e7d0a4c5755fbe4cf0bf1638df603596476fc73e7fa53a9` |
| `COSTS_before_author_totals.md` | `e465a363d177bd9ec752aea91716e925d621e49a0902c4a0f795dfa05be8c5b3` |
| `COSTS_author_totals.diff` | `0a64dbc0c967b6e158daff41e5f8109ce0bd0caffbd6d91a5d5538c69519b4a3` |
| `original_baseline/QUESTION.md` | `66d95bffc8272ba83855973ec3f26f323cdc666b858d19ba7ec7116b15b3459e` |
| `original_baseline/DISPATCH.json` | `e3583e61752eb312521b0df3e92979a39dc6ab761117addeb091e65ed8fe4c9d` |
| `original_baseline/DISPATCH_MESSAGE.md` | `5e7210169cf242e07f3aeddee75af0d36beca6484a7716e7549ef2338d6223a3` |
| `original_baseline/THEORY.md` | `7d7e30cbc130a039f4fc22234096a1a8dfa82204749ecf8faf3c6e4f56eae674` |
| `original_baseline/kernel_note.md` | `305efda62986d620c4cd481d44f760f618d0397f53fee18b6f7f00fecee9a411` |
| `original_baseline/obstruction_note.md` | `ba0c72a61e70373132efea9dfec9a75db6df54a94b1af516c302f8a27d7b78a0` |
| `original_baseline/RESULT_ZH.md` | `902dea907300d3ee2220b5480484d1f0b59316776b0e8ead53ee39c51d2fa44f` |
| `original_baseline/FAILED.md` | `b73e35180201936bbec0e57d2170dcccfed9e1bafdc1fdebfb036a54ac6fc555` |
| `original_baseline/COSTS.md` | `20d180001255a7a7c41f2487cedb9aec602d7897c4a3665fd0c4171259803e22` |
| `original_baseline/SOURCE_BINDINGS.json` | `c647d1a64553e1918a5f30ef7eada958ae2285f8a0494406e42aa3d2ecc38e55` |
| `original_baseline/THEORY_first_draft.md` | `be4fca4d5e56dc9de1990f38e109e813902b44686018d7e15d511eb972f85ee5` |
| `original_baseline/kernel_first_draft.md` | `268de95bb89c01a1de54ce1c472331c87cfda771e43dbb1fb09899d16811b108` |
| `original_baseline/obstruction_first_draft.md` | `6c641b725bc59f339d0c54bb2cc2b4e31b48df1bcbe6ab540447a625a3426525` |
| `original_baseline/THEORY_before_notation_clarification.md` | `5865c896aab3d16f4da14f45a0b72c065474bc1b05e534037a32f2708fa2db63` |
| `original_baseline/THEORY_notation_clarification.diff` | `d1657bac7419bda3b5ca274f8e3416016cd6a5245d0b9772472a0cdd6f982c37` |
| `original_baseline/obstruction_before_denominator_wording.md` | `7937f7713e3cbc2c0ad2470b2446a581ae715ce19d086d6ffee4e62509629cf8` |
| `original_baseline/obstruction_denominator_wording.diff` | `61ec51526b92ec184e7d0a4c5755fbe4cf0bf1638df603596476fc73e7fa53a9` |
| `original_baseline/COSTS_before_author_totals.md` | `e465a363d177bd9ec752aea91716e925d621e49a0902c4a0f795dfa05be8c5b3` |
| `original_baseline/COSTS_author_totals.diff` | `0a64dbc0c967b6e158daff41e5f8109ce0bd0caffbd6d91a5d5538c69519b4a3` |
| `review_baseline.json` | `aceac5c21d16f7772abddc82facc3782f05d4973a34d78d7bb3a16d59faabe47` |

### 8 项轮外来源

来源表另有三个轮内冻结文件，已列于上一表。轮外文件用于授权状态、先前接收范围及已有工具适用域与版本核验。

| 路径 | SHA256 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../round75_binary_exact_terminal_joint_chain/COORDINATOR_ACCEPTANCE.json` | `740154ded1c667ba3ca29f9121446a99deaf0991f5d37a70b474973aa2993193` |
| `../round75_binary_exact_terminal_joint_chain/THEORY.md` | `5cee821323b28c9a46d0cdf264ef36bec3939650613f58f64bedad796f710d68` |
| `../round53_true_merge_guard/THEORY.md` | `1930e81c2fb9d826ceb0a4d682e863f0ce025c17a6791c9b8a968619e8476374` |
| `../round71_general_posterior_terminal/THEORY.md` | `a1cf200273abf8343fd9d9e2476ba327e963cc57bbfd9ed77f396c0ea8b95bea` |
| `../round74_exact_terminal_joint_chain/obstruction_note.md` | `45b0698b252e2ea62af5150c7af9513fdb80f8f1622e3d838ee86427086d60c1` |
| `../round73_joint_power_log_chain/THEORY.md` | `d21b36eb1266ed3ff37a654815f50a766fadd96708912598395c39cce8584a73` |
