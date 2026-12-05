"""Shared data types used by the market simulator and the agent."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Quote:
    """Prices the agent is willing to trade at this step."""
    bid: float          # agent BUYS at this price
    ask: float          # agent SELLS at this price
    bid_size: int = 1   # 0 = not buying this step
    ask_size: int = 1   # 0 = not selling this step


@dataclass(frozen=True)
class Fill:
    """One executed trade, described from the AGENT's point of view."""
    step: int
    side: str       # "buy" (agent bought) or "sell" (agent sold)
    price: float
    size: int
    trader: str     # "noise" or "informed"


@dataclass(frozen=True)
class MarketState:
    """What the agent is allowed to see each step (no future prices!)."""
    step: int
    mid: float
    total_steps: int
