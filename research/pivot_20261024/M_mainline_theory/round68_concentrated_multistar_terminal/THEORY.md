# M68：任意重边星形源的绝对终端平方根界

P09-M68-CONCENTRATED-MULTISTAR-TERMINAL；2026-10-28。

**本稿给出整个冻结 M68 域的肯定终点，显式常数为 \(C=4\sqrt2\)。** 原输入按各叶父概率确定的阈值分成一个公共胞和每叶至多一个胞，全部原输入保持完整。若存在父概率超过一半的叶，对这一叶使用反向阈值。两种情形都在同一个真实分区上支付完整风险，得到
\[
\boxed{U_d\le4\sqrt2\,\sqrt{IR}.}
\tag{1}
\]
不要求同叶输入数量受限、偏置同带、中心占优、非集中核或 \(P\le cJ\)。本结果解决星形源冻结题，不将一般非星形 M67/M66/M65 一并闭合。

## 1. 原对象与完整分区

源有中心标签 \(0\) 和 \(d-1\) 个实际叶标签，每个原输入
\[
v_i=m_i[(1-s_i)e_0+s_i e_{\ell_i}],\qquad
m_i>0,\quad 0<s_i<1,\quad \sum_i m_i=1.
\tag{2}
\]
每叶出现，重边数、质量及偏置任意。冻结域另有 \(d\ge4\)、\(d+2\le q\le2d\)、\(\max_c\theta_c>2/d\)，其中 \(\theta=\sum_i v_i\)。定义
\[
F(v)=\left(\sum_c v_c\right)\ln\left(\sum_c v_c\right)-\sum_c v_c\ln v_c,
\quad I=\sum_i m_i h(s_i),\quad R=H(\theta),\quad 0\ln0=0,
\tag{3}
\]
\(h(s)=-s\ln s-(1-s)\ln(1-s)\)，并约定 \(F(0)=0\)。正质量严格二点给 \(I>0\)，熵凹性给 \(I\le R\)。全部实际父坐标严格正。

对任一原输入分区 \(\mathcal Q\)，完整风险为
\(\mathcal R(\mathcal Q)=\sum_{B\in\mathcal Q}F(\sum_{i\in B}v_i)\)；
\(U_d\) 是所有原非连续 at-most \(d\) 分区的最小值。下面只需构造其中一份；不会缩小最优值的允许类。

## 2. 三个初等支付工具

### 2.1 二元比值单调性与交叉熵

在 \(0<s<1\) 上，令
\[
f(s)=\frac{h(s)}s,\qquad g(s)=\frac{h(s)}{1-s}.
\tag{4}
\]
直接微分给
\[
f'(s)=\frac{\ln(1-s)}{s^2}<0,\qquad
g'(s)=\frac{-\ln s}{(1-s)^2}>0.
\tag{5}
\]
因此，若一组输入的叶概率均不超过 \(\tau\)，其叶质量 \(b=\sum_i m_is_i\) 与原熵 \(I_B=\sum_i m_ih(s_i)\) 满足
\[
I_B\ge b f(\tau).
\tag{6}
\]
若叶概率均大于 \(\tau\)，中心质量 \(A=\sum_i m_i(1-s_i)\) 则满足
\[
I_B\ge A g(\tau)\ge A\ln\frac1{1-\tau}.
\tag{7}
\]
这些是原输入内部熵的加和，没有先合并后重置原熵。

对任意 \(A,B\ge0\) 及 \(0<\tau<1\)，二元交叉熵上界为
\[
F_2(A,B)\le A\ln\frac1{1-\tau}+B\ln\frac1\tau.
\tag{8}
\]
总质量为零时两边均零；否则归一化后，上界与真实熵的差是总质量乘非负 KL 散度。该上界只计算同一实际胞的风险，不以交叉熵分布代替原输入。

### 2.2 一个多类胞的熵上界

