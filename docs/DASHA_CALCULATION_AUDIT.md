# Vimshottari Dasha calculation audit

An independent review of `backend/jyotisha/dasha.py`. No change was made to it. Figures come from `backend/tools/validation_audit.py` and can be reproduced by running it.

## 1. Summary

| Item | Status |
|---|---|
| Starting lord and balance from the Moon | Verified and passed |
| Order and length of Mahadasha, Antardasha, Pratyantardasha | Verified and passed |
| Dates against an independent calculation | Verified and passed, 145,800 periods within 1 second |
| Dates against PyJHora | Verified with limitations, 2,430 Antardasha starts within 2 minutes under the same year length |
| Dates against Jagannatha Hora | Not yet independently validated |
| Size of the date shift between twins | Verified and passed. It is a property of the method, not an error |
| Behaviour at a Nakshatra boundary | Verified and passed |
| Year of 365.25 days | Verified with limitations. A convention. It is not the only one in use |
| Balance shown as years, months and days | Recommended improvement, display only |

No defect was found.

## 2. What the code does

`vimshottari(moon_longitude, birth_utc, year_days=365.25)`.

1. The Moon's sidereal longitude is taken as the exact value of the stored number, with no rounding (`Fraction(moon_longitude)`).
2. Nakshatra index is the whole part of longitude divided by 13°20'. The fraction of the Nakshatra already crossed is the remainder divided by 13°20'.
3. The starting lord is the index modulo 9 in the order Ketu, Venus, Sun, Moon, Mars, Rahu, Jupiter, Saturn, Mercury, with 7, 20, 6, 10, 7, 18, 16, 19, 17 years.
4. The first Mahadasha is placed so that the crossed fraction of it lies before birth. Its start is therefore before the birth instant.
5. Each Antardasha is the Mahadasha length times the sub lord's years over 120, starting from the Mahadasha lord. Each Pratyantardasha divides an Antardasha the same way.
6. All lengths are exact fractions. A boundary is one value shared by the period ending and the period starting, so gaps and overlaps cannot occur. Dates are printed in UTC to the second.

## 3. Verification by hand, Bengaluru 15 January 1990, 10:00

| Step | Value |
|---|---|
| Moon, unrounded | 139.8616937398271° |
| Nakshatra index | 10, Purva Phalguni, starting at 133.3333° |
| Lord | index 10 modulo 9 is 1, Venus, 20 years |
| Fraction crossed | (139.86169 − 133.33333) ÷ 13.33333 = 0.48962703 |
| Balance by hand | (1 − 0.48962703) × 20 × 365.25 = 3728.27454229 days |
| Balance from the engine | 3728.27454229 days |

They agree to nine decimal places.

## 4. Why twins minutes apart get dates days apart

The report showed 9.6 days for a 2 minute gap at Bengaluru. This was checked from the raw numbers.

| Step | Value |
|---|---|
| Moon at 10:00 | 139.8616937° |
| Moon at 10:02 | 139.8791737° |
| Moved | 0.0174800°, at 12.586° a day |
| Venus period per degree of the Moon | 20 × 365.25 ÷ 13.3333 = 547.875 days |
| Shift by hand | 0.0174800 × 547.875 = 9.5768 days |
| Shift from the engine | 9.5768 days |

The cause is arithmetic. A whole Mahadasha is mapped onto 13°20' of the Moon's path. The Moon covers that in about a day. So one day of birth time stands for up to 20 years of Dasha, and one minute stands for days.

Days of shift in every later Dasha date, for each minute of birth time.

| Starting lord | Slow Moon, 11.8° a day | Mean Moon, 13.18° | Fast Moon, 15.4° |
|---|---|---|---|
| Sun, 6 years | 1.35 | 1.50 | 1.76 |
| Ketu or Mars, 7 | 1.57 | 1.76 | 2.05 |
| Moon, 10 | 2.24 | 2.51 | 2.93 |
| Jupiter, 16 | 3.59 | 4.01 | 4.69 |
| Mercury, 17 | 3.82 | 4.26 | 4.98 |
| Rahu, 18 | 4.04 | 4.51 | 5.27 |
| Saturn, 19 | 4.27 | 4.76 | 5.57 |
| Venus, 20 | 4.49 | 5.01 | 5.86 |

