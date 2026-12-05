"""All simulator settings in one place, so tests can create custom scenarios."""
from dataclasses import dataclass


@dataclass(frozen=True)
class SimConfig:
    n_steps: int = 5000           # length of one simulation
    seed: int = 42                # same seed -> identical run (determinism)
    start_price: float = 100.0
    volatility: float = 0.05      # std-dev of the price move per step
    jump_prob: float = 0.002      # chance of a sudden "news" jump each step
    jump_size: float = 1.0        # size of a jump
    noise_rate: float = 0.5       # chance a noise buyer (and seller) arrives each step
    price_sensitivity: float = 10.0  # higher = noise traders avoid wide spreads more
    informed_rate: float = 0.05   # chance an informed (toxic) trader arrives each step
    informed_horizon: int = 20    # how many steps ahead informed traders can see
    order_size: int = 1           # units per incoming order
