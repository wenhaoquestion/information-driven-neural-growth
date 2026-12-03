# M51 结果：低 lambda 跨胞接口由双链有限闭合

P09-M51-RELEASED-SIBLING-ANCESTOR；RESUME12_CONTEXT_RESET；2026-10-27。

**完整冻结接口已解答，分类为有限推论，不另立新独立科学批次。**
实际证书
\[
P_2=12|345678\to P_3=1|2|345678,\quad R(P_j)\le sU_j,
\]
配合实际
\[
W_4=1|2C|D|E,\quad CDE=345678,\quad R(W_4)\le sU_4,\quad
\lambda=U_4/U_7\le8b
\]
时，整个指定接口类满足
\[
\boxed{\tau_8\le8sb,\qquad s=2T_8\Longrightarrow\tau_8/T_8\le16b,}
\qquad b=[1+\log(1/\gamma)]^{1/3}.
\]
一般共同 s 保留 \(8(s/T_8)b\)。

关键有限推导同时保留两项预算变化：R12没有 U3 支付，而右父345678获得 U3。令 \(r=U_3/U_4=u/\lambda\)：

- \(r\le b^2\)：旧三输入乘积以真实父 \(sU_3\) 选择右二胞 V2。完整 P2→P3→1|2|V2→W5→W6→W7 的第四层价格除以 s 至多 \(1+\sqrt r\le2b\)。
- \(r>b^2\)：\(p\ge u>b^2\lambda\) 支付旧方向界选出的共同粗祖先，价格除以 s 小于 \(1+b/c_0<2b\)。完整 A*→D3→W4→W5→W6→W7 的第三层在2s内。

两条链的末三层都由实际 W4 拆成的 W5及同链细化支付，原价格除以 s 为至多 \(\lambda/\mu,\lambda/\nu,\lambda\le8b\)。因此第七层真实费用没有省略，也不需要其他独立见证的端点。两支选择的是完整链，未混拼单层。

证明及逐层支付见 [FINITE_COROLLARY](FINITE_COROLLARY.md)、[chain_note](chain_note.md)、[ancestor_note](ancestor_note.md)。没有使用题给 \(R_{12}\le sU_3\) 条件分支的2s转移，没有新的熵不等式、反例或数值证据。低 r 时两个直接祖先的更强局部命题未被证明或否定；它不再是原冻结主问题的障碍。

结论仅为冻结的低 lambda、指定跨2|3实际 W4 接口上界；全拆12类、其他形状、高 lambda、全2+6、全G8及子类匹配下界均不在本轮结论内。到有界去重门结束，等待协调下一次明确冻结。

科学稿稳定后唯一正式独立适用性复核见 [independent_review](independent_review.md)，实际状态与最终绑定见 [STATUS](STATUS.json)、[validation](validation.json)。作者／复核完成不等于协调接收。

科学数值、扫描、模拟、训练、科学数值内存、安装、付费、上传均0；不增加无新证据科学失败次数。旧全部数学最终核验、外部原创性及实际网络质量／规模／总成本义务仍开放。
