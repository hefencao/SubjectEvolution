# CAT-A7 as-of-interaction reception→effect binding

CAT-A6 qualified only the bounded next-tick reception lifecycle. CAT-A7 qualifies the next attribution boundary: whether an already-received low-semantic A5 event can be bound to the effect-conditioned historical Action that was objectively current **when the interaction occurred**, without using evaluator causal identity or consequence value.

The critical causal cut is ordinary runtime phase order. OI1 interaction settlement occurs before same-tick OA1 actuation. Therefore a same-relation OA1 effect later on interaction tick `t` is future with respect to the OI1 consequence at `t`; at A6 reception on `t+1`, a naive lookup of the current CAT-A2 candidate can select that future Action. CAT-A7 adds bounded superseded-effect history while preserving the CAT-A2 current-candidate API, and binds with the frozen rule `effect_tick < interaction_tick <= superseded_tick_if_any`.

Formal arms are matched prior effect, post-consequence same-tick supersession, pre-consequence supersession, expired prior effect, competing relation, and staging/no-candidate. The selector may consume only A6 internal receiver-subject/relation/interaction-tick routing metadata plus the bounded effect-history owner. Evaluator `conditioning_custody_event_id`, requester damage, failure reason, A5 carrier values, reward/value/fitness and graph state are forbidden selector inputs.

Development seeds `7991/7992` and tick offsets `9907991/9907992` are excluded. Both passed all eight mechanism gates before target freeze. In the post-consequence arm, the naive current lookup selected the same-tick future OA1 event while the as-of lookup selected the evaluator-confirmed prior cause.

Passing qualifies only non-oracle reception→historical-effect binding. It does not qualify credit sign/magnitude, interpretation of A5 carrier values, Subject Graph ingress, modulation/live-write, feedback learning, or chronic selection. Formal commands are kept only in `LOCAL_RUN_COMMANDS.md`.
