# I1：受限tanh对称分裂的profile四次KL与局部总体积分

2026-10-25。本文是一项经典奇异学习框架下的具体适用性证明，不是新RLCT理论、全自由网络定理或增长方法。下文所有积分渐近均是**总体KL的确定性指数积分**，不是观察数据的边际似然。

## 1. 定义与固定局部域

令 \(P_X\) 为 \([-1,1]\) 上的均匀分布，

\[
H=L^2(P_X),\qquad \langle u,v\rangle=\tfrac12\int_{-1}^1u(x)v(x)\,dx.
\]

固定 \(a_0w_0\ne0\)、\(\sigma>0\)，真实模型为

\[
Y=f_0(X)+\epsilon,\quad f_0(x)=a_0\tanh(w_0x),\quad
\epsilon\perp X,\quad \epsilon\sim N(0,\sigma^2).
\]

写 \(p=(a,w)\)、\(p_0=(a_0,w_0)\)。只研究

\[
F(p,\delta)(x)=\frac a2\{\tanh((w+\delta)x)+\tanh((w-\delta)x)\}.
\]

两孩子的幅度绑为 \(a/2\)，没有偏置，没有其他可调单元。输入密度不依赖参数、噪声方差已知且相同，因此联合/条件Gaussian KL均为

\[
K(p,\delta)=\frac{\|F(p,\delta)-f_0\|_H^2}{2\sigma^2}.
\tag{1}
\]

我们会选择一个**不随n或delta变化**的闭凸球 \(D=\overline B_r(p_0)\) 及 \(\eta>0\)，只在 \(D\times[-\eta,\eta]\) 上积分和profile。r可取小到排除a=0、w=0及另一符号等价支 \((-a_0,-w_0)\)。结论是存在足够小的固定域；不声称任意大邻域成立。

## 2. 切空间满秩，分裂二阶项具有非零法向分量

父参数Jacobian的两列是

\[
t_1(x)=\tanh(w_0x),\qquad
t_2(x)=a_0x\operatorname{sech}^2(w_0x).
\]

记 \(Jv=v_1t_1+v_2t_2\)、\(T=\operatorname{ran}J\)、\(G=J^*J\)。对称分裂的二阶系数是

\[
q(x)=\frac12\partial_\delta^2F(p_0,0)(x)
=\frac{a_0x^2}{2}\tanh''(w_0x)
=-a_0x^2\tanh(w_0x)\operatorname{sech}^2(w_0x).
\tag{2}
\]

**引理1。** 对所有非零a0、w0（无需假定正号），\(G\succ0\)，且 \(q\notin T\)。

**证明。** 这些函数连续。H中的几乎处处恒等式若在区间某点失败，连续性会给一个正测度的失败开区间，矛盾。因此恒等式在整个[-1,1]成立。相关函数又在整个实轴上实解析，实解析恒等定理将它延拓到所有实数。

若 \(A t_1+B t_2=0\)，令 \(x\to+\infty\)。有 \(t_1\to\operatorname{sign}(w_0)\ne0\)、\(t_2\to0\)，故A=0。对x>0，\(a_0x\operatorname{sech}^2(w_0x)\ne0\)，遂B=0。两列线性独立，故Gram矩阵正定。

若 \(q=A t_1+B t_2\)，同一无穷远极限先给A=0（q也趋于0）。再对x>0除以非零的 \(a_0x\operatorname{sech}^2(w_0x)\)，得到

\[
-x\tanh(w_0x)=B.
\]

左边随x趋于正无穷而无界，不能为常数，矛盾。因此q不属于T。有限维T闭，故 \(q_\perp=(I-P_T)q\) 的H范数严格为正。□

此证明使用连续输入的完整区间支撑和解析恒等式；数值Gram特征值不是该结论的依据。

## 3. 统一余项和固定域上的唯一profile

在任何足够小的紧参数邻域乘[-1,1]上，F所需的各阶参数导数均连续有界。微分可由支配收敛移入(1)的积分，故K是C∞。先对delta作对称Taylor展开，再对p展开，得到同一邻域上

