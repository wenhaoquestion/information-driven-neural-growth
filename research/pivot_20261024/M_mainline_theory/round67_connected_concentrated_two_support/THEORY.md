# M67：完整混合跨界输入的投影容量接口与受限平方根界

P09-M67-CONNECTED-CONCENTRATED-TWO-SUPPORT；2026-10-28。

**冻结的 M67 全域仍未解决。** 本稿证明一个新的条件容量接口：外部输入真实连接同一核标签与互异新叶，保留其完整二元聚合代价，仅按新叶概率质量支付打包的叶条件熵。它不要求叶端占优，不拆输入、不以纯标签代替混合边。由此得到无纯输入、父集中度可无界的一类原源满足 \(U_d\le4\sqrt{IR}\)。额外的可核熵预算不是 M67 自动条件；本稿给出域内严格失败且具有便宜原分区的例子，明确区分接口缺口与全分区反例。

## 1. 原对象与混合跨界输入

自然对数下定义
\[
F(v)=\left(\sum_c v_c\right)\ln\left(\sum_c v_c\right)-\sum_c v_c\ln v_c,\qquad
I=\sum_iF(m_ip_i),\quad R=F\!\left(\sum_i m_ip_i\right),\quad 0\ln0=0.
\tag{1}
\]
总质量为 1；\(U_d\) 始终是全部原不可分输入的非连续 at-most \(d\) 胞分区的最小完整风险。以下每个方案都是这一允许类的成员，不限制最优解必须采用它。

先给一般接口。取一组核输入，其任一实际分区 \(\mathcal P\) 有 \(m\) 个非空胞、完整风险 \(W(\mathcal P)\)。其余 \(a\) 个原输入分别为
\[
v_j=A_je_c+B_je_{\ell_j},\qquad A_j>0,\ B_j>0,\quad
\mu_j=A_j+B_j,\quad \varepsilon_j=B_j/\mu_j.
\tag{2}
\]
标签 \(c\) 属于核；各 \(\ell_j\) 彼此不同，且不出现在核或其他桥输入中。桥在全文只指式 (2) 的完整原输入，不能分流两端。令
\[
J=\sum_jF_2(A_j,B_j)=\sum_j\mu_jh(\varepsilon_j),\qquad
P=F_2(A,B),\quad A=\sum_jA_j,\ B=\sum_jB_j.
\tag{3}
\]
这里 \(F_2\) 是同一 \(F\) 在二元向量上的值，\(h\) 是二元熵。\(J\) 是全部桥原内部熵，\(P\ge J\) 是将桥标签投影为“核标签 \(c\)／新叶”后全部聚合的完整二元熵。\(P\) 一般不能由 \(J\) 的绝对常数倍控制。

## 2. 新接口：按叶概率质量付费的真实容量交换

**引理 1。** 对整数 \(1\le h<a\)、\(b\ge2\)，按 \(B_j\) 从大到小保留前 \(h\) 条桥各为一胞，把其余原桥恰打包成 \(\lceil(a-h)/b\rceil\) 个非空组，每组至多 \(b\) 条。连同核分区得到实际胞数
\[
m+h+\left\lceil\frac{a-h}{b}\right\rceil
\tag{4}
\]
及完整风险界
\[
\mathcal R(\mathcal Q)\le W(\mathcal P)+J+\Delta_{\rm bin}+B_{\rm tail}\ln b
\le W(\mathcal P)+P+\frac{R\ln b}{\ln(h+1)},
\quad 0\le\Delta_{\rm bin}\le P-J.
\tag{5}
\]
其中 \(\mathcal R(\mathcal Q)\) 为该实际分区的完整风险；叶条件熵已用 \(B_{\rm tail}\ln b\) 放大。原内部熵 \(J\) 没有消失。

**证明。** 对每个实际桥组 \(G\)，写 \(A_G=\sum_{j\in G}A_j\)、\(B_G=\sum_{j\in G}B_j\)。熵的链式恒等式给出
\[
F\!\left(\sum_{j\in G}v_j\right)
=F_2(A_G,B_G)+F((B_j)_{j\in G}).
\tag{6}
\]
这只是同一聚合向量的风险分解，不是生成或路由新的端点输入。全体桥组的二元项等于 \(J+\Delta_{\rm bin}\)。\(F_2\) 的超可加性给出 \(0\le\Delta_{\rm bin}\le P-J\)。保留的单桥胞叶项为 0；尾组叶项不超过 \(B_G\ln b\)。求和即得 (5) 的第一个界。

