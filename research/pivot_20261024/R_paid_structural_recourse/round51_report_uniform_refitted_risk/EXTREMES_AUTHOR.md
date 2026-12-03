# R51 EXTREMES 作者稿：任意报告数的显著源删项与极端全尾

本文为作者推导分量，不是正式复核。独立证明任意有限报告数下的四个来源总流界、显著极端来源的真实正熵增与全部交边统一余项，以及任意尺度极端尾按来源聚合后的统一常数。另核算与 POOL、SOURCE 新接口拼接的常数。全文保留完整原源、同一未经平滑真 Z、所有原来源及原始熵；不抽取受限源、不重算投影、不要求新报告保序。没有真实负族，图或候选上界不作真正优化风险下界。

## 1. 原对象与任意 q 的全部真实流

采用冻结 QUESTION：j≥32，a=2⁻ʲ，有理 0<ε<a，Λ=ln(e/a)，g=a(ε/Λ)^(3/2)，a≤H_X≤16a。质量及后验均为正有理内点数据；Z 是原具名行、原质量及物理序上的唯一未经平滑真保序投影，η=H_Z−H_X。固定任一正式容量 k 和任意真正原最优分区，合并同报告后记 Q₁,…,Q_q、c₁<⋯<c_q、M_r>0，q≤k。报告排序仅作记号，不改物理服务序。

写 U=U_k(X)=Σ_r M_r h(c_r)，Δ=U_k(Z)−U，q_r=E[Z|Q_r]。R48 已收全源比较给

\[
0\le\Delta\le A_Q:=\sum_rM_r[h(q_r)-h(c_r)],\qquad
\eta_r:=M_rd(c_r\Vert q_r),\qquad \sum_r\eta_r\le\eta. \tag{1}
\]

这里 q_r 之间可任意越序。负重拟合收益的正确方向仍是 −ΣM_r d(q_r||c_r)，没有与(1)中反向 KL 互换。η=0、饱和 k≥p、原最优至多三报告等旧范围由综合稿按已收范围处理；以下对 η>0 给任意 q 的新预算。

原最优性保证每个原行选择全部旧报告中最低交叉熵者，否则整行改派再重拟合会改善完整原风险。因而对任意 r<s，不论是否相邻，其两报告交点 b_rs 满足 Q_r 上 X≤b_rs、Q_s 上 X≥b_rs。每个同一真池 B 内，来源质量 w_rB 与来源条件均值 t_rB 因此按 r 有序，真池质量及均值为

\[
W_B=\sum_rw_{rB},\qquad z_B={\sum_rw_{rB}t_{rB}\over W_B}.
\]

零质量交叉胞省略。定义全部非负真实流

\[
F_{rs,B}={w_{rB}w_{sB}\over W_B}(t_{sB}-t_{rB}),\quad
F_{rs}=\sum_BF_{rs,B}\quad(r<s),
\]

\[
G_r=\sum_{s>r}F_{rs},\qquad L_r=\sum_{s<r}F_{sr}.
\]

逐池展开 w_rB(z_B−t_rB)，再对 B 求和，直接得到

\[
M_r(q_r-c_r)=G_r-L_r. \tag{2}
\]

内部来源允许同时大入、大出，非相邻直接边全部保留。对每个来源先在整个真池内求和，利用 t_r−t_s≤t_r 及 t_s−t_r≤1−t_r，得到

\[
L_{r,B}\le w_{rB}t_{rB},\qquad G_{r,B}\le w_{rB}(1-t_{rB}).
\]

故连同(2)，四个总量界为

\[
\boxed{L_r\le M_rc_r,\quad G_r\le M_r(1-c_r),\quad
       G_r\le M_rq_r,\quad L_r\le M_r(1-q_r).} \tag{3}
\]

后两式分别由 G_r=M_r(q_r−c_r)+L_r 与 L_r=G_r−M_r(q_r−c_r) 得出。证明没有使用 q=3、第三胞不动或边度有界。

## 2. 显著极端来源的统一真实正熵增

称 c_r<a² 为低极端、c_r>1−a² 为高极端，其余为常规。定义

\[
S=\{r:c_r<a^2,\ q_r\ge2c_r\}
 \cup\{r:c_r>1-a^2,\ 1-q_r\ge2(1-c_r)\}. \tag{4}
\]

若 r 是低侧 S 来源，R48 已收端点 KL 下界给 M_rq_r≤8η_r，且 c_r≤q_r/2。由(3)，

