# Product communication review, version 0.13.1

A presentation and methodology update. The public methodology page was reorganised and reworded. No calculation, interpretation, yoga, Dasha, PDF, API or form code was changed.

## 1. What was wrong with the communication

Found by reading the page as a new visitor would, then counting.

| No. | Problem | Evidence in 0.13.0 |
|---|---|---|
| 1 | The page opened with the astronomy table and no statement of what the product is | No overview. First content was a list of settings |
| 2 | Limitations interrupted most sections | "Not yet done" twice, "nothing verified" six times, "does not yet claim", "not independently interpreted", "Still outstanding" in bold, and the same verification caveat in three separate sections |
| 3 | The source register listed six classical texts in the main flow, each tagged "Planned for future research. No edition selected, nothing verified" | Six identical negative lines in a row |
| 4 | Completed validation was described in two sentences, while pending work had its own bold paragraph | The work done read as smaller than the work not done |
| 5 | The life area description named "the related divisional chart" as a factor | It suggested a full divisional reading. The engine uses sign dignity only |
| 6 | Eleven cards with no hierarchy, including a separate card for the chart layout | Hard to scan |

The home page was already led by capabilities and needed one line.

## 2. What changed and why

| Section | Change | Rationale |
|---|---|---|
| Overview | New opening. What is calculated, by which standard and framework, and that the method is documented so it can be examined | A visitor should learn what the product is before reading its conventions |
| Astronomical calculations | Same specifications. Boundary precision promoted from a sentence to a row | It is a capability and now reads as one |
| Birth-time accuracy | The approved paragraph kept word for word. The three things that move fast (Lagna, divisional Lagnas, Dasha dates) set out as a short list | An ordinary reader can see what depends on the minute and that this is true of any software |
| Jyotisha framework | Chart layout folded in as a row. The statement that no other system is mixed in kept | One less card. The framework reads as a defined choice |
| How readings are produced | Opens with the deterministic engine. Five factors listed exactly as the code uses them. Traceability stated | Confident and accurate |
| Divisional chart methodology | Opens with the capability, all 13 charts calculated and displayed. Scope given as five plain lines. The reason given as a deliberate choice tied to birth time | The distinction is kept and no longer reads as an apology |
| Calculation validation | Four numbered groups. Internal testing, external astronomical comparisons, independent Jyotisha software, comparisons pending | Completed work is visible. Pending work is two lines in one place |
| Interpretation methodology and sources | One factual paragraph on verification, with the live count of verified rules. The six classical references moved into an expandable list | The limitation is stated once, plainly, where it belongs |
| What a reading is | Unchanged | |
| Home page | "Charts. D1 and 12 divisional charts" added to the Calculation method card | Home page and methodology now list the same capabilities |

Every limitation that was on the page is still on the page. Each now appears once.

| Limitation | Where it now appears |
|---|---|
| Jagannatha Hora and Parashara's Light comparisons pending | Calculation validation, group 4, and the register |
| Rules not yet verified against named editions. Practitioner review still to come | Interpretation methodology and sources |
| 0 of 22 rules verified to edition, chapter and verse | The same paragraph, taken live from the engine |
| Divisional Lagnas, houses, lords and aspects outside the readings | Divisional chart methodology |
| Neecha Bhanga not applied | How readings are produced |
| The JPL sample is small. PyJHora shares the ephemeris | Calculation validation, in the lines that name them |
| Jyotisha is not scientifically established prediction | What a reading is |

## 3. Before and after

