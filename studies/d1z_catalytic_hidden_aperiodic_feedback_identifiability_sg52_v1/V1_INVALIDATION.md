# SG-52A v1 invalidation — post-hoc clock-fit gate was over-strong

The first frozen development execution completed both sources, but one source
failed the hard gate `best_tick_periodic_accuracy_max_p96 <= 0.80`.

That diagnostic grants an observer the *entire future hidden schedule* and then
chooses, independently for every `tick mod p` residue, the majority hidden state
for the best `p <= 96`.  It therefore represents a post-hoc lookup table, not an
inherited/static tick-only policy available to the subject.  The subject cannot
read the hidden world seed/hash or future switches.

The physical and feedback-history results are preserved unchanged.  v2 keeps the
same hidden schedule, ordinary custody/contest physics, REST/SIGNAL recoding and
feedback-history helper, but treats the post-hoc periodic fit as descriptive only.
The hard shortcut control is the preregistered `clock-64` policy, fixed before
world execution and allowed to read only absolute episode/tick.  v1 is not
scientific evidence for feedback identifiability and is never silently regraded.
