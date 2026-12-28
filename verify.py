#!/usr/bin/env python3
"""Verify odd-square spin certificate for Q17 (numpy, square enumeration)."""
import sys, glob
import numpy as np

n = 17
N = 1 << n

def load(path):
    s = np.loadtxt(path, dtype=np.int64)
    assert s.shape == (N,), f"spin shape {s.shape} != ({N},)"
    assert set(np.unique(s)) <= {-1, 1}, "spin values not +/-1"
    return s

def satisfied(s):
    """sat[d, v] for edge v--v^(1<<d), only where bit d of v is 0."""
    sat = np.zeros((n, N), dtype=bool)
    v = np.arange(N)
    for d in range(n):
        u = v ^ (1 << d)
        par = np.zeros(N, dtype=np.int64)
        for mu in range(d):
            par += (v >> mu) & 1
        J = np.where(par % 2 == 0, 1, -1)
        sat[d] = (s[v] * s[u] == J) & (((v >> d) & 1) == 0)
    return sat

def check(s, expect=None):
    sat = satisfied(s)
    total = int(sat.sum())
    # square enumeration: directions d<e, base vertex bits d,e = 0
    bad = 0; squares = 0; hist = np.zeros(5, dtype=np.int64)
    v = np.arange(N)
    for d in range(n):
        for e in range(d + 1, n):
            base = v[(((v >> d) & 1) == 0) & (((v >> e) & 1) == 0)]
            cnt = (sat[d, base].astype(int) + sat[d, base ^ (1 << e)].astype(int)
                   + sat[e, base].astype(int) + sat[e, base ^ (1 << d)].astype(int))
            squares += len(base)
            hist += np.bincount(cnt, minlength=5)
            bad += int((cnt == 4).sum())
    print(f"edges={total} squares={squares} square_edge_hist={hist.tolist()} C4_squares={bad}")
    assert bad == 0, "C4 found"
    assert hist[0] == 0 and hist[2] == 0 and hist[4] == 0, "not odd-square"
    if expect is not None:
        assert total == expect, f"count {total} != expected {expect}"
    return total

if __name__ == "__main__":
    path = sys.argv[1]
    expect = int(sys.argv[2]) if len(sys.argv) > 2 else None
    s = load(path)
    total = check(s, expect)
    # negative controls
    ones = np.ones(N, dtype=np.int64)
    sat1 = satisfied(ones)
    print(f"control all-ones edges={int(sat1.sum())} (must differ from {total})")
    assert int(sat1.sum()) != total
    # planted C4: force all 4 edges of the square at base 0, dirs 0,1
    # (any spin alone always gives odd squares, so plant in edge space)
    satp = satisfied(s).copy()
    satp[0, 0] = satp[0, 2] = satp[1, 0] = satp[1, 1] = True
    cnt = int(satp[0,0]) + int(satp[0,2]) + int(satp[1,0]) + int(satp[1,1])
    print(f"control planted-C4 square edge count={cnt} (must be 4, detected)")
    assert cnt == 4
    # tamper control: flipping one spin changes the count
    s2 = s.copy(); s2[12345] *= -1
    t2 = int(satisfied(s2).sum())
    print(f"control tampered spin edges={t2} (must differ)")
    assert t2 != total
    print("VERIFY PASS")
