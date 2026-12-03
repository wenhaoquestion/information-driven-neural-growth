# M51 唯一正式独立复核：双完整链有限推论

P09-M51-RELEASED-SIBLING-ANCESTOR；RESUME12_CONTEXT_RESET；2026-10-27。
复核者：unique_review；未参与 M51 作者证明。本次只复核 M51 当前有限推论的适用性，为该批次唯一一次正式独立复核，未再派复核。

**结论：PASS。** 在冻结的原八源模型、两层证书以及低 \(\lambda\) 的指定跨胞 W4 接口下，两条各自完整的链确给
\[
\boxed{\tau_8\le8sb,\qquad
s=2T_8\Longrightarrow\tau_8/T_8\le16b.}
\]
一般 s 的归一化为 \(8(s/T_8)b\)。科学阻断0、证明／常数／适用域修正0、正式复核措辞修正0。

## 1. 实际阅读与复核边界

全文读取本目录 QUESTION.md、DISPATCH.json、DISPATCH_MESSAGE.md、review_baseline.json、FINITE_COROLLARY.md、chain_note.md、ancestor_note.md、RESULT_ZH.md、FAILED.md。

旧输入只定点读取 M45 low_cross_note.md §1 的三输入乘积／方向界，以及 §5 的方向风险差和共同祖先构造，核对其实际聚合适用域。没有重新证明旧工具，没有重审 M50 或其他已接收批次。

本复核以已经接收的 M20／M21 工具为输入，检查当前证书能否合法调用及组成完整链；不认证外部原创性或全历史数学终审。

## 2. 两项预算变化都被保留

当前真实 P3 是 \(1|2|345678\)，故提供
\[
h_1+h_2+R(CDE)\le sU_3=suv,\qquad CDE=345678.
\]
右父 \(R(CDE)\le suv\) 是本轮比旧父预算更强的输入。另一方面，R12 只由 P2 按 U2 支付，本证明的任何第三层或三输入预算都没有暗中使用 \(R_{12}\le sU_3\)。

实际 \(W_4=1|2C|D|E\) 拆开2C产生
\[
W_5=1|2|C|D|E,\qquad R(W_5)\le s\lambda v.
\]
其后固定同一逐次精确细化 \(W_5\to W_6\to W_7\)，真实第5、6、7层的价格除以 s 分别至多
\[
\lambda/\mu,\qquad\lambda/\nu,\qquad\lambda.
\]
八个不可分原子允许从五胞逐次细化到七胞；风险不增，且 \(\mu,\nu\ge1\)。冻结的 \(\lambda\le8b\) 因而实际支付所有这三层，包括原 U7，而不是免费添加末层或使用其他独立边的端点。

## 3. 第一条完整链的原分母支付

三输入为真实有序非空块 C、D、E。其完整 TOTAL 和满足
\[
I=R_C+R_D+R_E\le R(W_5)\le s\lambda v,
\qquad R_{CDE}\le suv.
\]
没有将 I 替换成 H0 或 v，也没有用旧父 U2 冒充本轮 U3。旧乘积选择较小的 \(R_{CD}\) 或 \(R_{DE}\)，再以合并增量不超过对应 TOTAL 风险，合法得到固定合并的
\[
j\le\sqrt{IR_{CDE}}\le sv\sqrt{\lambda u}.
\]
选择较小因子无需除以可能为零的局部风险。

对应完整链
\[
P_2\to P_3\to1|2|V_2\to W_5\to W_6\to W_7
\]
有精确2、3、4、5、6、7胞；P3到第四层只细分右父，第四到第五层只拆开选中的合并。其第四层准确风险为 \(R(W_5)+j\)，六层原价格除以 s 至多
\[
1,\quad1,\quad1+\sqrt{u/\lambda},\quad
\lambda/\mu,\quad\lambda/\nu,\quad\lambda.
\]
令 \(r=u/\lambda\)。在 \(r\le b^2\) 时，第四层因子不超过 \(1+b\le2b\)，其余层均已在8b内。因此该整条链支付低 r 区域，阈值等号包含在此支。

## 4. 第二条完整链的方向与共同祖先支付

两个候选粗祖先及共同第三层为
\[
A_L=12C|DE,\quad A_R=1|2CDE,\quad D_3=1|2C|DE.
\]
直接展开 TOTAL 风险，两个准确差分别为
\[
R(A_L)-R(P_2)=J(12,C)-J(C,DE),\qquad
R(A_R)-R(P_2)=J(2,CDE)-J(1,2).
\]
两个被减的 Jensen 增量非负；旧有序方向工具因此给上界 \(b^3Y_C\)、\(b^3Z_2\)，没有误认这两个风险差本身非负。所有聚合维持原质量和后验次序。

