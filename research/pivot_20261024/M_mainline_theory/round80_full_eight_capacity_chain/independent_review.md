# M80 原八原子六层链独立复核

**PASS_full_frozen_M80_affirmative。** 全部冻结八原子二元源上，存在一条实际的 \(P_2\preceq P_3\preceq P_4\preceq P_5\preceq P_6\preceq P_7\)。六个原价格同时满足
\[
 \max_{2\le k\le7}\frac{R(P_k)}{U_k}
 \le 24\,2^{1/3}t_2[1+\ln(1/\gamma)]^{1/3}
 \le 32T_8[1+\ln(1/\gamma)]^{1/3}.
\]
第一式只需调用原 \(2/3\) 的一条相邻证书，仍按目的容量的六个原平坦分母计价。按 \(T_8\) 归一的最坏质量对数指数 \(1/3\) 有匹配下界。

本人未参与 M80 作者推导。这是本轮首次且唯一正式非作者复核。**科学阻断 0；正式科学、形式、措辞、排版修正各 0；待修 0。** 核查时 RESUME14 与协调迁移有效，未见后续人类暂停或活动 STOP。复核限于本轮科学主张、已接收依赖的有关接口及送审实物。科学数值、实例评价、枚举、采样、扫描、模拟、训练及外检均为零。

## 完整风险与实际链

记 \(H=H_0,\ B^3=2(1+\ln(1/\gamma)),\ (p,u,v,m)=(U_2,U_3,U_4,U_5)/H\)。全纯源用两标签胞可得 \(U_7=0\)，故本域 \(H>0\)，各 \(p_k=U_k/H\ge1\)。下文的单胞与分区费用均除以 \(H\)。任一实际单位的质量至少为 \(\gamma\)。在同 MAP 的胞中，少数标签的 KL 项至多用 \(\ln(1/\gamma)\) 倍错误质量支付，多数标签的项至多再用一次错误质量。错误质量至多单位熵。逐父相加并保留原熵，得到单位 MAP 粗化的完整风险至多是原分区的 \(B^3\) 倍；特别有 \(p\le B^3\)。

平坦最优在全体有限原分区上可达。对原相邻最小最大价 \(t_j\)，取正权 \(1/U_j,1/U_{j+1}\) 后，同一对的和至多 \(2t_j\)。M78 的闭域区间化给一个和仍在此界内的区间对。先补细层至恰 \(j+1\) 胞，再使粗层沿整子胞补至恰 \(j\) 胞，各层风险只降，且恰拆一父。此处未假定任意给定的原证书可以逐端无损区间化。整个证明中的 \(U_k\) 始终取全部非连续 at-most 竞争者。

M53 的三子乘积在当前实际基线 \(I\) 上给 \(\pi_{12}\pi_{23}\le I S\)，\(S\) 是只并这三子的完整费，包括全部外部单位。固定一父连续回退时每一步更新此基线，以同一父的最终费为上端点，得到四子父的两步同链插值。前缀分档使用 \(g(l,r)=s+\Delta(l,r)\)；归一的全源单列费为 1，\(s\ge2\)，故各次三子不等式中的外部平移为非负量。由重叠区间乘积得 \(g(l,r)\le s\exp(z_r-z_l)\)。实际胞费不超过该量。纯胞与相同后验仍保有实际质量，零局部熵、空值带均无须作分母。

## 六层构造的逐支核算

**小三层及两父中带。** 先取 \(s=2\max(t_2,t_4)\) 核主证明。\(u\le B\) 时用原 \(2/3\) 见证，将其三层原样付到第七层。当 \(B<u\le B^2m\) 时，从同一见证的已拆父 \(G\)、未拆父 \(J\) 得到 \(F(G)\le sp,\ F(J)\le su\)。两父最高前缀比分别至多 \(1+p,1+u\)。保留首带 \(\ln(2B)\)，仅把余带平分，粗精度每父至多二胞、细精度至多三胞。因余宽至多 \(2\ln B\)，细带每胞至多 \(2sB\)。若存在粗第二带，\(G,J\) 的该胞分别至多 \(sB^2,su/B\)。

