"""Baseline agent: fixed spread, ignores inventory and toxic flow. Your smart agent must beat this."""
from src.sim.types import Fill, MarketState, Quote


class NaiveAgent:
    def __init__(self, half_spread: float = 0.1, size: int = 1):
        self.half_spread = half_spread
        self.size = size

    def quote(self, state: MarketState, inventory: int) -> Quote:
        return Quote(state.mid - self.half_spread, state.mid + self.half_spread, self.size, self.size)

    def on_fill(self, fill: Fill, state: MarketState) -> None:
        pass
