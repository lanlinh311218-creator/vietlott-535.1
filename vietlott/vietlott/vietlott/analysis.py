from collections import Counter
from itertools import combinations

MAIN_RANGE = range(1, 36)
SPECIAL_RANGE = range(1, 13)
CHI2_CRITICAL_DF34_5PCT = 48.60


def frequency(draws):
    c = Counter(n for d in draws for n in d.main)
    return {n: c.get(n, 0) for n in MAIN_RANGE}


def special_frequency(draws):
    c = Counter(d.special for d in draws)
    return {n: c.get(n, 0) for n in SPECIAL_RANGE}


def current_gaps(draws):
    gap = {n: len(draws) for n in MAIN_RANGE}
    for i, d in enumerate(draws):
        for n in d.main:
            gap[n] = len(draws) - 1 - i
    return gap


def top_pairs(draws, top=10):
    c = Counter()
    for d in draws:
        c.update(combinations(sorted(d.main), 2))
    return c.most_common(top)


def odd_distribution(draws):
    c = Counter(sum(n % 2 for n in d.main) for d in draws)
    return {k: c.get(k, 0) for k in range(6)}


def sum_percentiles(draws, lo=10, hi=90):
    if len(draws) < 30:
        return 50, 130
    sums = sorted(sum(d.main) for d in draws)
    return sums[int(len(sums) * lo / 100)], sums[min(len(sums) - 1, int(len(sums) * hi / 100))]


def chi_square_uniform(draws):
    freq = frequency(draws)
    expected = sum(freq.values()) / 35
    stat = sum((v - expected) ** 2 / expected for v in freq.values())
    return stat, CHI2_CRITICAL_DF34_5PCT
