"""Twin births. Same day, place and settings, clock times minutes or one second apart.

The harness lives in tools/twin_sensitivity.py and only reads the production functions. Every birth here is invented.
"""
import csv
import sys
from datetime import date, time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import twin_sensitivity as tw  # noqa: E402


@pytest.fixture(scope="module", params=range(len(tw.DATASETS)), ids=[d.place for d in tw.DATASETS])
def result(request):
    return tw.run(tw.DATASETS[request.param])


def test_TWIN_001_every_pass_or_fail_check_passes(result):
    failed = [(c["id"], c["detail"]) for c in result["checks"] if not c["pass"]]
    assert len(result["checks"]) == 11 and failed == []


def test_TWIN_002_twins_minutes_apart_share_planet_signs_and_differ_only_by_exact_motion(result):
    first = result["snaps"][0]
    for s, d in zip(result["snaps"][1:], result["diffs"]):
        assert all(s["planets"][p]["rashi"] == first["planets"][p]["rashi"] for p in tw.POINTS)
        assert 0 < d["degrees"]["Moon"] < 0.2 and 0 < d["degrees"]["Lagna"] < 8          # the Moon barely moves, the Lagna moves degrees
        assert abs(d["degrees"]["Rahu"] - d["degrees"]["Ketu"]) < 1e-9                    # the nodes stay opposite


def test_TWIN_003_divisional_lagnas_move_with_the_clock_and_planets_do_not_invent_changes(result):
    widest = result["diffs"][-1]
    assert widest["vargas"][60]["lagna"] is not None                                      # the D60 Lagna cannot survive a quarter of an hour
    for d in result["diffs"]:
        for n, v in d["vargas"].items():
            for p in v["planets"]:                                                        # a planet may change division only by its own motion
                a = result["snaps"][0]["planets"][p]["longitude"]
                assert tw.division(a, n) != tw.division(a + d["degrees"][p], n)


def test_TWIN_004_dasha_dates_shift_by_the_balance_and_never_reorder(result):
    for d in result["diffs"]:
        assert d["dasha"]["sequence_same"] and d["dasha"]["lord"][0] == d["dasha"]["lord"][1]
        assert d["dasha"]["balance_days"] < 0                                             # a later twin has less of the first period left
        assert abs(d["dasha"]["first_end_shift_s"] - (d["minutes"] * 60 + d["dasha"]["balance_days"] * 86400)) < 1.5


def test_TWIN_005_readings_differ_only_where_a_calculated_factor_differs(result):
    for d in result["diffs"]:
        for it in d["interpretation"]:
            assert it["only_numbers"] or not d["same_inputs"], it                         # wording never changes on identical chart factors


def test_TWIN_006_boundary_twins_one_second_apart_change_exactly_what_the_boundary_governs(result):
    found = [b for b in result["boundaries"] if b.get("found")]
    assert len(found) >= 5 and all(b["pass"] for b in found), [(b["label"], b["detail"]) for b in found if not b["pass"]]
    by = {b["label"]: b for b in found}
    assert by["Lagna sign"]["interpretation_changes"] > 0                                 # a new Lagna is a new reading
    for b in found:
        assert b["lon_before"] < b["boundary"] <= b["lon_after"] and b["lon_after"] - b["lon_before"] < 0.01


def test_TWIN_007_independent_reference_agrees_within_the_known_position_convention(result):
    pj = result["pyjhora"]
    if not pj.get("available"):
        pytest.skip("PyJHora is not installed")
    assert pj["worst_arcsec"] < 75
    assert not [x for x in pj["rows"] if x.get("class") == "investigate"]
    assert not [m for x in pj["rows"] for m in x.get("varga_mismatches", []) if m["class"] == "investigate"]


def test_TWIN_008_the_jagannatha_hora_sheet_round_trips_and_classifies_differences(tmp_path):
    ds = tw.DATASETS[0]
    snaps = [tw.snapshot(ds, t) for t in ds.times[:2]]
    sheet = tmp_path / "sheet.csv"
    tw.write_jhora_sheet(ds, snaps, sheet)
    rows = list(csv.reader(sheet.open(encoding="utf-8")))
    head = next(i for i, r in enumerate(rows) if r == tw.JHORA_FIELDS)
    assert any("Lahiri" in c for c in rows[3]) and len(rows) - head - 1 == 2 * (10 + 1 + 12 * 10 + 1 + 9)
    for r in rows[head + 1:]:
        r[4] = r[2]                                                                       # fill the reference column with the same values
    moon = next(r for r in rows[head + 1:] if r[1] == "Moon longitude")
    moon[4] = moon[2].replace("19°", "20°")                                               # and plant one real difference
    with sheet.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    out = tw.compare_jhora_sheet(sheet)
    verdicts = [o[4] for o in out]
    assert sum(v.endswith("match") or v == "match" for v in verdicts) == len(out) - 1
    assert [o for o in out if "investigate" in o[4]][0][1] == "Moon longitude"


def test_TWIN_009_other_dates_and_places_can_be_supplied():
    ds = tw.Dataset("Custom", date(2001, 3, 9), 19.076, 72.8777, "Mumbai", [time(4, 0, 0), time(4, 3, 0)])
    r = tw.run(ds, with_boundaries=False)
    assert all(c["pass"] for c in r["checks"]) and "Mumbai" in tw.render([r])