因为新叶独有，全父坐标准确为 \(\theta_{\ell_j}=B_j\)。排序后每个尾 \(B_j\le1/(h+1)\)，故
\[
B_{\rm tail}\ln(h+1)
\le\sum_{j>h}B_j\ln(1/B_j)\le R.
\tag{7}
\]
这里用的是总父熵的实际坐标项，不是原桥整质量 \(\mu_j\)，也未假定叶端优势 \(\varepsilon_j\ge\kappa\)。将 (7) 代入完成证明。若全部桥保留，则容量为 \(m+a\)，桥完整风险准确为 \(J\le P\)，不使用尾部公式；\(h=0\) 时不能使用含 \(\ln(h+1)\) 的界。

与旧纯储备或优势叶条件交换的区别是：即使全部 \(\varepsilon_j\to0\)，尾费也没有 \(1/\kappa\) 因子；相应的二元聚合上界 \(P-J\) 必须单独保留。它不是对一般源免费提供分解或预算的结论。

## 3. 受限无纯输入定理

**定理 2。** 核有 \(n\ge4\) 个实际标签、\(q_0\ge n+2\) 个原输入，归一化质量 \(\omega_i>0\)、和为 1；每个核输入恰有两个严格正后验坐标，支撑多重图连通。核父分布满足
\[
\theta^0=\sum_i\omega_ip_i,\qquad \max_c\theta^0_c\le2/n.
\tag{8}
\]
核实际总质量为 \(0<t<1\)。添加 \(a\ge1\) 条式 (2) 的完整混合桥，均连到同一个核标签 \(c\)，总桥质量为 \(1-t\)。令
\[
d=n+a,\qquad q=q_0+a\le2d.
\tag{9}
\]
在额外可核条件
\[
P\le2J
\tag{10}
\]
下，存在真实原分区及其合法同一合并链，使
\[
\boxed{U_d\le4\sqrt{IR}.}
\tag{11}
\]
所有质量及核偏置任意，桥偏置只受 (10) 限制；无统一端点距离下限。定理不需限制全父最大坐标，因而其与 \(\max_c\theta_c>2/d\) 的交集是 M67 内的受限正向。该交集包含 \(d\max\theta_c\to\infty\) 的源，见第 6 节。没有证明任意 M67 源具有这里的核／桥结构或满足 (10)。

### 3.1 完整熵与共享标签父风险

对核输入选一最大后验标签 \(g_i\)，并列固定任选；令小端概率 \(\eta_i=1-p_i(g_i)\in(0,1/2]\)，
\[
D=\sum_i\omega_i\eta_i,\quad K=\sum_i\omega_i h(\eta_i),\quad
I=tK+J,\quad 2(\ln2)D\le K\le h(D),\quad h(D)\le2\sqrt D.
\tag{12}
\]
前两界来自二元熵凹性与端点弦界；最后一界可由
\(-D\ln D\le(2/e)\sqrt D\le\sqrt D\) 及
\(-(1-D)\ln(1-D)\le D\le\sqrt D\) 得出。严格二点正概率保证 \(D,K,J,I>0\)。

设 \(R_0=H(\theta^0)\)、\(L=\ln n\)、\(z=R/t\)。由 (8) 及熵凹性，
\[
R_0\ge\ln(n/2),\qquad R\ge tR_0,\qquad
z\ge\ln(n/2)\ge L/2,\qquad R\ge I.
\tag{13}
\]
核与桥共享 \(c\)，不能沿用互异纯标签时父熵的可加等式；(13) 只用两个归一化总体分布混合的熵凹性。后面的叶尾支付仍用准确坐标 (7)。

### 3.2 第一个实际方案与打包原理

核按 \(g_i\) 分至多 \(n\) 胞，全部桥各为单胞，容量至多 \(d\)。令 \(Y\) 为核随机标签、\(G=g_X\)，错误事件概率为 \(D\)。条件熵链式关系给 \(H(Y\mid G)\le h(D)+D\ln(n-1)\)。因而
\[
U_d\le J+t[h(D)+DL]\le P+t[h(D)+DL].
\tag{14}
\]
这是含原核内部熵的完整风险，没有删除错误事件成本。

另将每至多 \(b\) 个原核输入合一，组内熵增量至多组质量乘 \(\ln b\)：其增量准确为质量乘该组原输入编号与标签的互信息。故核恰分成 \(\lceil q_0/b\rceil\) 个非空组后，完整风险不超过 \(tK+t\ln b\)。以下始终保留 \(tK\)。

## 4. 三个容量分支共同给出加性界

先证明不依赖 (10) 的真实分区上界
\[
U_d\le P+4\sqrt{tKR}.
\tag{15}
\]

