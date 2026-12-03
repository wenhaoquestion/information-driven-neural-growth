# 任意权重四点 endpoint obstruction：独立审查

日期：2026-10-07。审查对象为 `research/extensions/unequal_weights_endpoint.tex` 的完整289行版本，SHA-256：

`61f39070c8c117cf32341d916312e9f0aa3a6d885dfae003db26e3a2b206096e`。

**结论：解析证明通过本次独立内部审查；未发现实质 gap，无必要数学修订。** 这是原等质量基线之外的新增定理：允许四个源权重随 degree 退化时，deterministic 和 stochastic 两/三预算最坏超额价格均至少为 Ω(r²/log²r)。它排除 weight-uniform 的 O(r/log r) 上界，尚未闭合与一般 O(r²) 上界之间的平方对数差距。本结论不是外部同行评审或原创性认证。

## 1. 权重比较与两个随机化结论

对于固定 channel W，即使不同权重下各输出的 posterior mean 不同，仍有

\[
D_p(W)=\min_{c_z}\sum_{i,z}p_iW(z\mid i)B_\varphi(x_i,c_z).
\]

各被加项非负，因此先逐点比较权重、再取 minima，得到 ℓD_q≤D_p≤uD_q。零输出概率的 label 对目标为零，不影响此最小化。相同可行 channel/degradation chain 集合不依赖源权重，flat optimum 也满足相同两侧比较，故 price 的 (ℓ/u,u/ℓ) 比较成立。于是固定正四元权重具有 Θ_p(r/log r) degree envelope 是正确的直接推论，并不提供随最小质量退化时的统一常数。

通用 two-level stochastic ≥ deterministic/2 引理成立。独立随机函数表同时实现 encoder 和 coarsener，其联合表 U 与源独立，条件于 U 后嵌套性保持。揭示 U 使每个 conditional distortion 的期望不超过原随机失真。某个表的两个 ratio **之和** 至多原随机 chain price 的2倍；该表的最大 ratio 不超过其和。因此对任意给定随机链 ρ_det≤2R，再取 infimum 得结论。没有公共 seed 可被实际 predictor 使用，也没有把两个分别最好的表错误合并。

## 2. Endpoint needle 的尺度和次数

定义

\[
d=(4\log n/n)^2,\quad
p_n(t)=T_n((2t-1-d)/(1-d))^2,\quad
\kappa_n=p_n/\int_0^1p_n.
\]

在 [d,1] 上 argument∈[-1,1]，故 p≤1。在 [0,d/2] 上 argument 的绝对值至少1+d，故 p≥(1/4)exp(2n√d)，normalizer≥(d/8)exp(2n√d)。这里 interval 长度d/2、square 的 exponent2和1/4系数均正确。

尾部质量

\[
\tau=8d^{-1}e^{-2n\sqrt d}=1/(2n^6\log^2n),
\quad \tau/d^3=1/(8192\log^8 n)\to0.
\]

κ为 degree2n 的全实轴非负多项式。Markov 在[0,1]上给导数最大值≤8n²M；在长度1/(16n²)的一侧区间κ≥M/2，积分得 M≤32n²。其用途仅是排除极靠端点的小质量区，未用来主张 finite-n 的 sharp concentration。

\[
g_n(t)=\kappa_n(t)+\kappa_n(1-t)+d^2
\]

全实轴严格正、关于1/2对称、次数恰2n；两个最高偶次项同正号，无抵消。生成元次数2n+2。

## 3. 小质量 factor 被 kernel 正确保留

源点(0,2d,1−2d,1)，权重(a,b,b,a)，其中b=d²、a=1/2−b。每个cell始终用原权重，不重新归一化。

任意weighted pair 的kernel为min{p_u(t−u),p_v(v−t)}。任意cell则为加权hinge差。用这些kernel积分避免了先做不含b的uniform函数值误差，再试图证明o(bd²)的无效步骤。

取I=[4b,d]，由κ的最大值与尾质量

\[
\int_I\kappa\ge1-\tau-128n^2b\ge1/2
\]

最终成立，因为 n²b=256log⁴n/n²→0。I非空要求4d²≤d，在d≤1/16下自动满足。

- **Near pair AB：** 均值4bd≤4b，I位于均值右侧；其kernel=b(2d−t)≥bd。另一方面kernel≤2bd，且[0,2d]上总曲率质量≤1+τ+2d³≤2。故bd/2≤P≤4bd。
- **Middle pair BC：** kernel≤b/2，区间[2d,1−2d]上的两needle质量≤2τ，baseline质量≤d²。若τ≤d²/2，则0<q≤bd²。
- **Triple ABC：** 均值b/(1/2+b)≤2b<I左端；I上两inner points均在t右侧，kernel=b(1−2t)≥b/2，故T≥b/4。
- **Outer pair AD：** I上kernel=at≥4ab≥b，故J≥b/2。

所有用到I的推导都在[0,1]内；没有把尾部normalization误用于更大的实轴区间。

