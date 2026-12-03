# R51 POOL 作者稿：任意报告数的单一全池缺陷预算

本稿为作者分量，不是正式独立复核。本稿的独立新结论是：在完整原真池上，所有来源对的远带能量共用一个缺陷预算，常数独立报告数。先给精确等权中点 Jensen 恒等式，再给独立的平方根向量证明；两者均推出总能量至多 (4\eta)，故采用同一尺度 (u) 的所有合格远带合计至多 (8\eta/u)。本稿不单独声称完整主终点或任意池数的无条件同史；近带来源熵、极端项和同史接口由本轮其他作者及综合稿另行证明和衔接。

## 1. 完整原源与任意来源数

保持本轮 QUESTION 的全部条件。固定正式容量 (k)，令 (Q_1,\ldots,Q_q) 为一份真正达到 (U_k(X)) 的原确定性最优分区，合并同报告后 (c_1<\cdots<c_q)、(q\le k)，(M_r>0)。这只是按报告标记来源，未重排物理行。令 (q_r=E[Z\mid Q_r])，不要求其保序。所有期望均为有限加权和。

原最优的每行必须取这些旧报告中最低交叉熵之一。否则将该行改派到更便宜的报告，再按每胞均值重拟合，即严格降低总风险；即使原供体被清空，at-most (k) 约束仍允许该候选。因此对每对 (r<s)，交叉点

\[
 \lambda_{rs}=\operatorname{logit}c_s-\operatorname{logit}c_r>0,
 \qquad b_{rs}=
 \frac{\ln((1-c_r)/(1-c_s))}{\lambda_{rs}}
\]

满足 (c_r<b_{rs}<c_s)，且 (Q_r) 的每个原 (X\le b_{rs})，(Q_s) 的每个原 (X\ge b_{rs})。保留所有最低报告平局分配。

固定同一个未经平滑真保序投影的真池 (B)，总质量为 (W_B>0)，池值为 (z_B)。来源交叉胞 (B\cap Q_r) 的质量为 (w_{rB})；只有 (w_{rB}>0) 时定义其原 (X) 均值 (t_{rB})。真池校准给

\[
 z_B=\frac{\sum_r w_{rB}t_{rB}}{W_B}.
\]

每对非零来源均值满足 (t_{rB}\le b_{rs}\le t_{sB})。零来源项一律为零，不引入虚假均值。以下一池内暂略 (B) 下标，并写

\[
 \kappa_{rs}=\frac{w_rw_s}{W},\quad
 \delta_{rs}=t_s-t_r\ge0,\quad
 v_{rs}=b_{rs}(1-b_{rs}),\quad
 F_{rs,B}=\kappa_{rs}\delta_{rs},\quad
 D_{rs,B}=\frac{\kappa_{rs}\delta_{rs}^2}{v_{rs}+\delta_{rs}}.
 \tag{1}
\]

这里流分母始终是原完整池质量 (W)，没有删去其余来源。所有 (b,v,\delta) 仅供解析，不改变真 (Z)。

记原池缺陷和来源均值压缩后的缺陷为

\[
 \eta_B=\sum_{i\in B}m_i d(x_i\Vert z_B),\qquad
 J_B=\sum_r w_{rB}d(t_{rB}\Vert z_B).
\]

逐交叉胞的 KL 均值分解准确给

\[
 \eta_B-J_B
 =\sum_r\sum_{i\in B\cap Q_r}m_i d(x_i\Vert t_{rB})\ge0.
 \tag{2}
\]

所以 (0\le J_B\le\eta_B)，且 \(\sum_B\eta_B=\eta\)。这是唯一全池缺陷账本。

## 2. 等权中点的精确成对预算

对每对非零来源定义分析中点

\[
 m_{rs}=\frac{t_r+t_s}{2},\qquad
 E^*_{rs,B}=\kappa_{rs}
       [d(t_r\Vert m_{rs})+d(t_s\Vert m_{rs})].
 \tag{3}
\]

