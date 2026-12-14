# Twin birth-time testing

How My Janma Patrika is tested for twins born minutes or seconds apart. This is a testing and validation record. No calculation, interpretation, PDF or page code was changed to produce it.

The measured results are in `docs/TWIN_BIRTH_SENSITIVITY_REPORT.md`, which the harness regenerates on every run.

## 1. The existing calculation pipeline

| Step | Module | What happens | Precision |
|---|---|---|---|
| 1. Input | `birth.py`, `BirthInput` | Date, clock time, latitude, longitude, place name, optional zone and fold | Clock time to the second |
| 2. Time zone | `birth.py`, `timeres.py` | Zone found from the coordinates, then the historical rules for that date applied from the IANA database. A time that never existed or happened twice is detected | Exact |
| 3. Astronomical time | `ephemeris/swiss.py` | UTC converted to Julian Day in UT and TT by the Swiss Ephemeris, with Delta T | Double precision |
| 4. Positions | `ephemeris/swiss.py` | Apparent geocentric sidereal longitude and speed of nine points, Lahiri ayanamsha with nutation, mean node by default | Double precision, never rounded |
| 5. Lagna | `ephemeris/swiss.py` | Rising degree for the instant and place | Double precision |
| 6. Rashi, Nakshatra, Pada, house | `zodiac.py` | Taken from the unrounded longitude with exact fractions. Houses by whole sign from the Lagna | Exact rational arithmetic |
| 7. Divisional charts | `vargas.py` | 13 charts (D1, D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D30, D60), one explicit rule each, from the unrounded longitude | Exact rational arithmetic |
| 8. Dasha | `dasha.py` | Vimshottari balance from the Moon's unrounded longitude. Mahadasha, Antardasha and Pratyantardasha as exact fractions of a 365.25 day year, printed to the second | Exact, printed to 1 s |
| 9. Chart conditions | `analysis.py` | Dignity, lordship, aspects, conjunction, combustion, exchange, vargottama | From steps 4 to 7 |
| 10. Yogas | `rules.py`, `guide.py` | 14 rules evaluated on the chart conditions | Deterministic |
| 11. Reading | `interpret.py`, `personal.py`, `synthesis.py`, `consult.py` | Fixed rules and tables turn steps 8 to 10 into text. No language model is involved | Deterministic |

Rounding happens only when a value is printed. Nothing rounded is fed back into a calculation.

## 2. Test architecture

One file, `backend/tools/twin_sensitivity.py`, kept apart from the application. It imports the production functions and never writes to them.

| Part | Purpose |
|---|---|
| `Dataset` | Date, place, coordinates, settings and a list of clock times. Any date and place can be supplied on the command line |
| `snapshot` | Runs the production pipeline for one twin and keeps every unrounded value, the yoga results and every reading |
| `compare` | Compares a twin with the first. Unchanged factors, changed factors, exact degree movement, divisional Lagnas apart from divisional planets, Dasha shifts, yoga differences, reading differences with their cause |
| `checks` | Eleven pass or fail tests, T01 to T11 |
| `boundary_cases` | Searches, on whole seconds, for the instant a boundary is crossed, then builds twins one second apart on either side |
| `pyjhora_compare` | Independent comparison with the PyJHora library |
| `write_jhora_sheet`, `compare_jhora_sheet` | A sheet to fill in from Jagannatha Hora, and a classifier for the filled sheet |
| `render` | Writes the report |

`backend/tests/test_twins.py` runs the harness inside the regular suite (TWIN 001 to 009), so a regression fails the build.

The independent arithmetic used by T05 and T07 is written inside the harness and shares no code with the application.

## 3. Datasets

Every birth is invented.

| Dataset | Date | Place | Zone | Times |
|---|---|---|---|---|
| Fixed offset | 15 January 1990 | Bengaluru, 12.9716, 77.5946 | Asia/Kolkata, UTC+05:30 | 10:00:00, 10:02:00, 10:05:00, 10:10:00, 10:15:00 |
| Daylight saving | 10 July 1985 | New York, 40.7128, -74.0060 | America/New_York, UTC-04:00, daylight time | the same five |
| Boundary twins | both days | both places | as above | found by search, one second apart |

Settings held constant across twins. Lahiri ayanamsha, mean node, whole sign houses, 365.25 day Dasha year.

## 4. What the tests establish

Results on the two datasets, 33 of 33 checks passed.

1. **Time.** Clock gaps reach UTC and the Julian Day with an error of 0.0000 s, with and without daylight saving.
2. **Motion.** Each planet moves by its speed times the gap, to within 0.0022 arcsecond. No jumps.
3. **Lagna.** It advances 0.30 degree a minute at Bengaluru and 0.20 at New York on these days.
4. **Divisional charts.** 28 and 24 placements changed across the twins. Every change coincides with a crossing of that chart's own division. No planet changed any divisional sign in 15 minutes. Every change was a divisional Lagna.
5. **Dasha.** Lord, balance and order match an independent calculation. Sub periods tile their parents with no gap. A later twin's dates all shift by one amount. At Bengaluru that is 9.6 days for a 2 minute gap and 71.8 days for 15 minutes, because the Moon moved 0.13 degree.
6. **Yogas.** All 14 rules gave the same result for all five twins in both datasets.
7. **Readings.** Of 30 readings per twin at Bengaluru and 31 at New York, none differed in wording. Those that differ do so only in a printed date.
8. **Boundaries.** Eleven one second pairs. Each changed exactly what the boundary governs and nothing else of that kind.

