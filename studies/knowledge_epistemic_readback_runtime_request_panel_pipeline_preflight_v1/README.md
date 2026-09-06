# Natural epistemic readback runtime-request panel pipeline preflight v1

Development-only exact-F1 pipeline preflight. Fixed seed 5201 is run once as the current baseline F1 harness and once with the already-accepted packet+ingress+readback composition. Both runs stop only because validation catches the same shared ObjectiveItem dead-target lifecycle defect. No fresh family, formal evidence, request qualification, utility claim, Selection or V7 is produced here.

The blocker is generic: a live owner can retain ObjectiveItems targeting an entity that dies later in the same world step. `SubjectVMRuntime.release_deaths()` clears the dead owner's own working-set row, but other live rows are not invalidated before the end-of-step owner invariant executes. The next unit must review and repair that shared lifecycle rather than weakening validation or changing the F1 seed.