中点是两标量的等权中点；它不是原来源质量加权均值，也不是替代投影。真实流仍使用 (1) 的 (\kappa=w_rw_s/W)。

二点 KL 均值恒等式为

\[
 d(t_r\Vert z)+d(t_s\Vert z)
 =d(t_r\Vert m_{rs})+d(t_s\Vert m_{rs})
       +2d(m_{rs}\Vert z).
 \tag{4}
\]

乘 (\kappa_{rs})，在同一池全部来源对上求和。每个 (d(t_r\Vert z)) 的总权恰为

\[
 \sum_{s\ne r}\frac{w_rw_s}{W}
          =w_r\left(1-\frac{w_r}{W}\right).
\]

因此得到精确恒等式

\[
 \boxed{
 \sum_{r<s} E^*_{rs,B}
 =\sum_r w_r\left(1-\frac{w_r}{W}\right)d(t_r\Vert z)
       -2\sum_{r<s}\kappa_{rs}d(m_{rs}\Vert z)
 \le J_B.}
 \tag{5}
\]

特别地

\[
             \sum_{B,r<s}E^*_{rs,B}\le\eta.                 \tag{6}
\]

每个来源缺陷只按不超过自身质量的总系数出现，没有 (q-1)、边度或报告对数因子。若一池仅有一种来源，全部成对和为零，恒等式仍成立。

这与 R50 的另一种合法成对量
\((w_r+w_s)J_{rs}/W\) 不同。后者用真实两来源质量重新归一化，其逐对上界在简单求和时带 (q-1)；本稿没有把旧三来源的 (2\eta) 外推到任意 (q)。式 (5) 是新的全对恒等式。

## 3. 同一预算控制全部边能量

令 (l=t_r\le t_s=t)，(b=b_{rs}\in[l,t])，(\delta=t-l)，(v=b(1-b))。函数 (x(1-x)) 在 ([0,1]) 上为 1-Lipschitz，所以每个 (x\in[l,t]) 满足

\[
 x(1-x)\le v+|x-b|\le v+\delta.
\]

对凸函数 \(f=-h\) 因而有

\[
 f''(x)=\frac1{x(1-x)}\ge\frac1{v+\delta}.
\]

取等权中点 (m=(l+t)/2)，二阶强凸下界给

\[
 \begin{split}
 d(l\Vert m)+d(t\Vert m)
 &=f(l)+f(t)-2f(m)\\
 &\ge\frac{(l-m)^2+(t-m)^2}{2(v+\delta)}
 =\frac{\delta^2}{4(v+\delta)}.
 \end{split}
 \tag{7}
\]

乘 (\kappa\)，由 (1)(3) 得 (D_{rs,B}\le4E^*_{rs,B})。结合 (5)(6)：

\[
 \boxed{\sum_{r<s}D_{rs,B}\le4J_B\le4\eta_B,
        \qquad\sum_{B,r<s}D_{rs,B}\le4\eta.}
 \tag{8}
\]

所有项非负，所以 (6)(8) 对任意边子集、任意池子集或其组合仍成立，无须为每个子集再开一份缺陷预算。若同时处理几个不交的分支，可以在总和内分别估计，然后统一只用一次 (8)。

## 4. 独立的平方根向量证明

本节是本作者首先独立得到并及时发送给协调者的证明；中点路线随后由同轮沟通得到。两种证明达到同一绝对常数，可以交叉检查而不把正式复核次数增加。

令

\[
 \psi(x)=(\sqrt{x},\sqrt{1-x}),\qquad
 H^2(x,y)=\|\psi(x)-\psi(y)\|_2^2.
\]

对 (l<t)、(m=(l+t)/2)，有

