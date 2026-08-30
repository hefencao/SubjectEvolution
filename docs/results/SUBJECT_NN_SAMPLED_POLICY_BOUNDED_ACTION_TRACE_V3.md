# Sampled-policy bounded Action trace V3

状态：**COMPLETE_DIAGNOSTIC / 16/16 complete / 5 Action-level crossings / 5/5 treated-owner first / 0 cross-owner first / no Selection verdict**

冻结 target：`38239dd1eee2f839d65b1d8a937cf2ae2c6ab1902f8a7a670654f82e6f484640`。

## 1. 执行完整性

formal source commit：`a887bcccbc0aeebf8c3771b92ef90def15d9fab2`。

本轮严格执行 v0.368 的 scientific / transport 分离合同：

- fresh family：structure `318101..318124`、world `318201..318216`、assignment `318301..318316`；
- `--max-workers 16`；
- outer launcher 为完整 full-FD `setsid -f bash -lc ... </dev/null >controller.stdout 2>controller.stderr`；launcher约 1 ms 返回；
- controller自然完成并写出 RC=`0`，没有重现 v0.366 的“PID有而RC无”transport failure；
- 16 final worlds / 0 partial；
- 16 `observation_report.json` / 16 `world_manifest.json`；
- 16 child stderr全部为空，controller stderr=`0` bytes；
- 机械完整门通过后 independent raw-only assessor仅调用一次，RC=`0`；没有second assessment、resume、rerun、seed替换或horizon extension。

所有16个raw worlds均保持 branch boundary：neutral clone exact、neutral intervention scope exact、neutral masked post-intervention与source一致、pre-intent world/body equality成立、future Learning两臂继续enabled。

## 2. 冻结结果

16/16 worlds均找到 generation>=1 owner-lifetime first persistent write opportunity并完成bounded trace；0 invalid、0 no-opportunity censor。

Action/intent endpoint：

| 分类 | worlds |
|---|---:|
| `COMPLETE_ACTION_DIVERGENCE` | **5** |
| `COMPLETE_NO_ACTION_DIVERGENCE_WITHIN_HORIZON` | **11** |
| invalid | 0 |
| no-opportunity censor | 0 |

5个Action-level crossings的first owner：

| first Action owner | worlds |
|---|---:|
| treated owner | **5** |
| cross-owner | **0** |
| mixed | **0** |

first Action-level layer：

- `canonical_intent`：3 worlds；
- `sampled_action`：2 worlds。

crossing offset分布：`0:1, 1:2, 2:1, 4:1`。因此全部5个positive crossings都在branch后的前5个记录内出现；这一事实是描述性结果，**不能**用于把未来horizon缩成5 ticks或重新调参。

first policy layer在16/16 worlds中均为 `subject_vm_logits`。owner集合进一步显示：

- 15/16 worlds的first-policy owner集合包含treated owner；
- 6/16同时包含至少一个cross-owner；
- 其中1/16 first-policy集合只含cross-owner；
- 5个最终Action crossing worlds中，有3个在最早 `subject_vm_logits` 层同时出现cross-owner key，但first Action-level divergence仍全部属于treated owner。

这说明中间 policy 数值传播可以不是“treated owner独占”，但本fresh panel没有证据支持把任意cross-owner intermediate logit difference升级为causal owner或distributed mediation。对当前冻结same-owner B2来说，真正关键的Action boundary在5/5 evaluable crossings中保持treated-owner first。

## 3. 相对 v0.361 / v0.364 的科学更新

v0.361的integrated panel因一条 `FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH` fail-closed：treated X被cut后，第一个canonical intent差异出现在Y，导致完整Selection无verdict。v0.362因此要求先建立per-owner policy-phase causal surface。

v0.364 fresh one-tick V1随后定位：11/16 first numerical effects位于treated owner自身 `subject_vm_logits`，0 cross-owner first，但one-tick内0 Action crossing，因此仍无法回答B2 owner。

V3把这条链推进到Action边界：

> 在固定16-tick、fresh 318xxx、exact learned-state neutralization、future Learning继续开启的合同下，5/16 worlds出现Action/intent crossing；**5/5 first Action owner均为treated owner，0 cross-owner first**。

因此，现有 sampled-policy owner 在当前bounded Action manifestation上获得正面支持；v0.361的单个cross-owner final-intent mismatch没有在fresh V3 endpoint上复现。这个结果不证明cross-owner propagation永远不可能，只说明**没有必要为了当前证据放宽same-owner B2，更没有依据提前实现latent ownership**。

11/16无Action crossing的world只固定记 `COMPLETE_NO_ACTION_DIVERGENCE_WITHIN_HORIZON`。它们不能被解释成Selection negative，也不能通过延长horizon“救结果”。

## 4. claim boundary

本结果只关闭当前bounded Action-owner identifiability诊断：

- 不构成 Selection qualification；
- 没有fitness/reproduction endpoint，因此没有B3/B4或lineage fitness verdict；
- 不授权baseline promotion或catalytic screening；
- 不把cross-owner policy-layer difference定义成distributed mediation；
- same-owner B2保持不变；
- latent ownership与correlated motif mutation继续 `HYPOTHESIS_ONLY / NOT ADMITTED`；
- 318xxx与本result root从formal启动起single-use，禁止rerun/reassess/seed substitution；
- 不按本轮crossing offset反向修改未来horizon。

## 5. 下一最低成本动作

v0.362规定“只有observer证明 first-divergence ownership/phase可稳定解释后，才讨论fresh integrated target”。当前V1+V3已经满足这个诊断前提：数值first layer可定位，且Action crossing出现时5/5保持treated-owner first。

因此下一P0不是新的Action-trace重复，也不是直接启动昂贵32-arm B2→B4，而是一个 **zero-Simulation fresh integrated Selection return source-first review**：

1. 明确哪些V3 observer fields应作为future integrated fail-closed sidecar保留，但不改变production science；
2. 保持same-owner B2，禁止把cross-owner intermediate logits自动算mediation；
3. 复核v0.357/v0.360的B3/B4、balanced pair、H1/H0、T=256哪些合同可protocol-exact复用，哪些只需artifact/transport identity更新；
4. 评估能否在不牺牲ITT与pair balance的前提下降低无必要observer/transport成本；
5. 只有review通过才冻结新的fresh integrated target。

## 6. artifact identities

- target canonical SHA：`38239dd1eee2f839d65b1d8a937cf2ae2c6ab1902f8a7a670654f82e6f484640`
- target file SHA：`a5adf9ad680f52a89bbd812c2c9444362e76f0cb4581514499808d65caeebe91`
- panel canonical SHA：`ded2c87c4b7da233e78cfb49b6b881cc411631d9e568aa33844eabd64f45aa8a`
- panel file SHA：`3a6fdca96faeeedb59a9e9f07d39f110f5ecad0fd179f5e63c928966ebca7eaf`
- artifact manifest canonical SHA：`a5a8d0d1c8f5a8602d0806f20bbf2a5ee3fbacad3c737c197646e8471dd13a0e`
- artifact manifest file SHA：`9a7dac56aa236b18bc252736d6a1315d3446960953feb6fbdbd4cda2ae221142`
- controller stdout SHA：`d8eb1fac61e5cd61fe230e42a760b9e7f43d3760763038aa1ea61c891bb42da6`
- controller stderr SHA：`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
