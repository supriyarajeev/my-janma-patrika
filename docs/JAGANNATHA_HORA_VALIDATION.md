# Jagannatha Hora validation

**Status. Not yet independently validated.** The comparison with Jagannatha Hora has not been performed. Jagannatha Hora is a Windows desktop program and cannot be run in the environment where this audit was made. This document gives the settings, a checklist and a sheet so the comparison can be completed by hand, and it records what has been validated by other means.

Nothing in this document should be read as a claim that Jagannatha Hora agrees with the application.

## 1. What has and has not been done

| Item | Status | Evidence |
|---|---|---|
| Comparison sheet generator | Verified and passed | `write_jhora_sheet` in `backend/tools/twin_sensitivity.py`. Test TWIN 008 fills a sheet and reads it back |
| Classifier for a filled sheet | Verified and passed | `compare_jhora_sheet`, same test. A planted one degree error is reported as investigate |
| Comparison with Jagannatha Hora itself | Not yet independently validated | No value from the program has been entered |
| Comparison with PyJHora, a separate Python library by another author that follows the same book | Verified with limitations | 500 longitudes and 6,000 divisional placements on ten datasets. See section 5 |
| Comparison with NASA JPL Horizons | Verified with limitations | Seven bodies at three instants, largest difference 0.088 arcsecond. `docs/ASTRONOMICAL_VALIDATION.md` |

## 2. Settings to select in Jagannatha Hora

Menu names are given as they are commonly described for version 7 and 8. Confirm each on screen, because names differ between versions.

| Setting | Select | Why |
|---|---|---|
| Ayanamsa | Lahiri, the standard Chitrapaksha value. Not a "true" Chitra or Pushya variant | The application uses the Swiss Ephemeris Lahiri mode |
| Planet positions | Geocentric and **apparent**. The program's own default is reported to be true positions | The application reports apparent positions. Leaving the default gives a steady difference of up to about 55 arcseconds on a planet |
| Nodes | Mean | The application default. Use true only if the application is also set to true |
| Rasi chart houses | Whole sign, each sign one house from the Lagna | As in the application |
| Divisional charts | The traditional Parasara method for each. D2 by the Sun and Moon Hora. D30 by the unequal Parasara Trimsamsa. Do not apply the "recommended by author" preset, which changes some charts | The application implements one traditional rule per chart, listed in `backend/jyotisha/vargas.py` |
| Vimshottari year | A fixed year of 365.25 days if a user defined length is offered. Otherwise 365.2425 days | The application uses 365.25. See section 4 for the size of the difference |
| Time zone | Type the offset shown in the sheet header by hand, including daylight saving | Avoids relying on the program's own zone tables |
| Coordinates | The latitude and longitude in the sheet header, to four decimals | |

Options found under Preferences, Related to Calculations, Planet Calculation Options.

## 3. Checklist

1. Open the core sheet for one dataset, for example `jhora_core_sheet_bengaluru_1990-01-15.csv`. It holds two twins, 10:00 and 10:15, 98 values each.
2. In Jagannatha Hora create a chart with the date, time, coordinates and offset from the sheet header.
3. Apply every setting in section 2.
4. For each row type the program's value into the `jhora_value` column.
   - Longitudes as `Sign DD°MM'SS.ss"`, for example `Simha 19°51'42.10"`.
   - Signs by the names used in the sheet (Mesha to Meena).
   - Nakshatra and Pada as `Purva Phalguni 2`.
   - Dasha starts as `YYYY-MM-DD` in UTC, or with a time as `YYYY-MM-DDTHH:MM:SS+00:00`.
5. Save as CSV and send it back, or run `python tools/twin_sensitivity.py --jhora-filled <file>`.
6. Repeat for the second twin. Two datasets are enough for a first result. Bengaluru (fixed offset) and New York (daylight saving) are suggested.

## 4. What each row covers and how a difference is classed

| Rows per twin | Content |
|---|---|
| 10 | D1 longitude of the Lagna and nine points |
| 10 | Nakshatra and Pada of each |
| 50 | Sign of each point in D9, D10, D12, D30 and D60 |
| 1 | Vimshottari balance at birth |
| 9 | Start of each Mahadasha |
| 9 | Start of each Antardasha in the first full Mahadasha |
| 9 | Start of each Pratyantardasha in its first Antardasha |

| Size of difference | Class | Meaning |
|---|---|---|
| Longitude within 1 arcsecond | Match | |
| Within 2 arcseconds | Rounding | The program prints fewer digits |
| Planet within 75 arcseconds, steady across twins | Position setting | Apparent against true positions |
| Lagna within about 16 arcseconds, births after 1972 | Time scale convention | See below |
| Every planet off by one constant amount | Ayanamsa setting | A different Lahiri variant |
| Rahu and Ketu off by up to 2.5 degrees | Node setting | Mean against true |
| Dasha start within 0.01 day | Match | |
| Dasha start within 3 days, growing with age | Dasha year setting | 365.25 against 365.2425 gives 0.45 day at age 60. A solar or 360 day year gives far more |
| Divisional sign differs, planet within 75 arcseconds of a division edge | Explained by the position setting | |
| Anything else | Investigate | Recorded as a possible defect until explained |

### A convention found during this audit. Clock time is treated as UTC

`SwissEphemerisEngine.julian_day` in `backend/jyotisha/ephemeris/swiss.py` calls `swe.utc_to_jd`. It treats the birth clock time as UTC and converts to UT1, the time scale the ephemeris needs. PyJHora, and most astrology programs, treat the clock time as UT directly.

| Dataset | Year | Application minus naive reading | Effect on the Lagna |
|---|---|---|---|
| Kolkata | 1943 | 0.00 s | 0.00 arcsecond |
| New York | 1985 | 0.56 s | 6.6 arcseconds |
| Bengaluru | 1990 | 0.30 s | 5.5 arcseconds |

The difference is UT1 minus UTC, always under 0.9 second, and it exists only from 1972, when UTC took its present form. Computing the ascendant directly from the Swiss Ephemeris at each Julian Day reproduces both programs exactly, so this is a convention and not an error. The application's choice is the stricter one. Test TWIN 017 pins it.

**Verified with limitations.** Expect Jagannatha Hora to show the same small Lagna offset for births after 1972.

## 5. The PyJHora comparison in detail

Ten datasets, five twins each, run by `pyjhora_compare`. The application was set to the true node for the Rahu and Ketu rows only, because PyJHora uses the true node.

| Quantity | Compared | Result |
|---|---|---|
| Longitudes | 500 | Largest difference 54.35 arcseconds (Mercury, Quito). Each planet's difference is steady across the five twins |
| Moon | 50 | Within 1 arcsecond in every case |
| Divisional placements, 12 charts | 6,000 | 8 differ. All 8 are a planet within 25 arcseconds of a division edge in D20 or D60 |
| Classed investigate | | 0 |

**Limitations.**
1. PyJHora uses the Swiss Ephemeris for raw positions, as the application does. Agreement on longitudes therefore tests settings and conventions more than astronomy. The astronomy is tested against JPL Horizons, on a small sample.
2. PyJHora's divisional and Dasha code is separate from the application's, so agreement there is meaningful.
3. One item is unexplained. With the true node, Rahu differs from PyJHora by up to 3.72 arcseconds at some Bengaluru instants and by 0.01 or less in the other nine datasets. **Potential defect, low severity**, in one program or the other. Not investigated further.

## 6. Recommended next step

Complete the core sheet for Bengaluru and New York. About 390 values. That would move D1, five divisional charts and three Dasha levels from "verified against a library that shares the ephemeris" to "verified against the reference program most Jyotisha practitioners use".
