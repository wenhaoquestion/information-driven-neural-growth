# M72：同一真实合并链的全容量对数风险曲线

任务 P09-M72-SAME-CHAIN-LOG-RATIO-CURVE。

**全部冻结源存在同一条合法原指标合并链，使每个整数层同时满足**
\[
\boxed{\mathcal R(\mathcal Q_k)\le32\sqrt{IR[1+\ln(q/k)]},
\qquad d\le k\le q.}
\tag{1}
\]
常数独立于声明维数、输入数、容量比、质量、后验及支撑数。
每步恰合并两个当前非空胞，所有层共用原源的内部熵 \(I\) 与父熵 \(R\)。

实质新增是固定二元原分区证书与一条最大基数细化序列的兼容：
二元证书只选择一次，之后所有细层的二元风险均由它控制；
同一状态恢复全部原标签的费用则由当前胞的原输入个数控制。
各容量单独的终端参数推广并不充当本轮全链证明。

最新 live STOP 为 finish_current_then_pause，当前 M72 列在允许收尾任务内。
本稿只完成当前冻结批次；当前批次完成后暂停，不自行开启后继。

## 1. 原量、风险单调性与闭端点

声明 \(d\ge2\)，原输入数 \(q>2d\)。每条原输入不可分，
\(m_i>0\)、\(\sum_i m_i=1\)，后验 \(p_i\in\Delta_d\) 任意闭。
纯输入、零坐标、缺失标签、并列、任意小质量及任意增长支撑均允许。
令 \(v_i=m_ip_i\)，所有对数自然，\(0\ln0=0\)，
\[
F(v)=\|v\|_1\ln\|v\|_1-\sum_jv_j\ln v_j,\qquad
I=\sum_iF(v_i),\qquad
\theta=\sum_i v_i,\quad R=F(\theta).
\tag{2}
\]
对真实原指标分区，
\[
\mathcal R(\mathcal Q)=\sum_{S\in\mathcal Q}F\!\left(\sum_{i\in S}v_i\right).
\]
熵凹性给 \(I\le\mathcal R(\mathcal Q)\le R\)；细化原指标胞使风险不增。
此处始终是包含内部熵的完整风险。

若 \(I=0\)，每条原后验纯。按实际纯标签分组得 \(s\le d\) 个零风险胞。
在这些纯胞内部每次二分到原单胞；倒序从 \(q\) 截到恰 \(d\)，
得到所有层均零的真实链。\(R=0\) 包含于此，且同样不对零作商。
若 \(I=R>0\)，每份原分区风险恰为 \(R\)；
任意合法链满足 (1)，常数甚至为 \(1\)。

以下只需 \(0<I<R\)。写
\[
\kappa=\ln2,\qquad A=\sqrt{IR},\qquad
L=1+\ln(q/d),\qquad L_k=1+\ln(q/k),\qquad T_k=A\sqrt{L_k}.
\tag{3}
\]
于是 \(1\le L_k\le L\)、\(I\le A\le T_k\)。

## 2. 每个整数层的最大原基数引理

**引理 1。** 固定一份含 \(s\) 个非空胞的原指标分区。
反复选择当前原输入个数最多的胞，将其按固定指标顺序分为
\(\lfloor n/2\rfloor,\lceil n/2\rceil\) 两个非空胞；
并列按固定规则处理。只要尚非全部单胞，便有可分胞。
每次胞数增加一，最终到 \(q\)，故倒序是逐次合并两胞的实际链。

在这份实际细化序列的 \(k\) 胞状态，记最大胞基数为 \(M_k\)。
最大胞基数随细化不增。当前至多 \(s\) 胞是仍未被分裂的初始胞。
其他当前胞在生成时由当时最大胞等分而来，该父胞基数至少为当前 \(M_k\)，
故每个这样的当前胞基数至少为 \((M_k-1)/2\)。因而
\[
q\ge(k-s)(M_k-1)/2,\qquad
M_k\le1+\frac{2q}{k-s}\quad(k>s).
\tag{4}
\]
特别地，
\[
k\ge2s\quad\Longrightarrow\quad
M_k\le1+4q/k\le5q/k,\qquad \ln M_k\le2L_k.
\tag{5}
\]
最后用 \(q/k\ge1\)、\(\ln5<2\)。
若初始每胞至多 \(B\) 个原输入，则全过程另有 \(M_k\le B\)。
本引理是一条固定序列的逐层性质，不是按容量另选分区。证毕。

