# I1 一手来源核对与适用范围

2026-10-25（America/Los_Angeles）。本次仅做有界文献核对，没有数值计算、训练或全面优先权检索。主证明限于局部总体KL积分；本笔记没有完成随机边际似然定理的逐项应用证明。

## Watanabe 2013：成熟的奇异模型证据框架

[Watanabe, *A Widely Applicable Bayesian Information Criterion*, JMLR 14 (2013), 867–897](https://jmlr.csail.mit.edu/papers/volume14/watanabe13a/watanabe13a.pdf)。直接读取正式PDF的§3 Fundamental Conditions、Theorem 1及RLCT定义、Theorem 2与紧随归因段（印刷页872–876）。

Theorem 2讨论的是**实际随机数据**的负对数边际似然：

    F = n L_n(w0) + λ log n − (m−1) log log n + R_n，

其中R_n依分布收敛。原文明确将该结果归于此前论文及2009年著作，不是2013年新提出的实验结论。其条件包括：紧且具有解析边界的参数域；先验为非负解析因子乘正C∞因子；对数密度比的L^s(q)值解析性（s≥6）；局部KL支配该比值二阶矩的条件。本文的实KL积分不能仅凭此公式被改名为观察数据Bayes factor。上述来源直接支持这些条件和归因，不承担I1特定切空间计算的证明。[正式PDF §3](https://jmlr.csail.mit.edu/papers/volume14/watanabe13a/watanabe13a.pdf)

**本任务的适用性判断：** 一般κ>-1的|δ|^κ先验并不自动满足这里的“非负解析×正光滑”假设；非负偶整数κ符合这项形式，分数或负κ通常不符合。因此I1若以直接积分证明处理全部κ，应保持该独立论证，不能把Theorem 2当作所有κ的随机边际结论。这里只指出需要映射的假设，未完成随机项控制或定理全条件映射。

## Aoyagi 2019：直接的冗余tanh近邻

[Aoyagi, *Learning Coefficient of Vandermonde Matrix-Type Singularities in Model Selection*, Entropy 21(6), 561 (2019)](https://www.mdpi.com/1099-4300/21/6/561)，DOI:10.3390/e21060561。直接MDPI网页/PDF返回429，PMC浏览页进入浏览器验证；随后从[Europe PMC官方全文XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC7515050/fullTextXML)成功读取300,905字节全文，并提取、逐式检查完整§4.1；没有因此宣称通读全部定理与证明。

§4.1明确给出N维连续输入密度q(z)、H个隐藏单元、M维输出的三层网络，回归函数为独立系数a_ki与权重b_ij构成的tanh和；条件噪声为单位协方差Gaussian，真回归由r个隐藏单元产生且包含在学习模型中。这是I1的直接领域近邻。[§4.1官方全文](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC7515050/fullTextXML)

**本任务的适用性判断：** 该节所写模型没有I1“两个孩子幅度均为a/2、斜率w±δ”的约束。不能把自由模型的学习系数直接当作这个三参数局部子族的系数，也不能从本次定向阅读认证其某条后续定理已逐项给出I1的profile系数。本次已确认的是：tanh冗余节点、Gaussian回归和学习系数已有直接先例；不是认证I1的新颖性。

## 对I1交付的归因

正四次法向项所产生的分裂方向四分之一次幂，是经典奇异学习/退化Laplace分析的具体实例。I1需自行完成的是该**固定受限族**的切空间满秩、q非切向、重新拟合分支及余项、局部域唯一性和先验换元。若这些成立，应作为项目中适用条件明确的实例交付，不称新RLCT框架、新增长规则或完整自由双神经元的全局结论。

人口KL积分与随机边际似然在本轮保持区分；没有利用先求噪声期望来省略样本随机项。若未来确需随机结论，须另完成相应先验、参数域、解析性和随机项条件，而不是直接复用本轮确定性积分常数。
