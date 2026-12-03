# I1 真实tanh对称分裂与局部KL积分

状态：解析任务已完成，唯一数值校验保留check_failed；按经典框架具体实例收束，停止本回合供协调读取。日期2026-10-25（America/Los_Angeles）。当前任务P09-I1-SPLIT-EVIDENCE；STOP未发现，THREADS/current_plan已核对。

完整证明：父切空间满秩，q不在其中；固定小域唯一profile满足C delta⁴+O(delta⁶)，C>0。已证明总体局部积分父n^-1、平滑正delta先验分裂n^-5/4，额外n^-1/4；一般|delta|^kappa先验额外n^-(kappa+1)/4，含领先常数、正确先验换元和零幅度/零斜率反例。未推广至全自由模型或随机数据Bayes factor。THEORY.md与SOURCES.md已完成，最终稿针对性复核通过。

数值：一次0.170265833秒，a0=1.2,w0=1.1,sigma=.7，C≈.0001305543096482286；最后两delta比值和跨求积精度检查通过。delta=.1的两次Newton均到50步上限，因此整体状态check_failed原样保留，未改容差/重跑。原始值、拒绝和成本齐全，见RESULT_ZH.md和numerical_check/。

只写本目录，旧E/G结果不读作新数据、不重跑；不启动Lean或新用户聊天。
