# M68 作者稿：共同中心与逐叶阈值的完整平方根界

本文为正向作者证明，不是正式独立复核。已检查 live STOP（未发现），完整读取本轮 QUESTION.md、DISPATCH.json、DISPATCH_MESSAGE.md，并读取 M67 协调接收范围，不重做旧轮复核。仅写本轮作者稿，不改冻结、旧交付、全局控制或并行 R17。

## 1. 全部冻结源上的结论

在 M68 的全部允许源上，存在真实原 at-most \(d\) 胞分区 \(\mathcal Q\)，满足
\[
 \boxed{R(\mathcal Q)\le4\sqrt2\,\sqrt{IR},
 \qquad U_d\le4\sqrt2\,\sqrt{IR}.}                              \tag{1}
\]
构造使用一个公共低组胞，以及每个叶至多一个高组胞。任意重边、异质偏置、质量差异、中心非优势和集中度无界均保留。没有额外的 \(P\le cJ\) 预算、偏置带、非集中核或每叶重边数限制。

记原输入为
\[
 v_i=m_i[(1-s_i)e_0+s_i e_{\ell_i}],\qquad
 m_i>0,\quad 0<s_i<1,
\]
并记原父坐标
\[
 \theta_0=\sum_i m_i(1-s_i),\qquad
 \theta_j=\sum_{\ell_i=j}m_i s_i
 \quad(1\le j\le d-1).
                                                               \tag{2}
\]
所有这些坐标均正，且总和为 1。完整原内部熵与父风险为
\[
 I=\sum_i m_i h(s_i)>0,\qquad
 R=\sum_{j=0}^{d-1}\theta_j\ln(1/\theta_j)>0,
 \qquad I\le R.
                                                               \tag{3}
\]
这里 \(h(s)=-s\ln s-(1-s)\ln(1-s)\)。最后一个不等式由熵凹性得到。

先对任意 \(0<\alpha\le1\) 构造同一真实分区并证明
\[
 R(\mathcal Q_\alpha)\le\frac{2I}{\alpha}+4\alpha R.
                                                               \tag{4}
\]
取
\[
 \alpha=\sqrt{\frac{I}{2R}}\in(0,1)
                                                               \tag{5}
\]
即得式 (1)。所有商和平方根在冻结严格正概率域内合法。全程使用式 (3) 的原 \(I\)，不以聚合后的当前熵替换。

## 2. 标量熵估计

定义
\[
 f(s)=\frac{h(s)}s,\qquad 0<s<1.
                                                               \tag{6}
\]
直接求导得
\[
 f'(s)=\frac{\ln(1-s)}{s^2}<0.
                                                               \tag{7}
\]
因此若一组原输入的叶概率均不超过 \(\tau\)，其叶质量为 \(b\)、原内部熵和为 \(I_{\rm group}\)，则
\[
 I_{\rm group}=\sum_i m_i s_i f(s_i)
 \ge b f(\tau).                                               \tag{8}
\]
该式保留整条输入熵，只用于估计组内某个真实坐标的质量。

**标量 Young 型界。** 对 \(0<\theta\le1/2\)、\(0<\alpha\le1\)、任意 \(b\ge0\)，有
\[
 b\ln(e/b)
 \le\frac2\alpha\,b f(\theta^\alpha)
       +\alpha\theta\ln(1/\theta).
                                                               \tag{9}
\]
\(b=0\) 按连续约定解释。

证明：对任意 \(c>0\)，函数 \(b\ln(e/b)-cb\) 在 \(b=e^{-c}\) 处取得最大值 \(e^{-c}\)。令 \(c=2f(\theta^\alpha)/\alpha\)，只需估计该最大值。写
\[
 L=\ln(1/\theta),\qquad x=\alpha L,\qquad
 \theta^\alpha=e^{-x}.
\]
由
\[
 f(e^{-x})
 =x-(e^x-1)\ln(1-e^{-x}),
\]
得到
\[
 \exp\!\left(-\frac2\alpha f(\theta^\alpha)\right)
 =\theta^2(1-e^{-x})^{2(e^x-1)/\alpha}.
                                                               \tag{10}
\]
因为 \(e^x-1\ge x\)，指数至少为
\[
 \frac{2x}{\alpha}=2L\ge2\ln2>1.
                                                               \tag{11}
\]
对 \(0<1-e^{-x}<1\)，可据此降低其幂次，再用 \(1-e^{-x}\le x\)，得
\[
 \theta^2(1-e^{-x})^{2(e^x-1)/\alpha}
 \le\theta^2(1-e^{-x})
 \le\theta^2x
 \le\alpha\theta\ln(1/\theta).
                                                               \tag{12}
\]
代回即证式 (9)。这里 \(2\ln2>1\) 可由 \(\int_1^2 dx/x>1/2\) 得到。

