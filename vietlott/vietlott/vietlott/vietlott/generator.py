import random

from .analysis import (MAIN_RANGE, SPECIAL_RANGE, current_gaps, frequency,
                       special_frequency, sum_percentiles)

STRATEGIES = ("random", "freq", "gap", "mix")


def build_weights(draws, strategy):
    nums = list(MAIN_RANGE)
    if strategy == "random" or not draws:
        return {n: 1.0 for n in nums}
    f, g = frequency(draws), current_gaps(draws)
    fw = {n: f[n] + 1 for n in nums}
    gw = {n: g[n] + 1 for n in nums}
    if strategy == "freq":
        return fw
    if strategy == "gap":
        return gw
    sf, sg = sum(fw.values()), sum(gw.values())
    return {n: fw[n] / sf + gw[n] / sg for n in nums}


def weighted_sample(weights, k, rng):
    pool, out = dict(weights), []
    for _ in range(k):
        r = rng.uniform(0, sum(pool.values()))
        acc = 0.0
        for n, w in pool.items():
            acc += w
            if r <= acc:
                break
        out.append(n)
        del pool[n]
    return sorted(out)


def longest_run(nums):
    best = run = 1
    for a, b in zip(nums, nums[1:]):
        run = run + 1 if b == a + 1 else 1
        best = max(best, run)
    return best


def passes_filters(nums, lo, hi):
    odd = sum(n % 2 for n in nums)
    return 2 <= odd <= 3 and lo <= sum(nums) <= hi and longest_run(nums) <= 2


def generate_tickets(draws, count=5, strategy="mix", use_filters=True, seed=None):
    rng = random.Random(seed)
    w = build_weights(draws, strategy)
    lo, hi = sum_percentiles(draws)
    if strategy == "random" or not draws:
        sw = [1] * len(SPECIAL_RANGE)
    else:
        sf = special_frequency(draws)
        sw = [sf[n] + 1 for n in SPECIAL_RANGE]
    tickets, seen, tries = [], set(), 0
    while len(tickets) < count and tries < count * 5000:
        tries += 1
        nums = weighted_sample(w, 5, rng)
        key = tuple(nums)
        if key in seen:
            continue
        if use_filters and not passes_filters(nums, lo, hi):
            continue
        seen.add(key)
        special = rng.choices(list(SPECIAL_RANGE), weights=sw)[0]
        tickets.append((nums, special))
    return tickets
