# M70：任意连通严格二点支撑图的绝对终端平方根界

任务 P09-M70-ARBITRARY-GRAPH-TWO-SUPPORT-TERMINAL。

**全部冻结 M70 源满足**
\[
\boxed{U_d\le16\sqrt{IR}.}
\tag{1}
\]
常数独立于图的顶点覆盖数、度数、重边、质量、偏置及父集中度。证明同时构造一份真实原 at-most \(d\) 分区，支付完整风险，并补成合法的同一 \(q\to d\) 合并链。

新机制是按父质量分常规／稀有标签：稀有主端输入可按至多六个原输入打包；其余输入先把稀有标签组成大小与常规标签数匹配的桶，再使用每常规标签的低胞和每常规标签—桶的高胞。按错误标签跨低胞汇总，消除了父熵费用随中心数重复的问题；桶恢复费由这些输入自身的原二元熵支付。整个构造不用固定中心覆盖。

## 1. 原对象、固定参数与三个分支

每个原输入 \(i\) 的质量 \(m_i>0\)，\(\sum_i m_i=1\)，严格支撑不同标签 \(u_i,v_i\)。记
\[
F(v)=\|v\|_1\ln\|v\|_1-\sum_jv_j\ln v_j,\quad
\theta=\sum_i m_ip_i,\quad
I=\sum_i m_iH(p_i),\quad R=H(\theta).
\tag{2}
\]
熵用自然对数，\(0\ln0=0\)。恰有 \(d\) 个实际标签，\(d\ge4\)、\(d+2\le q\le2d\)，支撑图连通，\(\max_j\theta_j>2/d\)。质量、偏置、重边及集中度均任意。

令
\[
k=\ln2,\qquad
\alpha=\frac14\sqrt{\frac IR},\qquad
\rho=2^{-1/\alpha}.
\tag{3}
\]
严格二点与熵凹性给 \(0<I\le\min\{k,R\}\)，故 \(0<\alpha\le1/4\)、\(0<\rho\le1/16\)。参数始终使用原 \(I,R\)，没有在子源或粗标签上重新选取。

先处理大预算 \(\alpha R\ge k/4\)。其余情形定义
\[
C=\{j:\theta_j\ge\rho\},\quad D=\{j:\theta_j<\rho\},\quad
c=|C|,\ r=|D|,\quad
\beta=\sum_{j\in D}\theta_j.
\tag{4}
\]
称 \(C\) 为常规标签，\(D\) 为稀有标签，并不要求常规标签是任何图覆盖。由于
\[
\beta\le\frac{\alpha R}{k}<\frac14,
\tag{5}
\]
有 \(c\ge1\)。按 \(r<2c\) 与 \(r\ge2c\) 分为两个分支。等于 \(\rho\) 的坐标归常规；概率并列和输入顺序固定处理。

## 2. 三个支付工具

### 2.1 原输入打包

若一个组含至多 \(b\) 个完整原输入，令组质量为 \(M\)，以原输入编号为随机变量，熵链式法则给
\[
F\!\left(\sum_{i\in B}m_ip_i\right)
\le\sum_{i\in B}m_iH(p_i)+M\ln b.
\tag{6}
\]
这包含原内部熵和全部混合费用。它不把输入拆成端点，也不删除组内异质偏置。

### 2.2 一个基准坐标及跨胞汇总

对质量为 \(M\le1\) 的向量 \(v=(a,(b_j)_j)\)，以 \(a\) 为基准坐标，
\[
F(v)\le\sum_j b_j\ln(eM/b_j).
\tag{7}
\]
因为 \(a\ln(M/a)\le\sum_jb_j\)，其余坐标项保留原 \(M\)；零坐标连续处理。