## 3. 完整多类胞风险与二元交叉熵

若一个实际胞的标签向量为 \((a,b_1,\ldots,b_r)\)，总质量不超过 1，令 \(B=\sum_jb_j\)，则
\[
\begin{aligned}
 F(a,b_1,\ldots,b_r)
 &=a\ln\frac{a+B}{a}
   +\sum_jb_j\ln\frac{a+B}{b_j}\\
 &\le B+\sum_jb_j\ln(1/b_j)
 =\sum_jb_j\ln(e/b_j).
\end{aligned}                                                   \tag{13}
\]
第一项用 \(a\ln(1+B/a)\le B\)，第二项用 \(a+B\le1\)。零坐标按极限处理。这里背景坐标 \(a\) 的完整风险没有被删去；它已被第一项的上界 \(B\) 支付。

特别地，对 \(a,b\ge0,\ a+b\le1\)，
\[
 F_2(a,b)\le a\ln(e/a).                                       \tag{14}
\]

另对任意 \(u\in(0,1)\)，二元熵不超过对目标概率 \((u,1-u)\) 的交叉熵：
\[
 F_2(x,y)\le x\ln(1/u)+y\ln(1/(1-u)).
                                                               \tag{15}
\]
这由归一化后的 KL 非负性得到，或直接由二元对数和不等式得到。式 (15) 用于同一真实胞内的完整风险，并不改变该胞的后验。

## 4. 分区构造及容量

若所有叶坐标 \(\theta_j\le1/2\)，对每个叶取阈值
\[
 \tau_j=\theta_j^\alpha.
                                                               \tag{16}
\]
如果存在叶 \(*\) 满足 \(\theta_*>1/2\)，该重叶必唯一。令
\[
 \delta=1-\theta_*\in(0,1/2),
 \qquad \tau_*=1-\delta^\alpha,
                                                               \tag{17}
\]
其他普通叶仍使用式 (16)。

每个原输入依据其原叶标签分配：

- 若 \(s_i\le\tau_{\ell_i}\)，整条原输入进入同一个公共低组胞；
- 若 \(s_i>\tau_{\ell_i}\)，整条原输入进入叶 \(\ell_i\) 的高组胞。

阈值等号始终归低组。空胞丢弃。因而至多有一个公共低组胞及 \(d-1\) 个叶高组胞，总胞数不超过 \(d\)。所有原输入恰被分配一次；中心端与叶端概率未分流，任意重边照原输入逐条分配。

叶坐标恰等于 \(1/2\) 时归普通叶。中心坐标可能最大，也可能极小；构造不要求中心是优势标签。这里的“重叶”仅指父叶坐标超过 \(1/2\) 的唯一标签，与支撑中心是否占优无关。

记叶 \(j\) 的低组、高组原内部熵和分别为 \(I_{j,\mathrm L}\)、\(I_{j,\mathrm H}\)。这些量只是原输入熵的分拆：
\[
 \sum_j(I_{j,\mathrm L}+I_{j,\mathrm H})=I.
                                                               \tag{18}
\]
所有低组输入虽然最终合在一个胞内，其费用仍按这些原熵分量逐项支付。

## 5. 普通叶的高组完整风险

对普通叶 \(j\)，记高组中心质量为 \(A_{j,\mathrm H}\)，叶质量为 \(B_{j,\mathrm H}\)。式 (15) 以叶目标概率 \(\tau_j\) 给出
\[
 F_2(A_{j,\mathrm H},B_{j,\mathrm H})
 \le A_{j,\mathrm H}\ln\frac1{1-\tau_j}
      +B_{j,\mathrm H}\ln\frac1{\tau_j}.
                                                               \tag{19}
\]
每个高组原输入满足 \(s_i>\tau_j\)，故
\[
 m_i h(s_i)
 \ge m_i(1-s_i)\ln\frac1{1-s_i}
 \ge m_i(1-s_i)\ln\frac1{1-\tau_j}.
                                                               \tag{20}
\]
第一项因此由完整的 \(I_{j,\mathrm H}\) 支付。第二项用 \(B_{j,\mathrm H}\le\theta_j\)，得到
\[
 F_2(A_{j,\mathrm H},B_{j,\mathrm H})
 \le I_{j,\mathrm H}
       +\alpha\theta_j\ln(1/\theta_j).
                                                               \tag{21}
\]
此式不限制同一叶高组的输入数或质量差异。

