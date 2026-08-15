# SG-36 controlled birth-state rare value bridge — development

状态：**DEVELOPMENT-READY-FOR-FORMAL-BIRTH-STATE-BRIDGE**。本页不是 formal qualification。

## 1. 研究问题

SG-34 已资格化 controlled `1/48` rare phenotype 在 founder-state 的 long-run lineage gradient；SG-35 ordinary value mutation则发生在真实 newborn 上。SG-35 500 tick显示17个 non-neutral newborn mutation 中只有3个 unique entity曾进入 ordinary `REPRODUCE` policy eligibility，因此不能把 SG-34 founder-state rare gradient直接等同于 newborn mutation的selection gradient。

SG-36 不改 lifecycle physics，而只验证 founder-state → newborn-state bridge。

## 2. paired birth-state contract

每个 seed / placement 的 world 都先正常运行到第 `placement` 个 ordinary birth完成。随后三个 arm 各自从该 deterministic post-birth state重放并 hard-audit：

- `static-positive-newborn`
- `neutral-newborn-sham`
- `static-negative-newborn`

三臂的 parent / child entity id、birth tick、newborn energy/integrity/fertility、alive population、累计 births/deaths 与 full entity/environment/SubjectGraph projection SHA 必须 exact。intervention只替换该 newborn 的 reproduction value scaffold，不写 body state；acquisition-positive middleware保留为SG-34一致的诊断背景，topology mutation关闭。lineage identity只由observer沿parent→child关系维护。

Development使用 seeds `36001,36002`，每source固定8个 birth placements，注入后继续300 tick。

## 3. Development完整性

48/48 arm全部完成；16/16 placement均满足：

- pre-injection projection exact across arms；
- newborn body state exact matched；
- newborn energy统一为约 `0.59`；
- value inheritance mismatch=`0`；
- acquisition gate mismatch=`0`；
- follow-up opportunity schedule exact；
- no correct sign / correct Action / fitness selector / observer write-back。

## 4. Exposure

neutral newborn sham：

- seed 36001：4/8 placements出现至少一次 focal reproduction-eligible decision，4/8 placements实际采样REPRODUCE；eligible decisions总数136，attempts总数25；
- seed 36002：4/8 placements出现 eligibility，3/8 placements实际采样REPRODUCE；eligible decisions总数112，attempts总数18。

因此与 SG-35 integrated mutation相比，matched birth placement replication使 newborn-state selection bridge在development里具备可测 exposure；但仍保留大量0-exposure placement，formal必须把 exposure qualification与selection ordering分开。

## 5. Development effects（只用于判断是否值得 formal，不作为资格结论）

以每个 placement 的 final log focal/resident expansion 相对 matched neutral newborn计算：

- seed 36001：static-positive vs neutral mean≈`+0.15495`；neutral vs static-negative mean≈`+0.08970`；
- seed 36002：static-positive vs neutral mean≈`-0.15035`；neutral vs static-negative mean≈`+0.09656`。

方向并不跨development source稳定。因此不能把 SG-34 的 founder-state ordering提前写成 newborn-state事实，也不能基于development调 phenotype、newborn state或lifecycle。

## 6. 下一步

进入预登记 formal：仍使用8 placements/source、static+/neutral/static-三臂、300 tick follow-up和同一 newborn-state matched contract；用独立formal seeds跨source判断。

formal必须先判 exposure qualification，再判 SG-34 已冻结的诊断 ordering `static-positive > neutral > static-negative` 是否在 newborn state的最终 lineage representation中保持。该ordering只是 founder-state frozen evidence的 bridge target，不等于世界预设good/bad，也不资格化 evolved value formation。
