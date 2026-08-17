# PRED-CF0 — pre-sample neutral candidate consequence projection

This bounded development component asks only whether the already learned fixed-topology P1/PRED-G0/BIND prediction representation can be exposed as a read-only feasible-Action × Objective-Fact surface before ordinary Action sampling.

It does not rank candidates, attach value/reward, alter Action logits, commit a prediction, learn during the probe, or mutate topology. Training uses ordinary BIND prediction learning on three visible contexts; the held-out fourth context gets zero direct outcome samples. The probe returns both A0/A1 consequences in one read-only batch and is checked against feasible-mask and action-node-slot-permutation controls.