二层为原二父，三层为 \(G_2,J\)，五层为 \(G_3,J_2\)，六、七层均为 \(G_3,J_3\)。这给三层费 \(\le s(2B+B^2+u)\le4sBu\)，五层费 \(\le s(8B+u/B)\le9sBm\)，最后两层各 \(\le12sB\)。若 \(v\ge B\)，四层选 \(G_2,J_2\)，因 \(u\le B^3\)，四胞合计 \(\le6sBv\)。若 \(v<B,\ u\le Bv\)，四层改选 \(G_3,J\)，费 \(\le7sBv\)。两个选择都在已经指定的三、五层之间。下标是容量上限，空带不改变细化关系。

**低四层，\(v<B,\ u>Bv\)。** 取原 \(2/3\) 粗端 \(X\) 和一个原精确最优四层 \(Q\)。其切口并集 \(W\) 有四或五胞，费 \(I\le v\)，故一旦四层能接到 \(W\)，它就可占五至七层。两父为 \(1+4\) 时，在四子父内同链回退，四、三层费依次至多 \(I^{2/3}(sp)^{1/3}\le sBv\) 与 \(I^{1/3}(sp)^{2/3}\le sBu\)，用到 \(p\le B^3,\ u>Bv,\ v\ge1\)。为 \(1+3\) 时一次回退至多 \(\sqrt{Isp}\le sBu\)；为 \(2+2\) 时并回原未拆父，费至多 \(su+I\)。反射的分配同理。

剩下 \(2+3\) 时有序单位可写 \(A,D_0\mid C,D,E\)，而 \(Q=A\mid D_0C\mid D\mid E\)。若 \(\pi_{CD}\) 或 \(\pi_{DE}\) 至多 \(sBv\)，先取该真对为四层，再合回原未拆父为三层，费至多 \(sBv+su\)。若两者都贵，\((sBv)^2<\pi_{CD}\pi_{DE}\le Isp\le vsp\)，故 \(p>sB^2v\) 且 \(\pi_{DE}<p/B\le B^2\)。现整条链采用 \(Q\) 的单位 MAP 祖先 \(Y\)，其费 \(B^3v<Bp\) 可付二层；若只有一个父，可沿 \(Q\) 边界补一刀。若分配为 \(1+3\)（含反射），在三子父回退一对的完整费至多 \(B^{3/2}v\le Bu\)。若 \(2+2\)，则右父恰含 \(D,E\)。从 \(Q\) 并 \(DE\) 的完整费准确为 \(\pi_{DE}+v-I\)：相对于 \(W\) 上的同一次合并，只多了不交的 \(D_0C\) 增量。其值至多 \(B^2+v\le2Bu\)。此支第四至第七层均用 \(Q\)，二、三层也全在同一新祖先下。

**高三层，\(u>B^2m\)。** 此时 \(m<B,\ p<Bu\)。若 \(v<B\)，已归入低四层支。若 \(v\ge B,\ v>Bm\)，将五层最优的单位 MAP 祖先兼作二、三层，费 \(\le B^3m<Bu\)。至少一父含连续三子，一次真合并费至多 \(B^{3/2}m<Bv\)，作四层。五至七层均用原五层，费 \(m<B\)。细端作者稿的附加选法也成立：在高三层、低四层范围确有 \(p<Bu\)，故保原最优二层的分支可用它兼三层；若改祖先则须走其另付费的三层。

在 \(B\le v\le Bm\) 的高三层支，先核主稿的双边版本。沿同一个最优二层 \(X\) 的切口细化同一份 \(A_4\preceq A_5\)，得 \(W=X\vee A_4\preceq Z=X\vee A_5\)，至多五、六胞且费分别至多 \(sv,sm\)。二、三层均取 \(X\)；五层取 \(W\)，因 \(sv\le sBm\)；六、七层均取 \(Z\)，因 \(sm<sB\)。四层可在 \(W\) 至多四胞时直接取它；若恰五胞，则在 \(X\) 同父的三个连续单位中回退真对，费至多 \(\sqrt{svp}\le sBv\)，用 \(p\le B^2v\)。切口与原 4/5 两个端态均相容。

## 只用 \(t_2\) 的替代证明

在小三层、中带及低四层支直接令 \(s=2t_2\)。高三层且 \(v\ge B\) 的源可全部改用下述同一证明，免去 4/5 的调用。取原精确区间五层最优 \(Q\)，先区分两个操作：按 \(Q\) 单位聚合后验划其 MAP 父；在原行本身的 MAP 半区之间取固定切口。二者都可将全部半数平局统一归同一侧。完全落在一个原半区的单位，其均值也属该侧。若另一半空，或切口已是五层边界，至少一侧已有三个完整单位。