\[
F(p_0+u,\delta)-f_0=Ju+\delta^2q+R(u,\delta),
\]
\[
\|R(u,\delta)\|_\infty
\le M_0\bigl(\|u\|^2+\|u\|\delta^2+\delta^4\bigr),
\qquad
D_pF=J+O(\|u\|+\delta^2).
\tag{3}
\]

常数不依赖x、u或delta（只依赖固定邻域和真参数）。具体地，对称平均消去delta的奇数次项，其余项由四阶导数统一控制；\(a\tanh(wx)\)的父参数二阶余项为O(||u||²)，\(a x²\tanh''(wx)/2\)偏离q为O(||u||)，给出(3)。

在原点残差为零，故

\[
\nabla_pK(p_0,0)=0,\qquad
\nabla_p^2K(p_0,0)=G/\sigma^2\succ0.
\tag{4}
\]

由连续性，可选择固定r、eta和常数0<m<M，使

\[
mI\preceq\nabla_p^2K(p,\delta)\preceq MI
\quad(p\in D,\ |\delta|\le\eta).
\tag{5}
\]

**命题2。** 进一步缩小eta后，存在C∞偶函数 \(p_*(\delta)\in\operatorname{int}D\)，它对每个|delta|≤eta都是同一个固定D上的唯一全局极小点，并满足

\[
p_*(\delta)=p_0+b\delta^2+O(\delta^4),
\qquad b=-G^{-1}J^*q.
\tag{6}
\]

**证明。** 对 \(\nabla_pK=0\) 应用隐函数定理，(4)保证p方向导数可逆，得到p*(0)=p0的光滑驻点支。缩小eta使其落在D内部。(5)表明每个固定delta时K关于p在凸域D上强凸，因此该驻点是D上唯一全局极小点；这一步排除了“只有驻点却不是固定域最小值”的缺口。

K关于delta为偶函数，唯一性给 \(p_*(-\delta)=p_*(\delta)\)。光滑性于是给 \(p_*(\delta)=p_0+b\delta²+O(\delta⁴)\)。将(3)代入驻点方程

\[
0=\sigma^{-2}(D_pF)^*(F-f_0),
\]

delta²系数为 \(Gb+J^*q=0\)，得(6)。特别地 \(p_*''(0)=-2G^{-1}J^*q\)。□

## 4. Profile四次项与局部正则二次方向

**定理3。** 记 \(k(\delta)=\min_{p\in D}K(p,\delta)\)，则

\[
\boxed{k(\delta)=C\delta^4+O(\delta^6),\qquad
C=\frac{\|(I-P_T)q\|_H^2}{2\sigma^2}>0.}
\tag{7}
\]

**证明。** (3)、(6)给

\[
F(p_*(\delta),\delta)-f_0
=\delta²(q+Jb)+O_H(\delta⁴)
=\delta²(I-JG^{-1}J^*)q+O_H(\delta⁴).
\]

\(JG^{-1}J^*=P_T\)，且引理1给非零法向分量。平方后领先项为delta⁴，交叉项O(delta⁶)、余项平方O(delta⁸)，得到(7)。□

注意固定a,w的系数是 \(\|q\|²/(2\sigma²)\)，通常大于C；没有做profile便直接把该值称作重拟合后的系数是不正确的。C的严格正性是对每组固定非零真参数的断言，不提供在a0或w0趋近0时仍统一成立的正下界。

为积分作准备，令 \(z=p-p_*(\delta)\)。凸域内线段Taylor公式与(5)给

\[
\frac m2\|z\|²\le K(p,\delta)-k(\delta)\le\frac M2\|z\|².
\tag{8}
\]

再缩小eta，使 \((C/2)\delta⁴\le k(\delta)\le(3C/2)\delta⁴\)。于是有固定c1,c2>0：

\[
c_1(\|z\|²+\delta⁴)\le K(p,\delta)\le c_2(\|z\|²+\delta⁴).
\tag{9}
\]

特别地此局部域中唯一零KL参数为(p0,0)。进一步，利用偶性和(6)给profile处p-Hessian偏离G/sigma²为O(delta²)，得到

\[
K(p_*(\delta)+z,\delta)
=\frac{z^TGz}{2\sigma²}+C\delta⁴
+O(\|z\|³+\|z\|²\delta²+\delta⁶).
\tag{10}
\]

