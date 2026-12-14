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


@pytest.fixture(scope="module", params=range(len(tw.EXTENDED)), ids=[d.place for d in tw.EXTENDED])
def result(request):
    return tw.run(tw.EXTENDED[request.param])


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
        assert 0 < (b["boundary"] - b["lon_before"]) % 360 < 0.01 and 0 <= (b["lon_after"] - b["boundary"]) % 360 < 0.01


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
    assert any("Lahiri" in c for c in rows[3]) and len(rows) - head - 1 == 2 * (10 + 10 + 12 * 10 + 1 + 9 + 9 + 9)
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


# ---------------------------------------------------------------- expanded validation

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import validation_audit as va  # noqa: E402


def test_TWIN_010_ten_datasets_cover_both_hemispheres_seven_offsets_and_historic_clock_rules():
    offs = {}
    for ds in tw.EXTENDED:
        s = tw.snapshot(ds, ds.times[0])["settings"]
        offs[ds.place] = (s["utc_offset"], s["dst_in_effect"])
    assert offs["Kolkata"] == ("+06:30", True) and offs["London"] == ("+02:00", True) and offs["Tokyo"] == ("+10:00", True)     # wartime and occupation era rules
    assert offs["Kathmandu"][0] == "+05:45" and offs["Sydney"] == ("+11:00", True) and offs["Sao Paulo"] == ("-02:00", True)
    assert len({o for o, _ in offs.values()}) >= 9 and min(d.latitude for d in tw.EXTENDED) < -30 and max(d.latitude for d in tw.EXTENDED) > 60


def test_TWIN_011_sixty_random_twin_pairs_pass_every_check_and_every_reworded_reading_has_a_cause():
    r = va.random_twins(60)
    assert r["pairs"] >= 55 and r["failed"] == []
    assert "none found" not in r["causes"]


def test_TWIN_012_no_rounding_at_any_division_boundary_of_any_chart():
    r = va.varga_edges()
    assert r["longitudes_tested"] > 7000 and r["disagreements"] == 0


def test_TWIN_013_every_dasha_date_matches_an_independent_calculation():
    r = va.dasha_audit(40)
    assert r["periods_compared"] == 40 * 729 and r["worst_seconds"] < 1.0                # the application prints whole seconds
    h = r["by_hand"]
    assert abs(h["balance_days_by_hand_10_00"] - h["balance_days_engine_10_00"]) < 1e-6
    assert abs(h["shift_days_by_hand"] - h["shift_days_engine"]) < 1e-6 and 9.5 < h["shift_days_engine"] < 9.7


def test_TWIN_014_dasha_dates_move_between_one_and_six_days_for_each_minute_of_birth_time(result):
    d = result["diffs"][0]                                                                # the 2 minute twin
    if d["dasha"]["lord"][0] != d["dasha"]["lord"][1]:
        pytest.skip("a Nakshatra boundary falls inside the window")
    per_minute = abs(d["dasha"]["first_end_shift_s"]) / 86400 / d["minutes"]
    assert 1.2 < per_minute < 6.0, per_minute


def test_TWIN_015_twins_born_in_the_repeated_hour_of_a_clock_change_are_an_hour_apart():
    from jyotisha.birth import BirthInput, calculate_birth_identity
    from jyotisha.timeres import AmbiguousLocalTime, NonexistentLocalTime
    first = calculate_birth_identity(BirthInput(date(2004, 10, 31), time(1, 30), 40.7128, -74.0060, "New York", None, 0))
    second = calculate_birth_identity(BirthInput(date(2004, 10, 31), time(1, 30), 40.7128, -74.0060, "New York", None, 1))
    assert (tw._dt(second.resolved_time["utc"]) - tw._dt(first.resolved_time["utc"])).total_seconds() == 3600
    assert first.resolved_time["utc_offset"] == "-04:00" and second.resolved_time["utc_offset"] == "-05:00"
    assert 8 < tw._sep(second.lagna.longitude, first.lagna.longitude) < 20                # the same clock time, a different chart
    with pytest.raises(AmbiguousLocalTime):
        calculate_birth_identity(BirthInput(date(2004, 10, 31), time(1, 30), 40.7128, -74.0060, "New York", None, None))
    with pytest.raises(NonexistentLocalTime):
        calculate_birth_identity(BirthInput(date(2004, 4, 4), time(2, 30), 40.7128, -74.0060, "New York", None, None))


def test_TWIN_016_a_time_given_to_the_minute_is_read_as_the_start_of_that_minute():
    from fastapi.testclient import TestClient
    from jyotisha.api import app
    c = TestClient(app)
    body = {"birth_date": "1990-01-15", "latitude": 12.9716, "longitude": 77.5946, "place_name": "Bengaluru"}
    a = c.post("/v1/chart", json=dict(body, birth_time="10:00")).json()["record"]
    b = c.post("/v1/chart", json=dict(body, birth_time="10:00:00")).json()["record"]
    assert a["resolved_time"]["local"] == "1990-01-15T10:00:00" and a["fingerprint"] == b["fingerprint"] and a["lagna"]["longitude"] == b["lagna"]["longitude"]
    web = (Path(__file__).resolve().parents[1] / "jyotisha" / "web" / "app.js").read_text(encoding="utf-8")
    assert 'step: "60"' in web and 'f.birth_time + ":00"' in web                          # the form asks for minutes and sends :00


def test_TWIN_017_civil_time_is_treated_as_utc_and_converted_to_ut1():
    """After 1972 the application's Julian Day differs from a naive reading of the clock by UT1 minus UTC, under a second. Before 1972 it does not."""
    import swisseph as swe
    for ds, lo, hi in ((tw.EXTENDED[0], 0.05, 0.95), (tw.EXTENDED[1], 0.05, 0.95), (tw.EXTENDED[5], -0.001, 0.001)):
        s = tw.snapshot(ds, ds.times[0])
        u = tw._dt(s["utc"])
        naive = swe.julday(u.year, u.month, u.day, u.hour + u.minute / 60 + u.second / 3600)
        assert lo < (s["jd_ut"] - naive) * 86400 < hi, (ds.place, (s["jd_ut"] - naive) * 86400)