\[
 \begin{split}
 H^2(l,t)
 &=\frac{(t-l)^2}{(\sqrt l+\sqrt t)^2}
    +\frac{(t-l)^2}{(\sqrt{1-l}+\sqrt{1-t})^2}\\
 &\ge\frac{(t-l)^2}{2(l+t)}
       +\frac{(t-l)^2}{2(2-l-t)}
 =\frac{(t-l)^2}{4m(1-m)}.
 \end{split}
 \tag{9}
\]

又因 (m(1-m)\le v+|m-b|\le v+\delta)，由 (9) 得

\[
             \frac{\delta^2}{v+\delta}\le4H^2(l,t).          \tag{10}
\]

写 \(\bar\psi=\sum_r(w_r/W)\psi(t_r)\)。加权 Hilbert 方差恒等式准确给

\[
 \begin{split}
 \sum_{r<s}\kappa_{rs}H^2(t_r,t_s)
 &=\sum_r w_r\|\psi(t_r)-\psi(z)\|_2^2
       -W\|\bar\psi-\psi(z)\|_2^2\\
 &\le\sum_r w_r H^2(t_r,z).
 \end{split}
 \tag{11}
\]

Bernoulli KL 支付平方根距离：对正概率 (P,Q)，不等式 (-\ln u\ge2(1-\sqrt u)) 给

\[
 d(P\Vert Q)\ge2\left(1-\sum_i\sqrt{P_iQ_i}\right)
             =\sum_i(\sqrt{P_i}-\sqrt{Q_i})^2.
\]

因此 (H^2(t_r,z)\le d(t_r\Vert z))。把 (10)(11) 相乘求和再次得到 (8)。全部原后验内点保证分母正；(l=t) 时相关项全为零，直接连续解释即可。本节不使用来源数、报告间隔下界或真池数。

## 5. 全部远流只付一次 \(8\eta/u\)

给每个被处理的报告对选尺度 (0<w_{rs}\le v_{rs})。对该对将 (\delta_{rs,B}>w_{rs}) 的原池标为远池，定义

\[
 F_{rs}^{\rm far}
    =\sum_{B:\delta_{rs,B}>w_{rs}}F_{rs,B}.
\]

逐个远池直接由 (1) 计算

\[
 \frac{F_{rs,B}}{D_{rs,B}}
   =\frac{v_{rs}+\delta_{rs,B}}{\delta_{rs,B}}
   \le\frac{v_{rs}}{w_{rs}}+1
   \le\frac{2v_{rs}}{w_{rs}}.
 \tag{12}
\]

所以对于任意报告边集合 \(\mathcal E\)，

\[
 \sum_{(r,s)\in\mathcal E}\lambda_{rs}F_{rs}^{\rm far}
 \le 2\sum_{\substack{(r,s)\in\mathcal E\\B:\delta>w_{rs}}}
       \frac{\lambda_{rs}v_{rs}}{w_{rs}}D_{rs,B}.
 \tag{13}
\]

特别令所有被处理边使用同一个 (u>0)，

\[
           w_{rs}=u\lambda_{rs}v_{rs},\qquad
           u\lambda_{rs}\le1\quad((r,s)\in\mathcal E).
\]

则 (8)(13) 给

\[
 \boxed{\sum_{(r,s)\in\mathcal E}\lambda_{rs}F_{rs}^{\rm far}
                 \le\frac8u\eta.}                         \tag{14}
\]

R50 的统一量纲选择为

\[
 U=U_k(X),\quad
 u=\left(\frac{\eta}{U\Lambda^3}\right)^{1/3},\quad
 T=\Lambda U^{1/3}\eta^{2/3}=\frac\eta u
       =U\Lambda^3u^2.
\]

因此 (\eta>0) 时 (14) 正是总远流 (≤8T)。(\eta=0) 直接用旧退化结论 (X=Z)。本结论允许 \(\mathcal E\) 同时含常规边、非显著极端边及非相邻直接边，只须各边选择确实满足 (u\lambda\le1)。不满足该条件的边必须另行处理，不能在本稿偷用尺度假设。

