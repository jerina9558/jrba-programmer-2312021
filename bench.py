"""Benchmark comparing list scan, binary_search, and set lookup."""

import random
import time

from algorithms import binary_search


# AI-assisted (Gemini), checked by me.
def run_benchmark():
    """Time 500 random lookups across four list sizes and print a summary table."""
    sizes = [1_000, 10_000, 100_000, 1_000_000]
    lookups = 500
    rng = random.Random(42)

    print(f"{'n':>10} | {'x in list (s)':>15} | {'binary_search (s)':>18} | {'x in set (s)':>14}")
    print("-" * 66)

    for n in sizes:
        items = list(range(n))
        items_set = set(items)
        targets = [rng.randint(0, n - 1) for _ in range(lookups)]

        start = time.perf_counter()
        for target in targets:
            _ = target in items
        list_time = time.perf_counter() - start

        start = time.perf_counter()
        for target in targets:
            binary_search(items, target)
        bs_time = time.perf_counter() - start

        start = time.perf_counter()
        for target in targets:
            _ = target in items_set
        set_time = time.perf_counter() - start

        print(f"{n:>10,} | {list_time:>15.6f} | {bs_time:>18.6f} | {set_time:>14.6f}")


if __name__ == "__main__":
    run_benchmark()
