# J1：一手来源与真实 tanh 分裂的局部几何

2026-10-25（America/Los_Angeles）。任务 P09-J1-SSD-GENERALIZATION。本文件由独立子代理完成一手网页核对和解析推导；没有训练、数值运行或改变协议。主计划为 [CONTINUE04_SSD_GENERALIZATION_ZH.md](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/research/pivot_20261024/CONTINUE04_SSD_GENERALIZATION_ZH.md)，方向边界为 [POST_I1_DIRECTION_ZH.md](/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/research/pivot_20261024/POST_I1_DIRECTION_ZH.md)。以下不是原创性认证或完整文献综述。

## 1. 实际核对的三篇一手来源

| 来源与检视位置 | 核对结果和适用边界 |
|---|---|
| Liu, Wu, Wang，*Splitting Steepest Descent for Growing Neural Architectures*，arXiv v3 / NeurIPS 2019；[全文 §2.1–2.3、§3、Appendix B.1](https://arxiv.org/html/1910.02366) | Definition 2.1 定义残差乘神经元二阶导的 splitting matrix；Theorems 2.2–2.3 给出二阶展开及等权对称二分。Theorem 2.5(b) 的整体功能最陡解释要求稳定参数局部极小点。原文已有随机分裂、新生、从头宽网络对照及 eigenvalue–loss decrease 图；B.1 的 RBF toy 标签明确无噪。一次含噪 tanh 动作检验不是新分裂原理，也不是完整 SSD 复现。 |
| Wu, Ye, Lei, Lee, Liu，*Steepest Neural Architecture Descent: Escaping Local Optimum with Signed Neuron Splittings*，arXiv v5；[全文 §2、Appendix B](https://arxiv.org/html/2003.10392) | 允许子代混合系数为负，扩展原正权分裂；Appendix B 式(26)后的矩阵明确含原出边权重。其结论控制经验训练损失，要求二次特征样本 Gram 非退化、激活二阶导绝对值下界和可达区域三阶导界；不是独立样本收益或噪声校准保证。J1 不采用 signed 扩展。 |
| Drton，*Likelihood ratio tests and singularities*，Annals of Statistics 2009；[§2，Definition 2.1/2.5、Theorem 2.6、Remarks 2.8–2.9；§3](https://arxiv.org/pdf/math/0703360) | 在统计模型正则性、Chernoff 正则性及估计一致性等条件下，LRT 极限由高斯量到切锥的距离决定；嵌套模型对应距离差。本论文不是 J1 tanh 模型的现成定理。训练后择节点、择方向不能直接套固定方向的半卡方阈值；光滑性本身不足。J1 无需开展此渐近检验。 |

上述三篇均直接打开原文，未依赖二手综述。SSD 的 toy Random Split 同时随机选节点和方向；J1 的“同一个 SSD 选中节点、随机方向”是为隔离方向因素设计的条件对照，不能声称逐字复现其基线。来源见上表 SSD §3。

对 signed 论文假设另有简单的本地维数检查：若含偏置后的输入维度为 p=7，向量化 xbar*xbar^T 的列空间至多有 p(p+1)/2=28 维；因此样本数 n>28 时，该 n×n 样本 Gram 必然奇异。tanh'' 在零点为零且在饱和区趋零，也不能无条件假设其在全部可达参数/样本上有统一正下界。这是从矩阵秩与 tanh 公式直接得到的适用性判断，不是额外实验。

## 2. 独立推导：半 MSE 的分裂矩阵与系数

记 xbar=(x,1)，phi(z)=tanh(z)，父网络

\[
f(x)=c+\sum_k a_k\phi(\theta_k^\top\bar x),\qquad
L_n=\frac1{2n}\sum_i r_i^2,\quad r_i=f(x_i)-y_i.
\]

只对节点 j 动作，其余参数冻结；令 z_i=theta_j^T xbar_i、u_i=v^T xbar_i、||v||=1。动作是

\[
(a_j,\theta_j)\longmapsto
\left(\frac{a_j}{2},\theta_j+\epsilon v\right),
\left(\frac{a_j}{2},\theta_j-\epsilon v\right).
\]

由于两子代等权且位移对称，所有奇次项相消：

\[
\Delta f_i
=\frac{a_j}{2}\{\phi(z_i+\epsilon u_i)+\phi(z_i-\epsilon u_i)-2\phi(z_i)\}
=\frac{\epsilon^2}{2}q_i+O(\epsilon^4),
\quad q_i=a_j\phi''(z_i)u_i^2.
\]

半 MSE 的差是精确恒等式

\[
\Delta L_n=\frac1n\sum_i r_i\Delta f_i+
\frac1{2n}\sum_i(\Delta f_i)^2.
\]

因此

\[
\boxed{\widehat S_j=\frac1n\sum_i r_i a_j\phi''(z_i)\bar x_i\bar x_i^\top},
\qquad
\boxed{\Delta L_n=\frac{\epsilon^2}{2}v^\top\widehat S_jv+O(\epsilon^4)}.
\]

这里 phi''(z)=-2*tanh(z)*(1-tanh(z)^2)。若 v 是最小特征值 lambda 的单位特征向量，主项就是 epsilon²*lambda/2。无需再乘或除 2；也不能把残差写成 y-f 后仍保持原符号。若结果表报告 **MSE 而不是半 MSE**，同一动作的预测变化是 epsilon²*lambda；实用绝对阈值必须说明所用损失单位。

这个 O(epsilon^4) 是本次对称 tanh 动作的更具体结论，不应被说成原论文对任意动作的统一余项。有限数据下直接成立；总体高斯输入、有限参数和通常含有限矩的标签噪声下，可以用 tanh 的有界导数和高斯矩控制积分余项。它不保证某个事前选定的有限 epsilon 必然降损：负的二阶项可能被四阶及更高阶项盖过。

该展开对任意父检查点成立，**不要求父梯度为零**。但是将动作称为“逃离稳定局部极小点”或整体最陡功能下降，需要满足更强条件。有限步父训练只提供一个检查点；应记录梯度范数与训练轨迹，而不自动称其收敛。

本轮最小特征向量的最优性也仅限于已声明的隐藏权重加偏置的单位位移、出边固定平分这一动作类；不能据此声称在额外允许出边共同扰动、任意重参数化或有限步恢复的全部动作中最优。

## 3. 为什么不能换成全 Hessian，以及负出边符号

在单个原隐藏参数块上，半 MSE Hessian 为

\[
\nabla^2_{\theta_j\theta_j}L_n
=\widehat S_j+
\frac1n\sum_i a_j^2\phi'(z_i)^2\bar x_i\bar x_i^\top.
\]

第二项是半正定 Gauss–Newton 项。在对称分裂路径上，f 关于 epsilon 的一阶导在 0 处为零，所以这一项不进入二阶分裂曲率。Fisher、Gauss–Newton 和整个参数 Hessian 都不能替代 S_j。

公式中的 a_j 必须保留其符号；不能改为 abs(a_j) 或 a_j²。原 SSD 的正权二分指的是相对父函数的混合权重 1/2、1/2，不要求网络原出边 a_j 为正。即使 a_j<0，两个子代都是 a_j/2，仍是本次正混合权重的二分；这与 signed splitting 后续允许混合权重一正一负不同。

一个很强的符号检查是 tanh 的等价表示：(a_j,theta_j)→(-a_j,-theta_j)。由于 tanh 为奇函数，原网络预测完全相同；tanh'' 也是奇函数，故 a_j*tanh''(theta_j^T xbar) 及 S_j 也完全相同。丢失出边符号的实现会破坏这种等价性。对称 ±v 的分裂预测在相应等价变换后亦保持不变，子代顺序可互换。

## 4. 零扰动克隆不是普通 SGD 的继续训练

epsilon=0 时，两个子代 (a/2,theta) 的函数和原节点 (a,theta) 相同，但参数化改变了。给定同一个 minibatch，记原节点梯度

\[
g_a=\operatorname{mean}(r\phi),\qquad
g_\theta=\operatorname{mean}(r a\phi'\bar x).
\]

零克隆每个子代的输出梯度为 g_a，隐藏梯度为 g_theta/2。相同学习率 eta 的无动量 SGD 因而给出

\[
a_++a_-=a-2\eta g_a,\qquad
\theta_+=\theta_-=\theta-\frac\eta2g_\theta.
\]

继续训练父节点则为 a-eta*g_a、theta-eta*g_theta。二者通常第一步后就不再表示同一函数。

在精确算术、同批次且无独立扰动的对称 SGD 下，两个克隆仍始终相等。合并它们后，等效为该节点**输出学习率 2eta、隐藏/偏置学习率 eta/2**，其余参数学习率不变。它没有自动利用两个分离特征的表示能力，却改变了训练动态。故本轮应保留 zero-clone 独立臂，不能只凭瞬时函数保持就与 continue 合并。

只有刻意把每个子代的输出学习率设为 eta/2、隐藏学习率设为 2eta，才可在上述理想条件下与父节点普通 SGD 对齐；这只是解析说明，不建议为了 J1 另增学习率变体或改变已冻结实验。

## 5. 含噪真父函数负控的解析预期

假设仅在诊断负控中，父函数恰好是真条件均值 m(x)，且 y=m(x)+xi、E[xi|x]=0。则总体残差为 -xi，故总体 S_j=0。训练样本上的最小特征值仍可能为负；训练样本用于选择节点和方向会进一步带来选择偏差。

动作冻结后，在独立 audit 数据上，该固定 (j,v) 的方向曲率条件期望为 0。不要在 audit 数据重算最负特征方向：那会重新引入选择。与此同时，有限扰动的总体风险差满足

\[
R(f_\epsilon)-R(m)
=\frac12 E[(f_\epsilon-m)^2]\ge0,
\]

并且

\[
R(f_\epsilon)-R(m)
=\frac{\epsilon^4}{8}E[(a_j\phi''(z)(v^\top\bar x)^2)^2]+O(\epsilon^6).
\]

所以“训练选出负曲率、独立曲率无真实负值、有限动作增加真实风险”可以同时发生。这不需要新增拟合实验来证明。仅仅 teacher 宽2、学生宽4，并不能把实际训练父函数等同于 m；尚未收敛或优化不足时，真实曲率仍可能非零，不能把这组所有负值都自动称为标签噪声造成。

## 6. 建议纳入一次小 smoke 的必要检查

本子代理没有执行以下检查。由主实现使用原有单数值进程、共享锁及累计预算执行；不建议另扩种子或训练轮次。

1. **动作与符号**：epsilon=0 的完整预测保持；两个出边之和等于原 a；其它单元不变；正/负 a 均覆盖；进行上节的 (a,theta)→(-a,-theta) 等价变换，核对预测及 S_j 不变。不能只测 a>0。
2. **曲率和 Taylor**：核对 S 对称、v 单位范数和特征残差；固定同一节点方向，用少量递减 epsilon 检查 2*Delta(half-MSE)/epsilon²→v^T S v。报告原始差、预测项和绝对误差；lambda 近零时不用不稳定的相对误差宣称失败或成功。对一般对称 tanh 点，系数误差预期为 O(epsilon²)，过小 epsilon 会受浮点相消影响。
3. **零克隆 SGD**：在同一个非平稳小 minibatch 上，检查两个子代梯度分别为 g_a、g_theta/2；检查一步后子代仍对称，但一般不等于父继续训练。这个检查解释为何 zero-clone 必须保留，不需要再训练一个新科学对照。
4. **负控与无负值分支**：真条件均值父函数的 noiseless 残差为零时 S=0；应保存 no-split 状态而非强行选任意方向。含噪真父函数负控的有限样本曲率无确定符号，不能写“smoke 必须选出负值”。
5. **数据边界**：训练评分只接触 train；audit 只评价已冻结 (j,v,epsilon)，eval 只记风险。用于开发挑参数的数据不能充当 eval 种子；teacher 参数仅用于生成和明确诊断。零出边随机出生第一步隐藏梯度为零应与实现一致。

## 7. 结果解释边界

同节点随机方向与 SSD 的差可检验方向选择的条件价值，但它们共享了 SSD 的节点选择，不能把随机方向称为完全无评分成本算法。zero-clone 区分方向扰动和新增参数化的训练动态；random birth 区分普通新增特征；continue 检查同容量优化是否已足够；完整预算 fixed5 才约束整体训练策略的成本主张。

负经验 splitting eigenvalue 保证的只是充分小步时该训练目标的局部下降，不自动保证独立曲率、有限步恢复或泛化收益。独立 audit 估计也不是人口真值。四个评估块只能支持预先冻结的探索去留判断；门槛未通过不否定一般 SSD，门槛通过亦不证明普遍优势或外部原创性。
