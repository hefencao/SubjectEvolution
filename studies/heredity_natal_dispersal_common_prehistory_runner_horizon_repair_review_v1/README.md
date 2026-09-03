# Common-prehistory runner horizon repair review v1

Zero-Simulation source-first review of the v0.515 formal halt. It binds the consumed 414xxx halt evidence and frozen v0.514 runner, compares replay-config validation strategies, and admits only exact equality against the checkpoint source config after applying the explicitly declared replay override (`run.ticks <- final_tick`). It does not mutate the frozen runner or authorize a fresh panel.