考虑若干不交原输入胞，胞 \(z\) 的质量为 \(M_z\)，在其基准之外的某一错误标签 \(j\) 有质量 \(b_{zj}\)。令 \(B_j=\sum_zb_{zj}\)。对数和不等式给
\[
\sum_zb_{zj}\ln(eM_z/b_{zj})
\le B_j\ln\!\left(\frac{e\sum_{z:b_{zj}>0}M_z}{B_j}\right)
\le B_j\ln(e/B_j).
\tag{8}
\]
这里 \(\sum_zM_z\le1\)，并且只汇总真实不同胞的质量。因此每个错误标签的校正只需一次，与它在多少个胞出现无关。所有 \(b_{zj}=0\) 时该标签贡献为零。

### 2.3 已接收的二元阈值工具

设 \(h(s)=-s\ln s-(1-s)\ln(1-s)\)，\(f(s)=h(s)/s\)。已接收 M68 的直接微分和标量引理为
\[
f'(s)=\frac{\ln(1-s)}{s^2}<0,\qquad
\phi(b):=b\ln(e/b)
\le\frac2\alpha b f(\xi^\alpha)+\alpha\xi\ln(1/\xi)
\tag{9}
\]
对 \(0<\xi\le1/2\)、\(0<\alpha\le1\)、\(b\ge0\) 成立。如果若干原输入的某端概率都不超过 \(\xi^\alpha\)，则这些输入的原内部熵至少为该端总质量乘 \(f(\xi^\alpha)\)。

若一组二点输入以 \(s_i>\tau\) 为高端概率，另一端和高端总质量分别为 \(A,B\)，则
\[
F_2(A,B)\le A\ln\frac1{1-\tau}+B\ln\frac1\tau
\le I_{\rm group}+B\ln\frac1\tau.
\tag{10}
\]
最后一步逐输入使用
\(h(s_i)\ge(1-s_i)\ln[1/(1-\tau)]\)。
这些是已接收的标量／交叉熵接口，不依赖星形拓扑；本轮新的工作是使同一原分区满足全图容量与全部收费。

## 3. 大预算分支：\(\alpha R\ge k/4\)

按固定顺序每两个完整原输入成一组，最后允许单个输入。由 \(q\le2d\)，至多 \(\lceil q/2\rceil\le d\) 胞。式 (6) 给
\[
\mathcal R(\mathcal Q)\le I+k
\le I+4\alpha R\le2\sqrt{IR}.
\tag{11}
\]
此后仅考虑 \(\alpha R<k/4\)，故式 (5) 适用。

## 4. 稀有标签较少：\(r<2c\)

对每个原输入选一个 MAP 主标签 \(a_i\)，并列固定；以主标签分组至多 \(d\) 胞。令
\[
\varepsilon_i=1-p_i(a_i)\in(0,1/2],\qquad
E=\sum_i m_i\varepsilon_i.
\tag{12}
\]
二元熵弦界给 \(2kE\le I\)。错误事件及错误标签的条件熵界给同一实际 MAP 分区
\[
\mathcal R(\mathcal Q)\le h(E)+E\ln(d-1).
\tag{13}
\]
这是完整风险，包含错误事件本身的熵。

此时 \(d=c+r<3c\)。若 \(c=1\)，则 \(r\le1\)、\(d\le2\)，矛盾；故 \(c\ge2\)。至少两个父坐标不小于 \(\rho\)，因而
\[
\max_j\theta_j\le1-\rho,\quad
R\ge-\ln(\max_j\theta_j)\ge-\ln(1-\rho)\ge\rho.
\tag{14}
\]
同时 \(c\rho\le1\)，所以
\[
\ln d<\ln3+\frac{k}{\alpha},\qquad
\ln(1/I)\le\frac{k}{\alpha}+2\ln(1/\alpha),
\tag{15}
\]
第二式由 \(I=16\alpha^2R\ge16\alpha^2\rho\) 丢弃负项 \(-\ln16\) 得到。

