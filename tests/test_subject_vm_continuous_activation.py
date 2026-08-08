from pathlib import Path

from se.cfg import load_config
from se.runtime.sim import Simulation


def test_recall_metadata_without_emitted_token_does_not_block_next_tick(tmp_path: Path) -> None:
    cfg = load_config("configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json")
    sim = Simulation(cfg, tmp_path / "continuous", backend="cpu")
    sim.step()
    assert not sim.subject_vm.has_pending_thought_tokens
    sim.step()
    assert sim.tick == 2
    assert not sim.subject_vm.has_pending_thought_tokens
