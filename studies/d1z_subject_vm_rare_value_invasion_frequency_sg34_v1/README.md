# SG-34 rare-invasion lifecycle conversion component

SG-33 已从 SG-32 frozen formal 证明：同一个预登记 gate 在 proximal birth 层得到 `static-positive > neutral > static-negative` 的稳定 ordering，但该 ordering 没有保留为 final-lineage winner。SG-34 不把 `static-positive` 定义为正确 value；它只把这条**由冻结证据产生的 proximal ordering**当作 conversion probe。

SG-32 的 controlled standing phenotype 从 8/48 founder 开始，而 ordinary birth mutation 初现通常是单个/极少 lineage。SG-34 因此只改变一个科学因素：focal frequency 从 8/48 降为 1/48。rare founder 使用与 SG-32 完全相同的 deterministic focal shuffle，取 frozen 8-focal 集合中的第一个 founder，因此 rare focal 是 SG-32 focal set 的严格子集。

Development 使用 `static-positive-rare / neutral-rare-sham / static-negative-rare` 三臂；其余 47 founder、acquisition-positive controlled middleware、world/lifecycle、300 tick、48 founders 全部保持不变。不得调整 reproduction cost、maintenance、resource budget、value gate 或 threshold 来追结果。

本门若最终 positive，只能资格 rare-invasion lifecycle conversion / frequency sensitivity；不能资格 correct sign、evolved value 或 mutation+selection integration。

## Single-placement development 冻结结果

首版 1/48 rare founder、单 placement development 2/2 structural health，但 **不具 formal 可识别性**：seed `34001` 的 rare founder 在 positive/neutral/negative 三臂均 0 focal births，birth/final effect 全0；seed `34002` 才出现 6–8 focal births，且单 lineage final ordering 受随机周转影响而反转。

因此不得把该 development 写成 rare-invasion negative，也不得通过提高 simultaneous focal count 来救 exposure。下一 development 保持每个 world 始终 1/48，只把 frozen SG-32 同一 8-founder focal set 的 8 个 founder **逐个作为独立 rare placement world**。这提高 mutation-event replication，不提高单 world mutant frequency，并使 rare aggregate 与 SG-32 8/48 standing probe 使用完全相同 founder identity 集合。

## Replicated-rare placement development contract

为解决 single-placement zero-exposure，而不提高任何单 world mutant frequency，SG-34 固定 `placement_index=0..7`：对 SG-32 同一 deterministic 8-founder focal set 的每个 founder 分别建立一个 1/48 rare world。8 个 rare founder identity 的并集必须 exact 等于 frozen SG-32 focal set。

第一步只运行 neutral rare sham 的 2 source × 8 placement exposure panel，不读取 selection effect。只有该 panel 证明同一 8 founder set 在逐个出现时拥有足够 reproduction exposure，才允许冻结 formal aggregation。

## Replicated-rare exposure development 冻结结果

2 source × 8 neutral placement 全部 structural health。两 source 的 8 rare founder identity 并集都 exact 等于 frozen SG-32 8-founder focal set。neutral rare exposure：

- seed `34001`: exposed placements `7/8`，total focal births `34`；
- seed `34002`: exposed placements `8/8`，total focal births `67`。

因此下一 formal 可在每个 source 对 8 个 founder分别运行 `static-positive / neutral / static-negative` 三臂并先做 placement 内 paired effect，再聚合为 source-level rare invasion score。formal 可与 frozen SG-32 同 seed 的 8/48 standing score直接比较，因为 founder identity set相同、唯一科学差异是同时出现频率。

## Formal gate（结果前冻结）

Formal 复用 SG-32 的 **同一 8 个 source seed** 和同一 8-founder identity set，但每个 source 把 8 founder 分成 `placement=0..7` 八个独立 1/48 worlds。每个 placement 跑 `static-positive / neutral / static-negative` 三臂，先 placement 内配对，再对8 placement取 source-level mean。

qualification 不从 SG-34 development 调参，继续复用 `6/8 source + mean log effect >=0.10`：

1. neutral baseline 每 source 至少 6/8 rare placements 有 focal birth exposure，且 8 个 rare founder union exact 等于 frozen SG-32 focal set；
2. rare proximal ordering 分别要求 `positive>neutral`、`neutral>negative`、`positive>negative` 都过同一门；
3. rare final-lineage ordering也要求同样三对都过门；
4. frequency attribution 只看 positive conversion probe：`rare final effect - frozen 8/48 final effect` 与 `(rare final-birth conversion) - (standing final-birth conversion)` 两项都须过 `6/8 + 0.10` 才资格 negative frequency-dependent conversion。

rare final ordering通过只说明 mutation-like rare lineage存在可筛选 gradient；不把 static-positive 晋升为 correct value。frequency attribution通过也只定位 selection conversion owner，不资格 evolved value 或 mutation+selection integration。

## Formal execution handoff

远程 5-core 环境只产生了少量 target-valid partial worlds，未做任何 partial assessment。正式执行由 `LOCAL_RUN_COMMANDS.md` 的 fresh-process resumable operator 完成；`--max-workers` 不进入 scientific identity。只有192/192 worlds配齐后才允许生成 formal assessment。
## Formal 冻结结果

用户本地 192/192 worlds 已按冻结 target 完成，并由 authority 内 `assemble-formal` 独立重组；report/assessment 与上传结果 JSON exact。正式状态：

`QUALIFIED-RARE-INVASION-LINEAGE-GRADIENT`

- structural health：8/8 source；
- neutral rare exposure：8/8 source 满足至少 6/8 placements；
- rare birth ordering：`static-positive > neutral > static-negative` 三个 pairwise gate 全部通过，且三对均 8/8 source 同向；
- rare final-lineage ordering：同样三个 pairwise gate 全部通过，三对均 8/8 source 同向；
- `static-positive > neutral` final mean paired log effect=`+0.128545`；
- `neutral > static-negative` final mean=`+0.167261`；
- `static-positive > static-negative` final mean=`+0.295806`；
- rare 相对 frozen 8/48 standing 的 positive final frequency gain 仅 5/8、mean=`+0.083978`，post-birth conversion gain 仅5/8、mean=`+0.070344`，因此 **negative frequency-dependent conversion 未资格化**。

合法结论仅为：**ordinary-mutation-like 1/48 rare lineage 在当前真实 lifecycle/world physics 下存在可筛选的 long-run lineage gradient**。这里的 static+/static- 仍只是由 frozen SG-33 proximal ordering 得到的诊断 phenotype，不是 designer-declared correct value。该结果允许下一门把 SG-31 已资格化的 ordinary graph mutation candidate generation 与当前 lifecycle selection 第一次接成 neutral-founder integrated formation；它本身仍不资格 `evolved_context_value`。