## 6. 与来源熵及完整风险的接口和限制

原全池流的守恒对任意 (q) 都是逐项恒等式：

\[
 M_r(q_r-c_r)=G_r-L_r,\quad
 G_r=\sum_{s>r}F_{rs},\quad L_r=\sum_{s<r}F_{sr}.
\]

逐池 (L_{rB}\le w_rt_r)、(G_{rB}\le w_r(1-t_r))，相加再用净漂移给

\[
 L_r\le M_rc_r,\quad G_r\le M_r(1-c_r),\quad
 G_r\le M_rq_r,\quad L_r\le M_r(1-q_r).
 \tag{15}
\]

这些是来源总流界，内部来源的双向流和相消保留。原风险的合法上界仍为

\[
 0\le\Delta_k\le A_Q=\sum_rM_r[h(q_r)-h(c_r)],\qquad
 \sum_rM_rd(c_r\Vert q_r)\le\eta,
\]

并且准确的旧切线展开含负项

\[
 A_Q=\sum_{r<s}\lambda_{rs}F_{rs}
        -\sum_r M_r d(q_r\Vert c_r).
\]

本稿只统一控制流展开中的远带，既不交换两个 KL 方向，也不把 (A_Q) 当成真正优化的 (U_k(Z)-U_k(X))。

来源近带必须另外控制。同一来源的 (M_rh(c_r)) 若在任意多边上逐次使用，(8) 不能自动支付该重复；因此“缺陷预算已经统一”本身还不闭合主桥。本轮 SOURCE 分支已向协调者给出非相邻近边排斥思路，使适用小尺度下的近边只在相邻报告间出现；若其完整证明成立并核尺度条件，每个来源最多支付两条相邻近边。EXTREMES 分支另处理显著内移及极大跨度的来源总流。此处只是明确接口，不把沟通中的结论冒充本稿独立证明。

只有当这些剩余来源预算与 (14) 对同一个完整原源、同一个 (Z)、统一小缺陷常数合并后，才可声称无 (q) 的完整桥。即便所有容量的静态桥成立，完整原史仍须一次性调用 R30/R48 接口选择同一日志；本稿未选择任何静态切口或执行任何结构动作。

## 7. 来源、保管和资源

本稿读取本轮 QUESTION、DISPATCH_MESSAGE、OPERATION_PROTOCOL、QUALITY_ADDENDUM；读取 R50 COORDINATOR_ACCEPTANCE、THEORY、FAILED、FLOW_AUTHOR。旧真池校准、完整风险定义及重拟合比较仅按其明确已收范围使用，没有重审。平方根向量预算为本作者独立推导；等权中点路线由 root 转达 EXTREMES 的同轮推导，本稿进一步写出式 (5) 的精确全对恒等式。两路属于同一新全池结论的作者论证，不是额外正式复核。

POOL_DEV.md 保留真实发展首写，未覆写。本文件是首次稳定作者稿。每次写前核查 live CONTROL 的 research_paused=false、pause_request.active=false，根/live/本轮 STOP 不存在。仅写本轮两份获授权文件；不改全局控制、旧轮、冻结输入，不派代理，不开后继，不作正式复核。

科学数值、源实例、PAVA/DP、切口评价或枚举、采样、扫描、模拟、训练、R31、外网、安装、付费及上传全部为零。本稿所有求和、候选与矩阵量均为解析定义，未执行实例计算。来源编码、实际位长、精确算术、对数包围、所有候选与拒绝、选路、日志、路由、存储及独立真值审计的实际成本仍须另计。

本稿不提供否定源族，不把一种方法的失败当成真实桥或全部原史的反例。超细隐藏源统计/计算、无公开熵底、自适应停止、最佳常数、数学终审、外部原创性和真实网络质量/规模/总成本均保留原状态。
