import math
import statistics
from math import comb

from .generator import generate_tickets

CONFIGS = [
    ("random_thuan", "random", False),
    ("random+loc", "random", True),
    ("freq+loc", "freq", True),
    ("gap+loc", "gap", True),
    ("mix+loc", "mix", True),
]


def theoretical():
    total = comb(35, 5)
    probs = {k: comb(5, k) * comb(30, 5 - k) / total for k in range(6)}
    mean = sum(k * p for k, p in probs.items())
    return mean, sum(probs[k] for k in (3, 4, 5))


def run_backtest(draws, test_ratio=0.2, tickets_per_draw=10, seed=42):
    split = int(len(draws) * (1 - test_ratio))
    rows = []
    for name, strat, filt in CONFIGS:
        matches = []
        for i in range(split, len(draws)):
            actual = set(draws[i].main)
            ts = generate_tickets(draws[:i], tickets_per_draw, strat, filt, seed=seed + i)
            matches += [len(actual & set(t[0])) for t in ts]
        n = len(matches)
        mean = statistics.mean(matches)
        se = statistics.pstdev(matches) / math.sqrt(n)
        ge3 = sum(1 for m in matches if m >= 3) / n
        rows.append((name, n, mean, se, ge3))
    return split, rows