若某一侧有三个完整单位，取同侧连续三子。它们合一的裸费至多整原半区的 \(B^3\)，其余单位的费至多 \(m\)。三子乘积给一个可在 \(Q\) 的单位 MAP 父内执行的真合并，四层费 \(\le\sqrt{m(m+B^3)}\le2B^2\le2Bv\)。二、三层用单位 MAP 父，费 \(\le B^3m<Bu\)；五至七层用 \(Q\)。否则两半各只有两个完整单位，唯一一个跨缝胞的左右均含实际非空原行，五层必为 \(A,C,X,D,E\)。在 \(Q\) 上若 \(AC\) 或 \(DE\) 的单并费至多 \(3Bv\)，同样用单位 MAP 父及 \(Q\) 完成全链。

两项皆贵时沿原行间接缝拆 \(X\)，得六胞 \(W=A,C,X_L,X_R,D,E\)，费 \(I\le m\)。外对在 \(W\) 的单并费比在 \(Q\) 恰少 \(m-I\)，故各 \(>2Bv\)。对左三子、右三子分别以这个真实 \(I\) 用乘积，各自整半合并的全费至多 \(I+B^3\le2B^3\)。于是内对 \(CX_L\) 及 \(X_RD\) 的单并全费 \(\phi_L,\phi_R\le B^2m/v\le Bm\)。两对不交，且各自留在一个原 MAP 父内。二、三层改用原行 MAP 半区，其费 \(\le B^3<Bu\)；四层在 \(W\) 上同时保留两对，**完整费为 \(\phi_L+\phi_R-I\)**，至多 \(2Bm\le2Bv\)。五层解除其中一对，实际费至多 \(Bm\)；六、七层取 \(W\)，各费 \(I\le m<B\)。新五层是这个六胞态的祖先。原五层 \(Q\) 在本支只用于取得细分和费用差。

各等号有明确归属：\(u=B\) 归小支，\(u=B^2m\) 归中带或已覆盖的低四层，中带内 \(v=B\) 可插两父粗带，\(u=Bv\) 可插保留 \(J\) 的状态；高三层且 \(v\ge B\) 时 \(v=Bm\) 可用叠切路线，单并等于阈值归便宜支。每支均有实际六层，最大价格 \(\le12sB=24\,2^{1/3}t_2\beta<32t_2\beta\)。需要恰好各容量时，把整条原嵌套链的相容分裂按从粗到细排序并补到单行，在第 \(k-1\) 个分裂事件截取。因原第 \(k\) 层只有至多 \(k\) 胞，这个截面细于原第 \(k\) 层，完整风险不升。实际第七层直接按原 \(U_7\) 支付。

## 下界、范围与实物核对

M59 已接收族在任意充分大 \(L\) 取真实 \(\gamma=e^{-L}\)，有 \(T_8\le4\)。该族覆盖全部原非连续 at-most 链的二、四层二择一下界给 \(\tau_8\ge L^{1/3}/16\)。取 \(L=\ln(1/\gamma)\)，得到 \(\tau_8/T_8\ge L^{1/3}/64\) 的匹配阶。因此冻结的八原子二元六层 G8 在本轮闭合。最优数值常数、更多原子、外部原创性、全历史终审及实际网络的质量、规模、总成本仍须另行论证。求平坦最优、选证书、确立并列和比较精度、计算原风险、路由和存储均有各自成本。

共核 21 份稳定件、21 份实际副本和初始基线。每份副本与当前文件逐字节一致，当前与原始摘要表相同，送审后修订为空。三份实际作者首稿、两个证明加强前件和两份台账前件均在下表。用对应前后实物、原文件头和统一差异格式逐字复现四份差异。正式前同一项单边数学加强写入两个证明文件，另有两次台账补记。作者的科学、措辞、排版纠错均为 0。全部 16 项来源实物摘要已核，其中 3 项冻结文件已列于本地表。原件中的相对链接按本轮原目录解释。

### 本地 43 项