\[
G_r\le8\eta_r,\qquad L_r\le4\eta_r.
\]

高侧用同一个标量熵/KL 公式反射得 L_r≤8η_r、G_r≤4η_r。因此

\[
\sum_{r\in S}(G_r+L_r)\le12\eta. \tag{5}
\]

S 内部边在左边按两端计两次，S 与外部交边计一次；所以全部 S/nonS 交边总流≤12η。没有把中央净流误当其相接总流，也没有逐边各重复使用完整 η。

为明确正熵增的报告数无关性，对每个 S 来源记 y_r=q_r（低侧）或 y_r=1−q_r（高侧），并令 A=Σ_S M_ry_r≤8η。由 h(y)≤y ln(e/y)、对数和不等式及 Σ_S M_r≤1，

\[
\begin{aligned}
D_S&:=\sum_{r\in S}M_r[h(q_r)-h(c_r)]_+\\
&\le\sum_{r\in S}M_ry_r\ln(e/y_r)
 \le A\ln\!\left({e\sum_{r\in S}M_r\over A}\right)
 \le A\ln(e/A)
 \le8\eta\ln(e/\eta). \tag{6}
\end{aligned}
\]

最后用 A≤8η<1 及 x ln(e/x) 在(0,1)递增。A=0 按连续延拓理解。低、高两类共同使用一份 Ση_r 预算；没有分别再乘来源数。

## 3. 全部 S/nonS 有符号交边只付一次总预算

对 r∉S 用熵凹切线，而对 S 使用(6)：

\[
\Delta\le D_S+\sum_{r\notin S}h'(c_r)(G_r-L_r). \tag{7}
\]

设 θ_r=logit c_r，λ_rs=θ_s−θ_r>0。两端均不在 S 的边在(7)中给 λ_rs F_rs；两端均在 S 的边已由真实熵增处理；恰一端在 S 的边只留下 nonS 端的一个有符号系数。非正项可丢弃，正项按 nonS 端聚合。

若 nonS 端常规，|h'(c_r)|≤2Λ。由(5)，其全部正交边贡献合计≤24Λη。

若 nonS 端为低极端，只有 G_r 方向留下正项；若为高极端，只有 L_r 方向留下正项。将每个此类来源所有正的 S 交边流量相加，记为 E_r，并设 t_r=min(c_r,1−c_r)。由非显著条件和(3)，

\[
E_r\le2M_rt_r,\qquad E:=\sum_rE_r\le12\eta. \tag{8}
\]

同时 |h'(c_r)|≤ln(1/t_r)。对 E_r>0 的项，t_r≥E_r/(2M_r)，所以再次用对数和不等式，

\[
\begin{aligned}
\sum_rE_r\ln(1/t_r)
&\le\sum_rE_r\ln(2M_r/E_r)\\
&\le E\ln\!\left({2\sum_rM_r\over E}\right)
 \le E\ln(2/E)
 \le12\eta\ln(e/\eta). \tag{9}
\end{aligned}
\]

若 E=0，左边为0。最后一步因 E≤12η<2/e，函数 x ln(2/x) 在此区间递增，且 ln(2/(12η))≤ln(e/η)。这里聚合的是全部极端来源，无论同侧、异侧、尺度多少、来源质量多小；没有使用来源数的熵 H(E_r/E)。质量 M_r 正是消除这一虚假报告数因子的关键。

结合(6)–(9)，得到任意 q 的统一删项引理：

\[
\boxed{\displaystyle
\Delta\le\sum_{\substack{r<s\\r,s\notin S}}\lambda_{rs}F_{rs}
       +20\eta\ln(e/\eta)+24\Lambda\eta.} \tag{10}
\]

令

\[
T=\Lambda U^{1/3}\eta^{2/3},\qquad
u=\left({\eta\over U\Lambda^3}\right)^{1/3},\qquad
T=U\Lambda^3u^2=\eta/u. \tag{11}
\]

此处公式中的 u 即上行定义的正参数。若 η≤2⁻⁶⁰g，由 ε<a、Λ≥1 得 η≤a^(5/2)。函数 t^(1/3)ln(e/t) 在所用小区间递增，U≥a，故

\[
{20\eta\ln(e/\eta)\over T}
\le {20\sqrt a[1+(5/2)\ln(1/a)]\over\Lambda}
\le50\sqrt a<1,
\]