按 \(Y_C,Z_2\) 较小者选固定一个 A*，结合实际
\[
c_0\min(Z_2,Y_C)\le R_{2C}\le s\lambda v
\]
可得
\[
\frac{R(A_*)}{sU_2}
\le1+\frac{b^3\lambda}{c_0p}.
\]
这是被选祖先的预算，不是两个祖先同时廉价的断言。

共同第三层的支付也正确：
\[
R(D_3)=R(W_4)+J(D,E)
\le R(W_4)+R_{DE}
\le s(\lambda+u)v.
\]
最后一步只用 \(R_{DE}\le R_{CDE}\le suv\)，没有借 R12 或旧第三层。因此其原 U3 价格除以 s 不超过 \(1+\lambda/u\le2\)。

在 \(r>b^2\) 时，\(p\ge u>b^2\lambda\)，故
\[
1+\frac{b^3\lambda}{c_0p}<1+b/c_0<2b.
\]
这里 \(c_0=2\log2>1,b\ge1\)，不需要 \(p\le2b^3\)。完整链
\[
A_*\to D_3\to W_4\to W_5\to W_6\to W_7
\]
精确经过第2至第7层：两个候选祖先都能真实拆分至同一个 D3，D3拆DE到W4，W4拆2C到W5。六层价格除以 s 至多
\[
1+\frac{b^3\lambda}{c_0p},\quad
1+\lambda/u,\quad1,\quad
\lambda/\mu,\quad\lambda/\nu,\quad\lambda.
\]
高 r 区域因此由该整条链支付到8sb。

两种 r 区域穷尽；选用的是完整链，而非逐层混用两个构造。chain_note 中对两个完整链最大价格作比较的概括式也与这一逻辑一致，证明终点不依赖对更强局部祖先命题的判断。

## 5. 范围与分类核对

结论只覆盖冻结的 \(\lambda\le8b\)、指定实际 \(W_4=1|2C|D|E\) 接口。原八原子、原质量、自然对数 TOTAL、全部非连续确定性 at-most 分母、真实 T8 和第七层均保持。构造出的区间链属于原优化问题的可行域，未将分母改为区间最优。

证明没有要求额外廉价对或独立见证共享端点，没有使用题给额外 \(R_{12}\le sU_3\) 分支的2s转移，没有构造局部祖先或全链反例。低 r 时直接祖先的更强无条件上界未被证明或否定，但原冻结主问题已由替代完整链解决，稿件对此区分正确。

使用既有三输入乘积、既有方向界和当前已给预算作有限组合的分类符合冻结去重门。没有包装成新熵不等式或新独立科学批次，也没有扩成高 lambda、全部拆12证书类、全2+6或全G8。

未发现需要作者修改的科学步骤或措辞。本次复核开始前 FAILED 已记录的三处作者定稿表述整理不属于本次正式复核修正；未改动其历史。

## 6. 实际阅读版本与 SHA256

复核者直接计算下列9个已读文件哈希。8个 review_baseline 条目全部与当前文件一致；三个冻结文件和全部稳定作者交付在本次复核中未改变。

| 文件 | 实际 SHA256 |
| --- | --- |
| QUESTION.md | 806c84f4a2033ef827bf8ad5b5fc2052fae244d0222211db678c20d1029a9800 |
| DISPATCH.json | e38ce73a4483122bc6ba72ccc05cd63878778f2015ed5519fc14f202704f4b25 |
| DISPATCH_MESSAGE.md | 706b130b3b015c0dec5f895f8b8dc6ce37fc60b45d0d270da655275b117e47cf |
| FINITE_COROLLARY.md | ea491439ca9e989e85821808d1e0dd3df4823df216ae3ba5b74d9013f317be2c |
| chain_note.md | 09a3d34828307471d4ac7363ae192debbb5c6af5a1c4fd42d285ca29d558ae9f |
| ancestor_note.md | 55b4a15d852fae8bacb619dce080c06dd748d3d5c85f515c3ec6664b9174eb4d |
| RESULT_ZH.md | 5667fdca8620854af6bb156e9a78a02b6a35d7c2fee4a0c90ae35a14839fdf4d |
| FAILED.md | c9d98daf49519cb4681f84bab10a9aa5cabb1cef7c4485873bc2bdfc62462c2e |
| review_baseline.json | 841875f58106d9b01b28298408c9cab746b40be5ea048c12d9ebed220661a65b |

## 7. 独立性、成本与结束

本复核只写本目录 independent_review.md，未修改作者／冻结／旧稿／全局控制，未创建或消息用户聊天，未另派复核。科学数值、扫描、模拟、训练、安装、付费、上传均0；文件读取与哈希计算为行政检查。

PASS 表示本次有限推论适用性通过，不表示协调已接收，也不完成全历史终审、外部原创性或实际神经网络质量／规模／总成本义务。M51唯一正式独立复核1次，到此停止。
