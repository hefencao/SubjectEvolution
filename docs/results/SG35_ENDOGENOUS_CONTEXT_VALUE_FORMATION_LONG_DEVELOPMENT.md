# SG-35 neutral-founder endogenous context-value formation — 500 tick long development

状态：**DEVELOPMENT-HOLD-NEWBORN-MUTANT-REPRODUCTION-ELIGIBILITY-SPARSE**。本页不是 formal qualification，也不是 endogenous value formation negative。

## 1. 为什么进行 500 tick development

SG-35 的300 tick development已经证明：neutral founder 经 SG-31 已资格化的 ordinary generic graph birth mutation 能产生可遗传的 non-neutral value phenotype；一旦这些 phenotype 真正收到 reproduction Objective-Fact，既有 graph-owned modulation → sampled-policy eligibility / plasticity write 链是健康的。但300 tick内只有2 / 1个 unique non-neutral entity实际得到 reproduction feedback，因此尚无法把 mutation supply 与 lifecycle selection enrichment区分开。

500 tick阶段只增加自然经验时间。使用新的独立 seeds `35111, 35112`；founders/max entities、opportunity schedule、resource budget、maintenance、reproduction threshold/cost、ordinary mutation参数、Action substrate和四个arms均保持不变。正式 winner/gate仍未冻结。

## 2. 路径等价的新增 observer

为区分“没有采样 REPRODUCE”“采样但 resolver失败”“根本没有进入 ordinary reproduction eligibility”，在已经验证的 SG-35 arm loop 中增加只读 `phenotype_action_resolution_audit`：

- 使用同一次实际 policy decision 的 authoritative `action_mask` 统计 `REPRODUCE` eligible decisions；
- 读取同一次 `last_intents / last_resolutions` 统计 Action intent、REPRODUCE attempt/success；
- 只读记录 pre-action energy；
- observer不进入 graph、mutation、Action sampling、feedback或selection。

加入该 observer 后重跑500 tick的8/8 arms；删除新增字段后，所有 arm 与原 long-development arm **整份 canonical JSON exact**。因此下面的 eligibility / resolver 归因没有改变主体路径。

## 3. 500 tick冻结事实

### seed 35111

`mutation-intact`：

- final alive=`52`，total births=`125`；
- non-neutral births=`9`；
- 只有2个 unique non-neutral entity获得 reproduction feedback；
- feedback routed / nonzero modulation / plasticity update=`2 / 2 / 2`；
- static-positive：3 births、146个 ordinary Action intents，但 **0 个 reproduction-eligible decision**、0 REPRODUCE attempt；
- static-negative：6 births、493个 Action intents；只有2个 unique entity共 **6 个 reproduction-eligible decisions**，其中采样2次 REPRODUCE，**2/2 resolver success**；
- 两次 attempt 的 pre-action energy=`2.91–3.03`，均不低于 reproduction threshold `2.8`。

### seed 35112

`mutation-intact`：

- final alive=`48`，total births=`109`；
- non-neutral births=`8`；
- reproduction feedback / modulation / update均为 `0`；
- static-positive：5 births、402个 Action intents；只有 **1 个 unique entity** 曾进入 reproduction eligibility，共8个 eligible decisions，但0次采样 REPRODUCE；
- static-negative：3 births、249个 Action intents，但 **0 个 reproduction-eligible decision**；
- 因此不存在“已采样但 resolver拒绝”的失败事件。

两个 source 合计17个 non-neutral births，只有3个 unique mutant entity曾进入 ordinary REPRODUCE policy eligibility。实际发生的两次 non-neutral REPRODUCE attempt均成功。

对照方面：

- `mutation-fact-cut` 仍切断 reproduction fact routed/modulation/write；
- `mutation-write-cut` 保持 mutation/world路径但 retained learning被清零；
- `zero-mutation-intact` 仍保持 neutral；
- 观察到的 non-neutral parent reproduction仍支持 phenotype遗传保持；
- 两个 long-development source仍未自然产生 crossing phenotype。

## 4. 合法解释

500 tick没有把 SG-35 推进成 formal negative。它反而把前置瓶颈定位得更上游：

**ordinary birth mutation产生了non-neutral phenotype，但绝大多数新生 mutant在其生命周期内从未进入 ordinary reproduction-eligible policy state；一旦真正采样REPRODUCE，resolver成功且既有feedback/plasticity链健康。**

因此当前证据不支持：

- “feedback network失效”；
- “value candidate-space不足”；
- “mutation load立即洗掉phenotype”；
- “REPRODUCE已尝试但被resolver / energy threshold拒绝”；
- 通过继续机械延长到800/1200 tick来解决可识别性。

同时不能重新用 newborn provisioning bonus修门：SG-22 已经否定 provisioning sufficiency，SG-23也否定“第一次资源窗前立即饿死”的稳定故事。

## 5. 与 SG-34 的关键桥接缺口

SG-34 已资格化的 `1/48` rare lineage gradient把 controlled phenotype放在**initial founder**上，因此其起始主体处于 founder lifecycle state和初始能量；SG-35 的 ordinary value mutation则发生在**真实 newborn**上，出生能量约0.59，并需经过普通 acquisition / maintenance / fertility / energy过程后才可能进入 REPRODUCE mask。

两者都可称“rare 1-lineage”，但 lifecycle state并不相同。SG-35 当前不能直接用 SG-34 founder-level rare gradient证明 newborn mutation已经有可识别的selection gradient。

## 6. 下一合法 component

在不修改任何 lifecycle physics 的情况下，做 **birth-introduced rare phenotype bridge**：

- controlled diagnostic value phenotype只在一个真实 ordinary birth event上进入；
- matched neutral newborn使用同一 birth identity / parent / tick / newborn energy / world state；
- 保留正常0.59 newborn energy、maintenance、resources、reproduction threshold/cost、Action sampling与feedback/plasticity；
- 不增加 newborn bonus，不提高 mutation rate，不给予mutant特权；
- positive/negative等标签仍只用于诊断已冻结的SG-34 proximal ordering，不是世界 correct value；
- 先回答“SG-34 founder-level rare lineage gradient能否跨到自然 newborn state”，再决定 SG-35 integrated selection formal是否有资格继续。

若 birth-introduced component仍保留 long-run gradient，则 SG-35 的主要问题是 ordinary mutation event 获得有效生命周期经验的频率，可再讨论对所有lineage对称的generic interaction exposure；若 birth-introduced gradient本身消失，则 selection substrate对 newborn mutation state仍不可识别，不能用提高mutation/horizon掩盖。