Across the ten twin datasets the measured shift for a 2 minute gap ran from 71.3 hours (3.0 days) to 229.8 hours (9.6 days), inside this table. Test TWIN 014 asserts the range.

**What this means for the product.** A birth time recorded to the minute fixes Dasha dates to within about 1 to 6 days at best. A time that is 15 minutes out moves them by 3 weeks to 3 months. This is true of every Vimshottari program. The dates should be read as approximate, and the application's time sensitivity panel already says so.

## 5. Behaviour at a Nakshatra boundary

Twins one second apart, on either side of the Moon's entry into Uttara Phalguni (Bengaluru dataset, 23:03:45 and 23:03:46).

| | One second before | One second after |
|---|---|---|
| Nakshatra | Purva Phalguni | Uttara Phalguni |
| Starting lord | Venus | Sun |
| Fraction of first period left | 0.0000094 | 0.9999986 |
| Sun Mahadasha begins | 19:12:48 UTC, 1.65 hours after birth | 17:29:27 UTC, 4.3 minutes before birth |
| Sun Mahadasha ends | 16 January 1996, 07:12:48 | 16 January 1996, 05:29:27 |

The starting lord changes, as it must. The dates on the two sides differ by 1.72 hours for one second of birth time. That equals the ordinary rate in section 4 (about 2 hours a second under Venus). There is no extra jump at the boundary. The two timelines join.

## 6. Independent recalculation

`independent_dasha` in `backend/tools/validation_audit.py` builds all 729 Pratyantardashas with ordinary floating point from the textbook description. It shares no code with `dasha.py`.

| Charts | Periods compared | Lord order | Largest date difference |
|---|---|---|---|
| 200 random | 145,800 | identical in all | 0.999 second |

The application prints whole seconds, which accounts for the difference. Test TWIN 013 repeats this on 40 charts in the regular suite.

`backend/tests/test_reference_pyjhora.py` also compares 30 charts and 81 Antardasha starts each with PyJHora, under two year lengths, within 2 minutes.

## 7. The 365.25 day year

**Verified with limitations.** The arithmetic is right for the chosen year. The choice itself is a convention.

Difference in a Dasha date from the application's value, in days, at a given age.

| Year length | Age 20 | Age 40 | Age 60 | Age 80 |
|---|---|---|---|---|
| 365.25, the application | 0 | 0 | 0 | 0 |
| 365.2425, Gregorian mean | −0.15 | −0.30 | −0.45 | −0.60 |
| 365.2422, tropical | −0.16 | −0.31 | −0.47 | −0.62 |
| 365.2564, sidereal | +0.13 | +0.26 | +0.38 | +0.51 |
| 360, savana | −105 | −210 | −315 | −420 |

Among solar years the choice moves a date by under a day in a lifetime. That is smaller than the effect of one minute of birth time. The 360 day year is a different tradition and gives dates years apart by old age. Some programs also offer a year measured by the Sun's own motion.

The application states its convention in `CALCULATION_CONVENTIONS.md` section 9 and in the Dasha output (`year_days`). When comparing with any other program, match this setting first.

## 8. Points noted

| No. | Point | Class |
|---|---|---|
| 1 | The balance is also shown as years, months and days using 30 day months (`as_years_months_days`). It is a display approximation and can differ by a few days from a calendar count | Recommended improvement, display only. The exact value in days is correct |
| 2 | Dates are cut to the whole second, not rounded | No practical effect |
| 3 | Only Vimshottari is implemented. Conditional Dashas are not | Scope, by design |
| 4 | The Moon used is the apparent position with the Lahiri ayanamsha. A program using true positions differs by under 1 arcsecond on the Moon, which is about 13 minutes of Dasha time under Venus | Negligible |

## 9. Conclusion

The Vimshottari implementation is mathematically correct for its stated conventions. The large shifts between twins are real and come from the method. The remaining gap is external validation against Jagannatha Hora, described in `JAGANNATHA_HORA_VALIDATION.md`.