若 \(v=(a,b_1,\ldots,b_r)\) 非负、总质量 \(S\le1\)，则
\[
F(v)\le\sum_{j=1}^r b_j\ln\frac e{b_j},
\qquad 0\ln(e/0):=0.
\tag{9}
\]
确实，当 \(a>0\)，
\[
a\ln(S/a)=a\ln\!\left(1+\frac{\sum_jb_j}{a}\right)\le\sum_jb_j;
\]
其余项 \(b_j\ln(S/b_j)\le b_j\ln(1/b_j)\)。\(a=0\) 或空向量用连续性或直接定义处理。特别地，若 \(A+B\le1\)，则
\[
F_2(A,B)\le A\ln(e/A)
\tag{10}
\]
（在 (9) 中把 \(B\) 作为基准坐标）。这仍是完整熵上界，非仅合并增量。

### 2.3 关键标量引理

**引理 1。** 对任意 \(0<\alpha\le1\)、\(0<\vartheta\le1/2\)、\(b\ge0\)，
\[
b\ln\frac e b
\le \frac2\alpha\,b f(\vartheta^\alpha)
      +\alpha\vartheta\ln\frac1\vartheta.
\tag{11}
\]

**证明。** 对任意 \(\lambda>0\)，函数
\(b\ln(e/b)-\lambda b\) 在 \(b>0\) 上的最大值为 \(e^{-\lambda}\)，于 \(b=e^{-\lambda}\) 取得；\(b=0\) 时连续成立。取
\[
\lambda=\frac2\alpha f(\vartheta^\alpha),\quad
L=\ln(1/\vartheta),\quad x=\alpha L>0.
\]
由 \(f\) 的准确表达，
\[
e^{-\lambda}
=\vartheta^2(1-e^{-x})^{\,2(e^x-1)/\alpha}.
\tag{12}
\]
指数满足
\[
\frac{2(e^x-1)}\alpha\ge\frac{2x}\alpha=2L
\ge2\ln2>1.
\tag{13}
\]
可用 \(\ln2=\int_1^2dt/t>1/2\) 验证最后一步。因为 \(0<1-e^{-x}<1\)，
\[
e^{-\lambda}\le\vartheta^2(1-e^{-x})
\le\vartheta^2x
\le\alpha\vartheta\ln(1/\vartheta).
\tag{14}
\]
代回极大值不等式得到 (11)。所有步骤对整个参数范围成立，不依赖渐近或数值检查。证毕。

## 3. 没有重叶：所有叶父坐标不超过 \(1/2\)

固定 \(0<\alpha\le1\)。对每叶 \(j\) 令
\[
\tau_j=\theta_j^\alpha.
\tag{15}
\]
把所有满足 \(s_i\le\tau_{\ell_i}\) 的完整原输入放入同一个公共胞 \(S\)；其余输入按叶编号放入 \(H_j\)。等号始终归入 \(S\)。删除空组后，这是一份原输入分区
\[
\mathcal Q_\alpha=\{S\}\cup\{H_j:1\le j\le d-1\},
\qquad |\mathcal Q_\alpha|\le d.
\tag{16}
\]
集合符号只保留非空成员。重边可以任意多，不会增加输出胞数；中心标签不需占优。

记低组在叶 \(j\) 的质量为 \(b_j\)，该叶低组原熵为 \(I_j^-\)；高组原熵为 \(I_j^+\)。令 \(I^-=\sum_jI_j^-\)、\(I^+=\sum_jI_j^+\)，准确有 \(I^-+I^+=I\)。由 (6)、(9)、(11)，公共胞完整风险满足
\[
F(v(S))\le\sum_j b_j\ln(e/b_j)
\le\frac2\alpha I^-+\alpha\sum_j\theta_j\ln(1/\theta_j).
\tag{17}
\]

高组 \(H_j\) 只含中心与叶 \(j\) 两个标签。设其中心、叶质量为 \(A_j^+,B_j^+\)。由 (7)、(8) 及 \(B_j^+\le\theta_j\)，
\[
F(v(H_j))
\le I_j^++B_j^+\ln(1/\tau_j)
\le I_j^++\alpha\theta_j\ln(1/\theta_j).
\tag{18}
\]
空组时可直接取零，亦满足上界。将同一分区的全部胞求和，记 \(R_{\rm leaf}=\sum_j\theta_j\ln(1/\theta_j)\le R\)，得到
\[
\mathcal R(\mathcal Q_\alpha)
\le\frac2\alpha I^-+I^++2\alpha R_{\rm leaf}
\le\frac2\alpha I+2\alpha R.
\tag{19}
\]
最后用 \(2/\alpha\ge1\)。若单独优化此情形，\(\alpha=\sqrt{I/R}\) 给常数 4；下文使用一个共同常数处理可能的重叶。

