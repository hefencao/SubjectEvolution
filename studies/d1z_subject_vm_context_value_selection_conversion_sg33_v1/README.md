# SG-33 frozen SG-32 selection-conversion route recovery

SG-33 不重跑世界，也不新增 qualification gate。输入固定为 SG-32 已冻结的 40/40 formal report/assessment；observer 只复用其中已经记录的 `birth_score_vs_neutral` 与 `lineage_score_vs_neutral`。

关键约束：对 proximal birth score **原样复用 SG-32 formal 的同一个 `6/8 + mean paired log >= 0.10` pairwise gate**，不从 SG-32 结果另造阈值。这样可以直接问：SG-32 的 no-winner 是在 reproduction/birth leverage 之前就不存在 selection ordering，还是同一 ordering 在 birth 之后被 long-run lifecycle conversion 洗掉。

本门是路线恢复 observer，不资格任何 lifecycle owner，也不把 proximal winner 宣布为“正确 value”。若 birth 层已有唯一 winner、final lineage 无 winner，只允许把缺口定位到 birth 之后，并授权下一 component 检查真实频率依赖/lifecycle selection owner；不得回到 seed/threshold 调参或直接宣称 mutation+selection 已可识别。
