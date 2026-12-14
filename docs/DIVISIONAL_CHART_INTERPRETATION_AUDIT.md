# Divisional chart usage in the interpretation engine

An audit of what the readings actually draw on. It was made by reading the code, then measured on 300 random charts and on the twin boundary tests. No interpretation rule was changed.

## 1. The short answer

The earlier twin report said the readings do not use divisional Lagnas. That is correct, and it needs a more exact statement.

| Divisional factor | Used in readings? | Where |
|---|---|---|
| A planet's sign dignity in the divisional chart assigned to a life area | **Yes** | `synthesis.read`, `consult.area_main`, `personal._career` |
| A planet's Navamsa sign dignity and Vargottama | **Yes** | `analysis.py`, `interpret._limits`, `personal._marriage` |
| The divisional Lagna of any chart | No | |
| Houses counted inside a divisional chart | No | |
| House lords of a divisional chart | No | |
| Aspects or conjunctions inside a divisional chart | No | |
| Combined strength across the divisions (Vimshopaka) | No | |

So the divisional charts are used in one way only. The engine asks how strong a D1 house lord is by sign in one other chart. It never reads a divisional chart as a chart, with its own Lagna and houses.

All 13 charts are calculated and displayed correctly. That is a separate matter, covered in `TWIN_BIRTH_VALIDATION_EXPANSION.md`.

### Evidence from the boundary tests

| Boundary crossed, twins one second apart | Pairs | Readings reworded |
|---|---|---|
| Navamsha Lagna | 10 | 0 in every pair |
| Dashamsha Lagna | 10 | 0 in every pair |
| Shashtiamsha Lagna | 10 | 0 in every pair |
| Moon Pada, which moves the Moon's Navamsa sign | 10 | 0 in 8 pairs, 1 in 2 pairs |
| Lagna sign | 10 | 28 to 30 of about 30 |

Test T10 treats the divisional Lagnas as outside the inputs of a reading. It passed on 10 datasets, 55 boundary pairs and 150 random pairs. If a divisional Lagna ever came into use, that test would fail and show it.

## 2. How one life area is read

Every area follows the same frame, defined in `taxonomy.LIFE_AREAS` and applied by `synthesis.read`.

1. One or more main houses. Each house lord is judged by sign dignity, combustion and the kind of house it sits in (`synthesis.condition`).
2. Planets in the main houses and planets aspecting them (`_house_influence`).
3. Up to two natural significators, judged the same way.
4. One assigned divisional chart. Each main house lord's sign dignity there. Own, exalted or moolatrikona "confirms". Debilitated "tempers". Anything else has no effect.
5. Yoga rules tagged with the area.
6. The label (strong, supportive, mixed, challenging) from the house lord first, then influences, then the significator, then the divisional result.
7. Timing from the running Mahadasha and Antardasha lords, by whether they rule or occupy the area's houses (`consult.current_influence`).

The personal sentences (`personal.py`) are chosen from tables keyed on these same verdicts.

A second list of supporting houses exists in the taxonomy for each area. It is not read by `synthesis.read`.

## 3. The matrix

"Share" is the percentage of 300 random charts in which the area's divisional chart confirmed or tempered the reading.