| Before | After |
|---|---|
| (no opening) | "My Janma Patrika calculates a Vedic birth chart with the Swiss Ephemeris in the sidereal zodiac, using the Lahiri (Chitrapaksha) ayanamsha by default. It follows the Parashari framework, with whole sign houses and Vimshottari Dasha, and calculates 13 charts, D1 and 12 divisional charts." |
| "Each area of life is judged from its houses, their lords, the planets placed in and aspecting those houses, the natural significators, the related divisional chart and the Dasha periods of the planets involved." | "Each area of life is read primarily from the D1 chart, through these factors." Then five lines, the third being "The sign dignity of the governing planets in the divisional chart linked with the area, as a secondary check." |
| "Not currently used. Divisional Lagnas, divisional houses, divisional house lords and aspects within a divisional chart." | "Outside the current readings. Divisional Lagnas, divisional houses, divisional house lords and aspects within a divisional chart." |
| "Calculated and displayed, not independently interpreted. The Pratyantardasha, the third level of the Dasha." | "Calculated and displayed. The Pratyantardasha, the third level of the Dasha. The readings interpret the Mahadasha and Antardasha." |
| "Still outstanding. A comparison with Jagannatha Hora has not yet been made. The yoga and interpretation rules have not been systematically verified... A practising astrologer has not yet independently reviewed the readings." | "4. Comparisons pending. Jagannatha Hora. Parashara's Light." The rule verification moves to its own section |
| "My Janma Patrika does not yet claim to be based on these texts. 0 of its 22 interpretive rules have been verified..." | "Systematic verification of these rules against named editions of the classical texts has not yet been completed, and a practising astrologer's review of the readings is still to come. For that reason the readings quote no verse and claim no classical authority. So far 0 of the 22 interpretive rules have been verified to a named edition, chapter and verse." |
| "Brihat Parashara Hora Shastra. Planned for future research. No edition selected, nothing verified." (six such lines, always visible) | "Brihat Parashara Hora Shastra. Planned reference. Edition to be selected" (inside "Planned classical references", closed by default) |
| "Jagannatha Hora desktop program. Not yet done. Whole chart comparison..." | "Jagannatha Hora desktop program. Pending. Whole chart comparison..." (inside the register) |

## 4. Statements checked against the code

| Statement on the page | Checked in |
|---|---|
| Swiss Ephemeris, sidereal, Lahiri default with two options, apparent geocentric, mean node default | `config.py`, `ephemeris/swiss.py` |
| Historical time zone rules | `birth.py`, tests TWIN 010 and 015 |
| Exact fractions at boundaries | `zodiac.py`, `vargas.py`, test TWIN 012 |
| Whole sign houses and aspects, 27 Nakshatras, 365.25 day year, three Dasha levels, 13 charts | `analysis.py`, `dasha.py`, `vargas.py` |
| The five reading factors | `synthesis.read`, `consult.current_influence`, `taxonomy.LIFE_AREAS` |
| No language model | No model call exists in the code |
| Divisional scope, five lines | `docs/DIVISIONAL_CHART_INTERPRETATION_AUDIT.md` |
| 1.3 to 5.9 days per minute. 10 to 24 and 2 to 4 minutes | `docs/DASHA_CALCULATION_AUDIT.md`, expanded twin report |
| JPL Horizons at three instants, 0.09 arcsecond. Meeus fixture. Equinox and lunation times. PyJHora | `sources.py`, `tests/test_astronomy_independent.py`, `tests/test_reference_pyjhora.py` |
| More than 1,300 automated tests | 1,340 in this run |
| 0 of 22 rules verified | Read live from `/v1/sources` |

## 5. Review of the life area readings, with recommendations

Nothing in the readings was changed. These are findings and proposals for approval. Measured on 200 random charts, 15 area readings each, about 2,600 words a chart.

### Findings, ranked by how much they weaken the reading

| Rank | Finding | Measure |
|---|---|---|
| 1 | Closing lines built from two generic slots | "Your main asset in X is reliability. The thing to work on is pacing yourself." 73% of supportive readings and 96% of mixed ones end with "The thing to work on is". "Pacing yourself" appears in 93% of charts |
| 2 | Sentences identical for every chart | Three "In everyday terms" lines are the same for all 200 charts, in parents, fortune and obstacles |
| 3 | Repeats inside one chart | 34 sentences on average appear in more than one area of the same chart |
| 4 | Timing lines that say nothing | "Your current period does not especially emphasize this area." appears in every chart, usually for 9 of 15 areas |
| 5 | Certainty | Low. 107 uses of "will" across 3,000 readings, mostly in two aphorisms. No dramatic predictions found |
| 6 | Technical language | Low in the simple reading. House numbers and lordships stay in the reasoning panels |
| 7 | Contradictions between sections | None found by the probes run. This was a limited search, not a proof |

### Examples and proposed alternatives