因 \(E\le I/(2k)\le1/2\)，且 \(h(x)\le x\ln(e/x)\)、\(x\ln(e/x)\) 在 \([0,1]\) 递增，
\[
\begin{aligned}
\mathcal R(\mathcal Q)
&\le\frac{I}{2k}\,[1+\ln(2k/I)+\ln d]\\
&\le\frac{I}{2k}
\left[1+\ln(6k)+\frac{2k}{\alpha}+2\ln(1/\alpha)\right]
\le\frac{3I}{\alpha}=12\sqrt{IR}.
\end{aligned}
\tag{16}
\]
最后一个纯解析估计可逐项核对：
\(2/3\le k<3/4\)，\(1+\ln(6k)<3\)，
\(2\ln(1/\alpha)\le1/\alpha\)，以及 \(3\le(3/4)/\alpha\)。
于是方括号不超过 \((2k+7/4)/\alpha\le6k/\alpha\)。
这里没有按数值验证常数。

## 5. 稀有标签较多：\(r\ge2c\)

### 5.1 两类原输入及坏类质量

仍逐输入选择 MAP 主标签，并列时优先常规标签。令
\[
\mathcal A=\{i:a_i\in C\},\qquad
\mathcal B=\{i:a_i\in D\},\qquad
I_A=\sum_{i\in\mathcal A}m_iH(p_i),\quad I_B=I-I_A.
\tag{17}
\]
这些是原输入集合，未作端点拆分。对 \(\mathcal B\) 每个输入，至少一半质量位于稀有标签，故
\[
M_B:=\sum_{i\in\mathcal B}m_i\le2\beta\le\frac{2\alpha R}{k}.
\tag{18}
\]
将 \(\mathcal B\) 按至多六个完整输入打包，式 (6) 给
\[
\mathcal R_B\le I_B+M_B\ln6
\le I_B+6\alpha R,
\tag{19}
\]
其中 \(2\ln6/k<6\) 由 \(6<8\) 直接得到。

### 5.2 桶、真实胞数与原标签返回费

令
\[
b=\left\lfloor\frac{r}{2c}\right\rfloor\ge1,\qquad r=2cb+s,\quad0\le s<2c.
\tag{20}
\]
把稀有标签分成 \(b\) 个不交桶：前 \(b-1\) 桶各含 \(2c\) 个标签，最后一桶含 \(2c+s\) 个。每桶大小在 \(2c\) 至 \(4c-1\) 之间。记桶 \(G\) 的完整原父质量
\[
\Theta_G=\sum_{j\in G}\theta_j,\qquad 0<\Theta_G\le\beta<1/4.
\tag{21}
\]
只有 \(\mathcal A\) 的风险估计使用桶标签。每条 \(\mathcal A\) 输入含一个常规主端；若另一端为稀有标签，其概率 \(s_i\le1/2\)，粗化后仍是该常规标签与桶之间的二点输入，两个原概率未改变。常规—常规输入也未改变。所有计算直接使用这些原输入的原内部熵，不把一般 \(I_g\le I\) 当作相等。

桶高／低阈值为 \(\tau_G=\Theta_G^\alpha\)。对常规—稀有的 \(\mathcal A\) 输入，若 \(s_i\le\tau_G\)，整条输入进入其常规端 \(c_i\) 的低胞 \(L_{c_i}\)；否则进入独立高胞 \(H_{c_i,G}\)。常规—常规输入按 MAP 主端进入相应低胞，中心并列固定。不同胞由不交原输入指标组成。

这给 \(\mathcal A\) 至多 \(c+cb\) 胞。\(\mathcal B\) 的输入数 \(N_B\) 满足
\[
N_B\le q\le2(c+r)\le3r,\qquad
c+cb+\lceil N_B/6\rceil
\le c+\lfloor r/2\rfloor+\lceil r/2\rceil=d.
\tag{22}
\]
空类产生零胞，删除空低／高胞。两个输入类使用不交输出集合，所以这是同一份真实原 at-most \(d\) 分区。

