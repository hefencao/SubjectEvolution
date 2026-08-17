# PRED-G0 fixed-topology feature generalization

Development-only leave-one-out assay for production SubjectVM prediction generalization. It reuses the PRED-P1 Objective-Fact owner plus ordinary Subject Graph edge learned deltas; no second generalization network, Action/value owner, or topology evolution is admitted.

The four visible contexts are `(-1,-1)`, `(-1,+1)`, `(+1,-1)`, `(+1,+1)` with frozen relation `y = 0.75*x1 + 0.25*x2`. Each of 8 seeds withholds one context from all outcome settlements and probes it only after training on the other three.