| Interpretation area | Engine area | D1 factors used | D9 used | D10 used | Other division used | Dasha factors | Yogas and conditions | Missing or possibly useful |
|---|---|---|---|---|---|---|---|---|
| 1. Overall chart overview | `personal.overview` | Lagna sign, Moon sign and house, Lagna lord, element and mode balance of nine points, planets in kendras and in houses 6, 8, 12, the fullest house | None | None | None | Running Mahadasha and Antardasha, for the current chapter | Established yogas, with their tier | Lagna and Moon Nakshatra. Houses counted from the Moon. Navamsa Lagna |
| 2. Personality and temperament | `personal.patterns`, area `health` | As above, plus the 1st lord, Sun, Moon, Mars, Saturn, Mercury verdicts and the 4th, 5th, 9th lords | None | None | None. The area's chart is D1 | Current influence | Lagna lord rules | Moon Nakshatra, the usual basis for temperament. Atmakaraka. D9 Lagna |
| 3. Career and profession | `career` | 10th house, its lord, occupants, aspects. Sun, Saturn, Mercury, Jupiter. Sun or Mars in the 10th | Yoga limits only | **Yes.** Dignity of the 10th lord in D10. Share 32.3% | None | Current influence through houses 10 | Raja, Mahapurusha, Gajakesari, Budhaditya | D10 Lagna and its lord. The 10th house of D10. Planets in the D10 kendras. The 10th from the Moon. All are time sensitive except the last |
| 4. Finances and wealth | `wealth` | 2nd and 11th houses and lords, 12th lord's house, Jupiter, Venus | Yoga limits only | None | D2 Hora is assigned. It is stated in the reasoning and does not affect the label. Share 0% | Current influence through houses 2, 11 | Dhana, Chandra Mangala | A real use of the Hora. The 2nd and 11th from the Moon |
| 5. Marriage and relationships | `marriage`, `love` | 7th house, lord, occupants. 5th lord. Venus, Jupiter | **Yes.** Navamsa dignity of the 7th lord (5th lord for love). A partner is described only if the Navamsa agrees. Share 29.7% and 31.0% | None | None | Current influence through house 7 or 5 | Malavya | D9 Lagna, the 7th house of D9 and its lord. Venus in D9 is covered only when Venus is the house lord. The 7th from the Moon and from Venus |
| 6. Children and family | `children`, `parents` | 5th house and lord, Jupiter. 9th and 4th houses and lords, Sun, Moon | Yoga limits only | None | **Yes.** D7 for children, share 33.0%. D12 for parents, share 48.3% | Current influence | None tagged | The 5th house of D7. The Lagna of D7 and D12. The 5th from Jupiter and from the Moon |
| 7. Education and learning | `education` | 4th, 5th, 9th houses and lords, Mercury, Jupiter | Yoga limits only | None | **Yes.** D24, share 64.3% across three lords | Current influence | Gajakesari, Budhaditya, Bhadra | D24 Lagna. The 2nd house, listed as support and unread |
| 8. Health and vitality | `health` | 1st house and lord, 6th lord's house, Sun, Moon | Yoga limits only | None | None. The area's chart is D1 | Current influence | Lagna lord rules | D30, which the engine assigns to obstacles and not to health. Houses 6 and 8, listed as support and unread |
| 9. Spirituality | `spirituality` | 9th and 12th houses and lords, Jupiter, Ketu's house | Yoga limits only | None | **Yes.** D20, share 47.3% | Current influence | Hamsa | D20 Lagna. The 12th from the Atmakaraka in D9, a Jaimini idea outside the present method |
| 10. Property and assets | `home` | 4th house and lord, occupants, Moon, Mars, Venus | Yoga limits only | None | **Yes.** D4, share 27.3% | Current influence | Malavya | D16 for vehicles. D4 Lagna |
| 11. Partnerships | Read within `marriage` | 7th house only | As marriage | None | None | As marriage | None | No separate reading for business partnership |
| 12. Foreign travel and relocation | `foreign` | 12th and 9th houses and lords, 4th lord in the 12th, Rahu's house | Yoga limits only | None | None. The area's chart is D1 | Current influence | None tagged | Movable signs and the 3rd, 7th and 12th houses are commonly cited. No divisional basis is proposed |
| 13. Personal development | No dedicated area. Nearest are `fortune` and `courage` | 9th house and lord, Jupiter. 3rd house and lord, Mars | Fortune uses D9, share 26.0% | None | Courage uses D3, share 26.7% | Current influence | Gajakesari, Hamsa, Raja, Ruchaka | A decision on whether this should be an area at all |
| 14. Challenges and opportunities | `obstacles`, `fortune` | 6th, 8th, 12th houses and lords, Saturn | Yoga limits only | None | **Yes.** D30 for obstacles, share 68.3% across three lords | Current influence | Viparita Raja | Neecha Bhanga, stated as not applied |
| 15. Current Mahadasha and Antardasha | `personal.periods` | D1 house and verdict of each period lord | None | None | None | Mahadasha and Antardasha lords and dates. Pratyantardasha is calculated and shown but not interpreted | Yogas whose planets include a period lord | The period lord's Navamsa strength. Its Nakshatra lord. Its position from the Mahadasha lord |
| 16. Future planetary periods | `personal.periods`, timeline | D1 house of the next Antardasha lord, and of the next Mahadasha lord | None | None | None | Upcoming list to 25 years | None | As row 15 |

Friends and networks (`friends`) reads the 11th house, its lord and Jupiter, with no divisional chart.

## 4. Which uses are traditional

The commonly cited statement of what each division is for is the chapter on the use of the sixteen divisions in the Brihat Parashara Hora Shastra. It associates the Lagna chart with the body, Hora with wealth, Drekkana with siblings, Chaturthamsa with fortune and property, Saptamsa with children, Navamsa with the spouse, Dasamsa with power and position, Dvadasamsa with parents, Shodasamsa with conveyances, Vimsamsa with worship, Chaturvimsamsa with learning, Trimsamsa with misfortune, and Shashtiamsa with all matters.

