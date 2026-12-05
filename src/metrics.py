"""Performance numbers for a simulation result."""
import numpy as np

from src.sim.engine import SimResult


def summarize(result: SimResult) -> dict:
    pnl = result.pnl
    step_pnl = np.diff(pnl, prepend=0.0)
    std = step_pnl.std()
    sharpe = float(step_pnl.mean() / std * np.sqrt(len(step_pnl))) if std > 0 else 0.0
    max_drawdown = float(np.max(np.maximum.accumulate(pnl) - pnl))
    return {
        "final_pnl": round(float(pnl[-1]), 2),
        "sharpe": round(sharpe, 2),
        "max_drawdown": round(max_drawdown, 2),
        "max_abs_inventory": int(np.max(np.abs(result.inventory))),
        "fills_noise": sum(f.trader == "noise" for f in result.fills),
        "fills_informed": sum(f.trader == "informed" for f in result.fills),
    }
