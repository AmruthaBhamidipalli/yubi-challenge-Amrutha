from src.agent.naive import NaiveAgent
from src.metrics import summarize
from src.sim.config import SimConfig
from src.sim.engine import run_simulation


def main():
    config = SimConfig()
    result = run_simulation(NaiveAgent(), config)
    print("=== Naive agent (fixed spread) ===")
    for key, value in summarize(result).items():
        print(f"{key:>18}: {value}")


if __name__ == "__main__":
    main()
