import pytest

from src.agent.naive import NaiveAgent
from src.sim.config import SimConfig
from src.sim.engine import run_simulation
from src.sim.market import Market
from src.sim.types import Quote


def test_same_seed_gives_identical_run():
    a = run_simulation(NaiveAgent(), SimConfig(seed=7))
    b = run_simulation(NaiveAgent(), SimConfig(seed=7))
    assert a.fills == b.fills
    assert (a.pnl == b.pnl).all()


def test_accounting_matches_fills():
    """Rebuild cash and inventory from the fill list; they must match the engine exactly."""
    r = run_simulation(NaiveAgent(), SimConfig(seed=3))
    cash = sum(-f.price * f.size if f.side == "buy" else f.price * f.size for f in r.fills)
    inventory = sum(f.size if f.side == "buy" else -f.size for f in r.fills)
    assert inventory == r.final_inventory
    assert cash == pytest.approx(r.final_cash, abs=1e-6)
    assert r.pnl[-1] == pytest.approx(cash + inventory * r.final_mid, abs=1e-6)


def test_crossed_quote_is_rejected():
    with pytest.raises(ValueError):
        Market(SimConfig()).step(0, Quote(bid=101.0, ask=100.0))


def test_zero_size_quote_never_fills():
    class Silent(NaiveAgent):
        def quote(self, state, inventory):
            return Quote(state.mid - 0.1, state.mid + 0.1, 0, 0)

    assert run_simulation(Silent(), SimConfig(seed=1)).fills == []


def test_informed_traders_make_naive_agent_lose():
    """Sanity check of the simulator: pure toxic flow must hurt a fixed-spread agent."""
    cfg = SimConfig(seed=11, noise_rate=0.0, informed_rate=0.5)
    assert run_simulation(NaiveAgent(), cfg).pnl[-1] < 0
