"""Runs one agent through one simulated market and records everything."""
from dataclasses import dataclass

import numpy as np

from .config import SimConfig
from .market import Market
from .types import Fill


@dataclass
class SimResult:
    pnl: np.ndarray          # mark-to-market profit after each step
    inventory: np.ndarray    # position after each step
    fills: list[Fill]
    final_cash: float
    final_inventory: int
    final_mid: float


def run_simulation(agent, config: SimConfig) -> SimResult:
    market = Market(config)
    cash, inventory = 0.0, 0
    pnl = np.zeros(config.n_steps)
    inv_hist = np.zeros(config.n_steps, dtype=int)
    all_fills: list[Fill] = []

    for t in range(config.n_steps):
        state = market.state(t)
        quote = agent.quote(state, inventory)   # engine owns the true inventory
        fills = market.step(t, quote)
        for f in fills:
            if f.side == "buy":
                cash -= f.price * f.size
                inventory += f.size
            else:
                cash += f.price * f.size
                inventory -= f.size
            agent.on_fill(f, state)
        all_fills.extend(fills)
        pnl[t] = cash + inventory * state.mid    # value holdings at current price
        inv_hist[t] = inventory

    return SimResult(pnl, inv_hist, all_fills, cash, inventory, float(market.path[config.n_steps - 1]))
