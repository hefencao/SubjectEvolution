# Sampled-policy integrated B2-B4 Selection V3 — fail-closed result

状态：**FORMAL COMPLETE / INVALID_FAIL_CLOSED / compact sidecar PASS / no Selection verdict**

Frozen target：`26178b0db84cc57bd701f34a48f60ee4648de5388234d88f20ff8aac74da0015`

Formal source commit：`b673975f2edb590ca360a2442ee80de3ea0550de`

## Mechanical completion

- full-FD detached controller RC=0；formal `--max-workers 16`；
- 32 final arms / 0 partial / 32 raw reports / 32 arm manifests；
- 32 child stderr全部为空；controller stderr为空；
- independent raw-only assessor exactly once，RC=0、stderr为空；
- compact policy sidecar integrity=`PASS`，34 anchored branches全部通过raw/sidecar/recomputed-Action一致性检查。

因此本panel不存在transport、partial artifact或observer consistency invalidity。320xxx与该result root从此single-use冻结，不resume/rerun/reassess。

## Scientific panel result

Independent panel返回：

- status=`INVALID_FAIL_CLOSED`；
- invalid blocks=0；
- invalid branches=4；
- identified pairs=0；
- Selection qualification=false。

96个prospective mediation side branches的frozen assessor状态：

- `CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY`：62；
- `EVALUABLE_NO_CANONICAL_INTENT_DIVERGENCE`：21；
- `EVALUABLE_NO_COMPLETE_B0_B4_BRIDGE`：9；
- `FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH`：4。

34条anchored branch中，earliest policy difference **34/34都在 `subject_vm_logits`**，且34/34都包含treated owner；仅1/34在这一最早层同时包含cross-owner，0 cross-only。13条随后出现canonical-intent divergence的branch中，9条first divergence属于treated owner，4条由cross-owner先发生。因此当前invalid不是“干预从一开始打错owner”，而是treated-owner effect在后续ticks演化后，first behavior manifestation有4/13先出现在其它owner。

## Four fail-closed branches

1. `P2A2__B__H1`，pair 4 `[8,9]`，side 9：treated `46:1000000069`；record 0 earliest policy difference仅treated `subject_vm_logits`；record 3 first canonical divergence owner=`37:1000000060`。learned/neutral policy RNG key与uniform exact-equal，cross-owner sampled Action `1 -> 2`，stateless recomputation逐臂exact复现。
2. `P2B2__A__H1`，pair 4 `[8,9]`，side 8：treated `28:1000000051`；record 0 earliest policy difference仅treated；record 9 first canonical divergence owner=`18:1000000034`。sampled Action两臂都为1、paired RNG exact，但canonical target从无target变为entity 26——cross-owner manifestation发生在sampled Action之后的intent/target层。
3. `P2B2__A__H1`，pair 4 `[8,9]`，side 9：treated `57:1000000080`；record 0 earliest `subject_vm_logits`同时含treated与owner `59:1000000082`；record 16 owner `59:1000000082` first Action crossing `3 -> 2`，paired RNG exact且recomputation exact。
4. `P2B2__B__H1`，pair 9 `[18,19]`，side 19：treated `37:1000000060`；record 0 earliest policy difference仅treated；record 19 owner `20:1000000038` first Action crossing `0 -> 1`，paired RNG exact且recomputation exact。

所以 v0.361 的cross-owner fail-close在fresh integrated V3中不是孤立复现，而是4条独立side branches再次出现；compact sidecar同时排除了shared mutable policy RNG与sample reconstruction错误。

## Descriptive primary/heredity layers are not a rescue

在panel fail-close前的描述性层：

- P1 primary recurrence pairs=`[0,3,6,9]`，identity-heredity pairs=`[3,10]`，因此pair 3在两层重合；
- P2 primary recurrence pairs=`[0,3,10]`，identity-heredity pairs=`[10]`，因此pair 10在两层重合；
- 两panel balanced mediation-aligned pair均为0。

这些只说明fresh panel仍有standing Selection/heredity structure；它们不能绕过4条invalid，也不能把0 identified解释成Selection negative。即使只作描述性观察，当前target也没有完整B0→B4 mediation witness。

## Current interpretation

v0.369证明在独立fixed-16-tick diagnostic中5/5 observed Action crossings是treated-owner first；v0.372则证明在完整integrated lifecycle continuation中，treated-owner logit effect可先稳定出现，但后续其它owner可在record 3/9/16/19抢先发生canonical behavior divergence。两者并不矛盾：短窗fresh diagnostic建立了treated-owner Action manifestation的存在性，integrated panel则暴露了更长时程、更多branch context下的cross-owner propagation。

因此不能：

- 把same-owner B2直接放宽成“任意owner first divergence”；
- 跳过cross-owner first divergence继续寻找treated owner；
- 把4条invalid删掉后重算Selection；
- 再跑320xxx或second-assess；
- 直接从cross-owner propagation准入latent ownership/distributed mediation。

下一P0必须是 **zero-Simulation repeated cross-owner causal-responsibility source-first review**。因为同一 `FIRST_INTENT_DIVERGENCE_OWNER_MISMATCH` 已在v0.361与fresh v0.372重复出现，review必须重新读取capability/ownership architecture并明确区分：same-owner B2是否过窄proxy、是否存在合法跨owner内部传播路径、是否需要stable causal-responsibility lineage，还是仍有未纳入preintent projection的共享nonphysical state/identity ordering。