## 4. 存在重叶：其父概率超过 \(1/2\)

这样的叶至多一个，记为 \(*\)。令
\[
\theta_*>1/2,\qquad \delta=1-\theta_*\in(0,1/2),
\qquad L_\delta=\ln(1/\delta).
\tag{20}
\]
所有普通叶 \(j\ne *\) 仍使用 \(\tau_j=\theta_j^\alpha\)。对重叶改用
\[
\tau_*=1-\delta^\alpha\in(0,1).
\tag{21}
\]
仍把每叶的低组 \(s_i\le\tau_j\) 全放入同一个公共胞，其余逐叶成胞。因此始终是式 (16) 的真实 at-most \(d\) 分区，无额外胞。记普通叶的熵和为 \(I_{\rm ord}^{\pm}\)，重叶为 \(I_*^\pm\)，这些非负量之和准确为 \(I\)。

### 4.1 公共胞内的重叶与其余坐标

令公共胞的重叶质量为 \(b_*\)，其余坐标向量为
\[
w=(a_0,(b_j)_{j\ne *}),\qquad M_{\rm rest}=\|w\|_1.
\]
它们是全父相应坐标的子质量，故
\[
M_{\rm rest}\le\sum_{c\ne *}\theta_c=\delta.
\tag{22}
\]
同一个公共胞的熵链式恒等式为
\[
F(v(S))=F_2(M_{\rm rest},b_*)+F(w).
\tag{23}
\]
对重叶低输入 \(s_i\le\tau_*\)，原熵至少包含
\(m_is_i\ln(1/s_i)\ge m_is_i\ln(1/\tau_*)\)。因此交叉熵 (8) 给
\[
F_2(M_{\rm rest},b_*)
\le b_*\ln(1/\tau_*)+M_{\rm rest}\ln(1/(1-\tau_*))
\le I_*^-+\alpha\delta L_\delta.
\tag{24}
\]
向量 \(w\) 的基准坐标是中心 \(a_0\)，其余是普通叶低质量；它的总质量不超过 1。对普通叶逐项使用 (6)、(9)、(11)，有
\[
F(w)\le\frac2\alpha I_{\rm ord}^-+\alpha R_{\rm ord},
\qquad
R_{\rm ord}=\sum_{j\ne *}\theta_j\ln(1/\theta_j).
\tag{25}
\]
重叶低输入的中心质量也已包含于 \(a_0\)，没有被删除或另行路由。

### 4.2 重叶高胞与普通叶高胞

重叶高输入满足 \(s_i>\tau_*\)，所以其中心概率
\[
r_i=1-s_i<\delta^\alpha.
\]
设该实际胞的中心、叶质量为 \(A_*^+,B_*^+\)。由 \(h(r_i)=h(s_i)\) 及 (6)，
\[
I_*^+\ge A_*^+ f(\delta^\alpha).
\tag{26}
\]
该胞总质量不超过 1；对 (10) 再用引理 1，取 \(\vartheta=\delta\le1/2\)，得到
\[
F(v(H_*))\le A_*^+\ln(e/A_*^+)
\le\frac2\alpha I_*^++\alpha\delta L_\delta.
\tag{27}
\]
普通叶高胞仍逐项满足 (18)，合计风险至多
\[
I_{\rm ord}^++\alpha R_{\rm ord}.
\tag{28}
\]

### 4.3 同一分区的完整结算

