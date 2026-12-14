# Approved audit improvements, version 0.13.0

A controlled refinement after the validation audit. Text and presentation only. No calculation, detection, tiering, scoring, PDF, API, form or deployment code was changed.

## 1. Plan followed

1. Inspect the methodology page (`viewMethod`), the FAQ (`faqSection`), the yoga card (`yogaCard`), the Dasha tab and the wording about the number of charts, all in `backend/jyotisha/web/app.js`.
2. Add the approved text to the methodology page and the FAQ.
3. Change how Raja, Dhana and Viparita Raja Yoga are presented, using only data the page already receives.
4. Leave the engine alone, and prove it with a before and after comparison.

## 2. What changed

| Area | Change | Where |
|---|---|---|
| Birth time | New methodology section "Birth time", directly under Astronomy. The approved paragraph word for word, a line that a minute is read as its first second, and the Dasha sensitivity | `viewMethod` |
| Birth time FAQ | A second, shorter paragraph in "Why is my exact birth time important?" | `faqSection` |
| Dasha | The 1.3 to 5.9 days per minute explanation on the methodology page, and one line under "At birth" on the Dasha tab | `viewMethod`, `tabDasha` |
| Divisional charts | New methodology section "How divisional charts are used". The approved paragraph word for word, a plain language sentence, four scope lines, and why birth time makes the distinction matter | `viewMethod` |
| Validation language | "How the calculations are checked" rewritten in four short parts. Conventions, internal testing, external comparisons completed, and what is still outstanding | `viewMethod` |
| Chart count | "13 in total. D1 and 12 divisional charts" on the methodology page. "All 13 charts, D1 and 12 divisional charts" on the Downloads card. Eight documents corrected | `viewMethod`, downloads list, `docs/` |
| Raja and Dhana Yoga | Each now opens with "The combination in your chart", listing every qualifying pair, what each planet looks after in the chart and how the two are linked, then a caution that the yoga alone is not an outcome. It is written in plain words. The same pairs with their house numbers remain in the reasoning beneath, in keeping with the existing rule that the simple reading carries no house numbers (test E2E 016) | `yogaCombination` |
| Viparita Raja Yoga | Opens with the planet, the form and the placement in plain words, states that the placement is the yoga and not a separate weakness, and moves the "demanding position" line out of "What limits it" into "Part of the combination itself" | `yogaCombination`, `yogaCard` |

Neecha Bhanga is still listed as not evaluated. No yoga or dosha was added or removed.

## 3. What was deliberately not changed

| Item | Reason |
|---|---|
| The Viparita Raja Yoga tier | It is computed in `interpret._tier`, which is interpretation logic and also feeds the PDF. See section 5 |
| Yoga text inside the PDFs | PDF content is out of scope. The Comprehensive report still presents these three yogas as before |
| The years, months and days display of the Dasha balance | Left as it is. See section 5 |
| The time sensitivity panel, which says Dasha dates move "about 1.5 to 5 days" for 5 minutes | It comes from the engine and appears in a PDF. The new figure is per minute and the two are consistent |
| FAQ answers approved earlier | Unchanged, apart from the birth time answer |

## 4. Evidence that the engine is untouched

`backend/tools/compare_outputs.py`, five invented births, with the version number held constant.

| Output | Compared | Identical |
|---|---|---|
| Chart records, with yogas and readings | 5 | 5 |
| Life area summaries and all 16 area readings | 85 | 85 |
| Text of the three PDFs | 15 | 15 |

The only product files changed are `web/app.js` and `web/styles.css`.

## 5. Recommendations that need approval

### A. Viparita Raja Yoga tier

**Proposed rule.** When grading this yoga, judge each forming planet by its own state (sign dignity and combustion) and leave out the house it sits in, since that house is the definition of the yoga.

**Why it is defensible.** It adds no astrological rule. It removes a double count. Detection is unchanged.

**Measured effect on 468 instances in 1,000 random charts.**

| Tier | Now | Under the proposed rule |
|---|---|---|
| Well supported | 0% | 48.3% |
| Established, with qualifications | 0% | 33.3% |
| Established, but weakened | 100% | 18.4% |

**Cost.** One special case in `interpret._tier`. It changes the label on screen and in the Comprehensive PDF for charts with this yoga, and the sentence "the planets that form it are under real strain". The interpretation version number would rise.

### B. Carry the new yoga presentation into the Comprehensive PDF

So that screen and report agree. A change to PDF content.

### C. Dasha balance display

The balance is shown as years, months and days with 30 day months. The underlying value in days is exact. A calendar based count would be a display only change in `dasha.py`, but that file is the Dasha engine and its output also appears in the PDFs, so it is not touched here.

### D. Carried over from the audit

Complete the Jagannatha Hora comparison. Verify rules against named editions. Arrange a practitioner's review.

## 6. Tests

| Test | Holds |
|---|---|
| AUD 001 | The methodology text, at desktop and phone width. Exact approved paragraphs, the four scope lines, the outstanding items, no claim of full validation, no paragraph over 560 characters |
| AUD 002 | No "13 divisional" wording anywhere in the page code |
| AUD 003 | The three yogas show their combination first. Every label on screen equals the engine's label. Neecha Bhanga still disclosed |
| AUD 004 | The FAQ answer, the Dasha note, and the birth form still a time input in minutes with three fields |