现在支付原叶／标签身份。令
\(\theta_j^A=\sum_{i\in\mathcal A}m_ip_i(j)\)，以及
\(B_A=\sum_{j\in D}\theta_j^A\)。
每条 \(\mathcal A\) 输入至多含一个稀有端，概率不超过 \(1/2\)，故
\[
2kB_A\le I_A.
\tag{23}
\]
设 \(g\) 是把各桶内标签合为一个标签、保留常规标签的确定映射。因为最终输出 \(Z\) 确定输入类 \(\mathcal A/\mathcal B\)，在 \(\mathcal A\) 上不归一化的条件熵链式法则给同一分区
\[
\mathcal R_A^{\rm original}
\le\mathcal R_A^{\rm coarse}
+\sum_G F((\theta_j^A)_{j\in G}).
\tag{24}
\]
恢复费用只使用 \(\mathcal A\) 的真实标签质量，并非对全部父稀有质量免费粗化。由桶大小、\(c\rho\le1\) 及 \(\alpha\le1/4\)，
\[
\begin{aligned}
\sum_G F((\theta_j^A)_{j\in G})
&\le B_A\ln(4c)
\le \frac{I_A}{2k}\left(2k+\frac{k}{\alpha}\right)\\
&\le\frac{3I_A}{4\alpha}.
\end{aligned}
\tag{25}
\]
没有多次粗化，每个原标签身份费恰在这一次返回中支付。

### 5.3 全部低胞：错误标签费用只付一次

在 \(L_c\) 中，以常规标签 \(c\) 为基准。每个原输入只有一个错误粗坐标。桶错误端概率不超过 \(\Theta_G^\alpha\)。若错误端为普通常规标签 \(j\) 且 \(\theta_j\le1/2\)，则原输入是按 MAP 路由的常规—常规边，故
\[
p_i(j)\le1/2\le\theta_j^\alpha
\tag{26}
\]
（使用 \(\theta_j\ge\rho\)）。

可能存在唯一重常规标签 \(j_*\) 满足 \(\theta_{j_*}>1/2\)，令 \(\delta=1-\theta_{j_*}\)。它若作为某个低胞的错误坐标，该输入必为常规—常规边，因此 \(c\ge2\)，且另一个常规父坐标给 \(\delta\ge\rho\)。于是
\[
p_i(j_*)\le1/2\le\delta^\alpha,\qquad 0<\delta<1/2.
\tag{27}
\]
当 \(c=1\) 时，没有常规—常规边，重常规标签从不作为低胞的错误坐标，因此不需使用 \(\delta\) 下界。

按错误标签跨所有低胞使用式 (7)—(9)。每条低输入的原内部熵只归属其唯一错误坐标一次。普通常规坐标使用参考 \(\xi_j=\theta_j\)，桶使用 \(\xi_G=\Theta_G\)，重常规错误坐标（若出现）使用 \(\xi_*=\delta\)。参考父熵和满足
\[
\sum_{j\in C,\ \theta_j\le1/2}\theta_j\ln(1/\theta_j)
+\sum_G\Theta_G\ln(1/\Theta_G)
+\mathbf1_{\{\text{重错误坐标出现}\}}\delta\ln(1/\delta)
\le2R.
\tag{28}
\]
前两项不超过原 \(R\)，因为桶聚合减少熵；最后一项不超过 \(R\)。因此全部低胞的完整粗风险为
\[
\mathcal R_{A,\rm low}^{\rm coarse}
\le\frac2\alpha I_{A,\rm low}+2\alpha R.
\tag{29}
\]
这里既未按中心数重复父预算，也未重复使用任何原输入熵。

### 5.4 全部高胞：按实际高端质量支付

