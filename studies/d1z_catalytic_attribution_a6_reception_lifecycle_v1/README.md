# CAT-A6 bounded ordinary interaction-event reception lifecycle

CAT-A5 qualified only low-semantic carrier-side event materialization. CAT-A6 qualifies the next ordinary Subject-VM boundary: when the already-qualified A5 carrier becomes receivable by the causal-source Subject, how long it remains retained, and whether that lifecycle remains bounded and causally neutral before any graph or credit consumer exists.

An ordinary event settled at world tick `t` is pending during that tick and can first become a Subject-VM reception at `t+1`; it therefore cannot alter the policy/graph execution that produced it. Reception is fixed-capacity and fixed-retention per subject, deterministically ordered by internal interaction tick/event identity, cleared on receiver death, not inherited at birth, and preserved by clone/full-checkpoint round trips. Stable event/relation identity remains internal join metadata; the Subject-visible carrier remains the two A5 physical coordinates only.

The frozen causal cuts include ordinary contained/exposed/no-source materialization, no-attempt, receiver death before delivery, pending clone/checkpoint equivalence, deterministic capacity overflow/order, and enabled-vs-disabled behavioral/RNG/world neutrality. Development seeds `6991/6992` and tick offsets `9906991/9906992` are excluded from the formal panel and both passed all ten mechanism gates before target freeze.

Passing qualifies only this bounded next-tick reception/retention lifecycle. It does not qualify reception-to-effect-candidate attribution binding, credit sign or magnitude, Subject Graph ingress, modulation/live-write, feedback learning, or chronic selection. Formal commands are kept only in `LOCAL_RUN_COMMANDS.md`.