## 6. 没有重叶的完整费用

设全部叶坐标均不超过 \(1/2\)。公共低胞的中心质量为 \(a\)，各叶质量为 \(b_j\)。式 (8) 给
\[
 I_{j,\mathrm L}\ge b_j f(\theta_j^\alpha).
                                                               \tag{22}
\]
由式 (13)、(9)，
\[
 R(\text{公共低胞})
 \le\sum_jb_j\ln(e/b_j)
 \le\frac2\alpha\sum_jI_{j,\mathrm L}
       +\alpha\sum_j\theta_j\ln(1/\theta_j).
                                                               \tag{23}
\]
再加所有高组的式 (21)，并使用 \(1\le2/\alpha\)，得同一分区的完整风险
\[
 R(\mathcal Q_\alpha)
 \le\frac{2I}{\alpha}
       +2\alpha\sum_{j=1}^{d-1}\theta_j\ln(1/\theta_j)
 \le\frac{2I}{\alpha}+2\alpha R.
                                                               \tag{24}
\]
因此这一分支当然满足式 (4)。式 (23) 已包含公共低胞中心坐标的混合风险，不能再把它理解为仅有叶坐标费用。

## 7. 存在唯一重叶的完整费用

设 \(\theta_*>1/2\)，使用式 (17)。记普通叶集合为 \(\mathcal O\)，并令
\[
 R_{\mathcal O}
 =\sum_{j\in\mathcal O}\theta_j\ln(1/\theta_j),
 \qquad L_\delta=\ln(1/\delta).
                                                               \tag{25}
\]

### 7.1 公共低胞：重叶与其余坐标的实际分解

记该胞的重叶质量为 \(b_*\)，其余坐标向量为 \(w\)，总质量为 \(M_{\rm rest}\)。所有其余坐标在原父中的总质量为 \(\delta\)，因此
\[
 M_{\rm rest}\le\delta.
                                                               \tag{26}
\]
真实 TOTAL 分解准确为
\[
 F(b_*,w)=F_2(b_*,M_{\rm rest})+F(w).
                                                               \tag{27}
\]
若公共低胞为空，两边均取零。

以 \(\tau_*\) 为重叶目标概率，式 (15) 给
\[
 F_2(b_*,M_{\rm rest})
 \le b_*\ln(1/\tau_*)
       +M_{\rm rest}\ln(1/(1-\tau_*)).
                                                               \tag{28}
\]
重叶低组中 \(s_i\le\tau_*\)，故
\[
 m_i h(s_i)\ge m_i s_i\ln(1/s_i)
                    \ge m_i s_i\ln(1/\tau_*).
                                                               \tag{29}
\]
又 \(1-\tau_*=\delta^\alpha\)，所以
\[
 F_2(b_*,M_{\rm rest})
 \le I_{*,\mathrm L}+\alpha\delta L_\delta.
                                                               \tag{30}
\]

向量 \(w\) 包含中心坐标和各普通叶坐标。以中心坐标为式 (13) 的背景坐标，再用式 (9)、(22)，得到
\[
 F(w)
 \le\frac2\alpha\sum_{j\in\mathcal O}I_{j,\mathrm L}
       +\alpha R_{\mathcal O}.
                                                               \tag{31}
\]
这里中心坐标包含所有低组输入的中心端质量，重叶低组的中心质量也在内。式 (13) 支付整个背景坐标，因此没有遗漏这部分混合费用。

### 7.2 重叶高胞

记重叶高胞的中心误差质量为 \(a_*\)，重叶质量为 \(b_{*,\mathrm H}\)。每个高组输入满足
\[
 r_i=1-s_i<\delta^\alpha.
                                                               \tag{32}
\]
利用 \(h(r_i)=h(s_i)\)、\(f\) 递减，
\[
 I_{*,\mathrm H}
 =\sum_{\mathrm{重叶高组}}m_i r_i f(r_i)
 \ge a_* f(\delta^\alpha).
                                                               \tag{33}
\]
其完整风险由式 (14) 及式 (9)（其中 \(\theta=\delta\)）控制：
\[
 F_2(a_*,b_{*,\mathrm H})
 \le a_*\ln(e/a_*)
 \le\frac2\alpha I_{*,\mathrm H}
       +\alpha\delta L_\delta.
                                                               \tag{34}
\]
重叶高胞不是原叶纯胞；中心误差质量及其熵都在式 (34) 中支付。