任意一胞 \(S\) 含至多 \(M\) 个原输入时，输入编号熵界给
\[
F\!\left(\sum_{i\in S}v_i\right)
\le\sum_{i\in S}F(v_i)+m_S\ln M,\qquad m_S=\sum_{i\in S}m_i.
\tag{6}
\]
所以从全源一胞开始使用引理 1，因所有保留层 \(k\ge d\ge2\)，
可得到同一条通用链，全部层满足
\[
\mathcal R(\mathcal Q_k)\le\min\{R,I+2L_k\}.
\tag{7}
\]

## 3. 固定二元证书在任意细层的完整恢复

使用 M71 已接收的闭二元两胞接口（该引理明确不限制原输入数）：
任意正质量二元原输入块，总内部熵 \(J\)、二元父熵 \(K\)，
存在至多两个实际原指标胞，完整二元风险至多
\[
4\sqrt{JK}.
\tag{8}
\]
局部质量无需为 \(1\)，该式齐次；\(J=0\) 按纯二元标签分组，
\(K=0\) 包含在内。该旧接口不单独记作本轮新科学。

现固定若干不交原输入父块 \(S\)，各块指定一个标签 \(h_S\)，
暂不要求它在每条后验中占优。
令
\[
\epsilon_i=1-p_i(h_S),\quad
J_S=\sum_{i\in S}m_i h(\epsilon_i),\quad
D_S=\sum_{i\in S}m_i\epsilon_iH(r_i),\quad
E_S=\sum_{i\in S}m_i\epsilon_i,\quad
K_S=F_2(m_S-E_S,E_S).
\tag{9}
\]
\(r_i\) 是非 \(h_S\) 标签上的归一化后验；
零尾概率的贡献取零，不作归一化。
精确恒等式为 \(I_S=J_S+D_S\)。

对每个固定父块仅应用一次 (8)，得到固定的至多两胞二元骨架。
以后考虑任何细于这些二元胞的原分区，且每个当前胞含至多 \(M\) 个原输入。
二元完整风险随细化不增，故总二元部分始终至多
\[
4\sum_S\sqrt{J_SK_S}\le4\sqrt{IR}.
\tag{10}
\]
这里 \(\sum_SJ_S\le I\)，且每块二元父熵不超过完整父熵；
将未列入块的原输入补成其他组后，
\(\sum_SK_S\le\sum_S F(\sum_{i\in S}v_i)\le R\)。
不同父块可用不同指定标签，比较逐块进行，不要求全源同一二元映射。

在一个当前胞 \(C\subseteq S\) 上，令尾质量 \(e_C=\sum_{i\in C}m_i\epsilon_i\)。
完整原标签熵精确分为二元熵和尾事件条件熵。
当 \(e_C>0\)，按尾事件中的原输入编号展开，
\[
e_CH(\text{尾混合})
\le\sum_{i\in C}m_i\epsilon_iH(r_i)
 +e_CH((m_i\epsilon_i/e_C)_{i\in C})
\le\sum_{i\in C}m_i\epsilon_iH(r_i)+e_C\ln M.
\tag{11}
\]
\(e_C=0\) 时该项为零。对同一实际细分区求和得到
\[
\mathcal R_{\rm blocks}
\le4A+\sum_SD_S+\left(\sum_SE_S\right)\ln M.
\tag{12}
\]
这是任意尾支撑数的完整恢复；输入编号数至多 \(M\)，不以标签支撑数代替它。

若每条 \(p_i(h_S)>1/2\)，二元熵弦界给
\(E_S\le J_S/(2\kappa)\)。若块是按 MAP 标签形成，则指定标签可以不大于 \(1/2\)；
(9)—(12) 仍成立，此时只用全源
\[
E_{\rm MAP}=\sum_i m_i(1-\max_jp_i(j))\le I,
\tag{13}
\]
因为 \(H(p_i)\ge-\ln\max_jp_i(j)\ge1-\max_jp_i(j)\)。
不将优势输入专用的半概率条件强加给一般 MAP 父块。

对于另一组固定坏输入，若每个当前坏胞至多含 \(M\) 个原输入，
(6) 同时给
\[
\mathcal R_{\rm bad}\le I_{\rm bad}+m_{\rm bad}\ln M.
\tag{14}
\]
好坏输入不交，各项在同一个当前状态相加。局部 \(J,K,D,E\) 一次定义，
没有以当前聚合熵重置原 \(I\)。

