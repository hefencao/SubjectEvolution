# SUBJECT-NN structural-inheritance cut observability correction

本 study 修正 v0.272 的 study-local assessment contract：原合同要求 cut 臂至少一个
accepted birth 的 structural hash 改变，但 runner 错误使用了全体 birth 的 `all()`。
本 study 逐条保存 changed count，以 `changed_count > 0` 作为 cut effective 条件；
`all_changed` 只作诊断。

它复用同一自然 panel：seeds `91501..91508`、256 ticks、ThoughtEvent capacity 64、
retention 48。参数、runtime、world、policy、settlement 和 birth owner 不变，因此这是
合同可识别性修正的新 target，不是 outcome rescue。

claim boundary 仍仅是 bounded natural structural-inheritance cross-generation consequence；
不构成 fitness、lifecycle selection、acquired learned-state heredity、lifetime learning
或 catalytic screening qualification。