| Existing wording | Problem | Proposed direction |
|---|---|---|
| "Your main asset in love and romance is reliability. The thing to work on is pacing yourself." | Generic. Fits almost anyone. "Reliability" comes from a table, not from a named planet | Name the factor. "Venus, which governs this area for you, is well placed, so affection comes easily. Saturn's aspect on the same house asks for patience in how fast things move." |
| "Your main asset in health and vitality is reliability. The thing to work on is checking a bold move twice." | The task does not fit the area | Drop the task line where the area is supportive. End on the strongest chart factor |
| "In everyday terms, guidance tends to reach you from one parent and comfort from the other." (every chart) | Identical for all | Vary by which of the 9th and 4th lords is stronger, which the engine already knows. "Guidance from your father's side is the steadier of the two in your chart." |
| "In everyday terms, saying yes to learning and travel tends to open doors for you." (every chart) | Identical for all | Tie to where the 9th lord sits. In the 10th, "luck tends to arrive through work". In the 4th, "through home and family" |
| "Your current period does not especially emphasize this area." (9 areas of 15) | Repeated filler | Say it once, on the Life Areas summary, and show timing only on the areas the running period does touch |
| "This area is prominent in your life now. The planet of your current sub period governs this part of your chart." | True but thin | Add the period and its end. "Mercury's sub period, running to March 2027, governs this part of your chart." The data is already in the reading |

Each proposal uses only factors the engine already computes. Each would still change `personal.py`, which is interpretation text, and would change the PDFs. None is implemented.

## 6. Issues found and left unchanged

| No. | Issue | Why left |
|---|---|---|
| 1 | The reasoning panels and the Ask Jyotisha answers still carry "The rules applied are commonly taught Parashari principles. Their verse level sources have not yet been verified by a reviewer." and "This reading has not been reviewed by a practicing astrologer." | They come from `consult.py` and `modes.py`, which are interpretation output. On screen each appears once per page, inside a panel the visitor opens. Consolidating them is a proposal |
| 2 | The PDFs carry their own caveat paragraph and the old yoga presentation | PDF content is out of scope |
| 3 | The Viparita Raja Yoga tier, the Dasha balance display and the closing lines above | Interpretation or engine output. Proposals already recorded |
| 4 | The home page line "Sixteen areas of life ... explored through the houses, planetary lords, Yogas, divisional charts and Dasha timing" | Approved copy. It is accurate in the sense the methodology now defines |

## 7. Final refinements, version 0.13.2

| No. | Refinement | Result |
|---|---|---|
| 1 | Lagna rate qualified | "about one degree every four minutes on average. This is approximate. The rate varies with latitude and with the sign that is rising" |
| 2 | Dasha range qualified | "Across the cases examined, one minute of birth time moved every later Dasha date by about 1.3 to 5.9 days. The amount varies with the starting Mahadasha lord and the Moon's speed that day." |
| 3 | Divisional section consolidated | Six paragraphs and five list lines became four paragraphs and four list lines. "Primarily based on the D1" is said once, in the approved paragraph |
| 4 | Verification disclosure repositioned | The main text carries one neutral paragraph. The exact figure, 0 of 22, and the statement that no practising astrologer has independently reviewed the readings are in the detailed validation register, under a new group "Interpretation review" |
| 5 | Opening | The supplied value sentence added as the second paragraph |
| 6 | Validation wording | Internal testing is labelled as the project's own checks and not independent validation. The JPL sample is stated as 21 positions. PyJHora is said to share the Swiss Ephemeris for raw astronomical positions |

### Statements corrected because the code did not support them

| Statement in 0.13.1 | Finding | Now reads |
|---|---|---|
| "More than 1,300 automated tests run on every change." | 1,340 tests exist. No automatic pipeline runs them. They are run by hand before each release | "More than 1,300 automated tests are run before each release." |
| "Calculated and displayed. The Pratyantardasha ... The readings interpret the Mahadasha and Antardasha." | `consult.area_main` also names the running Pratyantardasha lord in the timing evidence of each area and notes when it is connected to the area. It does not affect the current influence label (`consult.current_influence`) and has no reading in `personal.periods` | "...its lord is named in the timing evidence of each area. It has no reading of its own." |

### A wording that was not adopted as asked

The brief asked the main text to say that verification is ongoing. No edition has been selected and no rule has been verified, so "ongoing" would overstate the position. The text says verification "is not yet complete" and that practitioner review has "not yet" taken place. Change it to "ongoing" once the work has started.

### One unresolved matter in the test run

Twice during this session the full suite stalled at about 64% after one failing test, and passed in full when run again with no code change. Once before, on 13 December, it stalled in the same way. The cause has not been found. The final run passed, 1,339 passed and 1 skipped.
