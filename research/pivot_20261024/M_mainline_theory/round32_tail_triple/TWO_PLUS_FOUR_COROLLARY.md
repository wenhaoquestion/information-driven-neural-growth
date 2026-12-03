# 所有实际区间2+4及4+2父层的有限整合

本文件只整合已接收的 M28 matching、M29 quartet、M31、M32定理及已核 M15 成员条件，不是新科学批次，不重审其证明，数值0。模型、原 TOTAL 风险、原质量下限、非连续 at-most 完整链及 v=U5>0 沿用 THEORY.md。记 ell=1+log(1/gamma)，T=max(tau23,tau34,tau45) 是原同源相邻最优价格。

## 1. 共同预算下的全部实际第三层

设实际 exact 区间 P3 细化实际 exact 区间 P2，P2为12|3456或1234|56，二、三层风险分别不超过sU2、sU3，其中s>=2T。则

    tau <=128s ell^(1/3)。

特别原目标预算s=t=2T时，tau/T<=256ell^(1/3)。八种实际嵌套形状及原定理系数如下；系数C表示tau<=Cs ell^(1/3)。

| 原P2 | 原P3 | C | 接收接口 |
|---|---|---:|---|
| 12\|3456 | 1\|2\|3456 | 16 | M29 QUARTET_COROLLARY，端部四胞反射 |
| 12\|3456 | 12\|3\|456 | 128 | 本目录M32 THEORY，式(6) |
| 12\|3456 | 12\|34\|56 | 64 | M28 MATCHING_COROLLARY，式(2) |
| 12\|3456 | 12\|345\|6 | 128 | M31 THEORY，式(5) |
| 1234\|56 | 1\|234\|56 | 128 | M31的精确反射 |
| 1234\|56 | 12\|34\|56 | 64 | M28 MATCHING_COROLLARY，式(2) |
| 1234\|56 | 123\|4\|56 | 128 | M32的精确反射 |
| 1234\|56 | 1234\|5\|6 | 16 | M29 QUARTET_COROLLARY |

这里每行直接使用该定理已证明的一条完整合法链，未把不同定理的各层拼接。对左父层，第三层要么拆12为两个singleton，要么在3456内部三个区间切口之一拆分；表格因此穷尽。右父层由同一论证或反射得到。

精确反射m'_i=m_(7-i)、x'_i=1-x_(7-i)保留所有原风险、Uk、T、tau及gamma。s>=2T继续供应各原定理实际需要的独立3/4、4/5边；此整合不放宽为无额外见证的任意s>=2。表格既不改变s，也不将T替换为证书价格。

## 2. 整个父层类已有匹配阶下界

定义C_gamma为具有上述任一实际父层/第三层证书、预算恰为t=2T、质量下限gamma且U5>0的源类。M15是这个类的实际成员：它的原P2=12|3456、原P3=12|34|56。M15 THEORY Section 1明确给出这些实际tUk证书；M26 whole_left_corollary Section 4和M28 MATCHING_COROLLARY Section 5已经核实：

- 连续参数b的精确最小质量为gamma=exp(-b^3)，U5~exp(-b^3)>0；
- 原左父层风险比最终为1，matching第三层风险比趋于3/2，真实T趋于3/2，因此二者都满足t=2T预算；
- 每条允许的非连续 at-most 完整链都有tau>=b/16。

连续选b=[log(1/gamma)]^(1/3)覆盖所有充分小gamma，不只是子序列。与本文件统一上界合并，

    sup_{source in C_gamma} tau/T = Theta([log(1/gamma)]^(1/3))。

这是包含matching与nonmatching第三层的整个2+4/4+2父层证书类的最坏阶。其下界来自已有matching成员，不能回填表格的任何特定非matching行、便宜对或可接第四层子类。一般3+3父层仍需独立研究，本整合不宣称一般G6闭合或神经网络训练优势。

## 3. 直接依赖

- ../round28_middle_cheap_pair/MATCHING_COROLLARY.md：共同门槛式(2)、原T供应独立边的式(4)、M15实际成员与下界段。
- ../round29_quartet_parent/QUARTET_COROLLARY.md：全部实际四原子第三层及反射。
- ../round31_two_four_parent/THEORY.md：主定理式(3)--(5)。
- THEORY.md：M32主定理式(4)--(6)。
- ../round15_costly_middle/THEORY.md：实际matching证书、连续合法源及全非连续完整链下界；本次未重算。

旧完整数学核验及最终质量/规模/总成本义务保留。科学数值、训练、扫描执行均0。