这是严格的局部二次加四次形式及余项；无需调用整套奇点消解，也没有把原参数固定。

## 5. 总体KL积分的领先常数及幂次

令父先验密度 \(\pi_0(p)\) 在D上光滑且正。分裂先验在固定域上相对于 \(dp\,d\delta\) 为

\[
\pi_\kappa(p,\delta)=|\delta|^\kappa h(p,\delta),\qquad
\kappa>-1,
\]

其中h光滑、正且有界；允许已归一化先验或局部先验质量，常数中保留其真实归一化。定义确定性总体积分

\[
Z_n^{(0)}=\int_D e^{-nK(p,0)}\pi_0(p)\,dp,
\quad
Z_{n,\kappa}^{(s)}=\int_D\int_{-\eta}^{\eta}
 e^{-nK(p,\delta)}|\delta|^\kappa h(p,\delta)\,d\delta\,dp.
\tag{11}
\]

**定理4。** 设 \(\beta=(\kappa+1)/4>0\)、\(A=2\pi\sigma²/\sqrt{\det G}\)，则

\[
Z_n^{(0)}\sim\pi_0(p_0)A\,n^{-1},
\tag{12}
\]
\[
\boxed{Z_{n,\kappa}^{(s)}\sim
h(p_0,0)A\frac{\Gamma(\beta)}{2C^\beta}\,n^{-1-\beta}.}
\tag{13}
\]

因此

\[
\boxed{\frac{Z_{n,\kappa}^{(s)}}{Z_n^{(0)}}\sim
\frac{h(p_0,0)}{\pi_0(p_0)}\frac{\Gamma(\beta)}{2C^\beta}\,n^{-\beta}.}
\tag{14}
\]

**证明。** 作剪切与缩放变换

\[
p=p_*(\delta)+z,\quad z=n^{-1/2}v,\quad\delta=n^{-1/4}t.
\]

剪切的Jacobian为1，两个父参数贡献n⁻¹，delta的Lebesgue元素和先验权重共同贡献 \(n^{-(\kappa+1)/4}|t|^\kappa\)。由(10)，固定v,t时

\[
nK(p_*(n^{-1/4}t)+n^{-1/2}v,n^{-1/4}t)
\longrightarrow v^TGv/(2\sigma²)+Ct⁴.
\]

变换后的域随n增长最终包含每个固定(v,t)，因为p0在D内部，p*(delta)→p0。将域外被积函数置零；由(9)，放缩后的被积函数被

\[
M_h|t|^\kappa e^{-c_1(\|v\|²+t⁴)}
\]

支配。这在R²×R可积，t=0附近的可积性恰需kappa>−1。支配收敛给领先常数，分别计算

\[
\int_{\mathbb R²}e^{-v^TGv/(2\sigma²)}dv=A,
\quad
\int_{\mathbb R}|t|^\kappa e^{-Ct⁴}dt
=\frac{\Gamma(\beta)}{2C^\beta}.
\]

父积分取delta=0、p=p0+n⁻¹/²v，同一证明得到(12)。相除即(14)。□

平滑正的delta密度对应kappa=0：父积分n⁻¹，分裂积分n⁻⁵/⁴，额外因子n⁻¹/⁴，没有log n乘子。等价地，这个确定性积分比的负对数有 \(\frac14\log n+O(1)\) 项。不能用新增一个普通正则参数的n⁻¹/²直接替代它。

对于任意实kappa，(13)是我们直接证明的加权积分结论；不自动把其指数称作满足解析先验假设的经典RLCT。kappa=0时，它是局部二次—四次奇点的标准学习系数实例，不是完整自由双节点模型的全局学习系数。

## 6. 同先验换坐标与重新取先验

令u=delta²≥0，F和K关于delta为偶函数。将**同一个有符号delta先验**推前到u，密度必须为

\[
\widetilde\pi(p,u)
=\frac{\pi_\kappa(p,\sqrt u)+\pi_\kappa(p,-\sqrt u)}{2\sqrt u}
=u^{(\kappa-1)/2}\frac{h(p,\sqrt u)+h(p,-\sqrt u)}2.
\tag{15}
\]