将 (24)、(25)、(27)、(28) 相加，原四部分熵全部保留，得到
\[
\begin{aligned}
\mathcal R(\mathcal Q_\alpha)
&\le \frac2\alpha I_{\rm ord}^-+I_{\rm ord}^+
     +I_*^-+\frac2\alpha I_*^+
     +2\alpha(R_{\rm ord}+\delta L_\delta)\\
&\le\frac2\alpha I+2\alpha(R_{\rm ord}+\delta L_\delta).
\end{aligned}
\tag{29}
\]
有 \(R_{\rm ord}\le R\)，且
\[
\sum_{c\ne *}\theta_c\ln(1/\theta_c)
=\delta\ln(1/\delta)
  +\delta H((\theta_c/\delta)_{c\ne *})
\ge\delta L_\delta,
\tag{30}
\]
所以 \(\delta L_\delta\le R\)。于是
\[
\mathcal R(\mathcal Q_\alpha)\le\frac2\alpha I+4\alpha R.
\tag{31}
\]
没有用 \(R_{\rm ord}+\delta L_\delta\le R\) 这一一般不成立的更强界；两项分别支付，因此保留系数 4。

## 5. 绝对常数、域覆盖与合法同一链

无重叶情形的 (19) 也受 (31) 控制。对整个冻结域统一取
\[
\alpha=\sqrt{\frac{I}{2R}}\in(0,1/\sqrt2],
\tag{32}
\]
所有阈值及引理均合法。代入同一真实分区的界，得到
\[
U_d\le\mathcal R(\mathcal Q_\alpha)
\le\frac{2I}{\sqrt{I/(2R)}}+4R\sqrt{\frac{I}{2R}}
=4\sqrt2\,\sqrt{IR}.
\tag{33}
\]
这完成定理，不依赖额外投影预算。

每叶任意多重边只改变输入集合和质量求和，不改变胞数；每条输入无论偏向中心还是叶都保持不可分。父中心可小于某叶，重叶分支专门覆盖这点。恰 \(\theta_j=1/2\) 走普通叶分支；空低组或空高组直接删去。每个有限严格源有 \(I,R,\delta>0\)，没有对零量作商，也不对端点设统一距离下限。

风险构造本身不使用 \(q\le2d\) 或集中度上限：原输入任意有限多时仍是至多 \(d\) 胞。这里认证的研究终点是冻结 M68 的全部源，因而特别覆盖 \(q/d\) 的全部允许值、无界集中度及任意偏置差异；没有把这项星形性质推广到一般二点支撑图。

冻结域 \(q\ge d+2\) 保证若终端少于 \(d\) 个非空胞，可沿各胞内的原输入子集细分到恰 \(d\) 胞。熵超可加性保证细分风险不增。再从原单输入胞开始，仅在这份终端分区内部逐对合并，恰 \(q-d\) 步达到同一终点；所有层完整风险不超过终点。这不增加 M63 的逐层指数或 G8 独立预算结论。

## 6. 反向范围、来源及成本

式 (33) 对本域每个有限源给统一上界，故不存在本域全部原 at-most \(d\) 分区满足 \(U_d/\sqrt{IR}\to\infty\) 的反例族。坏逐叶、MAP、固定阈值或额外预算失败，只能说明那些证书不足；本构造允许同一公共胞包含不同叶的完整输入。

M67 已提出但未闭合的星图方向是本轮起点。本轮新增的支付机制是父叶概率阈值、标量引理 (11)、高组交叉熵与重叶反向阈值的联合结算。它不同于 M67 独有叶桥加 \(P\le2J\) 的条件结果，也不把复用的熵恒等式或合法补链单独计为新科学。

主作者提出普通叶阈值、标量余项及重叶分解；正向作者给出高胞交叉熵界并核对整体构造；边界作者对全部参数、重叶、空胞及反向量词进行作者核算。三者都参与本轮推导，不充当正式独立复核者。稳定原稿及实际字节副本将交唯一未参与推导者正式复核。

证明不付清实际读取、全父风险和阈值计算、质量／对数精度、分组、评价与拒绝、聚合、路由、重拟合、报告及存储成本，详细列于 [COSTS](COSTS.md)。原全部数学终审、外部原创性、一般 M67/M66/M65 和网络训练收益不由本星形结论闭合。

作者过程见 [kernel_note](kernel_note.md)、[obstruction_note](obstruction_note.md)、[FAILED](FAILED.md)，版本见 [SOURCE_BINDINGS](SOURCE_BINDINGS.json)。科学数值、枚举、采样、扫描、模拟、训练、外部检索、安装、付费和上传全部为 0。只写当前轮目录，冻结输入、旧交付、全局控制不改，R17 不干涉；交付后等待协调接收，不自行续题或操作其他用户聊天。