当 \(d=2\) 时，直接对全源使用 (8) 得至多两胞。
在这些胞内细化到恰两胞、再到原单胞，倒序取 \(q\to2\)。
所有层风险不超过 \(4A\le4T_k\)，完成此维数。下文可设 \(d\ge3\)。

## 4. 通用链覆盖的两个原预算分支

若 \(I\ge\kappa\)，对 (7) 使用
\(\min(R,x+y)\le x+\min(R,y)\) 与
\(\min(x,y)\le\sqrt{xy}\)，得
\[
\mathcal R(\mathcal Q_k)
\le I+\sqrt{2RL_k}
\le\left(1+\sqrt{2/\kappa}\right)T_k<3T_k.
\tag{15}
\]
可用 \(\kappa\ge2/3\) 验证最后常数。

以下 \(I<\kappa\)。固定一次原参数
\[
\alpha=\frac14\sqrt{\frac{I}{RL}},\qquad
\rho=2^{-1/\alpha},\qquad
I=16\alpha^2RL,\qquad \alpha R=\frac A{4\sqrt L}.
\tag{16}
\]
\(0<\alpha\le1/4\)。若 \(\alpha R\ge\kappa/4\)，则 \(A\ge\kappa\sqrt L\)，
全部层都有 \(2L_k\le(2/\kappa)T_k\)。
同一通用链 (7) 因此满足
\[
\mathcal R(\mathcal Q_k)\le(1+2/\kappa)T_k\le4T_k.
\tag{17}
\]

以后只需 \(I<\kappa\)、\(\alpha R<\kappa/4\)。
按原声明的全部标签定义
\[
C=\{j:\theta_j\ge\rho\},\quad c=|C|,\qquad
D=\{j:\theta_j<\rho\},\quad r=d-c,\quad
\beta=\sum_{j\in D}\theta_j.
\tag{18}
\]
缺失标签属于 \(D\)，质量和熵项为零。
稀有正坐标的自信息大于 \(\kappa/\alpha\)，所以
\[
\beta\le\alpha R/\kappa<1/4,\qquad c\ge1,\qquad c\rho\le1.
\tag{19}
\]
所有层使用同一 \(C,D,\alpha,\rho\)。

## 5. 多稀有标签分支 \(r\ge5c\)

原输入分为互不交的
\[
\mathcal B_0=\{i:p_{\max,i}\le1/2\},\qquad
\mathcal B_1=\{i:p_{\max,i}>1/2,\ \text{唯一主标签在 }D\},
\quad \mathcal B=\mathcal B_0\cup\mathcal B_1.
\]
剩余为好类 \(\mathcal A\)，各条有唯一常规主标签且概率大于 \(1/2\)。
记原内部熵为 \(I_A,I_B,I_0\)，其中 \(I_0\le I_B\)、\(I_A+I_B=I\)。
弥散输入熵至少为 \(\kappa\)，稀有主端输入至少一半质量在稀有标签，故
\[
m_B\le I_0/\kappa+2\beta
\le I_0/\kappa+2\alpha R/\kappa,\qquad
E_A\le I_A/(2\kappa).
\tag{20}
\]

固定 \(B=\lceil4q/d\rceil\)。按每个常规主标签分别将好输入依固定原顺序
划为至多 \(B\) 个原输入的父块；每块固定选择 (8) 的至多两胞。
将全部坏输入按同一大小上限打包为单胞。
令 \(N_h,N_A,N_B\) 为原输入个数（不是质量），所得非空胞总数 \(s\) 满足
\[
s\le2\sum_{h\in C}\lceil N_h/B\rceil+\lceil N_B/B\rceil
\le2q/B+2c+1
\le d/2+2c+1\le d.
\tag{21}
\]
空类的上取整为零；最后用 \(d=c+r\ge6c\)、\(c\ge1\)，
即 \(d/2-2c-1\ge c-1\ge0\)。
每个实际胞基数至多 \(B\)。

在这些固定胞内部任意逐次二分到恰 \(d\) 胞（已有 \(d\) 胞则不操作），
之后使用引理 1 的最大胞等分到 \(q\) 单胞。
由于 \(q>d\)，需要增加胞时必有非单胞可分。
整段每步都增加一个胞，倒序 \(q\to d\) 为所求候选链。
所有保留层细于已固定的二元胞或坏胞，且 \(M_k\le B\)。

