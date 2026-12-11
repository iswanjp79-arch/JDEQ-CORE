import math
from bisect import bisect_right

def quantile_edges(reference: list[float], bins: int = 10) -> list[float]:
    if not reference or bins < 2: return []
    ordered = sorted(reference)
    n = len(ordered)
    return sorted(set(ordered[min(n - 1, (n * i) // bins)] for i in range(1, bins)))

class DriftStatistics:
    @staticmethod
    def calculate_psi(expected: list[float], actual: list[float], bins: int = 10, eps: float = 1e-4) -> float:
        if not expected or not actual: raise ValueError("INVALID_REFERENCE")
        edges = quantile_edges(expected, bins=bins)
        eff_bins = len(edges) + 1
        ec = [0] * eff_bins; ac = [0] * eff_bins
        for v in expected: ec[bisect_right(edges, v)] += 1
        for v in actual: ac[bisect_right(edges, v)] += 1
        return max(0.0, sum((max(ac[i]/len(actual), eps) - max(ec[i]/len(expected), eps)) * math.log(max(ac[i]/len(actual), eps) / max(ec[i]/len(expected), eps)) for i in range(eff_bins)))

    @staticmethod
    def ks_2samp(sample_a: list[float], sample_b: list[float]) -> tuple[float, float]:
        if not sample_a or not sample_b: raise ValueError("INVALID_REFERENCE")
        a, b = sorted(sample_a), sorted(sample_b); n, m = len(a), len(b)
        i = j = 0; d = 0.0
        while i < n and j < m:
            x = min(a[i], b[j])
            while i < n and a[i] <= x: i += 1
            while j < m and b[j] <= x: j += 1
            d = max(d, abs((i / n) - (j / m)))
        if d == 0.0: return 0.0, 1.0
        lam = math.sqrt((n * m) / (n + m)) * d; acc = 0.0
        for k in range(1, 100):
            t = ((-1) ** (k - 1)) * math.exp(-2.0 * (k ** 2) * (lam ** 2))
            acc += t
            if abs(t) < 1e-12: break
        return d, max(0.0, min(1.0, 2.0 * acc))

    @staticmethod
    def _reg_lower_gamma(a: float, x: float) -> float:
        if x <= 0.0 or a <= 0.0: return 0.0
        if x > a + 1.0: return 1.0 - DriftStatistics._reg_upper_gamma(a, x)
        term = 1.0 / a; total = term
        for n in range(1, 200):
            term *= x / (a + n); total += term
            if abs(term) < 1e-12 * abs(total): break
        return total * math.exp(-x + a * math.log(x) - math.lgamma(a))

    @staticmethod
    def _reg_upper_gamma(a: float, x: float) -> float:
        if x < a + 1.0: return 1.0 - DriftStatistics._reg_lower_gamma(a, x)
        b = x + 1.0 - a; c = 1.0 / 1e-30; d = 1.0 / b; h = d
        for i in range(1, 200):
            an = -i * (i - a); b += 2.0; d = an * d + b
            if abs(d) < 1e-30: d = 1e-30
            c = b + an / c
            if abs(c) < 1e-30: c = 1e-30
            d = 1.0 / d; delta = d * c; h *= delta
            if abs(delta - 1.0) < 1e-12: break
        return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h

    @staticmethod
    def chi2_sf(statistic: float, dof: int) -> float:
        if dof <= 0 or statistic <= 0.0: return 1.0
        return max(0.0, min(1.0, DriftStatistics._reg_upper_gamma(dof / 2.0, statistic / 2.0)))

    @staticmethod
    def chi_square_test(reference_counts: dict[str, int], current_counts: dict[str, int]) -> dict:
        cats = [c for c in sorted(set(reference_counts) | set(current_counts)) if reference_counts.get(c, 0) + current_counts.get(c, 0) > 0]
        if len(cats) < 2: return {"chi2": 0.0, "dof": 0, "p_value": 1.0, "cramers_v": 0.0, "reliable": False}
        rows = [[reference_counts.get(c, 0) for c in cats], [current_counts.get(c, 0) for c in cats]]
        r_tot = [sum(r) for r in rows]; grand = sum(r_tot)
        if 0 in r_tot or grand == 0: return {"chi2": 0.0, "dof": 0, "p_value": 1.0, "cramers_v": 0.0, "reliable": False}
        chi2 = 0.0; low_exp = False
        for col in range(len(cats)):
            c_tot = rows[0][col] + rows[1][col]
            for r in range(2):
                exp = (r_tot[r] * c_tot) / grand
                if exp < 5.0: low_exp = True
                chi2 += ((rows[r][col] - exp) ** 2) / exp
        dof = len(cats) - 1
        return {"chi2": chi2, "dof": dof, "p_value": DriftStatistics.chi2_sf(chi2, dof), "cramers_v": math.sqrt(chi2 / grand), "reliable": not low_exp}