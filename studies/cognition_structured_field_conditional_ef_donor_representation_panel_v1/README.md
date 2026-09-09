# Structured-field conditional E/F donor representation panel v1

This directory freezes the v0.973 source-conditioned H128 donor panel. The
preregistration/validation path is zero-H128: `preexec.py` calls only static
contract validation. `run_panel.py` is single-use and must only run after the
clean preregistration commit; its external result root is consumed on creation.

E tests four physical raw-resource coordinates 1..4. F tests four identity-
independent lifecycle target roles represented by the existing neutral 6D
working-set descriptors. The source asset is the hidden/outcome-blind v0.972
snapshot. No founder genesis or source mutation occurs inside the task.