若 \(k\ge2d\)，由 (5) 得 \(\ln M_k\le2L_k\)。
若 \(d\le k\le2d\)，因 \(B\le5q/d\)，
\[
\ln M_k\le\ln(5q/d)
\le\ln10+\ln(q/k)\le3L_k.
\]
故保守地在全部层统一使用
\[
\ln M_k\le4L_k.
\tag{22}
\]
同一状态的 (12)、(14)、(20) 给
\[
\mathcal R(\mathcal Q_k)
\le\min\left\{R,\ 4A+I+
\left(\frac I\kappa+\frac{2\alpha R}{\kappa}\right)\ln M_k\right\}.
\tag{23}
\]
其中 \(D_A+I_B\le I\)，并用不交预算
\(I_A/(2\kappa)+I_0/\kappa\le I/\kappa\)；
未对同一份原内部熵重复借用。

由 (16)、\(L_k\le L\)，
\((8/\kappa)\alpha R L_k\le(2/\kappa)T_k\)。
结合 \(4A+I\le5T_k\)，(23) 推出
\[
\begin{aligned}
\mathcal R(\mathcal Q_k)
&\le(5+2/\kappa)T_k+
 \min\{R,(4/\kappa)I L_k\}\\
&\le\left(5+2/\kappa+\sqrt{4/\kappa}\right)T_k
<11T_k.
\end{aligned}
\tag{24}
\]
最后用 \(\kappa\ge2/3\)，常数至多 \(8+\sqrt6<11\)。
截取父熵上界的步骤使 \(I L_k>R\) 的层同样覆盖，不需要额外非平凡区间假设。

## 6. 少稀有标签且 \(c\ge2\)：MAP 父与固定二元骨架

现在 \(r<5c\)、\(c\ge2\)。先按每条原后验的 MAP 标签形成分区
\(\mathcal P\)，并列用固定规则，实际胞数 \(s\le d\)。
由 (13)，其错误质量 \(E\le I<\kappa<1\)。
Fano 型条件熵及 \(x\ln(e/x)\) 在 \([0,1]\) 递增给完整风险
\[
\mathcal R(\mathcal P)
\le h(E)+E\ln(d-1)
\le I[1+\ln(1/I)+\ln d].
\tag{25}
\]
至少两个父坐标不小于 \(\rho\)，故
\(R\ge-\ln\max_j\theta_j\ge-\ln(1-\rho)\ge\rho\)。
由 \(d<6c\le6/\rho\) 与 (16)，
\[
\ln d<\ln6+\kappa/\alpha,\qquad
\ln(1/I)\le\kappa/\alpha+2\ln(1/\alpha).
\tag{26}
\]
第二式丢弃了非正项 \(-\ln(16L)\)。
在 \(0<\alpha\le1/4\) 上，
\(1+\ln6<3\)、\(2\ln(1/\alpha)\le1/\alpha\)、
\(3\le3/(4\alpha)\)、\(\kappa<3/4\)，
所以 (25) 的括号小于 \(4/\alpha\)。得到
\[
\mathcal R(\mathcal P)\le4I/\alpha=16A\sqrt L.
\tag{27}
\]
\(R\ge\rho\) 只在此 \(c\ge2\) 分支使用。

对每个 MAP 父指定该父标签，固定选一次 (8) 的二元两胞。
依次执行其中非平凡的父内二分，从 \(\mathcal P\) 得到固定骨架
\(\mathcal T\)，其实际胞数 \(t\le2s\le2d\)。
每次非平凡二分只增加一个胞；若二元核只给一个胞则无需操作。
从 \(\mathcal T\) 开始，再用引理 1 最大胞等分到原 \(q\) 单胞。
这是一条从 \(s\le d\) 到 \(q\) 的逐胞细化序列。
倒序截到恰 \(d\)：

- 若 \(t<d\)，\(d\) 层位于等分阶段；
- 若 \(t\ge d\)，\(d\) 层位于父内二分阶段或骨架处。

所有实际状态都细于 \(\mathcal P\)，全部整数层均出现。