**小核 \(4\le n\le15\)。** 使用 (14)。由 (12)–(13)、\(z\ge\ln2\)、\(\ln2\ge2/3\)、\(L\le4\ln2\)，
\[
\frac{h(D)}{\sqrt{Kz}}\le\frac{\sqrt2}{\sqrt{(\ln2)z}}
\le\frac32\sqrt2,\qquad
\frac{DL}{\sqrt{Kz}}\le\sqrt{\frac{L}{2\ln2}}\le\sqrt2.
\tag{16}
\]
\(\ln2\ge2/3\) 可由凸函数 \(1/x\) 在 \([1,2]\) 积分的中点下界证明。两项和 \((5/2)\sqrt2<4\)，得到 (15)。

**大核、桥少 \(n\ge16,\ a<n\)。** (9) 给 \(q_0\le2n+a<3n\)。核恰打包为 \(\lceil q_0/3\rceil\le n\) 个三输入以内的组，桥全部单胞，容量至多 \(d\)，风险至多 \(J+t(K+\ln3)\)。与 (14) 比较两个完整方案，使用 \(K\le h(D)\)，得到
\[
U_d\le P+t\{h(D)+\min(DL,\ln3)\}
\le P+t[h(D)+\sqrt{DL\ln3}].
\tag{17}
\]
此时 \(z\ge3\ln2\)，且
\[
\frac{h(D)}{\sqrt{Kz}}\le\sqrt{3/2}<2,\qquad
\frac{\sqrt{DL\ln3}}{\sqrt{Kz}}\le\sqrt{\frac{\ln3}{\ln2}}<\sqrt2<2.
\tag{18}
\]
得到 (15)。

**大核、桥多 \(n\ge16,\ a\ge n\)。** 令 \(k=\lfloor a/4\rfloor\)，按实际叶质量 \(B_j\) 保留前 \(k\) 条桥各一胞，其余恰分成 \(\lceil(a-k)/4\rceil\) 个至多四桥的非空组。桥胞数满足
\[
k+\left\lceil\frac{a-k}{4}\right\rceil
\le\frac{7a}{16}+\frac34\le\frac a2,
\tag{19}
\]
因而至多 \(\lfloor a/2\rfloor\)。由 \(k+1>a/4\ge n/4\ge\sqrt n\)，引理 1 给桥完整风险至多 \(P+2(\ln4)R/L\)。

核恰打包为 \(\lceil q_0/2\rceil\) 个至多两输入的非空组。实际总容量
\[
\left\lceil\frac{q_0}{2}\right\rceil+\left\lfloor\frac a2\right\rfloor
\le\left\lceil\frac{q_0+a}{2}\right\rceil\le d,
\tag{20}
\]
总风险至多 \(P+tK+t\ln2+2(\ln4)R/L\)。与 (14) 选择一个完整实际方案，得到
\[
U_d\le P+t\left[h(D)+
\min\left(DL,\ln2+\frac{2(\ln4)z}{L}\right)\right].
\tag{21}
\]
由 \(L\le2z\)，后一个最小值不超过
\[
\min\left(DL,\frac{3(\ln4)z}{L}\right)
\le\sqrt{6(\ln2)Dz}\le\sqrt{3Kz}.
\tag{22}
\]
再用 (18) 第一界，\(\sqrt{3/2}+\sqrt3<4\)，完成 (15)。没有把某个分区的容量和另一个分区的风险拼成一份见证；每次只在两个合法分区中选风险较小者。

## 5. 吸收跨界二元熵与合法同链

由 \(I=tK+J\)、\(R\ge I>0\)，
\[
4\sqrt{IR}-4\sqrt{tKR}
=\frac{4\sqrt R\,J}{\sqrt I+\sqrt{I-J}}\ge2J.
\tag{23}
\]
在 (10) 下，(15) 立刻给出 (11)。这是对桥原内部熵新增预算的结算，没有把当前完整熵换回核原熵。

一个便于验证、允许趋近纯端点的充分条件是：存在随源变化的 \(0<\varepsilon\le1/4\)，所有桥叶比例满足
\[
\varepsilon\le\varepsilon_j\le2\varepsilon.
\tag{24}
\]
设桥总质量 \(M=1-t\)、平均叶比例 \(\bar\varepsilon=\sum_j\mu_j\varepsilon_j/M\)。二元熵在 \([0,1/2]\) 上递增，且凹性给 \(h(2\varepsilon)\le2h(\varepsilon)\)，故
\[
P=Mh(\bar\varepsilon)\le Mh(2\varepsilon)
\le2Mh(\varepsilon)\le2J.
\tag{25}
\]
该条件不要求桥质量相同或偏置相同，\(\varepsilon\) 可任意趋零。