| 路径 | SHA256 |
|---|---|
| `COSTS.md` | `e5a5574ca8a6c0803242571b559a7eda5a7739c358b37647786e9e3c99be9267` |
| `DISPATCH.json` | `83f63deb7a1e08ed4b6759002fc1fbedd50546804afcdf0922295fac6adeea75` |
| `DISPATCH_MESSAGE.md` | `5cd87ce3641afa48ef73a1e924bfcdb8fd9452033c0fdf6fb8a29830a01d855b` |
| `FAILED.md` | `5e6e7648de30775ecaa76378ef8be47f7df91eaf8a4b186d6151bebdb0de63ac` |
| `QUESTION.md` | `6748816b1ad82e3e7e09a91fd96a9b68ebf987e469f9f2e18a7d29af34052c16` |
| `RESULT_ZH.md` | `e54190739ce7662b40480a35d297cbac6d48e2741ef56b1073d8681f770f8101` |
| `SOURCE_BINDINGS.json` | `754f80b87f4b1edac9c00f1cff36ed0379d18dc24a08b68ee2758932c2a358f3` |
| `THEORY.md` | `afe34e7c3ffdc2a939e2fc4941b8f79a5cb50600a5be98f1afa2d6f240fba868` |
| `THEORY_before_one_edge.md` | `142d856f51b98f52beb9d2e81392a44f9606bf3201c333b8f08fdd1e40f38072` |
| `THEORY_first_draft.md` | `f86bacf53c961f647521b644574e48a0b41a6450e98ed12796c45811701ff85d` |
| `THEORY_one_edge.diff` | `39ddcd606f0d731621d7783e70784303a48492c4abf177df38608e7f07de1455` |
| `band_before_t2.md` | `11c09e9d687ef29ca94e3991bb7f9f9454ff058c150a30e28c895391543b6dd2` |
| `band_first_draft.md` | `6d8523ffc0106b85c6a3e57298c6f89598a22d61eceecb8f7abbc70b99e1f87f` |
| `band_note.md` | `eaae4aef6f3eba833fb871a04638b383f73fcd1271a9cce53bd89c1930acaa4b` |
| `band_t2_strengthening.diff` | `15aaebc3b8166e5872619b6de61eeeacd05fbf1eb2d4594255f0d77c3c94ad8f` |
| `costs_author_totals.diff` | `7d01508fb322ee9e7d019320657f87aa36ca62c4923c3cafed2d43aa6e2a0916` |
| `costs_before_author_totals.md` | `65ab8fabec6cf2c2266a82467903f80dc7aca686709175e54aeea61c3a9ee164` |
| `failed_author_totals.diff` | `e824d780b89a0a3c698f1077ab784c58a271b7c0272be445de9e853ed2971cf2` |
| `failed_before_author_totals.md` | `f84190b3d27beb9b7aa51090fbd4c283bb26b987fc33e60a92b0c6ccd3830757` |
| `fine_first_draft.md` | `8b3ad2db04171c409e1de31e1d2fb7670b1f0deacd01ba0ff337690119ccd7f9` |
| `fine_note.md` | `e9a83ebdf5f311011c19d0219aa91540dc7140c0b5da8fd0899b72bad7289b6c` |
| `original_baseline/COSTS.md` | `e5a5574ca8a6c0803242571b559a7eda5a7739c358b37647786e9e3c99be9267` |
| `original_baseline/DISPATCH.json` | `83f63deb7a1e08ed4b6759002fc1fbedd50546804afcdf0922295fac6adeea75` |
| `original_baseline/DISPATCH_MESSAGE.md` | `5cd87ce3641afa48ef73a1e924bfcdb8fd9452033c0fdf6fb8a29830a01d855b` |
| `original_baseline/FAILED.md` | `5e6e7648de30775ecaa76378ef8be47f7df91eaf8a4b186d6151bebdb0de63ac` |
| `original_baseline/QUESTION.md` | `6748816b1ad82e3e7e09a91fd96a9b68ebf987e469f9f2e18a7d29af34052c16` |
| `original_baseline/RESULT_ZH.md` | `e54190739ce7662b40480a35d297cbac6d48e2741ef56b1073d8681f770f8101` |
| `original_baseline/SOURCE_BINDINGS.json` | `754f80b87f4b1edac9c00f1cff36ed0379d18dc24a08b68ee2758932c2a358f3` |
| `original_baseline/THEORY.md` | `afe34e7c3ffdc2a939e2fc4941b8f79a5cb50600a5be98f1afa2d6f240fba868` |
| `original_baseline/THEORY_before_one_edge.md` | `142d856f51b98f52beb9d2e81392a44f9606bf3201c333b8f08fdd1e40f38072` |
| `original_baseline/THEORY_first_draft.md` | `f86bacf53c961f647521b644574e48a0b41a6450e98ed12796c45811701ff85d` |
| `original_baseline/THEORY_one_edge.diff` | `39ddcd606f0d731621d7783e70784303a48492c4abf177df38608e7f07de1455` |
| `original_baseline/band_before_t2.md` | `11c09e9d687ef29ca94e3991bb7f9f9454ff058c150a30e28c895391543b6dd2` |
| `original_baseline/band_first_draft.md` | `6d8523ffc0106b85c6a3e57298c6f89598a22d61eceecb8f7abbc70b99e1f87f` |
| `original_baseline/band_note.md` | `eaae4aef6f3eba833fb871a04638b383f73fcd1271a9cce53bd89c1930acaa4b` |
| `original_baseline/band_t2_strengthening.diff` | `15aaebc3b8166e5872619b6de61eeeacd05fbf1eb2d4594255f0d77c3c94ad8f` |
| `original_baseline/costs_author_totals.diff` | `7d01508fb322ee9e7d019320657f87aa36ca62c4923c3cafed2d43aa6e2a0916` |
| `original_baseline/costs_before_author_totals.md` | `65ab8fabec6cf2c2266a82467903f80dc7aca686709175e54aeea61c3a9ee164` |
| `original_baseline/failed_author_totals.diff` | `e824d780b89a0a3c698f1077ab784c58a271b7c0272be445de9e853ed2971cf2` |
| `original_baseline/failed_before_author_totals.md` | `f84190b3d27beb9b7aa51090fbd4c283bb26b987fc33e60a92b0c6ccd3830757` |
| `original_baseline/fine_first_draft.md` | `8b3ad2db04171c409e1de31e1d2fb7670b1f0deacd01ba0ff337690119ccd7f9` |
| `original_baseline/fine_note.md` | `e9a83ebdf5f311011c19d0219aa91540dc7140c0b5da8fd0899b72bad7289b6c` |
| `review_baseline.json` | `a5dd4867672a1751145ea16ce83ce2d72eeb5f38b4f2e988ad07bb0457c5fc4a` |