对粗层 \(d\le k\le\min(q,4d)\)，
\(L=L_k+\ln(k/d)\le(1+\ln4)L_k<3L_k\)，所以
\[
\mathcal R(\mathcal Q_k)
\le\mathcal R(\mathcal P)
\le16\sqrt3\,T_k<28T_k.
\tag{28}
\]
粗层不要求所有父二元证书已完成；只用其共同 MAP 父证书。

对细层 \(4d\le k\le q\)，已经在完整骨架之后，
且 \(k\ge2t\)。因此 (5) 给 \(\ln M_k\le2L_k\)。
这时所有层细于同一固定二元骨架，(12) 与
\(D_{\rm MAP}\le I,E_{\rm MAP}\le I\) 给
\[
\begin{aligned}
\mathcal R(\mathcal Q_k)
&\le\min\{R,4A+I+2I L_k\}\\
&\le4A+I+\min\{R,2I L_k\}\\
&\le(5+\sqrt2)T_k<7T_k.
\end{aligned}
\tag{29}
\]
此处没有假设原 MAP 概率大于 \(1/2\)。
若 \(q<4d\)，粗层已覆盖全部；若交界 \(k=4d\) 存在，两种界均有效。
粗细估计属于同一条 \(\mathcal P\to\mathcal T\to\) 单胞的反向链，
未逐层重选分区或原参数。

## 7. 唯一常规标签的小维数分支

剩余 \(c=1,r<5c\)，所以 \(d\le5\)，但 \(q\) 无上界。
\(d=2\) 已在 §3 处理，现为 \(d=3,4,5\)。

沿用 §5 的原好坏分类。全部好输入的唯一主标签相同，
对全部好输入作为一个父块，只选一次二元两胞证书；
全部坏输入放一个原胞。删除空类，固定骨架最多 \(3\le d\) 胞。
在其内部逐次二分补到恰 \(d\) 胞，再最大胞等分到 \(q\)，倒序为真实链。

若 \(k\ge2d\)，引理 1 给 \(\ln M_k\le2L_k\)。
若 \(d\le k\le2d\le10\)，则
\[
\ln M_k\le\ln q=\ln(q/k)+\ln k
\le\ln(q/k)+\ln10\le3L_k.
\tag{30}
\]
因此整条链仍满足 (22)。
好尾质量、坏质量及原预算与 (20)、(23) 完全相同，
(24) 的 \(11T_k\) 界逐层成立。
这里没有要求 \(q\le10\)；受常数控制的是粗层的 \(k\)，不是原输入数。
也没有在 \(c=1\) 时使用不成立的统一父下界 \(R\ge\rho\)。

## 8. 合并所有分支与范围

闭端点、二元维数、通用链两分支，以及
\(r\ge5c\)、\(r<5c,c\ge2\)、\(r<5c,c=1\) 互相补全全部冻结源。
每一分支在原源上先固定一条实际细化序列，随后倒序，
给确切的 \(q,q-1,\ldots,d\) 胞数。全部风险界使用同一个原 \(I,R\)。
最大分支常数小于 \(28\)，统一保守声明 \(32\)，证明 (1)。

所有标签粗化只用来选择原指标胞，并在同一状态按 (11) 返回完整尾熵。
不拆原输入、不随机分流、不复制标签或输入；
没有以独立各层的好分区替代一条整链。
声明 \(d\) 始终参与容量计数，缺失标签不缩减声明空间。
所有成本中的原输入类别、父块与二元证书均只固定一次。

本轮给完整肯定终点，故不提供全链 inf-max 发散族。
未优化常数，不声称外部原创性、M63 另一组逐层幂指数、G8 独立相邻预算、
R 线物理费用的联合保证或实际神经网络训练结论。
构造的选择、读源、排序、精度、存储和路由成本并非零，
详见 [COSTS.md](COSTS.md)。
科学数值、源实例评价、枚举、采样、扫描、模拟、训练、外检均为零。

## 9. 来源与实际发展材料

所用旧数学接口仅为已接收 M71 的任意原输入数闭二元两胞引理、
原标签恢复恒等式和原预算分类方法；本稿重新给出本域需要的全链证明。
来源版本见 [SOURCE_BINDINGS.json](SOURCE_BINDINGS.json)。
实际主作者首稿见 [THEORY_first_draft.md](THEORY_first_draft.md)，
正向与边界作者稿见 [kernel_note.md](kernel_note.md)、
[obstruction_note.md](obstruction_note.md)。
作者交叉核算不计独立正式复核；稳定版本之后仅由保留的唯一非作者复核一次。

