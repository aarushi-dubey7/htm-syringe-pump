"""USD per complete build. Inputs are (minimum, most likely, maximum), pre-tax."""
import json
import numpy as np

SHARED = dict(stop=(9,14,22), wire_connectors=(8,12,20), plywood=(11,11,15),
              LED=(0,8,12), pump=(9,13,18), screws=(5,8,14),
              syringes_tips_tube=(15,22,32), henna=(8,12,20))
BELTS, SERVO, CONVERTER = (10,15,22), (14,19,25), (5,8,12)
EXTRAS = {
    'A': dict(motor=(9,13,18), driver=(5,9,13), belt_kit=BELTS),
    'B': dict(rods=(20,28,40), belts=BELTS, servo=SERVO, converter=CONVERTER),
    'C': dict(belts=BELTS, bearings=(8,12,16), converter=CONVERTER),
    'D': dict(servo=SERVO, converter=CONVERTER, belts=BELTS, bearings=(7,9,13),
              extra_plywood=(11,11,15)),
    'E': dict(spare_servo=(0,19,25)),
    'F': dict(servos=(28,36,48), converter=(12,19,26), joints=(5,6,12), rods=(5,8,14))
}
REPLACEMENT = (15,25,35)
RATE = 0.40
TAX_FACTOR = 1.10
RUNS, SEED = 20000, 9031


def likely(k):
    return round(TAX_FACTOR * sum(t[1] for t in (SHARED | EXTRAS[k]).values()), 2)


def summary(totals):
    q5, median, q95 = np.percentile(totals, [5,50,95])
    return {k:round(float(v), 4) for k,v in dict(
        p05_usd=q5, median_usd=median, p95_usd=q95,
        under_150_pct=100*np.mean(totals<150), under_200_pct=100*np.mean(totals<200)
    ).items()}


def simulate(runs=RUNS, seed=SEED):
    rng = np.random.default_rng(seed)
    def draw(parts):
        return sum(rng.triangular(*t, size=runs) for t in parts.values())
    shared = draw(SHARED)
    results = {}
    for k, parts in EXTRAS.items():
        pre_tax = shared + draw(parts)
        extra = (0 if k=='E' else
                 (rng.random(runs)<RATE) * rng.triangular(*REPLACEMENT, size=runs))
        results[k] = dict(likely_usd=likely(k), reuse=summary(TAX_FACTOR*pre_tax),
                          replacement_risk=summary(TAX_FACTOR*(pre_tax+extra)))
    return results


if __name__ == '__main__':
    print(json.dumps(simulate(), indent=2))


def audit(base):
    out = {}
    for label, count, seed in [('double',2*RUNS,SEED), ('reseed',RUNS,4512)]:
        ref = simulate(count,seed)
        diff = [(key, abs(a-ref[k][case][key]), a) for k in base
                for case in ('reuse','replacement_risk') for key,a in base[k][case].items()]
        usd = max(100*d/a for key,d,a in diff if key.endswith('usd'))
        pp = max(d for key,d,a in diff if key.endswith('pct'))
        out[label] = dict(runs=count, seed=seed, max_price_change_pct=round(usd,4),
                          max_probability_change_pp=round(pp,4), passed=max(usd,pp)<=5)
    return out
