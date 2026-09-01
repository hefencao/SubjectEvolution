# Exact F1-v16 production-unified NGLK matched standing-entry supply v1

Re-runs the already-frozen v0.452 exact matched-entry **static supply** contract against the production-owned F1 SubjectVM profile introduced in v0.458. The only intended identity change is the config authority: `standing_config()` calls production `catalytic_feedback_network_incubation_f1._subject_vm_config(..., mutation_profile="standing")` directly.

Budget and estimator stay fixed: 8 fresh sources; 512 physical founders/source; 256 donors receive 3 standing replacement generations; final donor structure is exact-copied to 256 mates; 2048 donor structures are the independent final repeats; 6144 mutation births total. Frozen V2 classifier is unchanged. No world, fitness, Selection parent choice, pool widening, generation4, rate tuning, source/query-specific mutation, recombination or latent ownership is allowed. Simulation/Simulation.step remain zero.
