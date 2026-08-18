# PRED-LRQ0 Shared latent-token ThoughtEvent recall query — development

## 结论

PRED-LRQ0 在冻结 target `3522cc152b2b...`、fresh `70801..70804` 上为 **DEVELOPMENT_SUPPORTED 4/4**；独立 raw-only assessor 同样为 **4/4 all-gates**。

本门只资格化一条 shared-runtime access route：branch 可以提交 value-neutral 的 partial latent-token query 和 coordinate mask，经**同一个** strict-prior ThoughtEvent owner 选择一个历史 token；`request_source` 只保存 provenance，不改变 similarity / threshold / tie-break / read strength。被选 token 再通过 PRED-RBW0 的 multi-coordinate ingress，在同一次 live Subject Graph activation 中把另一组 latent coordinates 带回图。

## 冻结设计

- 16 subjects / seed；token width 8；fresh formal `70801..70804`；整个 `707xx` family diagnostic-only。
- query coordinates 固定 `(1,3,5,7)`；read coordinates 固定 `(0,2,4,6)`，两组严格不重叠。
- 每个 subject 有 older matching ThoughtEvent 与 newer distractor。newer distractor 在 read coordinates 与 match 相同、在 query coordinates 反向，因此 recency / masked coordinate leakage 不能伪造通过。
- `neutral-predictor` 与 `general-solver` 使用 exact-identical query/mask/arena，只改变 `request_source` provenance。
- masked-garbage control 只大幅修改 query mask 外坐标；request-cut 仅设置 `requested=false`，保持 recall structure。
- fixed similarity threshold `0.8` 由 Shared ThoughtEvent Recall config owner 持有，branch request 无权改变。

## Fresh development

四个 fresh seeds 全满足全部 gates；64 formal rows 中：

- predictor / solver / masked-garbage-control 均 64/64 选择预期 older strict-prior ThoughtEvent；
- 三个 active arms 的 similarity 全部精确为 `1.0`；
- predictor 与 solver event/tick/similarity/recalled-state exact，source provenance 不进入 selection；
- masked-garbage control 与 predictor event/tick/similarity/recalled-state exact，证明 query mask 外坐标不参与寻址；
- 三个 active arms aggregate active ingress 各为 `256`（64 rows × 4 read coordinates）；
- selected token 的 `(0,2,4,6)` 四个 disjoint read coordinates 及 downstream `[1,2,4,8]` audit integrator 均精确；
- request-cut 0 selected rows、0 active ingress，同时 recall structure 仍 configured；
- 每个 arm/seed 都只执行一个 live activation；
- independent raw-only assessor 不导入 experiment helper，并独立重算全部 gates，4/4 all-gates。

## 解释边界

这关闭的是 bounded route explanation：**PRED-CTX0/RBW0 已经拥有 shared memory owner 与多坐标读取，但 deep predictor/solver latent state 没有 live pre-activation query route，因此过去只能依赖 current-fact address。** 现在证明 partial latent state 可以通过一个 branch-neutral ABI 寻址 shared ThoughtEvent memory，而不需要各 branch 自己的 memory/similarity network。

它不证明：

- predictor 已经学会何时发 recall request 或哪些 latent coordinates 应进入 query；
- query coordinates 是固定 goal/desire/failure semantic ports；
- prediction-failure evidence 已历史化并能递归 recall；
- cognitive microsteps / deep solver / planning；
- candidate target/argument-conditioned prediction；
- long-horizon prediction；
- general value / Q / reward；
- relation network / `TOPO-T0`。

下一 state-first review 应首先审查 existing prediction settlement / ObjectiveEvent / trace identity，判断 historical predicted/realized/error/failure evidence 能否挂到已有 event identity，并由同一个 Shared Recall owner 间接访问；在这之前不新增 prediction-memory 或 cognitive scheduler。
