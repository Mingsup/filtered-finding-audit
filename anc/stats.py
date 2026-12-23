"""Recompute the statistics reported in the paper from mathematics alone (standard library only).

Each check prints the reported value, the recomputed value and OK/DIFF. Nothing here uses lost
archive data; values that need lost data (e.g. the kappa coefficients) are not attempted.
Usage: python reconstruction/stats.py
"""
from fractions import Fraction
from itertools import product
from math import comb

ALPHA = 0.05


def binom_cdf(k, n, p):
    """P(X <= k) for X ~ Binomial(n, p); k may be < 0."""
    if k < 0:
        return 0.0
    return sum(comb(n, j) * p**j * (1 - p) ** (n - j) for j in range(0, min(k, n) + 1))


def _bisect(f, lo=0.0, hi=1.0, it=200):
    """Root of a monotone function f on [lo, hi] by bisection (f(lo) and f(hi) differ in sign)."""
    flo = f(lo)
    for _ in range(it):
        mid = (lo + hi) / 2
        fm = f(mid)
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return (lo + hi) / 2


def clopper_pearson(x, n, alpha=ALPHA):
    """Exact (Clopper-Pearson) two-sided interval for a binomial proportion."""
    lower = 0.0 if x == 0 else _bisect(lambda p: (1 - binom_cdf(x - 1, n, p)) - alpha / 2)
    upper = 1.0 if x == n else _bisect(lambda p: binom_cdf(x, n, p) - alpha / 2)
    return lower, upper


def mcnemar_exact(b, c):
    """Exact two-sided McNemar p-value: 2 * P(X <= min(b, c)), X ~ Bin(b + c, 1/2), capped at 1."""
    n, k = b + c, min(b, c)
    tail = Fraction(sum(comb(n, j) for j in range(k + 1)), 2**n)
    return min(Fraction(1), 2 * tail)


def psa(n_a, n_b, n_both):
    """Positive specific agreement 2|A∩B| / (|A| + |B|)."""
    return Fraction(2 * n_both, n_a + n_b)


def fig3_curves(max_n=40):
    """Interval widths at sizes where the observed share is a whole count (Figure 3)."""
    curves = {}
    for share in (Fraction(1, 5), Fraction(1, 2)):
        pts = []
        for n in range(1, max_n + 1):
            x = share * n
            if x.denominator == 1 and n >= 4:
                lo, hi = clopper_pearson(int(x), n)
                pts.append((n, hi - lo))
        curves[f"observed {int(share * 100)}%"] = pts
    return curves


def batch_position_tail():
    """P(sum of three iid uniform positions on 1..10 >= 29)."""
    hits = sum(1 for t in product(range(1, 11), repeat=3) if sum(t) >= 29)
    return Fraction(hits, 1000)


def _check(label, reported, value, tol=0.005):
    ok = abs(float(reported) - float(value)) <= tol
    print(f"{'OK  ' if ok else 'DIFF'} {label}: reported {reported}, recomputed {value}")
    return ok


def main():
    results = []
    lo, hi = clopper_pearson(5, 15)
    results.append(_check("Clopper-Pearson 95% lower, 5/15", 0.12, round(lo, 4)))
    results.append(_check("Clopper-Pearson 95% upper, 5/15", 0.62, round(hi, 4)))

    p60 = mcnemar_exact(6, 0)
    results.append(_check("McNemar exact two-sided, 6:0", 0.031, round(float(p60), 5), tol=0.0005))
    p81 = mcnemar_exact(8, 1)
    results.append(_check("McNemar exact two-sided, 8:1", 0.039, round(float(p81), 5), tol=0.0005))
    print(f"     exact fractions: 6:0 -> {p60}, 8:1 -> {p81}")

    # Claim in main.pdf (2026-12-10): 'reaches a two-sided p < 0.05 only when at least six
    # discordant references all favor one system'. List every split with p < 0.05 up to 12 discordant.
    sig = [(b, c) for n in range(1, 13) for c in range(0, n + 1) for b in [n - c]
           if b >= c and mcnemar_exact(b, c) < Fraction(1, 20)]
    print("     splits (b>=c, b+c<=12) with exact p < 0.05:", sig)
    mixed = [s for s in sig if s[1] > 0]
    print(f"     -> smallest one-sided split: {min(s for s in sig if s[1] == 0)}; "
          f"mixed splits also significant: {mixed[:4]} ...")

    results.append(_check("Positive specific agreement, complete matches", 1, psa(2, 2, 2)))
    v = psa(22, 4, 4)
    results.append(_check("Positive specific agreement incl. partial (Claude 22, Terra 4, both 4)", 0.31, round(float(v), 4)))
    print(f"     exact: {v} = 8/26")

    t = batch_position_tail()
    results.append(_check("P(three omission positions sum >= 29)", 0.004, float(t), tol=1e-9))
    print(f"     exact: {t}")

    curves = fig3_curves()
    for name, pts in curves.items():
        print(f"     Figure 3 {name}: " + ", ".join(f"n={n}:{w:.3f}" for n, w in pts))
    print(f"\n{sum(results)}/{len(results)} checks agree with the reported values.")
    return curves


if __name__ == "__main__":
    main()
