# Generic structural-gene linkage / recombination evolvability review

v0.455在zero-Simulation source review中确认：当前SubjectVM结构是single-parent整结构继承，已有node字段组合会完整遗传；但 topology node-local fields、feedback ingress与node eligibility在birth mutation时分别独立选择host。8-node geometry下两字段同host概率仅1/8，符合v0.454观察到的组合稀疏量级。

设计结论：cross-parent recombination与latent ownership继续defer；禁止通过提高rate/horizon或恢复共享RNG做rescue。准入最小default-off shared-runtime工程 `generic-node-local-birth-mutation-host-linkage-v1`：一个独立NGLK namespace均匀选择linked node host，现有owner/field gates与mutation value streams保持，只有node host covariance改变。首版仅覆盖uniform node-local topology fields、feedback ingress host、node eligibility host；node expression/edge/specialized projection/lifetime state不联动。Selection/V7仍HOLD。
