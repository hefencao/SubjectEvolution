# SG-24 frozen SG-19 reproduction-sign origin audit

SG-24 是路线恢复 observer，不重跑世界、不修改主体，也不继续 SG-22/23 的 newborn 参数解释链。它重新读取 SG-19 已冻结的 `de-novo-intact` genealogy：只看 `acquisition-positive-first` 后普通 birth mutation 产生 reproduction 第二 locus 的真实 origin，并按 origin gate 的正/负号统计 mutation tick、最终 descendant 与 source 内是否同时暴露两种 sign。

关键边界：SG-19 的 `pooled second-locus exposure` 资格只证明整个 8-source panel 的 mutation supply 足够进入原来的 joint-positive gate；它不自动等于 sign-resolved、source-paired selection exposure 足够。本 audit 不设新 qualification threshold，也不把 pooled descendant 数当因果 sign winner。

若冻结证据不足以回答 sign，下一 causal component 必须模拟 ordinary mutation 的“稀有新 sign 入侵 neutral resident”几何；不得再用等频 `-/0/+` population，也不得用会同时切断 acquisition learning 的 whole-graph write-cut 作为 reproduction-sign fitness control。