所有输出均是原不可分输入的 at-most \(d\) 胞分区。因 \(q\ge d+2\)，可沿终胞内原输入子集细分到恰 \(d\) 胞，超可加性保证风险不增；然后只在每个终胞内逐对合并原输入，恰 \(q-d\) 步得到同一终点。这不提供 M63 逐层指数、G8 独立预算或训练收益。

## 6. 本域内集中度无界的严格混合实例

取整数 \(n\ge7\)，核为 \(n\) 标签完整图，每条边归一化质量 \(1/\binom n2\)、后验两端各 \(1/2\)。于是 \(q_0=\binom n2\)、\(\theta^0_c=1/n\)。取
\[
t=1/n,\quad a=q_0-2n=n(n-5)/2\ge n,\quad
d=n+a=q_0-n,\quad q=q_0+a=2d.
\tag{26}
\]
每条桥连核标签 \(1\) 与其独有新叶，质量均为 \((1-t)/a\)，叶比例
\[
\varepsilon_j=e^{-n}\left(1+\frac{j}{2a}\right),\qquad 1\le j\le a.
\tag{27}
\]
所有质量和两端概率严格正；图连通、恰 \(d\) 个实际标签，无纯输入。式 (24) 以 \(\varepsilon=e^{-n}\) 成立。因 \(e^n\ge1+n\ge8\)，各叶比例不超过 \(2e^{-n}\le1/4\)，故
\[
\theta_1\ge(1-1/n)(3/4)>1/2>2/d,\qquad
d\max_c\theta_c\ge d/2\longrightarrow\infty.
\tag{28}
\]
这是定理覆盖范围的解析证书，不是科学采样或全域反例；仅用固定集中度阈值不能概括该子类。

## 7. 预算不自动成立，亦不构成反例

取 \(0<\delta<1/4\)。核是四标签完整图的六条平衡边，总质量 \(t=\delta\)；再加两条桥 \(c\!-\!5,c\!-\!6\)，各质量 \((1-\delta)/2\)，叶比例分别为 \(\delta,1-\delta\)。则
\[
d=6,\quad q=8,\quad \theta_c=1/2-\delta/4>1/3=2/d.
\tag{29}
\]
所有原输入恰二点、两端概率及质量正，支撑图连通。桥量与全原熵为
\[
P=(1-\delta)\ln2,\quad J=(1-\delta)h(\delta),\quad
I=\delta\ln2+J\longrightarrow0,\quad R\longrightarrow\ln2.
\tag{30}
\]
所以 \(P/J\to\infty\)，且 \(P/\sqrt{IR}\to\infty\)。这否定了从冻结域条件自动推出 (10) 的尝试，也说明仅使用加性上界 (15) 不能统一闭合。

但保留两条桥各自为胞、整个核一胞，只需 3 胞，完整风险
\[
\delta\ln4+J\le2I.
\tag{31}
\]
故此源实际 \(U_d/\sqrt{IR}\le2\sqrt{I/R}\to0\)。它是条件不自动成立的证书，并明确排除了将它误报为全域负向的可能。

## 8. 未解范围、归因与交付

一般 M67 源未必有独有叶桥、共同核端点或满足 (8) 的实际核；即使有上述分解，桥偏置也未必满足 (10)。没有证明一般分解及其完整代价可同时实现。重边星图的逐叶、逐多数或阈值策略尚未闭合；坏策略不意味着全部原分区坏。M67、一般 M66 和 M65 仍开放，本轮没有全分区发散反例。

新内容是引理 1 的完整混合边投影支付、在同一实际分区中实现的容量交换、其可核预算下的无纯受限定理，以及第 7 节的域内条件失败证书。M66 已接收的核多数熵估计、三输入打包和整数容量框架按来源归因，不把复用或常数 4 本身单计为新科学。

正向作者提出并推导新接口与受限推论；边界作者核算接口并给出第 7 节严格实例，同时保留星图探索缺口；主作者整合完整证明、共享标签熵下界与范围。三者均为作者。稳定稿只交一名未参与本轮推导者进行一次正式独立复核。

作者过程见 [kernel_note](kernel_note.md)、[obstruction_note](obstruction_note.md) 和 [FAILED](FAILED.md)，执行费用见 [COSTS](COSTS.md)，来源版本见 [SOURCE_BINDINGS](SOURCE_BINDINGS.json)。全部科学数值、枚举、采样、扫描、模拟、训练、外部检索、安装、付费及上传为 0。模型容量中断单列运行故障，未改模型或增加科学失败。未重开关闭的方法，未干涉或重派 R16，仅写当前轮目录；完成后等待协调接收，不自行续题或向其他用户聊天发消息。
