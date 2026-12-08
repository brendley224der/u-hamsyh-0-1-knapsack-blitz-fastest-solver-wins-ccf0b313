#!/usr/bin/env python3
"""Exact 0/1 knapsack solver.

Reads one batch of cases from /input/<id>.in (the only file in /input) and
writes one answer line per case to /output/<id>.out. When /input holds no
.in file (local testing), reads stdin and writes stdout instead.

Standard library only. Every answer is the exact optimal integer value.

Method picked per case (all exact):
  * every usable item fits            -> sum of values
  * DP over capacities                 -> when n * W is small
  * DP over values (min weight)        -> when n * total value is small
  * meet in the middle                 -> when n is small
The bounty guarantees every case meets at least one of those bounds.
"""

import os
import sys
from bisect import bisect_right

INF64 = 1 << 62


def dp_weight(items, W):
    """Max value with capacity W; cost n * W cell updates."""
    dp = [0] * (W + 1)
    for wt, v in items:
        if v == 0 or wt > W:
            continue
        d = dp
        for w in range(W, wt - 1, -1):
            nv = d[w - wt] + v
            if nv > d[w]:
                d[w] = nv
    return dp[W]


def dp_value(items, W, sum_v):
    """Min weight for each exact value; answer is the largest value whose
    min weight fits in W. Cost n * sum_v cell updates."""
    dp = [INF64] * (sum_v + 1)
    dp[0] = 0
    for wt, v in items:
        if v == 0:
            continue
        d = dp
        for x in range(sum_v, v - 1, -1):
            nw = d[x - v] + wt
            if nw < d[x]:
                d[x] = nw
    d = dp
    for x in range(sum_v, -1, -1):
        if d[x] <= W:
            return x
    return 0


def meet_in_middle(items, W):
    """Exact meet in the middle; cost ~2 ** (n / 2)."""
    n = len(items)
    half = n // 2
    right = items[half:]
    pairs = [(0, 0)]
    for wt, v in right:
        pairs += [(w + wt, val + v) for w, val in pairs if w + wt <= W]
    pairs.sort()
    rw = []
    rv = []
    best = -1
    last_w = None
    for w, val in pairs:
        if val <= best:
            continue
        if w == last_w:
            rv[-1] = val
        else:
            rw.append(w)
            rv.append(val)
            last_w = w
        best = val
    left = items[:half]
    lpairs = [(0, 0)]
    for wt, v in left:
        lpairs += [(w + wt, val + v) for w, val in lpairs if w + wt <= W]
    ans = 0
    for w, val in lpairs:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = val + rv[i]
            if tot > ans:
                ans = tot
    return ans


def sparse_frontier(items, W):
    """Exact Pareto-frontier DP; last resort when no bounded method applies
    (the bounty guarantees every case meets a bound, so this never runs on
    a graded case, but it never crashes on an unbounded one either)."""
    frontier = [(0, 0)]
    for wt, v in items:
        if v == 0 or wt > W:
            continue
        cand = [(w + wt, val + v) for w, val in frontier if w + wt <= W]
        merged = sorted(frontier + cand)
        new = []
        best = -1
        for w, val in merged:
            if val > best:
                best = val
                new.append((w, val))
        frontier = new
    return frontier[-1][1] if frontier else 0


def solve_case(items, W):
    """items: usable items only (1 <= weight <= W, value >= 1)."""
    n = len(items)
    if n == 0 or W <= 0:
        return 0
    total_w = 0
    total_v = 0
    for wt, v in items:
        total_w += wt
        total_v += v
        if total_w > W:
            break
    if total_w <= W:
        return total_v
    sum_v = 0
    for _, v in items:
        sum_v += v
    inf = float("inf")
    cost_w = n * (W + 1) if W <= 2_000_000 else inf
    cost_v = n * (sum_v + 1) if sum_v <= 2_000_000 else inf
    if n <= 34:
        cost_m = (1 << (n // 2)) * 10 + (1 << (n - n // 2)) * 4
    else:
        cost_m = inf
    best = cost_w
    if cost_v < best:
        best = cost_v
    if cost_m < best:
        best = cost_m
    if best == inf:
        return sparse_frontier(items, W)
    if cost_w == best:
        return dp_weight(items, W)
    if cost_v == best:
        return dp_value(items, W, sum_v)
    return meet_in_middle(items, W)


def solve_all(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        n = nums[i]
        W = nums[i + 1]
        i += 2
        items = []
        base = 0
        for _ in range(n):
            w = nums[i]
            v = nums[i + 1]
            i += 2
            if v == 0:
                continue
            if w == 0:
                base += v
                continue
            if w <= W:
                items.append((w, v))
        out.append(str(base + solve_case(items, W)))
    return ("\n".join(out) + "\n").encode()


def main():
    # The sandbox mounts the batch at /input and the answers at /output; the
    # process driver passes the same directories through env vars instead.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    try:
        names = [nm for nm in os.listdir(in_dir) if nm.endswith(".in")]
    except OSError:
        names = []
    if names:
        names.sort()
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve_all(data)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(solve_all(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
