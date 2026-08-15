# SG-35 neutral-founder endogenous context-value formation

SG-34 已资格化 mutation-like `1/48` rare lineage 的 long-run selection gradient，但仍使用 controlled static sign phenotype；SG-31 则只资格化 ordinary generic graph mutation 的 context-value candidate-space reachability，未经过 lifecycle selection。SG-35 第一次把两者接在同一个 run 中。

## Development contract

- founder reproduction value interpretation exact neutral；
- **不使用 controlled-value middleware**；neutral-value viability smoke 已证明同一 SG-19/SG-34 ecology 在 300 tick 仍有健康 mutation exposure；
- world/lifecycle/opportunity 继续使用冻结 SG-19/SG-34 结构；
- 八个 ordinary Action 都由对称 Subject Graph output node 提供，founder logits 全0，不指定 correct Action；
- existing sampled-policy eligibility + feedback plasticity 是唯一 lifetime learning owner；
- reproduction Objective-Fact 使用 ordinary `resolution_energy_cost` ingress；
- SG-31 carrier nodes/edges 初始 value gate 与 edge gate 全0；
- ordinary birth variation只开启 SG-31 已资格化的 generic `edge_parameter` + `node_modulation` mutation，概率/尺度保持 SG-31；
- 只有两条 value-carrier edge expressed，所以 edge mutation不能直接改 Action policy edge；
- observer 用固定 context grid `0.1,0.3,0.5,0.7,0.9` 事后分类 neutral/static±/crossing±/other，不反馈给主体。

Development arms：

1. `mutation-intact`：ordinary mutation + ordinary feedback/plasticity；
2. `mutation-write-cut`：同 mutation，但每 tick 后切掉 retained lifetime learned delta；
3. `mutation-fact-cut`：同 mutation，但 reproduction Objective-Fact 不进入 value graph；
4. `zero-mutation-intact`：无 topology mutation，验证 neutral founder 不会凭空获得 value ownership。

Development 只检查 mutation supply、结构/shortcut control、phenotype exposure、learning mediation 和是否出现可解释的 selection enrichment。**正式 winner/gate 尚未冻结**，不得把 development 中任何 phenotype 的领先写成 correct value。

## 300-tick development result

状态：`DEVELOPMENT-DIAGNOSTIC-SPARSE-EFFECTIVE-MUTANT-EXPERIENCE`，不是 formal negative。两个 intact source 都有 ordinary non-neutral mutation supply，但只有 `2 / 1` 个 unique non-neutral entity 实际得到 reproduction feedback；一旦 routed，`4/4` 与 `1/1` event 均产生 graph-owned modulation + plasticity write。fact-cut 全0，write-cut retained learning全0，zero-mutation保持 neutral。观察到的 non-neutral parent births 对 parent phenotype 保持率为1.0。

因此下一步不调 mutation/value/reward；用新 development seeds 在完全相同 ecology/opportunity 下延长到 **500 tick**，只增加 ordinary mutant 的有效 lifetime experience。正式 winner/gate 仍未冻结。

## 500-tick long-development preregistration

为只增加 ordinary mutant 的实际 lifetime experience，而不改变 selection semantics，第二阶段 development 冻结为：

- independent seeds：`35111, 35112`（不复用已经观察过的 35011/35012）；
- horizon：`500` tick；
- founders/max entities：仍为 `48/384`；
- opportunity schedule、resource budget、maintenance、reproduction threshold/cost 全不变；
- topology mutation probability / field probability / gate-bandwidth scale 全不变；
- arms仍为 `mutation-intact / mutation-write-cut / mutation-fact-cut / zero-mutation-intact`；
- exposure/parent→child transition 全是 observer-only。

选择500 tick的唯一用途是 development exposure：300-tick frozen result只有2/1个 unique non-neutral entity获得feedback；project-external viability smoke显示延长经验可增加 routed/write event，而继续机械延长到800～1000 tick会在部分 neutral-value world引入总体 population decline。因此不以更长 horizon 或某 phenotype领先追门。formal qualification threshold/winner仍未冻结。

## 500-tick long-development result

状态：`DEVELOPMENT-HOLD-NEWBORN-MUTANT-REPRODUCTION-ELIGIBILITY-SPARSE`，仍不是 formal negative。独立 seeds `35111/35112` 中，mutation supply 与 control 均健康，但17个 non-neutral births合计只有3个 unique mutant entity曾进入 ordinary `REPRODUCE` policy eligibility；35111只有static-negative的2个entity共6次eligible decision并采样2次，2/2 resolver success，35112只有1个static-positive entity有8次eligible decision但0次采样。实际发生的non-neutral REPRODUCE attempt没有resolver failure。

新增 `phenotype_action_resolution_audit` 直接读取同一次 ordinary policy decision 的 authoritative Action mask以及 `last_intents/last_resolutions`；重跑8/8 long-development arms后，移除新增observer字段的旧arm projection整份canonical JSON exact。

因此不再机械延长horizon，也不提高mutation/reward/newborn provision。下一component先验证SG-34 founder-level rare gradient能否跨到**真实 ordinary birth state**：controlled diagnostic phenotype只在真实birth event进入，matched neutral newborn保持同一parent/tick/newborn energy/world state和全部lifecycle physics。正式SG-35 winner/gate仍未冻结。
