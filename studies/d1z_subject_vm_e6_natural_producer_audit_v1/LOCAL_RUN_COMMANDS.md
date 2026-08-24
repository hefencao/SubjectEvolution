# Local run contract

Verify `target.json` before every source run.  Run each frozen seed with
`run_diagnostic.py --target <target.json> --output-root <external-root> --seed
<seed> --ticks 64`.  The output root must be outside the project tree.

The runner is a recording-only observer.  It may not be used to select sources,
alter the graph, change the panel, or feed operation statistics into SubjectVM,
policy, world settlement, plasticity, or lifecycle.