**Not yet independently validated.** That list is given from the commonly taught form. It has not been checked against a named edition in this project, in line with the 0 of 22 sources verified recorded in `ASTROLOGY_RULES.md`.

| Assignment in the engine | Matches that list? |
|---|---|
| Career D10, marriage D9, children D7, parents D12, education D24, property D4, courage D3, spirituality D20, wealth D2 | Yes |
| Obstacles D30 | Yes |
| Love D9, fortune D9 | Reasonable. Navamsa is also the general chart of strength and dharma |
| Health, friends, foreign with no division | Defensible. No single division is the obvious choice |

So the established implementation picks the right chart for each subject. What it takes from that chart is narrow.

## 5. Established implementation against proposed enhancements

### Established

1. Sign dignity of the D1 house lord in the assigned division, with a three way outcome.
2. Navamsa dignity and Vargottama of the planets forming a yoga.
3. A time sensitivity note on areas whose division changes within minutes (`consult.py`, `TIME_SENSITIVE`).

### Proposed, none implemented

Each proposal is listed with its rationale and its cost. The cost matters more than it may seem.

| Rank | Proposal | Rationale | Cost and risk |
|---|---|---|---|
| 1 | Say plainly in the methodology what the readings take from divisional charts | Honesty. A reader may assume a full Navamsa or Dasamsa reading is behind the text | Text only |
| 2 | Add the Navamsa dignity of the period lord to the period reading | Navamsa as the test of a planet's strength is the most widely shared use | Low. A planet's Navamsa sign is stable for hours, except the Moon's |
| 3 | Read Venus and Jupiter in the Navamsa for marriage, whether or not they are the 7th lord | Significators in the chart of the spouse | Low, for the same reason |
| 4 | Read the 10th lord of D1 by house inside D10, counted from the D10 Lagna | The usual way a Dasamsa is read | **High.** Needs the D10 Lagna, which changes about every 12 minutes |
| 5 | Read the 7th house and lord of D9 from the D9 Lagna | The usual way a Navamsa is read for marriage | **High.** The D9 Lagna changes about every 13 minutes |
| 6 | Use D60 | Often called the finest chart | **Not recommended.** Its Lagna changes about every 2 minutes |

### The constraint that should govern proposals 4 to 6

The form accepts birth times to the minute, and recorded times are often rounded to 5 or 15 minutes. The twin tests measured how fast the divisional Lagnas move.

| Divisional Lagna | Width in the zodiac | Time to cross in the ten datasets |
|---|---|---|
| D9 | 3°20' | 11 to 24 minutes |
| D10 | 3° | 10 to 22 minutes |
| D60 | 0°30' | 1.7 to 3.6 minutes |

A reading built on a divisional Lagna would change with an error of a few minutes that the user cannot detect. The present design, which uses only planetary dignity in the divisions, is nearly immune to that. Twins up to 15 minutes apart received the same wording in 35 of 40 cases. Four exceptions were Lagna sign changes. The fifth had a different period running on the reference date, because its Dasha dates had shifted.

That robustness is a strength as well as a limit. The candid position is that the engine gives a D1 reading, with divisional dignity as a secondary check. It should be described that way.

## 6. How chart specific are the readings

| Measure | Value | Source |
|---|---|---|
| Sentences two random charts share in the Essential report | about 28% | `tools/measure_reading.py`, earlier measurement |
| Area labels across 4,500 readings | Mixed 49.4%, supportive 37.5%, challenging 6.9%, strong 6.3% | this audit |
| Twins up to 15 minutes apart with identical wording | 35 of 40 | expanded twin report |
| Random twin pairs, 1 to 15 minutes apart, with identical wording | 133 of 150 | this audit |

Readings are specific to the Lagna sign, the house lords and the yogas. They do not distinguish people who share those. Half of all area readings carry the label "mixed".

## 7. Status summary

| Item | Status |
|---|---|
| The right division is assigned to each subject | Verified with limitations, against the commonly taught list only |
| Divisional dignity is computed and applied as coded | Verified and passed, by reading the code and by the boundary tests |
| Divisional Lagnas and houses are unused | Verified and passed, as a statement of fact |
| Supporting houses in the taxonomy are unread by the main reading | Recommended improvement, or remove them from the table |
| The Hora chart is assigned to wealth but cannot affect the label | Recommended improvement |
| Pratyantardasha is calculated and not interpreted | By design. State it |
| Wider divisional use | Recommended improvement, subject to section 5 |
