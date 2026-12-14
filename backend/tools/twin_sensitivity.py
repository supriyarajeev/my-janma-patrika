"""Twin birth-time sensitivity. A test harness, kept apart from the application.

It reads the production calculation and interpretation functions and never changes them. For a set of births
that share everything but the clock time it captures the unrounded outputs, compares each twin with the first,
runs pass or fail checks, looks for boundary crossings by search, and compares with the independent PyJHora
library. It also writes a sheet that can be filled in from Jagannatha Hora and compared afterwards.

    python tools/twin_sensitivity.py                         the built in datasets, report to docs/
    python tools/twin_sensitivity.py --date 2001-03-09 --lat 19.076 --lon 72.8777 --place Mumbai \
           --times 10:00:00,10:02:00,10:05:00
    python tools/twin_sensitivity.py --jhora-filled docs/reference/twins/jhora_sheet.csv

Every birth used here is invented. No real person's details belong in this file or in its outputs.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jyotisha import guide, interpret                      # noqa: E402
from jyotisha.birth import BirthInput                      # noqa: E402
from jyotisha.chart import build_bundle                    # noqa: E402
from jyotisha.config import CalculationConfig              # noqa: E402
from jyotisha.vargas import VARGAS                         # noqa: E402

NOW = datetime(2026, 12, 14, tzinfo=timezone.utc)          # a fixed "today", so every run reads the same periods as current
POINTS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
SIGNS = ["Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya", "Tula", "Vrishchika", "Dhanu", "Makara", "Kumbha", "Meena"]
DASHA_ORDER = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
DASHA_YEARS = {"Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7, "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17}
NAK = Fraction(40, 3)                                       # 13 degrees 20 minutes
AREA_TEXT = ("rating", "assessment", "interpretation", "strengths", "challenges", "everyday", "timing", "overall")


@dataclass
class Dataset:
    name: str
    day: date
    latitude: float
    longitude: float
    place: str
    times: list
    note: str = ""
    config: CalculationConfig = field(default_factory=CalculationConfig)


DEFAULT_TIMES = [time(10, 0, 0), time(10, 2, 0), time(10, 5, 0), time(10, 10, 0), time(10, 15, 0)]
DATASETS = [
    Dataset("Bengaluru, fixed offset", date(1990, 1, 15), 12.9716, 77.5946, "Bengaluru", DEFAULT_TIMES, "India Standard Time, no daylight saving"),
    Dataset("New York, daylight saving in force", date(1985, 7, 10), 40.7128, -74.0060, "New York", DEFAULT_TIMES, "Eastern Daylight Time, UTC minus 4"),
]
# A wider spread of latitude, longitude, zone rule and era. All invented. Used by the expanded validation and the regular suite.
EXTENDED = DATASETS + [
    Dataset("Reykjavik, high northern latitude", date(1978, 11, 3), 64.1466, -21.9426, "Reykjavik", DEFAULT_TIMES, "64 degrees north, where the Lagna moves unevenly"),
    Dataset("Sydney, southern hemisphere summer time", date(2003, 12, 21), -33.8688, 151.2093, "Sydney", DEFAULT_TIMES, "UTC plus 11 with daylight saving"),
    Dataset("Kathmandu, quarter hour zone", date(1992, 8, 8), 27.7172, 85.3240, "Kathmandu", DEFAULT_TIMES, "UTC plus 5 hours 45 minutes"),
    Dataset("Kolkata, wartime clock", date(1943, 6, 15), 22.5726, 88.3639, "Kolkata", DEFAULT_TIMES, "India on advanced wartime time"),
    Dataset("London, double summer time", date(1944, 6, 6), 51.5074, -0.1278, "London", DEFAULT_TIMES, "British double summer time, UTC plus 2"),
    Dataset("Quito, on the equator", date(2010, 3, 20), -0.1807, -78.4678, "Quito", DEFAULT_TIMES, "latitude zero, at an equinox"),
    Dataset("Sao Paulo, southern summer time", date(1999, 2, 14), -23.5505, -46.6333, "Sao Paulo", DEFAULT_TIMES, "Brazilian summer time then in force"),
    Dataset("Tokyo, occupation era summer time", date(1950, 5, 10), 35.6762, 139.6503, "Tokyo", DEFAULT_TIMES, "Japan observed summer time from 1948 to 1951"),
]


# ---------------------------------------------------------------- capture

def _dms(x: float) -> str:
    s = round(x * 3600 * 100) / 100
    d, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    return f"{int(d):03d}°{int(m):02d}'{sec:05.2f}\""


def _flat(x):
    return " ".join(x) if isinstance(x, list) else ("" if x is None else str(x))


def _categorical(x):
    """The same structure with every measured number and every formatted degree removed. What is left is what a rule can branch on."""
    if isinstance(x, dict):
        return {k: _categorical(v) for k, v in x.items() if k not in ("degrees_dms", "degrees_in_sign", "separation", "elongation", "detail", "orb")}
    if isinstance(x, list):
        return [_categorical(v) for v in x]
    if isinstance(x, float):
        return None
    return x


def snapshot(ds: Dataset, t: time) -> dict:
    """Everything the application calculates for one birth, taken from the production functions at full precision."""
    bundle = build_bundle(BirthInput(ds.day, t, ds.latitude, ds.longitude, ds.place, None, None), ds.config, now=NOW)
    rec = bundle["record"]
    bundle["yogas"] = guide.yoga_audit(bundle)
    full = interpret.build(bundle, NOW)
    md = bundle["dasha"]["mahadashas"]
    snap = {
        "time": t.isoformat(),
        "settings": {**rec["config"], "timezone_id": rec["resolved_time"]["timezone_id"], "utc_offset": rec["resolved_time"]["utc_offset"],
                     "dst_in_effect": rec["resolved_time"]["dst_in_effect"], "latitude": ds.latitude, "longitude": ds.longitude,
                     "ephemeris": rec["ephemeris"]["library_version"]},
        "utc": rec["resolved_time"]["utc"],
        "jd_ut": rec["julian_day_ut"],
        "ayanamsha": rec["ayanamsha_degrees"],
        "lagna": {k: rec["lagna"][k] for k in ("longitude", "rashi", "rashi_number", "degrees_in_rashi", "nakshatra", "pada")},
        "planets": {p: {k: rec["grahas"][p][k] for k in ("longitude", "rashi", "rashi_number", "degrees_in_rashi", "house", "nakshatra", "pada",
                                                         "retrograde", "speed_deg_per_day")} for p in POINTS},
        "vargas": {int(n): dict(v["placements"]) for n, v in bundle["vargas"].items()},
        "dasha": {"lord": bundle["dasha"]["starting_lord"], "balance_days": bundle["dasha"]["balance_at_birth"]["days"],
                  "fraction": bundle["dasha"]["balance_at_birth"]["fraction_remaining"], "year_days": bundle["dasha"]["year_days"],
                  "md": [(m["lord"], m["start"], m["end"]) for m in md],
                  "ad": [(m["lord"], a["lord"], a["start"], a["end"]) for m in md for a in m["antardashas"]],
                  "pd": [(m["lord"], a["lord"], p["lord"], p["start"], p["end"]) for m in md for a in m["antardashas"] for p in a["pratyantardashas"]],
                  "running": {k: (bundle["running"][k]["lord"] if bundle.get("running") and bundle["running"].get(k) else None)
                              for k in ("mahadasha", "antardasha", "pratyantardasha")}},
        "analysis": bundle["analysis"],
        "categorical": json.dumps(_categorical(bundle["analysis"]), sort_keys=True),
        # What a reading may branch on. The Navamsa sign of the Lagna is left out on purpose. It is displayed, and only its Vargottama flag is read.
        # If a reading ever changed with it alone, test T10 would fail and show that it had come into use.
        "reading_inputs": json.dumps(_categorical({**bundle["analysis"], "lagna": {k: v for k, v in bundle["analysis"]["lagna"].items() if k != "navamsa_sign"}}), sort_keys=True),
        "rules": sorted(r["rule_id"] for r in bundle["rules"]),
        "yoga_status": {y["rule_id"]: y["status"] for y in bundle["yogas"]},
        "yoga_reading": {y["rule_id"]: {"tier": y["tier"], "expression": y["expression"], "status": y["status"],
                                        "text": " | ".join(_flat(y[k]) for k in ("in_life", "strengthens", "limits", "timing", "conclusion")),
                                        "facts": _flat(y["in_chart"])} for y in full["yogas"]["established"]},
        "areas": {k: {"text": {f: _flat(a.get(f)) for f in AREA_TEXT}, "facts": list(a["provenance"]["chart_facts"]),
                      "now": a["now"]["level"]} for k, a in full["areas"].items()},
        "overview": [(s.get("heading", ""), _flat(s.get("text") or s.get("points") or s.get("paragraphs"))) for s in full["overview"]["sections"]],
        "periods": [(s.get("heading", ""), _flat(s.get("text") or s.get("points") or s.get("paragraphs"))) for s in full["periods"]["sections"]],
        "planet_text": dict(full["planets"]),
    }
    return snap


# ---------------------------------------------------------------- independent arithmetic, written here and not shared with the application

def ind_sign(lon: float) -> int:
    return int(lon // 30) % 12


def ind_nakshatra(lon: float) -> tuple:
    f = Fraction(lon) % 360
    n = int(f // NAK)
    return n, int((f - n * NAK) // (NAK / 4)) + 1


def ind_d9(lon: float) -> int:
    return int(Fraction(lon) % 360 // Fraction(10, 3)) % 12       # 108 navamsas run round the zodiac from Mesha


def ind_d10(lon: float) -> int:
    s, part = ind_sign(lon), int(Fraction(lon) % 30 // 3)
    return (s + part + (0 if s % 2 == 0 else 8)) % 12


def ind_d3(lon: float) -> int:
    return (ind_sign(lon) + 4 * int(Fraction(lon) % 30 // 10)) % 12


def ind_d12(lon: float) -> int:
    return (ind_sign(lon) + int(Fraction(lon) % 30 // Fraction(5, 2))) % 12


IND_VARGA = {1: ind_sign, 3: ind_d3, 9: ind_d9, 10: ind_d10, 12: ind_d12}


def ind_dasha(moon_lon: float) -> tuple:
    f = Fraction(moon_lon) % 360
    n = int(f // NAK)
    lord = DASHA_ORDER[n % 9]
    left = 1 - (f - n * NAK) / NAK
    return lord, float(left), float(left * DASHA_YEARS[lord])


def division(lon: float, n: int) -> tuple:
    """Which sign and which of its n equal parts a longitude is in. A divisional placement can only change when this changes."""
    f = Fraction(lon) % 360
    return int(f // 30), int((f % 30) // Fraction(30, n))


def _sep(a: float, b: float) -> float:
    return (a - b + 180) % 360 - 180


def _dt(s: str) -> datetime:
    return datetime.fromisoformat(s)


# ---------------------------------------------------------------- comparison of one twin with the first

MASK = re.compile(r"\d+°\d+[′'](?:\d+(?:\.\d+)?[″\"])?|\b\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December) \d{4}\b"
                  r"|\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4}\b|\b\d{4}-\d{2}-\d{2}\b|\b\d+(?:\.\d+)?°")


def _masked(s: str) -> str:
    return MASK.sub("#", s)


def _undated(s: str) -> str:
    """The text with every sentence that states a date or a degree taken out. Two readings equal after this differ only in dated statements,
    for example an upcoming period that falls inside the look ahead window for one twin and just outside it for the other."""
    parts = re.split(r"(?<=[.!?])\s+|\"\s*,\s*\"|\s\|\s", s)
    return re.sub(r"[^A-Za-z0-9]+", " ", " ".join(x for x in parts if not MASK.search(x))).strip()


def compare(a: dict, b: dict) -> dict:
    """a is the first twin, b a later one. Returns unchanged and changed factors with the exact differences."""
    out = {"minutes": (_dt(b["utc"]) - _dt(a["utc"])).total_seconds() / 60, "unchanged": [], "changed": [], "degrees": {}, "vargas": {},
           "dasha": {}, "yogas": [], "interpretation": []}
    out["degrees"]["Lagna"] = _sep(b["lagna"]["longitude"], a["lagna"]["longitude"])
    for p in POINTS:
        out["degrees"][p] = _sep(b["planets"][p]["longitude"], a["planets"][p]["longitude"])

    def factor(label, x, y):
        (out["unchanged"] if x == y else out["changed"]).append(label if x == y else f"{label}. {x} to {y}")

    factor("Lagna sign", a["lagna"]["rashi"], b["lagna"]["rashi"])
    factor("Lagna Nakshatra and Pada", (a["lagna"]["nakshatra"], a["lagna"]["pada"]), (b["lagna"]["nakshatra"], b["lagna"]["pada"]))
    for p in POINTS:
        factor(f"{p} sign", a["planets"][p]["rashi"], b["planets"][p]["rashi"])
        factor(f"{p} house", a["planets"][p]["house"], b["planets"][p]["house"])
        factor(f"{p} Nakshatra and Pada", (a["planets"][p]["nakshatra"], a["planets"][p]["pada"]), (b["planets"][p]["nakshatra"], b["planets"][p]["pada"]))
    for n in sorted(a["vargas"]):
        lag = (a["vargas"][n]["Lagna"], b["vargas"][n]["Lagna"])
        moved = [p for p in POINTS if a["vargas"][n][p] != b["vargas"][n][p]]
        out["vargas"][n] = {"lagna": None if lag[0] == lag[1] else lag, "planets": {p: (a["vargas"][n][p], b["vargas"][n][p]) for p in moved}}
    da, db = a["dasha"], b["dasha"]
    out["dasha"] = {"lord": (da["lord"], db["lord"]), "balance_days": db["balance_days"] - da["balance_days"],
                    "first_end_shift_s": (_dt(db["md"][0][2]) - _dt(da["md"][0][2])).total_seconds(),
                    "sequence_same": [m[0] for m in da["md"]] == [m[0] for m in db["md"]],
                    "max_pd_shift_s": max(abs((_dt(y[4]) - _dt(x[4])).total_seconds()) for x, y in zip(da["pd"], db["pd"])) if len(da["pd"]) == len(db["pd"]) else None,
                    "running": (da["running"], db["running"])}
    for rid in sorted(set(a["yoga_status"]) | set(b["yoga_status"])):
        x, y = a["yoga_status"].get(rid), b["yoga_status"].get(rid)
        ra, rb = a["yoga_reading"].get(rid), b["yoga_reading"].get(rid)
        tier = (ra and (ra["tier"], ra["expression"]), rb and (rb["tier"], rb["expression"]))
        if x != y or tier[0] != tier[1]:
            out["yogas"].append({"rule": rid, "status": (x, y), "tier": tier})
    planet_vargas = lambda s: {n: {p: v[p] for p in POINTS} for n, v in s["vargas"].items()}      # noqa: E731. Divisional Lagnas are not inputs to a reading
    general = []
    if a["reading_inputs"] != b["reading_inputs"]:
        general.append("a D1 chart condition changed (sign, house, lordship, dignity, aspect, conjunction or combustion)")
    if planet_vargas(a) != planet_vargas(b):
        general.append("a planet changed sign in a divisional chart")
    if da["running"]["mahadasha"] != db["running"]["mahadasha"] or da["running"]["antardasha"] != db["running"]["antardasha"]:
        general.append(f"the period running on the reference date differs, {da['running']['mahadasha']} {da['running']['antardasha']} against {db['running']['mahadasha']} {db['running']['antardasha']}, because the Dasha dates shifted")
    if a["yoga_status"] != b["yoga_status"]:
        general.append("a yoga changed")
    same_inputs = not general
    out["same_inputs"] = same_inputs
    out["general_cause"] = general

    def text_diff(kind, key, x, y, facts_a=None, facts_b=None):
        if x == y:
            return
        only_numbers = _masked(x) == _masked(y) or _undated(x) == _undated(y)
        cause = []
        if facts_a is not None:
            fa, fb = {_masked(f) for f in facts_a}, {_masked(f) for f in facts_b}
            cause = sorted(fb - fa)[:3] + [f"no longer. {f}" for f in sorted(fa - fb)[:2]]
        out["interpretation"].append({"kind": kind, "key": key, "only_numbers": only_numbers, "cause": cause or ([] if only_numbers else general)})

    for k in a["areas"]:
        ta, tb = a["areas"][k], b["areas"][k]
        text_diff("life area", k, json.dumps(ta["text"], sort_keys=True), json.dumps(tb["text"], sort_keys=True), ta["facts"], tb["facts"])
    for rid in sorted(set(a["yoga_reading"]) & set(b["yoga_reading"])):
        text_diff("yoga", rid, a["yoga_reading"][rid]["text"], b["yoga_reading"][rid]["text"], [a["yoga_reading"][rid]["facts"]], [b["yoga_reading"][rid]["facts"]])
    text_diff("overview", "Understanding your horoscope", json.dumps(a["overview"]), json.dumps(b["overview"]))
    text_diff("periods", "Current and upcoming periods", json.dumps(a["periods"]), json.dumps(b["periods"]))
    for p in a["planet_text"]:
        text_diff("planet", p, a["planet_text"][p], b["planet_text"][p])
    return out


# ---------------------------------------------------------------- checks, each a pass or a fail with a reason

def checks(ds: Dataset, snaps: list, diffs: list) -> list:
    res = []

    def add(cid, name, ok, detail):
        res.append({"id": cid, "name": name, "pass": bool(ok), "detail": detail})

    first = snaps[0]
    add("T01", "Every twin is calculated with the same settings", all(s["settings"] == first["settings"] for s in snaps),
        f"{first['settings']['ayanamsha']}, {first['settings']['node_type']} node, {first['settings']['house_system']}, {first['settings']['timezone_id']} {first['settings']['utc_offset']}")
    worst = 0.0
    for s in snaps:
        local = datetime.combine(ds.day, time.fromisoformat(s["time"])) - datetime.combine(ds.day, time.fromisoformat(first["time"]))
        worst = max(worst, abs((_dt(s["utc"]) - _dt(first["utc"]) - local).total_seconds()), abs((s["jd_ut"] - first["jd_ut"]) * 86400 - local.total_seconds()))
    add("T02", "Clock differences carry through exactly to UTC and to the Julian Day", worst < 0.01, f"largest error {worst:.4f} s")
    worst, who = 0.0, ""
    for s, d in zip(snaps[1:], diffs):
        for p in POINTS:
            speed = (first["planets"][p]["speed_deg_per_day"] + s["planets"][p]["speed_deg_per_day"]) / 2
            err = abs(d["degrees"][p] - speed * d["minutes"] / 1440) * 3600
            if err > worst:
                worst, who = err, f"{p} at {s['time']}"
    add("T03", "Each planet moves by its own speed times the time gap, with no jump", worst < 0.5, f"largest departure {worst:.4f} arcsec ({who})")
    rates = [d["degrees"]["Lagna"] / d["minutes"] for d in diffs]
    # The rate depends on latitude and on the sign rising. Near the Arctic Circle it can pass 2 degrees a minute, so only direction and a wide bound are tested.
    add("T04", "The Lagna always advances between twins", all(0.03 < r < 8.0 for r in rates) and all(d["degrees"]["Lagna"] > 0 for d in diffs),
        "degrees per minute " + ", ".join(f"{r:.4f}" for r in rates))
    bad = []
    for s in snaps:
        pts = {"Lagna": s["lagna"]["longitude"], **{p: s["planets"][p]["longitude"] for p in POINTS}}
        for n, fn in IND_VARGA.items():
            for name, lon in pts.items():
                if s["vargas"][n][name] - 1 != fn(lon):
                    bad.append(f"D{n} {name} {s['time']}")
        for p in POINTS:
            nk, pada = ind_nakshatra(pts[p])
            if pada != s["planets"][p]["pada"] or ind_sign(pts[p]) != s["planets"][p]["rashi_number"] - 1:
                bad.append(f"{p} sign or Pada {s['time']}")
            if (ind_sign(pts[p]) - ind_sign(pts["Lagna"])) % 12 + 1 != s["planets"][p]["house"]:
                bad.append(f"{p} house {s['time']}")
    add("T05", "Signs, houses, Padas and D1, D3, D9, D10, D12 match an independent calculation from the unrounded longitudes", not bad,
        "all agree" if not bad else "; ".join(bad[:5]))
    bad, moves = [], 0
    for s, d in zip(snaps[1:], diffs):
        for n in sorted(s["vargas"]):
            for name in ["Lagna"] + POINTS:
                la = first["lagna"]["longitude"] if name == "Lagna" else first["planets"][name]["longitude"]
                lb = s["lagna"]["longitude"] if name == "Lagna" else s["planets"][name]["longitude"]
                crossed = division(la, n) != division(lb, n)
                changed = first["vargas"][n][name] != s["vargas"][n][name]
                moves += changed
                if changed and not crossed:
                    bad.append(f"D{n} {name} changed at {s['time']} without crossing a division")
    add("T06", "A divisional placement changes only when its own division boundary is crossed (all 13 charts)", not bad,
        f"{moves} placement changes, each with a crossing" if not bad else "; ".join(bad[:5]))
    bad = []
    for s in snaps:
        lord, frac, years = ind_dasha(s["planets"]["Moon"]["longitude"])
        if lord != s["dasha"]["lord"] or abs(frac - s["dasha"]["fraction"]) > 1e-9 or abs(years * s["dasha"]["year_days"] - s["dasha"]["balance_days"]) > 1e-6:
            bad.append(f"balance {s['time']}")
        seq = [m[0] for m in s["dasha"]["md"]]
        i = DASHA_ORDER.index(lord)
        if seq[:9] != [DASHA_ORDER[(i + k) % 9] for k in range(9)]:
            bad.append(f"sequence {s['time']}")
        for rows, parent in ((s["dasha"]["ad"], s["dasha"]["md"]), (s["dasha"]["pd"], s["dasha"]["ad"])):
            if any(rows[k][-1] != rows[k + 1][-2] for k in range(len(rows) - 1)) or rows[0][-2] != parent[0][-2] or rows[-1][-1] != parent[-1][-1]:
                bad.append(f"periods do not tile {s['time']}")
    add("T07", "Dasha lord, balance and order match an independent calculation from the Moon, and sub periods tile their parents exactly", not bad,
        "all agree" if not bad else "; ".join(bad[:5]))
    bad, shifts = [], []
    for s, d in zip(snaps[1:], diffs):
        if d["dasha"]["lord"][0] != d["dasha"]["lord"][1]:
            continue                                         # a Nakshatra crossing. Handled by the boundary tests
        expect = d["minutes"] * 60 + d["dasha"]["balance_days"] * 86400
        shifts.append(d["dasha"]["first_end_shift_s"])
        if abs(d["dasha"]["first_end_shift_s"] - expect) > 1.5 or abs(abs(d["dasha"]["max_pd_shift_s"]) - abs(expect)) > 2.5 or not d["dasha"]["sequence_same"]:
            bad.append(f"{s['time']} shift {d['dasha']['first_end_shift_s']:.0f} s, expected {expect:.0f} s")
    add("T08", "Every Dasha date shifts by one amount, equal to the time gap plus the change in balance", not bad,
        ("shift of all later dates, hours " + ", ".join(f"{x / 3600:.2f}" for x in shifts)) if not bad else "; ".join(bad))
    bad = []
    for s, d in zip(snaps[1:], diffs):
        if first["categorical"] == s["categorical"] and (first["rules"] != s["rules"] or first["yoga_status"] != s["yoga_status"]):
            bad.append(f"yogas differ at {s['time']} with identical chart conditions")
    add("T09", "Yoga detection is identical whenever the chart conditions are identical", not bad, "holds" if not bad else "; ".join(bad))
    bad, n_diff = [], 0
    for s, d in zip(snaps[1:], diffs):
        for it in d["interpretation"]:
            n_diff += 1
            if d["same_inputs"] and not it["only_numbers"]:
                bad.append(f"{it['kind']} {it['key']} at {s['time']}")
    add("T10", "The reading never differs in wording when the chart factors behind it are the same", not bad,
        f"{n_diff} text differences examined, none without a calculated cause" if not bad else "; ".join(bad[:6]))
    again = snapshot(ds, time.fromisoformat(snaps[-1]["time"]))
    add("T11", "The same input gives the same output on a second run", json.dumps(again, sort_keys=True, default=str) == json.dumps(snaps[-1], sort_keys=True, default=str),
        "identical")
    return res


# ---------------------------------------------------------------- boundary search, on whole seconds, using the production calculation only

def _lon(ds: Dataset, seconds: int, point: str) -> float:
    from jyotisha.birth import calculate_birth_identity
    t = (datetime.combine(ds.day, time(0)) + timedelta(seconds=seconds))
    rec = calculate_birth_identity(BirthInput(t.date(), t.time(), ds.latitude, ds.longitude, ds.place, None, None), ds.config)
    return rec.lagna.longitude if point == "Lagna" else rec.grahas[point].longitude


def find_crossing(ds: Dataset, point: str, n: int, start_s: int, limit_s: int, step_s: int):
    """The first whole second after start at which the point enters a new 1/n division of a sign. Returns the second before and the second after.
    For a divisional chart the crossing wanted is one inside a sign, so that the divisional change is seen on its own. A crossing that is also a
    sign change is passed over and the search goes on from there."""
    base = division(_lon(ds, start_s, point), n)
    lo, hi = start_s, None
    s = start_s
    while s < start_s + limit_s:
        s += step_s
        now = division(_lon(ds, s, point), n)
        if now != base:
            if n > 1 and now[0] != base[0]:
                base, lo = now, s
                continue
            hi = s
            break
        lo = s
    if hi is None:
        return None
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if division(_lon(ds, mid, point), n) == base:
            lo = mid
        else:
            hi = mid
    return lo, hi


def boundary_cases(ds: Dataset) -> list:
    start = 10 * 3600
    plan = [("Lagna sign", "Lagna", 1, 3 * 3600, 240), ("Navamsha Lagna (D9)", "Lagna", 9, 1800, 60), ("Dashamsha Lagna (D10)", "Lagna", 10, 1800, 60),
            ("Shashtiamsha Lagna (D60)", "Lagna", 60, 600, 20), ("Moon Pada", "Moon", 9, 9 * 3600, 600), ("Moon Nakshatra", "Moon", 27, 13 * 3600, 600)]
    out = []
    for label, point, n, limit, step in plan:
        if label == "Moon Nakshatra":
            found = _find_nakshatra(ds, start, 30 * 3600, 900)
        else:
            found = find_crossing(ds, point, n, start, limit, step)
        if not found:
            out.append({"label": label, "found": False})
            continue
        lo, hi = found
        if hi >= 86400 or lo >= 86400:                       # keep both twins on the dataset's own calendar day
            out.append({"label": label, "found": False, "why": "the next crossing falls after midnight"})
            continue
        ta, tb = (datetime.combine(ds.day, time(0)) + timedelta(seconds=lo)).time(), (datetime.combine(ds.day, time(0)) + timedelta(seconds=hi)).time()
        a, b = snapshot(ds, ta), snapshot(ds, tb)
        d = compare(a, b)
        la = a["lagna"]["longitude"] if point == "Lagna" else a["planets"][point]["longitude"]
        lb = b["lagna"]["longitude"] if point == "Lagna" else b["planets"][point]["longitude"]
        width = Fraction(30, n) if label != "Moon Nakshatra" else NAK
        edge = float((Fraction(lb) // width) * width)
        ok, why = True, []
        if not (0 < (edge - la) % 360 < 0.01 and 0 <= (lb - edge) % 360 < 0.01):          # taken round the circle, so 359.99 to 0.00 is a crossing of 0
            ok, why = False, why + ["the two longitudes do not straddle the boundary"]
        if label == "Lagna sign":
            exp = a["lagna"]["rashi_number"] % 12 + 1
            ok &= b["lagna"]["rashi_number"] == exp and all((b["planets"][p]["house"] - a["planets"][p]["house"]) % 12 == 11 for p in POINTS)
            why.append(f"Lagna {a['lagna']['rashi']} to {b['lagna']['rashi']}, every planet moves back one house")
        elif point == "Lagna":
            ok &= a["vargas"][n]["Lagna"] != b["vargas"][n]["Lagna"]
            if n in IND_VARGA:
                ok &= b["vargas"][n]["Lagna"] - 1 == IND_VARGA[n](lb) and a["vargas"][n]["Lagna"] - 1 == IND_VARGA[n](la)
            ok &= all(a["planets"][p]["house"] == b["planets"][p]["house"] for p in POINTS) and a["lagna"]["rashi"] == b["lagna"]["rashi"]
            why.append(f"D{n} Lagna {SIGNS[a['vargas'][n]['Lagna'] - 1]} to {SIGNS[b['vargas'][n]['Lagna'] - 1]}, D1 Lagna and houses unchanged")
        elif label == "Moon Pada":
            ok &= (b["planets"]["Moon"]["pada"] - a["planets"]["Moon"]["pada"]) % 4 == 1 and a["vargas"][9]["Moon"] != b["vargas"][9]["Moon"]
            why.append(f"Pada {a['planets']['Moon']['pada']} to {b['planets']['Moon']['pada']}, D9 Moon {SIGNS[a['vargas'][9]['Moon'] - 1]} to {SIGNS[b['vargas'][9]['Moon'] - 1]}")
        else:
            i = DASHA_ORDER.index(a["dasha"]["lord"])
            ok &= b["dasha"]["lord"] == DASHA_ORDER[(i + 1) % 9] and a["dasha"]["fraction"] < 0.001 and b["dasha"]["fraction"] > 0.999
            ok &= a["planets"]["Moon"]["nakshatra"] != b["planets"]["Moon"]["nakshatra"] and b["planets"]["Moon"]["pada"] == 1
            why.append(f"{a['planets']['Moon']['nakshatra']} to {b['planets']['Moon']['nakshatra']}, starting Dasha {a['dasha']['lord']} to {b['dasha']['lord']}, "
                       f"balance {a['dasha']['fraction']:.6f} to {b['dasha']['fraction']:.6f}")
        yoga_changes = [y["rule"] for y in d["yogas"] if y["status"][0] != y["status"][1]]
        if yoga_changes and a["categorical"] == b["categorical"]:
            ok, why = False, why + ["a yoga changed although no chart condition changed"]
        if [i for i in d["interpretation"] if not i["only_numbers"]] and d["same_inputs"]:
            ok, why = False, why + ["a reading was reworded although no chart factor changed"]
        out.append({"label": label, "found": True, "before": ta.isoformat(), "after": tb.isoformat(), "boundary": edge, "lon_before": la, "lon_after": lb,
                    "pass": bool(ok), "detail": "; ".join(why), "changed": len(d["changed"]), "varga_lagnas": [n2 for n2, v in d["vargas"].items() if v["lagna"]],
                    "yoga_changes": yoga_changes,
                    "interpretation_changes": len([i for i in d["interpretation"] if not i["only_numbers"]])})
    return out


def _find_nakshatra(ds, start_s, limit_s, step_s):
    key = lambda s: int(Fraction(_lon(ds, s, "Moon")) % 360 // NAK)          # noqa: E731
    base, lo, hi, s = key(start_s), start_s, None, start_s
    while s < start_s + limit_s:
        s += step_s
        if key(s) != base:
            hi = s
            break
        lo = s
    if hi is None:
        return None
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if key(mid) == base else (lo, mid)
    return lo, hi


# ---------------------------------------------------------------- independent reference. PyJHora now, Jagannatha Hora by hand

def pyjhora_compare(ds: Dataset, snaps: list):
    """Compare with PyJHora. It shares the Swiss Ephemeris for raw positions and has its own chart, divisional and Dasha code.
    PyJHora reports true (geometric) positions and the true node. The application reports apparent positions and, by default, the mean node.
    So the application is run a second time with the true node for the Rahu and Ketu comparison, and a small constant difference is expected."""
    try:
        from jhora import utils
        from jhora.horoscope.chart import charts
        from jhora.panchanga import drik
    except Exception as exc:                                  # pragma: no cover
        return {"available": False, "why": str(exc)}
    rows, worst = [], 0.0
    true_ds = Dataset(ds.name, ds.day, ds.latitude, ds.longitude, ds.place, ds.times, ds.note, CalculationConfig(node_type="true"))
    for s in snaps:
        t = time.fromisoformat(s["time"])
        sign = 1 if s["settings"]["utc_offset"][0] == "+" else -1
        hh, mm = s["settings"]["utc_offset"][1:].split(":")
        tz = sign * (int(hh) + int(mm) / 60)
        drik.set_ayanamsa_mode("LAHIRI")
        place = drik.Place("x", ds.latitude, ds.longitude, tz)
        jd = utils.julian_day_number((ds.day.year, ds.day.month, ds.day.day), (t.hour, t.minute, t.second))
        ref = {p: sg * 30 + deg for p, (sg, deg) in charts.divisional_chart(jd, place, divisional_chart_factor=1)}
        truth = snapshot(true_ds, t)
        mine = {"L": s["lagna"]["longitude"], **{i: (truth if POINTS[i] in ("Rahu", "Ketu") else s)["planets"][POINTS[i]]["longitude"] for i in range(9)}}
        for key in ["L"] + list(range(9)):
            diff = _sep(mine[key], ref[key]) * 3600
            worst = max(worst, abs(diff))
            cls = "match" if abs(diff) <= 1 else "expected, apparent against true position" if abs(diff) <= 75 else "investigate"
            rows.append({"time": s["time"], "point": "Lagna" if key == "L" else POINTS[key], "app": mine[key], "ref": ref[key], "arcsec": diff, "class": cls})
        mism = []
        for n in VARGAS:
            if n == 1:
                continue
            kwargs = {"chart_method": 2} if n == 2 else {}
            for point, (sg, _) in charts.divisional_chart(jd, place, divisional_chart_factor=n, **kwargs):
                name = "Lagna" if point == "L" else POINTS[point]
                src = truth if name in ("Rahu", "Ketu") else s
                if src["vargas"][n][name] - 1 != sg:
                    lon = mine[point]
                    width = 30 / n
                    near = min(lon % width, width - lon % width) * 3600
                    mism.append({"time": s["time"], "varga": n, "point": name, "app": SIGNS[src["vargas"][n][name] - 1], "ref": SIGNS[sg], "arcsec_to_boundary": near,
                                 "class": "expected, within the position difference of a boundary" if near <= 75 else "investigate"})
        rows.append({"time": s["time"], "vargas_compared": 12 * 10, "varga_mismatches": mism})
    return {"available": True, "rows": rows, "worst_arcsec": worst}


JHORA_FIELDS = ["twin_time_local", "item", "application_value", "application_degrees", "jhora_value", "notes"]


CORE_VARGAS = (9, 10, 12, 30, 60)


def write_jhora_sheet(ds: Dataset, snaps: list, path: Path, core: bool = False):
    """A sheet to fill in from Jagannatha Hora, one row per comparable value. The settings to select in Jagannatha Hora are in the first rows.
    The core sheet keeps to D1, Rashi, Nakshatra and Pada, five divisional charts, the balance and three levels of Dasha, so it can be typed by hand."""
    s0 = snaps[0]["settings"]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["# Dataset", ds.name, "invented births for testing"])
        w.writerow(["# Date", ds.day.isoformat(), "Place", ds.place, "Latitude", ds.latitude, "Longitude", ds.longitude])
        w.writerow(["# Time zone", s0["timezone_id"], "UTC offset", s0["utc_offset"], "Daylight saving in force", s0["dst_in_effect"]])
        w.writerow(["# Set in Jagannatha Hora", "Ayanamsa Lahiri (Chitrapaksha)", "Nodes " + s0["node_type"], "Rasi chart houses by whole sign",
                    "Vimshottari year 365.25 days", "Divisional charts by the traditional Parasara methods, Hora by the Parasara Sun and Moon method"])
        w.writerow(["# Note", "The application reports apparent positions. If Jagannatha Hora is set to true positions, expect a constant difference of up to about 55 arcseconds."])
        w.writerow(JHORA_FIELDS)
        for s in snaps:
            pts = {"Lagna": s["lagna"]["longitude"], **{p: s["planets"][p]["longitude"] for p in POINTS}}
            for name, lon in pts.items():
                w.writerow([s["time"], f"{name} longitude", f"{SIGNS[ind_sign(lon)]} {_dms(lon % 30)}", f"{lon:.9f}", "", ""])
            for name in ["Lagna"] + POINTS:
                src = s["lagna"] if name == "Lagna" else s["planets"][name]
                w.writerow([s["time"], f"{name} Nakshatra and Pada", f"{src['nakshatra']} {src['pada']}", "", "", ""])
            for n in sorted(s["vargas"]):
                if n == 1 or (core and n not in CORE_VARGAS):
                    continue
                for name in ["Lagna"] + POINTS:
                    w.writerow([s["time"], f"D{n} {name}", SIGNS[s["vargas"][n][name] - 1], "", "", ""])
            w.writerow([s["time"], "Vimshottari balance at birth", f"{s['dasha']['lord']} {s['dasha']['balance_days'] / s['dasha']['year_days']:.6f} years", f"{s['dasha']['balance_days']:.6f} days", "", ""])
            for lord, start, end in s["dasha"]["md"][:9]:
                w.writerow([s["time"], f"Mahadasha {lord} starts (UTC)", start, "", "", ""])
            second = s["dasha"]["md"][1][0]                       # the first full Mahadasha after birth, with its nine Antardashas
            for md, ad, start, end in [r for r in s["dasha"]["ad"] if r[0] == second][:9]:
                w.writerow([s["time"], f"Antardasha {md} {ad} starts (UTC)", start, "", "", ""])
            first_ad = next(r for r in s["dasha"]["ad"] if r[0] == second)[1]
            for md, ad, pd, start, end in [r for r in s["dasha"]["pd"] if r[0] == second and r[1] == first_ad][:9]:
                w.writerow([s["time"], f"Pratyantardasha {md} {ad} {pd} starts (UTC)", start, "", "", ""])


def compare_jhora_sheet(path: Path) -> list:
    """Read a filled sheet. Classify each row. Nothing is ever changed to force a match."""
    out = []
    with path.open(encoding="utf-8") as f:
        rows = [r for r in csv.reader(f) if r and not r[0].startswith("#")]
    head, body = rows[0], rows[1:]
    ix = {k: head.index(k) for k in JHORA_FIELDS}
    offsets = []
    for r in body:
        ref = r[ix["jhora_value"]].strip()
        if not ref:
            continue
        item, app = r[ix["item"]], r[ix["application_value"]]
        if item.endswith("longitude"):
            m = re.match(r"\s*(\w+)\s+(\d+)[°\s]+(\d+)['′\s]+([\d.]+)", ref)
            ma = re.match(r"(\w+) (\d+)°(\d+)'([\d.]+)", app)
            if not m or not ma:
                out.append((r[0], item, app, ref, "unreadable, enter as Sign DD°MM'SS.ss\""))
                continue
            sec = lambda g: SIGNS.index(g[0]) * 108000 + int(g[1]) * 3600 + int(g[2]) * 60 + float(g[3]) if g[0] in SIGNS else None   # noqa: E731
            a, b = sec(ma.groups()), sec(m.groups())
            if b is None:
                out.append((r[0], item, app, ref, "sign name not recognised"))
                continue
            d = a - b
            offsets.append((item, d))
            cls = "match" if abs(d) <= 1 else "rounding" if abs(d) <= 2 else "possible position setting (apparent or true)" if abs(d) <= 75 else \
                  "possible node setting" if item.startswith(("Rahu", "Ketu")) and abs(d) <= 2.5 * 3600 else "investigate"
            out.append((r[0], item, app, ref, f"{d:+.2f} arcsec. {cls}"))
        elif "starts (UTC)" in item:
            try:
                d = (datetime.fromisoformat(ref.replace("Z", "+00:00") if "T" in ref else ref + "T00:00:00+00:00") - datetime.fromisoformat(app)).total_seconds() / 86400
            except ValueError:
                out.append((r[0], item, app, ref, "unreadable, enter as YYYY-MM-DDTHH:MM:SS+00:00 in UTC, or YYYY-MM-DD"))
                continue
            cls = "match" if abs(d) <= 0.01 else "match to the day" if abs(d) <= 1 and "T" not in ref else "possible Dasha year setting" if abs(d) <= 3 else "investigate"
            out.append((r[0], item, app, ref, f"{d:+.3f} days. {cls}"))
        else:
            same = re.sub(r"\W+", "", app).lower() == re.sub(r"\W+", "", ref).lower()
            out.append((r[0], item, app, ref, "match" if same else "differs, investigate"))
    planet = [d for i, d in offsets if not i.startswith(("Lagna", "Rahu", "Ketu"))]
    if len(planet) >= 5 and max(planet) - min(planet) < 5 and abs(sum(planet) / len(planet)) > 5:
        out.append(("all", "pattern", "", "", f"every planet differs by about {sum(planet) / len(planet):+.1f} arcsec. A constant offset points to the ayanamsa setting, not to the planets"))
    return out


# ---------------------------------------------------------------- report

def run(ds: Dataset, with_boundaries=True, with_reference=True) -> dict:
    snaps = [snapshot(ds, t) for t in ds.times]
    diffs = [compare(snaps[0], s) for s in snaps[1:]]
    return {"dataset": ds, "snaps": snaps, "diffs": diffs, "checks": checks(ds, snaps, diffs),
            "boundaries": boundary_cases(ds) if with_boundaries else [],
            "pyjhora": pyjhora_compare(ds, snaps) if with_reference else {"available": False}}


def render(results: list) -> str:
    L = ["# Twin birth-time sensitivity report", "",
         "Generated by `backend/tools/twin_sensitivity.py`. Every birth is invented. The harness reads the production calculation and interpretation",
         "functions and changes nothing in them. Periods are read as of " + NOW.date().isoformat() + ", fixed so that every run is repeatable.", ""]
    total = sum(len(r["checks"]) + len([b for b in r["boundaries"] if b.get("found")]) for r in results)
    passed = sum(sum(c["pass"] for c in r["checks"]) + sum(b["pass"] for b in r["boundaries"] if b.get("found")) for r in results)
    L += [f"**Result. {passed} of {total} checks passed.**", ""]
    for r in results:
        ds, snaps, diffs = r["dataset"], r["snaps"], r["diffs"]
        s0 = snaps[0]["settings"]
        L += [f"## Dataset. {ds.name}", "",
              f"{ds.day.isoformat()}, {ds.place} ({ds.latitude}, {ds.longitude}), {s0['timezone_id']} UTC{s0['utc_offset']}, daylight saving {'in force' if s0['dst_in_effect'] else 'not in force'}. "
              f"Lahiri ayanamsha, {s0['node_type']} node, whole sign houses, Swiss Ephemeris {s0['ephemeris']}.", "",
              "### Pass or fail", "", "| Test | What is verified | Result | Detail |", "|---|---|---|---|"]
        L += [f"| {c['id']} | {c['name']} | {'PASS' if c['pass'] else 'FAIL'} | {c['detail']} |" for c in r["checks"]]
        L += ["", "### Raw values, unrounded", "", "| Local time | UTC | Lagna | Moon | Sun | Moon Nakshatra, Pada | Dasha balance at birth |", "|---|---|---|---|---|---|---|"]
        for s in snaps:
            L.append(f"| {s['time']} | {s['utc'][11:19]} | {s['lagna']['rashi']} {s['lagna']['degrees_in_rashi']:.6f}° | {s['planets']['Moon']['rashi']} {s['planets']['Moon']['degrees_in_rashi']:.6f}° | "
                     f"{s['planets']['Sun']['rashi']} {s['planets']['Sun']['degrees_in_rashi']:.6f}° | {s['planets']['Moon']['nakshatra']}, {s['planets']['Moon']['pada']} | "
                     f"{s['dasha']['lord']} {s['dasha']['balance_days']:.4f} days |")
        L += ["", "### A to C. Unchanged factors, changed factors and exact degree differences from the first twin", "",
              "| Twin | Gap | Lagna moved | Moon moved | Sun moved | Factors unchanged | Factors changed |", "|---|---|---|---|---|---|---|"]
        for s, d in zip(snaps[1:], diffs):
            L.append(f"| {s['time']} | {d['minutes']:.0f} min | {d['degrees']['Lagna']:.6f}° | {d['degrees']['Moon']:.6f}° | {d['degrees']['Sun']:.6f}° | {len(d['unchanged'])} | "
                     f"{len(d['changed'])}{'. ' + '; '.join(d['changed'][:3]) if d['changed'] else ''} |")
        L += ["", "Degree movement of every point for the widest gap, " + snaps[-1]["time"] + ".", "", "| Point | Moved | In arcseconds |", "|---|---|---|"]
        L += [f"| {p} | {v:+.8f}° | {v * 3600:+.3f} |" for p, v in diffs[-1]["degrees"].items()]
        L += ["", "### D. Divisional chart changes from the first twin", "",
              "Divisional Lagnas and divisional planet placements are listed apart. A Lagna change comes from the birth time. A planet change comes from the planet's own motion.", "",
              "| Twin | Divisional Lagnas that changed | Divisional planet placements that changed |", "|---|---|---|"]
        for s, d in zip(snaps[1:], diffs):
            lag = [f"D{n} {SIGNS[v['lagna'][0] - 1]} to {SIGNS[v['lagna'][1] - 1]}" for n, v in d["vargas"].items() if v["lagna"]]
            pl = [f"D{n} {p} {SIGNS[x - 1]} to {SIGNS[y - 1]}" for n, v in d["vargas"].items() for p, (x, y) in v["planets"].items()]
            L.append(f"| {s['time']} | {'; '.join(lag) or 'none'} | {'; '.join(pl) or 'none'} |")
        L += ["", "### E. Dasha date and balance differences from the first twin", "",
              "| Twin | Starting lord | Balance change | Shift of every later Dasha date | Order of periods | Largest Pratyantardasha shift |", "|---|---|---|---|---|---|"]
        for s, d in zip(snaps[1:], diffs):
            L.append(f"| {s['time']} | {d['dasha']['lord'][1]} | {d['dasha']['balance_days'] * 24:+.4f} hours | {d['dasha']['first_end_shift_s'] / 3600:+.4f} hours | "
                     f"{'same' if d['dasha']['sequence_same'] else 'different'} | {(d['dasha']['max_pd_shift_s'] or 0) / 3600:.4f} hours |")
        L += ["", "### F. Yoga detection differences from the first twin", ""]
        any_y = [(s, d) for s, d in zip(snaps[1:], diffs) if d["yogas"]]
        if not any_y:
            L += [f"None. All {len(snaps[0]['yoga_status'])} yoga rules give the same result for every twin. Formed in each. " + ", ".join(snaps[0]["rules"]) + ".", ""]
        for s, d in any_y:
            for y in d["yogas"]:
                L.append(f"- {s['time']}. {y['rule']}. Status {y['status'][0]} to {y['status'][1]}. Reading {y['tier'][0]} to {y['tier'][1]}.")
        L += ["", "### G. Interpretation differences and their calculated causes", ""]
        n_text = len(snaps[0]["areas"]) + len(snaps[0]["yoga_reading"]) + len(snaps[0]["planet_text"]) + 2
        L += [f"Readings compared for each twin {n_text} (15 life areas, {len(snaps[0]['yoga_reading'])} yogas, 9 planets, the overview and the periods).", "",
              "| Twin | Identical | Differ only in dated statements | Differ in wording |", "|---|---|---|---|"]
        worded = []
        for s, d in zip(snaps[1:], diffs):
            num = [i for i in d["interpretation"] if i["only_numbers"]]
            wrd = [i for i in d["interpretation"] if not i["only_numbers"]]
            L.append(f"| {s['time']} | {n_text - len(d['interpretation'])} | {len(num)} | {len(wrd)} |")
            worded += [(s["time"], i) for i in wrd]
        L += ["", "A dated statement differs because every Dasha date shifts, as section E shows. A date may change, or an upcoming period may fall inside the",
              "look ahead window for one twin and just outside it for the other. Every sentence without a date is the same."]
        if worded:
            L += ["", "| Twin | Part | Item | Calculated cause |", "|---|---|---|---|"]
            L += [f"| {t} | {i['kind']} | {i['key']} | {'; '.join(i['cause']) or 'see the changed factors and divisional changes above'} |" for t, i in worded]
        L += ["", "### Boundary tests. Twins one second apart on either side of a boundary", ""]
        if r["boundaries"]:
            L += ["| Boundary | Second before | Second after | Boundary at | Longitude before | Longitude after | Result | What changed |", "|---|---|---|---|---|---|---|---|"]
            for b in r["boundaries"]:
                if not b.get("found"):
                    L.append(f"| {b['label']} | not on this day | | | | | not run | {b.get('why', 'no crossing in the search window')} |")
                    continue
                L.append(f"| {b['label']} | {b['before']} | {b['after']} | {b['boundary']:.6f}° | {b['lon_before']:.6f}° | {b['lon_after']:.6f}° | {'PASS' if b['pass'] else 'FAIL'} | "
                         f"{b['detail']}. Divisional Lagnas changed {('D' + ', D'.join(map(str, b['varga_lagnas']))) if b['varga_lagnas'] else 'none'}. "
                         f"Yogas changed {', '.join(b.get('yoga_changes') or []) or 'none'}. Readings reworded {b['interpretation_changes']} |")
        pj = r["pyjhora"]
        L += ["", "### Independent reference. PyJHora", ""]
        if not pj.get("available"):
            L += ["PyJHora is not installed here, so this comparison was not run."]
        else:
            lon = [x for x in pj["rows"] if "point" in x]
            vm = [m for x in pj["rows"] if "varga_mismatches" in x for m in x["varga_mismatches"]]
            compared = sum(x["vargas_compared"] for x in pj["rows"] if "vargas_compared" in x)
            by = {}
            for x in lon:
                by.setdefault(x["point"], []).append(x["arcsec"])
            L += [f"Longitudes compared {len(lon)}. Largest difference {pj['worst_arcsec']:.2f} arcseconds. Divisional placements compared {compared}, different {len(vm)}.", "",
                  "| Point | Difference, arcseconds, smallest to largest | Class |", "|---|---|---|"]
            for p, v in by.items():
                cls = sorted({x["class"] for x in lon if x["point"] == p})
                L.append(f"| {p} | {min(v):+.2f} to {max(v):+.2f} | {', '.join(cls)} |")
            for m in vm:
                L.append(f"- D{m['varga']} {m['point']} at {m['time']}. Application {m['app']}, PyJHora {m['ref']}, {m['arcsec_to_boundary']:.1f} arcsec from a boundary. {m['class']}.")
        L.append("")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date"); ap.add_argument("--lat", type=float); ap.add_argument("--lon", type=float); ap.add_argument("--place", default="Test place")
    ap.add_argument("--times", default=",".join(t.isoformat() for t in DEFAULT_TIMES))
    ap.add_argument("--node", default="mean", choices=["mean", "true"]); ap.add_argument("--ayanamsha", default="lahiri")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parents[2] / "docs" / "TWIN_BIRTH_SENSITIVITY_REPORT.md"))
    ap.add_argument("--sheets", default=str(Path(__file__).resolve().parents[2] / "docs" / "reference" / "twins"))
    ap.add_argument("--jhora-filled")
    ap.add_argument("--extended", action="store_true", help="run all ten built in datasets and write the expanded report")
    a = ap.parse_args(argv)
    if a.jhora_filled:
        for row in compare_jhora_sheet(Path(a.jhora_filled)):
            print(" | ".join(map(str, row)))
        return 0
    if a.date:
        sets = [Dataset(f"{a.place}, custom", date.fromisoformat(a.date), a.lat, a.lon, a.place, [time.fromisoformat(t) for t in a.times.split(",")],
                        config=CalculationConfig(ayanamsha=a.ayanamsha, node_type=a.node))]
    elif a.extended:
        sets = EXTENDED
        a.out = str(Path(a.out).with_name("TWIN_BIRTH_SENSITIVITY_REPORT_EXTENDED.md"))
    else:
        sets = DATASETS
    results = [run(ds) for ds in sets]
    Path(a.out).write_text(render(results), encoding="utf-8")
    Path(a.sheets).mkdir(parents=True, exist_ok=True)
    for r in results:
        slug = re.sub(r"\W+", "_", r["dataset"].place.lower())
        write_jhora_sheet(r["dataset"], r["snaps"], Path(a.sheets) / f"jhora_sheet_{slug}_{r['dataset'].day.isoformat()}.csv")
        write_jhora_sheet(r["dataset"], [r["snaps"][0], r["snaps"][-1]], Path(a.sheets) / f"jhora_core_sheet_{slug}_{r['dataset'].day.isoformat()}.csv", core=True)
    fails = [c for r in results for c in r["checks"] if not c["pass"]] + [b for r in results for b in r["boundaries"] if b.get("found") and not b["pass"]]
    print(f"{sum(len(r['checks']) for r in results)} checks, {len(fails)} failed. Report at {a.out}")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