### 轮外 13 项

| 路径 | SHA256 |
|---|---|
| `../../RESUME14_20261106.json` | `fea869260f9f3efc0c1772b0f9678d0e285c93fd45559ebb923cb40c262b3776` |
| `../../MIGRATION_20261106.json` | `13b38716825827457996670e9af1a5f9082b372307b1b1183ebf69fb831e0a6c` |
| `../../CONTINUE117_FULL_EIGHT_CHAIN_AND_REFERENCE_REPLAY_ZH.md` | `b85351fe34d5a358e810f24565a1c6d290558dbeaf70a6a567c76c566ad33ad7` |
| `../round9_adjacent_composition/interval_witness.md` | `ce47110fad6e4dfb3410ec008fa7da73845b6896a46cd9a5ec1c07cad921b876` |
| `../round53_true_merge_guard/THEORY.md` | `1930e81c2fb9d826ceb0a4d682e863f0ce025c17a6791c9b8a968619e8476374` |
| `../round54_global_eight_atom/RESULT_ZH.md` | `a843d624c89f2c367ea15eed55a3a54ad0f4536eeae8d2386ee0607d5596852b` |
| `../round59_global_range_obstruction/THEORY.md` | `e2002c9f8ce2b5e9868ef658be3b2160d500182e97ad62e4ff2530f3b39837f5` |
| `../round59_global_range_obstruction/COORDINATOR_ACCEPTANCE.json` | `47a5728adcd6ecd3c96d9e79a3ac3c88d791e2a5d9d36d8ab55f275a4ba4f403` |
| `../round78_all_capacity_pair_prices/kernel_note.md` | `0acd5a444ae3f902ea05bec24449f4a56a528b887f145e8055a506ec53525bae` |
| `../round79_three_capacities_original_g8_budget/THEORY.md` | `1e15f698a26dc46b4475bbcd8ff85404a4261564c7f164f50fd9ce3fbf9da6ac` |
| `../round79_three_capacities_original_g8_budget/construction_note.md` | `1f90e7086924b2c805fa297f9a4b0c7b95699f8a6f7e88db24740c14e229bc41` |
| `../round79_three_capacities_original_g8_budget/kernel_note.md` | `76770dcee3448ad612506e3309a2b9454a1f31ba9ca27af8c772b067c3f70a1b` |
| `../round79_three_capacities_original_g8_budget/COORDINATOR_ACCEPTANCE.json` | `944388d0ef2e8258c5cf7ff2285e613a99f9aa367410e3cc6b01e8f4cc36803e` |
