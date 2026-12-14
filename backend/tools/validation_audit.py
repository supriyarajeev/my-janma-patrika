"""Figures for the validation audit documents. Reads the production functions. Changes nothing. Every birth is invented or random.

    python tools/validation_audit.py            prints one JSON object
"""
from __future__ import annotations

import json
import math
import random
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import twin_sensitivity as tw                                # noqa: E402
from jyotisha import guide, interpret                        # noqa: E402
from jyotisha.birth import BirthInput                        # noqa: E402
from jyotisha.chart import build_bundle                      # noqa: E402
from jyotisha.dasha import vimshottari                       # noqa: E402
from jyotisha.vargas import VARGAS, varga_sign               # noqa: E402

PLACES = [(d.latitude, d.longitude, d.place) for d in tw.EXTENDED]


def random_births(n: int, seed: int):
    rng = random.Random(seed)
    for _ in range(n):
        la, lo, name = rng.choice(PLACES)
        day = date(1930, 1, 1) + timedelta(days=rng.randrange(0, 33000))
        yield tw.Dataset(name, day, la, lo, name, [time(rng.randrange(1, 23), rng.randrange(60), 0)])


def independent_dasha(moon_lon: float, birth: datetime, year_days: float):
    """Written from the textbook description with ordinary floating point. Shares nothing with jyotisha/dasha.py."""
    span = 360.0 / 27.0
    lon = moon_lon % 360.0
    n = int(lon // span)
    done = (lon - n * span) / span
    order = tw.DASHA_ORDER
    i = n % 9
    t0 = -done * tw.DASHA_YEARS[order[i]] * year_days
    out = []
    for k in range(9):
        md = order[(i + k) % 9]
        md_len = tw.DASHA_YEARS[md] * year_days
        a0 = t0
        for j in range(9):
            ad = order[(i + k + j) % 9]
            ad_len = md_len * tw.DASHA_YEARS[ad] / 120.0
            p0 = a0
            for m in range(9):
                pd = order[(i + k + j + m) % 9]
                pd_len = ad_len * tw.DASHA_YEARS[pd] / 120.0
                out.append((md, ad, pd, birth + timedelta(days=p0), birth + timedelta(days=p0 + pd_len)))
                p0 += pd_len
            a0 += ad_len
        t0 += md_len
    return out


def dasha_audit(n=200):
    worst, rows = 0.0, 0
    for ds in random_births(n, 11):
        s = tw.snapshot(ds, ds.times[0])
        ref = independent_dasha(s["planets"]["Moon"]["longitude"], tw._dt(s["utc"]), 365.25)
        assert len(ref) == len(s["dasha"]["pd"]) == 729
        for (m, a, p, st, en), row in zip(ref, s["dasha"]["pd"]):
            assert (m, a, p) == tuple(row[:3]), (ds.day, m, a, p, row)
            worst = max(worst, abs((tw._dt(row[3]) - st).total_seconds()), abs((tw._dt(row[4]) - en).total_seconds()))
            rows += 1
    per_min = {}
    for lord, years in tw.DASHA_YEARS.items():
        per_deg = years * 365.25 / (360 / 27)
        per_min[lord] = [round(per_deg * sp / 1440, 2) for sp in (11.8, 13.18, 15.4)]
    ds = tw.EXTENDED[0]
    a, b = tw.snapshot(ds, time(23, 3, 45)), tw.snapshot(ds, time(23, 3, 46))
    sun_a = next(m for m in a["dasha"]["md"] if m[0] == "Sun")
    sun_b = next(m for m in b["dasha"]["md"] if m[0] == "Sun")
    years = {}
    for label, yd in (("365.25 (application)", 365.25), ("365.2425 (Gregorian mean, a Jagannatha Hora option)", 365.2425), ("365.2422 (tropical)", 365.2422),
                      ("365.2564 (sidereal)", 365.2564), ("360 (savana)", 360.0)):
        years[label] = {age: round((yd - 365.25) * age, 2) for age in (20, 40, 60, 80)}
    first = tw.snapshot(ds, time(10, 0, 0))
    second = tw.snapshot(ds, time(10, 2, 0))
    moon_move = tw._sep(second["planets"]["Moon"]["longitude"], first["planets"]["Moon"]["longitude"])
    by_hand = {"moon_10_00": first["planets"]["Moon"]["longitude"], "moon_10_02": second["planets"]["Moon"]["longitude"], "moved_deg": moon_move,
               "nakshatra_index": int(first["planets"]["Moon"]["longitude"] // (360 / 27)), "start_of_nakshatra": int(first["planets"]["Moon"]["longitude"] // (360 / 27)) * 360 / 27,
               "elapsed_fraction_10_00": (first["planets"]["Moon"]["longitude"] % (360 / 27)) / (360 / 27),
               "balance_days_by_hand_10_00": (1 - (first["planets"]["Moon"]["longitude"] % (360 / 27)) / (360 / 27)) * 20 * 365.25,
               "balance_days_engine_10_00": first["dasha"]["balance_days"],
               "days_per_degree_venus": 20 * 365.25 / (360 / 27), "shift_days_by_hand": moon_move * 20 * 365.25 / (360 / 27),
               "shift_days_engine": first["dasha"]["balance_days"] - second["dasha"]["balance_days"],
               "moon_speed_deg_per_day": first["planets"]["Moon"]["speed_deg_per_day"]}
    return {"charts": n, "periods_compared": rows, "worst_seconds": worst, "days_shift_per_minute_of_birth_time_slow_mean_fast_moon": per_min,
            "boundary": {"before": {"lord": a["dasha"]["lord"], "fraction": a["dasha"]["fraction"], "sun_md": sun_a[1:]},
                         "after": {"lord": b["dasha"]["lord"], "fraction": b["dasha"]["fraction"], "sun_md": sun_b[1:]},
                         "sun_end_gap_seconds": (tw._dt(sun_b[2]) - tw._dt(sun_a[2])).total_seconds()},
            "year_convention_days_difference_from_365_25_at_age": years, "by_hand": by_hand}


def yoga_audit(n=1000):
    fired, status, tier, expr, per_chart = Counter(), Counter(), Counter(), Counter(), []
    for ds in random_births(n, 5):
        b = build_bundle(BirthInput(ds.day, ds.times[0], ds.latitude, ds.longitude, ds.place, None, None), now=tw.NOW)
        ids = [r["rule_id"] for r in b["rules"]]
        fired.update(ids)
        per_chart.append(sum(1 for i in ids if i.startswith("YOGA_")))
        b["yogas"] = guide.yoga_audit(b)
        for y in b["yogas"]:
            status[(y["rule_id"], y["status"])] += 1
        for y in interpret.yogas(b, tw.NOW)["established"]:
            tier[(y["rule_id"], y["tier"])] += 1
            expr[y["expression"]] += 1
    rules = sorted({k[0] for k in status})
    return {"charts": n, "rules_in_audit": rules, "percent_of_charts_formed": {r: round(100 * fired[r] / n, 1) for r in sorted(fired, key=lambda r: -fired[r])},
            "named_yogas_per_chart": {"mean": round(sum(per_chart) / n, 2), "none": per_chart.count(0), "max": max(per_chart),
                                      "distribution": dict(sorted(Counter(per_chart).items()))},
            "tier_percent_when_formed": {r: {t: round(100 * tier[(r, t)] / max(1, sum(v for (rr, _), v in tier.items() if rr == r)), 1)
                                             for t in ("well supported", "qualified", "weakened")} for r in rules if any(k[0] == r for k in tier)},
            "expression": dict(expr), "partial": {r: status[(r, "Partially met")] for r in rules if status[(r, "Partially met")]}}


def varga_usage(n=300):
    used, total, nav, labels = Counter(), Counter(), 0, Counter()
    for ds in random_births(n, 21):
        b = build_bundle(BirthInput(ds.day, ds.times[0], ds.latitude, ds.longitude, ds.place, None, None), now=tw.NOW)
        b["yogas"] = guide.yoga_audit(b)
        full = interpret.build(b, tw.NOW)
        for k, a in full["areas"].items():
            total[k] += 1
            used[k] += "P_VARGA" in a["provenance"]["principles"]
            labels[a["rating"]] += 1
    return {"charts": n, "percent_of_readings_where_the_area_divisional_chart_confirmed_or_tempered": {k: round(100 * used[k] / total[k], 1) for k in total},
            "labels_percent": {k: round(100 * v / sum(labels.values()), 1) for k, v in labels.items()}}


def varga_edges():
    """Longitudes placed exactly on, one float below and one float above every division boundary of every chart."""
    bad, n = [], 0
    for v in VARGAS:
        for sign in range(12):
            for part in range(v):
                edge = Fraction(sign * 30) + Fraction(30 * part, v)
                x = float(edge)
                for lon, want in ((x, tw.division(Fraction(x), v)), (math.nextafter(x, 400), None), (math.nextafter(x, -1), None)):
                    if lon < 0 or lon >= 360:
                        continue
                    n += 1
                    same_cell = [varga_sign(lon, v)]
                    # the placement must be a function of the exact division the float itself falls in
                    cell = tw.division(lon, v)
                    mid = float(Fraction(cell[0] * 30) + Fraction(30 * cell[1], v) + Fraction(15, v))
                    if varga_sign(lon, v) != varga_sign(mid, v):
                        bad.append((v, lon))
    return {"longitudes_tested": n, "disagreements": len(bad), "examples": bad[:3]}


def random_twins(n=150):
    out = {"pairs": 0, "checks": 0, "failed": [], "pairs_with_wording_change": 0, "pairs_lagna_changed": 0, "pairs_yoga_changed": 0, "wording_change_without_lagna_change": 0,
           "causes": Counter()}
    rng = random.Random(3)
    for ds in random_births(n, 33):
        gap = rng.choice([1, 2, 3, 5, 8, 10, 15])
        t0 = ds.times[0]
        t1 = (datetime.combine(ds.day, t0) + timedelta(minutes=gap)).time()
        if t1 < t0:
            continue
        ds.times = [t0, t1]
        r = tw.run(ds, with_boundaries=False, with_reference=False)
        out["pairs"] += 1
        out["checks"] += len(r["checks"])
        out["failed"] += [(ds.place, ds.day.isoformat(), t0.isoformat(), gap, c["id"], c["detail"]) for c in r["checks"] if not c["pass"]]
        d = r["diffs"][0]
        worded = [i for i in d["interpretation"] if not i["only_numbers"]]
        lagna = r["snaps"][0]["lagna"]["rashi"] != r["snaps"][1]["lagna"]["rashi"]
        out["pairs_with_wording_change"] += bool(worded)
        out["pairs_lagna_changed"] += lagna
        out["pairs_yoga_changed"] += bool([y for y in d["yogas"] if y["status"][0] != y["status"][1]])
        if worded and not lagna:
            out["wording_change_without_lagna_change"] += 1
            why = [g.split(",")[0].split(" (")[0] for g in d["general_cause"]]
            out["causes"][" and ".join(why) or "none found"] += 1
    out["causes"] = dict(out["causes"])
    return out


def main():
    res = {"dasha": dasha_audit(), "yogas": yoga_audit(), "varga_usage": varga_usage(), "varga_edges": varga_edges(), "random_twins": random_twins()}
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