这是精确的换元恒等式，所有有限n的积分已经相同，因而渐近指数不能改变。profile项变成Cu²+O(u³)，但权重同时变成u^(kappa−1)/2，仍给n^−(kappa+1)/4。

- delta上平滑正密度：kappa=0；u密度在0附近按u⁻¹/²变化，额外n⁻¹/⁴保持不变。
- 若在u≥0上**另选**平滑正密度g(p,u)，法向积分额外给n⁻¹/²及常数 \(g(p_0,0)\sqrt\pi/(2\sqrt C)\)。这是不同先验。
- 后者在两个delta符号等分质量时对应 \(\pi(p,\delta)=|\delta|g(p,\delta²)\)，即kappa=1；若只用delta≥0，则密度为 \(2\delta g(p,\delta²)\)。分支计数和Jacobian一并处理后证据相同。

因此“在delta上均匀”和“在delta²上均匀”不是同一先验。u=delta²在原点不是局部微分同胚，但推前测度和换元恒等式依然正确，不产生坐标不变性的反例。

## 7. 退化反例及随机样本边界

**退化。** 若a0=0，f0=0，固定a=0即可使任意小delta和附近w的输出为0。若w0=0，f0=0，固定w=0、a=a0有

\[
F(a_0,0,\delta;x)=\frac{a_0}2\{\tanh(\delta x)+\tanh(-\delta x)\}=0.
\]

两种情况下局部profile恒为0，严格正四次项断言失败，父Jacobian也不满秩。本报告不推导这些不同退化模型的新积分指数；已足以反驳“每个克隆节点均有正四次项”。

**随机边际似然不同。** 对真实样本 \(Y_i=f_0(X_i)+\epsilon_i\)，记 \(r_\theta=F_\theta-f_0\)。准确的似然比为

\[
\log\frac{L_n(\theta)}{L_n(\theta_0)}
=\frac1{\sigma²}\sum_{i=1}^n\epsilon_i r_\theta(X_i)
-\frac1{2\sigma²}\sum_{i=1}^n r_\theta(X_i)^2.
\tag{16}
\]

其期望是−nK，但随机被积函数不是e⁻ⁿᴷ。对固定参数，第一项均值0、方差

\[
\operatorname{Var}\!\left[\sigma^{-2}\sum_i\epsilon_i r_\theta(X_i)\right]
=\frac n{\sigma²}\|r_\theta\|_H²=2nK(\theta).
\tag{17}
\]

在(13)的局部尺度r=O(n⁻¹/²)，该噪声项一般为O_p(1)，不能忽略以沿用确定性领先常数。将(16)在参数域积分还需要统一随机控制/渐近定理及假设映射。**本报告不作这一步**：不宣布观察数据Bayes factor、随机边际似然领先常数或实际分裂决策保证。

全自由孩子幅度、空孩子边界、独立偏置、其他隐藏单元或更大参数域，可能改变切空间、零集和主导积分。它们均不在定理范围内。

## 8. 已有框架与本交付定位

[Watanabe 2013 §3](https://jmlr.csail.mit.edu/papers/volume14/watanabe13a/watanabe13a.pdf)给出成熟的奇异学习标准表示与包含随机余项的自由能结果；任意|delta|^kappa不自动满足其解析先验条件。本文的总体积分证明是初等局部缩放，不借该定理暗中推出随机结论。

[Aoyagi 2019 §4.1](https://www.mdpi.com/1099-4300/21/6/561)直接研究连续输入、Gaussian噪声下的冗余tanh网络。已通过[Europe PMC官方全文XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC7515050/fullTextXML)核对该段；其自由参数族不同于这里的等幅对称子族。未完成逐公式优先权对照，也不以“没有找到完全相同约束”主张原创。

本项目新增交付是这个固定受限参数化的完整profile非抵消证明、固定域积分常数和边界说明。四分之一次幂是经典二次—四次局部几何的结果，按具体实例交付并收束，不自动扩维或推出增长算法。更详细的检视范围见SOURCES.md；旧项目全数学核验与最终验收仍未完成。
