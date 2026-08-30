# SUBJECT-NN exact first-write branch v2 — detector invalid audit

状态：**INVALID_OBSERVER_AUDIT / FRESH TARGET REQUIRED**。

v0.321 frozen raw/panel仍保持原字节，但其 16/16 `CENSOR_NO_FIRST_WRITE_OPPORTUNITY` 不能解释为真实 no-write exposure。source-first audit确认 exact study在 `Simulation.step()` 返回后读取 transient `last_feedback_plasticity_batch`；production ordered microstep每 tick固定追加两个 `internal_microstep=True` activation，而 internal activation禁用 feedback-plasticity并把该 transient field覆盖为 `None`。因此 detector结构性丢失了同 tick ordinary activation的 write batch。

关键对照排除了 runtime epoch漂移：v0.303 general Learning source commit `70b0d80f…` 与 v2 frozen source `7b00dd99…` 的 base observer、SubjectVM runtime/activation、Simulation adapter 与 `mvp_small.json` SHA逐字节相同；v0.303 同样启用 ordered microstep=2，却通过 cumulative feedback-plasticity accounting + pre/post stable-owner learned-state SHA检测 first write，并得到14/16 evaluable。

所以 v2 的 0/16 evaluable是 **observer identifiability failure**，不是 Learning→fitness mediation negative、真实 opportunity prevalence、horizon insufficiency或网络不写入的证据。16/16 final与0 partial仍有效证明v0.320 finalization repair。

replacement只允许 study-local detector修复：world-tick cumulative accounting增量判 write，pre/post stable-owner learned arrays恢复 treated owner set；B2–B5、128/256、runtime/network、Selection/catalytic边界均不变。`979xx/980xx` 永不 rerun/reassess；fresh target与fresh seeds必须独立预注册。