## 4. 非连续层次与未知 flat optimizer 全部覆盖

任何欠填的两层确定性分区都可拆到exactly3 fine和2 coarse，同时保持嵌套、不增两成本。其后只需考虑四点合并一个pair的6种fine选择和每种3个coarsenings，总共18个。

除BC之外的pair都至少P。对AC，相比AB，左端和两endpoint weights相同、右端更远，因此在旧区间上两个min项逐点不减，新增区间kernel非负；BD对称。AD利用J≥b/2和P≤4bd，在d≤1/16下得J≥P。

如果fine pair不是BC，用OPT3≤q得fine ratio≥P/q≥1/(2d)。如果fine pair是BC，其全部三种coarse为ABC|D、A|BCD、AD|BC；各成本≥b/4。用可行coarse AB|CD给OPT2≤2P≤8bd，得coarse ratio≥1/(32d)。因此

\[
\rho_{\rm det}\ge1/(32d),\quad
\rho_{\rm stoch}\ge1/(64d).
\]

既不需要知道exact flat optima，也不依赖contiguous hierarchy exhaustiveness。这是该新证明比直接移植等质量compatible-optimizer论证更稳妥的地方。

## 5. Degree envelope、interior后验和loss归一化

r=2n时1/d=n²/(16log²n)，得到所述Ω(r²/log²r)。degree-at-most-r取n=floor(r/2)，既不只局限于偶数subsequence，也未要求源权重固定。

把x变为y=1/4+x/2，四点成为(1/4,1/4+d,3/4−d,3/4)。新generator评估原变量范围[-1/2,3/2]，因此必须在这个较大区间定义M=maxg；作者确实如此处理。g全实轴为sum of squares+d²，故延伸仍严格正，可用Φ(2y−1/2)/(4M)确保0<Φtilde''≤1。若错误使用原[0,1]上的max，bounded-loss断言不成立；此稿未犯该错误。

对称性使Φtilde(0)=Φtilde(1)，取h=Φtilde(0)−Φtilde即可构造两种nonnegative strictly proper loss，最大值为Φtilde'(1)=−Φtilde'(0)≤1/2。价格不受affine坐标与正缩放影响，但绝对loss会缩小；文末已准确保留该边界。

## 6. 可给出的显式充分阈值

正文只断言sufficiently large n，正确且足够。为避免把数值观察误当所有中间inequality在有限n上成立，可取保守的 **n≥2^16**：

\[
128n^2b=32768\frac{\log^4n}{n^2}
\]

在logn>2单调下降。于n0=2^16用logn0<12得该量<81/512；同时τ<1/512，所以core质量>430/512>1/2。d≤1/16且τ/d²=1/(512n²log⁶n)<1/2。所有证明条件于是成立。

进一步，对任意整数r≥2^17，n=floor(r/2)≥r/4且logn≤logr，因此可具体写

\[
\widehat C_r^{\rm stoch}\ge
\frac{r^2}{16384\log^2r},\qquad
\widehat C_r^{\rm det}\ge
\frac{r^2}{8192\log^2r}.
\]

这些是审计提供的保守常数，不建议当作最优常数。程序浮点扫描发现正文列出的loose条件首次共同满足n=26570；该扫描未作为证书。实验n≤8192在其之外，仍可独立计算真实失真和价格，但不能宣称验证了每个loose中间bound。

## 7. 实验实现附带只读审查

已完整读取 `research/experiments/code/hierarchy_core.py`，未修改。Two-sided kernel分支在t<mean时用Σw(t−x)+、否则用Σw(x−t)+，与hinge difference恒等且无大数相减。7/6分区、18nested pair生成正确。

二维ratio凸包上min max的最优点可以取lower-left边界：若在内部，向(−1,−1)平移会降目标；边界位于某vertex或某edge。每条线段上max of two affine functions的最小值在endpoint或两坐标交点。因此枚举所有pair segment的对角交点足够，得到随机price下界；没有声称该凸组合就是cardinality预算内的可行channel。

EndpointCurvature的数值实现被当前cost调用限定在[0,1]。其t>1时clip的分支不代表whole-real polynomial，因此不能用于interior lift后的global curvature max；作者实验报告已专门区分这两种normalization。本审计已把该实现域提醒发给实验作者。有限精度quadrature和分母容差没有interval certificate，不作为解析定理的证明。

## 8. 依赖与剩余边界

新定理的外部数学组件为经典Markov inequality与Chebyshev三角/双曲identity。Pair kernels、all-hierarchy覆盖、随机表rounding、权重比较和boundedproperloss本次均直接重建。没有训练实验、无新增依赖安装、无修改旧稿。

原等质量Theta(r/logr)结果用于fixed-p比较corollary，但新weighted obstruction及其随机下界可独立于Poisson proof建立。新结果不说明weighted envelope的最优阶，也不说明fixedquartet + arbitraryweights是否有同样增长；这里generator、weights、posterior gaps三者都随n变。内点搬移只保证离binary边界有固定距离，不能消除随n退化的相邻gap。