\[
{24\Lambda\eta\over T}=24(\eta/U)^{1/3}\le24\sqrt a<1.
\]

因此(10)的全部余项≤2T。该步骤不要求 ln(1/ε)=O(Λ)，并且全 q 使用相同小常数 2⁻⁶⁰。

## 4. 最大绝对 logit 定向及全部极端尾 ≤4T

考虑任意 nonS 边 r<s，λ=λ_rs>8Λ。把该边只分配给两端中 |θ| 较大的一个，绝对值相等时固定选左端。设选中来源为 i，t_i=min(c_i,1−c_i)、ℓ_i=ln(1/t_i)。有

\[
\lambda\le2|\theta_i|\le2\ell_i,\qquad
\ell_i>4\Lambda,\qquad t_i<a^2. \tag{12}
\]

若选中低侧来源，其在该边必为较小报告端；否则更小的报告具有更大的负 logit 绝对值，矛盾。因此每个低侧来源被分配的所有边都属于其 G_i 方向。高侧同理，所有被分配边都属于 L_i 方向。该性质对同侧极端对、异侧极端对及含常规端的对同时成立，不要求每对包含常规报告。

选中来源不在 S，故对它被分配的任意边子集 \(\mathcal E_i\)，(3)给

\[
\sum_{e\in\mathcal E_i}F_e\le2M_it_i. \tag{13}
\]

定义极端尾边集为

\[
\mathcal T=\{(r,s):r,s\notin S,\ \lambda_{rs}>8\Lambda,
                         \ u\lambda_{rs}^2>1/256\}. \tag{14}
\]

被至少一条尾边命中的来源 i 还满足

\[
\ell_i>{1\over32\sqrt u}. \tag{15}
\]

由(12)(13)，先在每个来源求完其全部尾边而非逐边估计，得

\[
\sum_{(r,s)\in\mathcal T}\lambda_{rs}F_{rs}
 \le4\sum_{i\text{ hit}}M_i\ell_i e^{-\ell_i}. \tag{16}
\]

由 ℓ_i>4Λ，第一半指数满足 e^(−ℓ_i/2)≤e^(−2Λ)≤a²；由指数级数，

\[
e^{\ell_i/2}\ge{(\ell_i/2)^5\over5!},\qquad
4\ell_i e^{-\ell_i}\le 4\cdot5!\cdot2^5a^2\ell_i^{-4}
                         <2^{14}a^2\ell_i^{-4}.
\]

再用(15)，

\[
4\ell_i e^{-\ell_i}<2^{34}a^2u^2.
\]

所有被命中来源仍是原分区来源，Σ_i M_i≤1，因而

\[
\boxed{\displaystyle
\sum_{(r,s)\in\mathcal T}\lambda_{rs}F_{rs}
 \le2^{34}a^2u^2\le4U\Lambda^3u^2=4T.} \tag{17}
\]

最后只用 a≤2⁻³²、U≥a、Λ≥1。极端尺度与报告数任意；同一来源可能被任意多边命中，但(13)只支付一次总方向流。没有在失效的吸收分支继续使用近带来源最优性。

## 5. 大跨度有效近边的来源熵预算与共同常数

本节核算与其他作者新接口的拼接；POOL 的全池能量、SOURCE 的非相邻排斥及整行最优性完整证明由其稳定作者稿和综合稿承担，本稿不以通信替代那些证明，也不作正式复核。

对于大跨度但不在尾集的边，选择与第4节同一端点 i。记两报告交点 b、v=b(1−b)、该端到 b 的距离 d_i，以及 k_i=λv/d_i。R50 已收纯两点代数只涉及这两个报告，给

\[
k_i\le2+2\ell_i\le3\ell_i,\qquad
\lambda^2k_i^2M_ic_i(1-c_i)
            \le36M_it_i\ell_i^4. \tag{18}
\]

这同样不需要另一端常规。SOURCE 新排斥结论指出：任意非相邻来源，其同池均值差 δ≥λv/[16L]，L=max(1,λ)。在带宽 w=uλv 且局部吸收有效 uL²≤1/256 的分支，uL≤1/256，因此 δ≤w 的近池只可能来自相邻报告来源。于是每个来源至多被左右两条有效近边选作供体。

对全部大跨度有效近边，(18)可合法求和为