### 7.3 合计

将式 (30)、(31)、(34) 与全部普通高胞的式 (21) 加在同一个构造上，得到
\[
 R(\mathcal Q_\alpha)
 \le\frac{2I}{\alpha}
       +2\alpha(R_{\mathcal O}+\delta L_\delta).
                                                               \tag{35}
\]
所有原熵分量在式 (18) 中恰出现一次；对系数为 1 的项用 \(1\le2/\alpha\)。

显然 \(R_{\mathcal O}\le R\)。所有非重叶坐标总质量为 \(\delta\)，故
\[
 \sum_{j\ne *}\theta_j\ln(1/\theta_j)
 =\delta\ln(1/\delta)
   +\delta H((\theta_j/\delta)_{j\ne *})
 \ge\delta L_\delta.
                                                               \tag{36}
\]
因此 \(\delta L_\delta\le R\)，式 (35) 推出式 (4)。这一步没有假定非重叶质量集中在中心，也未忽略其他叶。

## 8. 常数、原分区与同一实际链

由式 (3)、(5)，\(0<\alpha\le1/\sqrt2<1\)。代入式 (4)，
\[
 \frac{2I}{\alpha}+4\alpha R
 =2\sqrt2\,\sqrt{IR}+2\sqrt2\,\sqrt{IR}
 =4\sqrt2\,\sqrt{IR}.
                                                               \tag{37}
\]
式 (1) 因而在全部冻结源上成立。允许类仍为所有原非连续 at-most \(d\) 分区；本证明只需构造其中一份合法见证，并未将最优值定义缩小为阈值策略。

如果丢弃空胞后少于 \(d\) 胞，因为原 \(q\ge d\)，可以在终胞内部按原输入集合细分到恰 \(d\) 个非空胞，风险不增。随后仅在这 \(d\) 个终胞内部逐对合并原输入，即得到一条实际
\[
 q\longrightarrow q-1\longrightarrow\cdots\longrightarrow d
\]
合并链；每层风险不超过终点风险。整条输入始终不可分。

风险证明未使用 \(q\le2d\)、父集中条件或重边数上限，因而论证对满足相同星形表示的更宽有限源也有效；本轮主终点仅按 M68 冻结域接收。不据此推广到一般非星形 M67/M66/M65，不自动给 M63 的逐层指数、G8 独立预算或训练收益。

## 9. 作者发展、失败边界与成本

本作者最初尝试逐叶比较聚合风险 \(S_j\) 与原内部熵 \(I_j\)：保留 \(S_j\le\lambda I_j\) 的叶组，再将其他叶的部分整输入归入公共中心胞。该路线未能同时控制任意重边的二元残余风险及公共中心胞的叶编号熵，没有形成有效定理，也未作为最终证明依赖。

最终路线由根作者提出父叶概率幂阈值、标量 Young 型估计及重叶的反向阈值与分解。本作者补出普通高胞的完整交叉熵支付，并逐式核算低胞、多类熵、重叶、所有边界及最终常数。另一作者的交叉核算仍属于作者工作。参与推导者均不计正式独立复核者，本文不派工正式复核，也不作外部原创性认证。

构造需要读取原质量、严格两点后验及标签索引，聚合父坐标并计算原 \(I,R\)，辨认是否存在重叶，计算 \(\alpha\) 和各阈值，逐输入比较并记录实际路由。精度、幂和对数求值、相等边界的确定比较、分区评价、聚合、若用于模型的重拟合、日志及存储均有成本。存在性证明不意味着维度无关工作或有限精度比较免费；若实际补链，需要 \(q-d\) 次合并。

本轮科学数值、枚举、扫描、采样、模拟、训练与外部搜索均为 0。以上函数求导、整数容量及实数不等式均为纯解析。仅编辑本轮 kernel_note.md；未操作其他用户聊天、R17、冻结或旧交付。

初稿落盘前无已落盘科学、措辞或排版修正；后续实际修正另行报告。作者稳定后停止新探索，等待根作者完成本轮交付及唯一非作者正式复核流程。