### What changes at each boundary

| Boundary crossed | Calculated change | Readings reworded |
|---|---|---|
| Lagna sign | Lagna, all 12 houses, 10 divisional Lagnas | 28 of 30, 29 of 31 |
| Navamsha Lagna | D9 Lagna only | 0 |
| Dashamsha Lagna | D10 Lagna, with other charts whose boundaries fall on the same degree | 0 |
| Shashtiamsha Lagna | D60 Lagna | 0 |
| Moon Pada | Pada, D9 Moon | 0 or 1 |
| Moon Nakshatra | Nakshatra, starting Dasha lord, balance from about 0 to about 1 | 0 |

## 5. Independent reference

### PyJHora, run here

100 longitudes and 1,200 divisional placements compared. Divisional placements different, 0. Largest longitude difference 35.60 arcseconds (Mars).

The difference is constant for each planet across the twins. PyJHora reports true positions. This application reports apparent positions, which include light time and aberration. That is the documented convention in `CALCULATION_CONVENTIONS.md`, and it is classed as expected, not as a defect.

PyJHora shares the Swiss Ephemeris for raw positions. Its chart, divisional and Dasha code is separate.

### Jagannatha Hora, prepared and not run

Jagannatha Hora is a Windows desktop program and could not be run in this environment. Running `python tools/twin_sensitivity.py` writes one sheet per dataset into `docs/reference/twins/`, with 141 rows per twin. The first rows state the settings to select. The repository ignores spreadsheet files as a privacy safeguard, so the sheets are produced on demand and are not stored.

To complete the comparison.

1. Enter the date, place, coordinates and zone from the sheet header into Jagannatha Hora.
2. Set Lahiri ayanamsa, the node type shown, and the traditional Parasara divisional methods.
3. Type each value into the `jhora_value` column. Longitudes as `Sign DD°MM'SS.ss"`.
4. Run `python tools/twin_sensitivity.py --jhora-filled <file>`.

Each row is then classed as match (within 1 arcsecond), rounding (within 2), possible position setting (within 75), possible node setting, or investigate. A constant offset on every planet is reported as an ayanamsa setting. Nothing is ever adjusted to force a match.

## 6. Findings and discrepancies

No defect was found in the calculation. Five points are worth recording.

| No. | Finding | Kind | Proposed action, not implemented |
|---|---|---|---|
| 1 | The birth form accepts whole minutes. The engine accepts seconds. Twins born in the same minute get identical charts, and the Lagna moves 0.2 to 0.3 degree in that minute | Product decision, 13 December 2026 | Keep minute precision. No seconds field. See `TWIN_BIRTH_VALIDATION_EXPANSION.md` section 1 |
| 2 | Twins up to 15 minutes apart, with no Lagna sign change, receive the same wording in every reading | By design | The readings use D1 houses, lords, dignity, yogas and the running periods. State this in the FAQ if you wish |
| 3 | A change of Navamsha, Dashamsha or Shashtiamsha Lagna rewords no reading | By design | Divisional Lagnas are calculated and shown, but the readings do not draw on them. Using them would be a change to interpretation logic |
| 4 | Dasha dates differ by days between twins minutes apart | Correct and expected | The time sensitivity panel already says so. No action |
| 5 | With the true node selected, Rahu differs from PyJHora by up to 3.72 arcseconds at some instants and 0.00 at others | Small, unexplained | Worth a look. It cannot change a sign or Nakshatra except within 4 arcseconds of an edge |

## 7. Files

Added. `backend/tools/twin_sensitivity.py`, `backend/tests/test_twins.py`, `docs/TWIN_BIRTH_TESTING.md`, `docs/TWIN_BIRTH_SENSITIVITY_REPORT.md`.

Changed. `backend/tools/make_test_report.py` (one line, to list the TWIN tests) and `docs/END_TO_END_TEST_REPORT.md`.

No file under `backend/jyotisha/` was changed.

## 8. Follow-up audit

The follow-up work is recorded in five documents. `JAGANNATHA_HORA_VALIDATION.md`, `DIVISIONAL_CHART_INTERPRETATION_AUDIT.md`, `DASHA_CALCULATION_AUDIT.md`, `YOGA_RULES_AUDIT.md` and `TWIN_BIRTH_VALIDATION_EXPANSION.md`. The expanded measurements on ten datasets are in `TWIN_BIRTH_SENSITIVITY_REPORT_EXTENDED.md`.

Two statements above are refined there. Finding 3 is restated exactly. Planetary dignity in a divisional chart is used. Divisional Lagnas and houses are not. And the small Lagna difference from PyJHora is explained by a time scale convention.