\[
\sum_{e\text{ large,near}}\lambda_e^2k_{i(e)}^2
                  M_{i(e)}c_{i(e)}(1-c_{i(e)})
 \le72\sum_{i\text{ selected}}M_it_i\ell_i^4
 \le72U\Lambda^3. \tag{19}
\]

第二步用 t_i<a²、t ln⁴(1/t) 在此区间递增、ΣM_i≤1，以及 R50 已收本参数域关系

\[
a^2[2\ln(1/a)]^4\le U\Lambda^3
\]

（由 U≥a、16aΛ<1 得出）。来源熵与相接流都按原质量支付，没有逐边把 M_i≤1 替换后再遗漏边数。

SOURCE 的整行改派最优性在供体非空及吸收条件核实后给近流项至多

\[
64u^2\lambda^2 k_i^2M_ic_i(1-c_i).
\]

故(19)给全部大跨度有效近项≤4608T。小跨度 λ≤8Λ 的同一接口用 k_i²c_i(1−c_i)≤20Lh(c_i)，每来源最多两次，给

\[
\sum_{e\text{ small,near}}\lambda_e^2k_i^2M_ic_i(1-c_i)
 \le20480U\Lambda^3,
\]

即近项≤1310720T。两类来源计数都明确来自“非相邻边没有近池”，不能只因原图被画成链就删去非相邻真实远边。

POOL 新统一能量预算为

\[
\sum_{B,r<s}{w_{rB}w_{sB}\over W_B}
 {\delta_{rs,B}^2\over v_{rs}+\delta_{rs,B}}\le4\eta.
\]

因此在全部采用 w=uλv≤v 的边上，远项总和≤8η/u=8T。该能量仅在整个原真池上计一次，分析中的成对中点不替换 Z。

这些接口若按其完整证明同时应用，结合本稿独立的(10)(17)，共同上界为

\[
\Delta\le(1310720+4608+8+2+4)T
       =1315342T<2^{21}T<2^{22}T. \tag{20}
\]

所以可保留 R50 的绝对 C=2²²、c₀=2⁻⁶⁰，不需要报告数、N、p、极端尺度或报告间距因子。该拼接核算不独立替代 POOL/SOURCE 的新证明；全域结论及同一原史组合以综合作者稿和唯一非作者正式复核为准。

## 6. 覆盖、方法界限与保管

第1–4节覆盖任意报告数、所有常规中心位置、任意数量同侧或异侧极端、来源极小质量、极端后验任意尺度、原最优阈值任意平局，以及新 q_r 的任意越序。至少一个常规报告不是“每个报告对都有常规端”；证明从未使用后者。高侧反射始终只是同一标量公式的变换，没有翻转服务源、行序或真 Z。

真正风险仅通过 Δ≤A_Q 上界控制。本文没有从 A_Q、单边流、删项余项或任何估计失败推出真实 U_k(Z) 下界，没有提供负端族或全部合法原史否定。近带最优性中的整行改派只是完整原自由分区的数学比较，不是物理协议中免费的重组。全史必须使用同一个 Z 的一整份原日志，永久 token、真实合并缓冲、新阶段原 U_K、原 N/s 和每次重复费用由综合接口保留。

实际发展先写 EXTREMES_DEV.md，其初始未闭合记录保留原字节；本文件为随后第一次稳定作者首写，没有覆写发展记录、旧轮或冻结文件。已完整读取本轮 QUESTION、DISPATCH_MESSAGE、双协议，R50 COORDINATOR_ACCEPTANCE、THEORY 主证明、FAILED、EXTREMES_AUTHOR、FLOW_AUTHOR 必要节，并读取本轮 SOURCE_DEV、POOL_DEV 以核对共同接口。只按已接收范围使用 R48/R50旧结论，不重审旧轮，不重试 R47 已关闭方法。

每次写前重新核验 live CONTROL 的 research_paused=false、pause_request.active=false，根、live 及本轮 STOP 不存在。只首次写本分工两文件，没有改全局、开后继、派代理或作正式复核。科学数值、源实例、PAVA/DP、实际切口评价或枚举、采样、扫描、模拟、训练、R31、外网、安装、付款、上传均为零。Python仅用于文件保管与暂停检查，未执行科学计算。

完整输入及极端数位、精确算术/对数包围、所有候选和拒绝、读源、选路、路由、日志、存储与锁路后独立真值审计仍另行计费。本文不默认闭合隐藏源统计/计算、无公开熵底、自适应停止、最佳常数、项目数学终审、外部原创性或真实网络质量、规模和总成本。