每个 \(H_{c,G}\) 在粗标签下仅有 \(c,G\) 两个坐标，原稀有端概率 \(s_i>\tau_G\)。由式 (10)，若其桶坐标质量为 \(B_{cG}\)，
\[
F(v(H_{c,G})^{\rm coarse})
\le I_{cG}+\alpha B_{cG}\ln(1/\Theta_G).
\tag{30}
\]
对同一桶，所有高胞使用不交原输入，故 \(\sum_cB_{cG}\le\Theta_G\)。因此
\[
\mathcal R_{A,\rm high}^{\rm coarse}
\le I_{A,\rm high}+\alpha\sum_G\Theta_G\ln(1/\Theta_G)
\le I_{A,\rm high}+\alpha R.
\tag{31}
\]
不把每个高胞的实际质量粗替换成整桶质量再重复相加；这正是与中心数无关的关键。

低／高输入不交且覆盖 \(\mathcal A\)，所以式 (29)—(31) 给
\[
\mathcal R_A^{\rm coarse}\le\frac{2I_A}{\alpha}+3\alpha R.
\tag{32}
\]

### 5.5 同一原分区的完整风险

把式 (19)、(24)、(25)、(32) 在已经满足式 (22) 的同一原分区相加，
\[
\begin{aligned}
\mathcal R(\mathcal Q)
&\le\frac{11I_A}{4\alpha}+I_B+9\alpha R\\
&\le\frac{11I}{4\alpha}+9\alpha R
=\frac{53}{4}\sqrt{IR}
\le16\sqrt{IR}.
\end{aligned}
\tag{33}
\]
所有端点质量及原内部熵均保留；常规标签从未被预设成原图覆盖，\(\mathcal B\) 已完整付费。式 (22) 只使用全局 \(q\le2d\)，没有推断任何子图稀疏性。

## 6. 完整终点、同一链与范围

三分支穷尽全部冻结源：大预算给常数 2；稀有标签较少给常数 12；稀有标签较多给常数 \(53/4\)。统一声明保守常数 16，不主张最优。每一源选择其中一份实际原分区，没有把不同候选的容量与风险拼接，也没有随机分流输入。

若胞数小于 \(d\)，利用 \(q\ge d+2\) 在终胞内部继续按原指标细分，直到恰有 \(d\) 个非空胞，完整风险不增。从原 \(q\) 个输入单胞出发，仅在这些终组内部逐对合并，恰 \(q-d\) 步到达同一终点。中间分区细于终点，风险不超过终端风险。

本轮解决 M70 冻结全域，亦闭合 M67 对应的集中、连通、严格二点完整终端问题。允许纯输入、非连通或一般后验的更广 M66/M65 全域未在本轮另行认证。若若干冻结条件未用于某一步估计，不据此将旧全域状态自动改为解决。同链终端界也不推出 M63 各层指数、G8/GN 独立相邻预算、外部原创性或神经训练收益。

## 7. 归因、实际成本与留档

M68 的标量阈值及完整胞／交叉熵工具、M69 同一分区的条件熵返回接口均按已接收结果使用。Fano 型 MAP 估计为基本条件熵论证，M66 也曾在受限源中使用；本稿重新列出本分支需要的全部尺度估计。主作者提出跨胞错误标签汇总；正向作者提出稀有主端六输入打包、与常规标签数适配的桶及重常规坐标的参考补质量；主作者和边界作者进行作者交叉核算。参与者均按作者处理，不算独立复核。

本轮为纯解析。科学数值、源实例评价、枚举、采样、扫描、模拟、训练、外部检索、安装、付费、上传均为 0。原读取、标签／支撑表示、分支和桶发现、阈值精度、候选评价与拒绝、分组、聚合、路由、重拟合、报告、日志和存储另列 COSTS.md。存在性与有限分组不构成免费精确实数算法或维度无关计算保证。

实际首次文字稿、各作者发展、稳定原字节及唯一正式非作者报告均保留。仅写本轮目录，冻结输入和旧交付不改，不干涉 R19，不操作其他用户聊天；完成后等待协调接收。

