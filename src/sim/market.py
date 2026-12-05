"""Simulated market with good (noise) and toxic (informed) traders."""
import numpy as np

from .config import SimConfig
from .types import Fill, MarketState, Quote


class Market:
    def __init__(self, config: SimConfig):
        self.cfg = config
        self.rng = np.random.default_rng(config.seed)
        self.path = self._generate_price_path()

    def _generate_price_path(self) -> np.ndarray:
        """Random walk + rare jumps. Generated up front so informed traders can 'see the future'."""
        c = self.cfg
        n = c.n_steps + c.informed_horizon + 1
        moves = self.rng.normal(0.0, c.volatility, n)
        is_jump = self.rng.random(n) < c.jump_prob
        jump_dir = self.rng.choice([-1.0, 1.0], n)
        moves += is_jump * jump_dir * c.jump_size
        moves[0] = 0.0
        return np.maximum(c.start_price + np.cumsum(moves), 1.0)

    def state(self, t: int) -> MarketState:
        return MarketState(step=t, mid=float(self.path[t]), total_steps=self.cfg.n_steps)

    def step(self, t: int, quote: Quote | None) -> list[Fill]:
        """Send incoming traders to the agent's quote; return the resulting fills."""
        c = self.cfg
        # Draw ALL random numbers every step, whatever the quote is. This way two different
        # agents with the same seed face exactly the same traders -> a fair comparison.
        arrive = self.rng.random(2)      # [noise buyer, noise seller]
        accept = self.rng.random(2)
        informed_arrives = self.rng.random() < c.informed_rate

        if quote is None:
            return []
        if not quote.bid < quote.ask:
            raise ValueError(f"Invalid quote: bid {quote.bid} must be below ask {quote.ask}")
        if quote.bid_size < 0 or quote.ask_size < 0:
            raise ValueError("Quote sizes must be non-negative")

        mid = self.path[t]
        fills: list[Fill] = []

        # Noise traders: random direction, less likely to trade if the price is far from mid.
        if arrive[0] < c.noise_rate:
            if accept[0] < np.exp(-c.price_sensitivity * max(quote.ask - mid, 0.0)):
                fills += self._fill(t, "buy", quote, "noise")
        if arrive[1] < c.noise_rate:
            if accept[1] < np.exp(-c.price_sensitivity * max(mid - quote.bid, 0.0)):
                fills += self._fill(t, "sell", quote, "noise")

        # Informed trader: knows the future price and only trades when the agent is wrong.
        if informed_arrives:
            future = self.path[t + c.informed_horizon]
            if future > quote.ask:
                fills += self._fill(t, "buy", quote, "informed")
            elif future < quote.bid:
                fills += self._fill(t, "sell", quote, "informed")
        return fills

    def _fill(self, t: int, trader_side: str, quote: Quote, trader: str) -> list[Fill]:
        """A trader BUYING hits the agent's ask (agent sells), and vice versa."""
        if trader_side == "buy":
            size = min(self.cfg.order_size, quote.ask_size)
            return [Fill(t, "sell", quote.ask, size, trader)] if size > 0 else []
        size = min(self.cfg.order_size, quote.bid_size)
        return [Fill(t, "buy", quote.bid, size, trader)] if size > 0 else []
