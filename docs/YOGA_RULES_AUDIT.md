# Yoga rules audit

A review of the yoga rules as they stand in `backend/jyotisha/rules.py`, `backend/jyotisha/guide.py` and `backend/jyotisha/interpret.py`. Nothing was changed and no yoga or dosha was added. Frequencies come from 1,000 random charts built by `backend/tools/validation_audit.py`.

## 1. What "14 yoga rules" refers to

| List | Entries | Where |
|---|---|---|
| Rules the engine evaluates | 15. Twelve named yogas, Vargottama, a well placed Lagna lord, a strained Lagna lord | `rules.RULES` |
| Rows in the yoga audit shown to the reader | 14. The twelve named yogas, the well placed Lagna lord, and Neecha Bhanga marked "Not evaluated" | `guide.yoga_audit` |

Neecha Bhanga is listed so the reader can see it is not applied. No rule for it exists in the engine.

## 2. Each rule as implemented

All conditions use the D1 chart with whole sign houses. Aspects are whole sign aspects with the special aspects of Mars, Jupiter and Saturn, from `analysis.py`. "Linked" means same sign, exchange of signs, or mutual aspect (`_associated`).

| Rule | Exact condition in code | Charts used | Formed in |
|---|---|---|---|
| Raja Yoga | Any lord of house 1, 4, 7 or 10 linked with any lord of house 1, 5 or 9, among the seven planets. Or one planet ruling both a kendra and a trikona (yogakaraka), which counts on its own | D1 | 89.8% |
| Dhana Yoga | Any two lords of houses 2, 5, 9, 11 that rule different houses of that set, linked | D1 | 66.5% |
| Vargottama | Any planet or the Lagna in the same sign in D1 and D9 | D1 and D9 | 65.5% |
| Viparita Raja Yoga | The lord of house 6, 8 or 12 placed in house 6, 8 or 12. One of the three is enough | D1 | 56.8% |
| Budhaditya Yoga | Sun and Mercury in the same sign. No limit on distance | D1 | 51.9% |
| Parivartana Yoga | Two planets in each other's signs. Named Maha, Khala or Dainya by the houses involved | D1 | 40.9% |
| Well placed Lagna lord | Lagna lord in a kendra or trikona, dignity not below neutral | D1 | 36.8% |
| Strained Lagna lord | Lagna lord in house 6, 8 or 12, or debilitated | D1 | 34.2% |
| Gajakesari Yoga | Jupiter in house 1, 4, 7 or 10 counted from the Moon, by sign | D1 | 33.5% |
| Malavya Yoga | Venus in own, exaltation or moolatrikona sign, in a kendra from the Lagna | D1 | 9.4% |
| Shasha Yoga | The same for Saturn | D1 | 8.5% |
| Hamsa Yoga | The same for Jupiter | D1 | 8.3% |
| Ruchaka Yoga | The same for Mars | D1 | 8.2% |
| Chandra Mangala Yoga | Moon and Mars in the same sign | D1 | 7.1% |
| Bhadra Yoga | The same as Malavya, for Mercury | D1 | 5.4% |

A chart has 3.86 named yogas on average. Three charts in 1,000 had none. The most common count is four.

## 3. Cancellation and modification

| Question | Answer | Where |
|---|---|---|
| Is any yoga cancelled by a weakening condition? | No. Detection is the stated condition only | `rules.py`, `_weakness` docstring |
| Are weakening conditions recorded? | Yes, for Raja, Dhana and Gajakesari. Debilitation, combustion, placement in house 6, 8 or 12, and lordship of those houses. Combustion is noted for Budhaditya and the Mahapurusha yogas | `_weakness` |
| Is Neecha Bhanga applied? | No. The text of each reading says the question is left open | `guide.yoga_audit`, `interpret._limits` |
| Is strength assessed after detection? | Yes, in the reading. Each planet involved gets a verdict from sign dignity, combustion and house. The yoga is then called well supported, established with qualifications, or established but weakened | `interpret._tier`, `synthesis.condition` |
| Does the Navamsa enter? | Yes, in the reading only. Vargottama and Navamsa dignity are listed as strengthening or limiting. They do not change detection or tier | `interpret._limits` |

Tier given when a yoga is formed.

| Yoga | Well supported | With qualifications | Weakened |
|---|---|---|---|
| Raja | 12.0% | 46.0% | 42.0% |
| Dhana | 8.7% | 53.2% | 38.0% |
| Budhaditya | 8.1% | 57.2% | 34.7% |
| Gajakesari | 16.7% | 50.1% | 33.1% |
| Parivartana | 20.8% | 34.2% | 45.0% |
| Chandra Mangala | 22.5% | 43.7% | 33.8% |
| Hamsa | 57.8% | 37.3% | 4.8% |
| Malavya | 50.0% | 33.0% | 17.0% |
| Ruchaka | 74.4% | 8.5% | 17.1% |
| Shasha | 75.3% | 16.5% | 8.2% |
| Bhadra | 59.3% | 0.0% | 40.7% |
| Viparita Raja | 0.0% | 0.0% | 100.0% |

## 4. Assessment of each rule

Sources. None of these rules has been checked against a named edition of a classical text. `rules.py` marks every one `verification_status: unverified`. The remarks below compare the code with the forms commonly taught. They are not citations.

| Rule | Status | Remark |
|---|---|---|
| Five Mahapurusha yogas | Verified with limitations | The condition matches the form commonly taught. Some teachers also count the kendra from the Moon. Frequencies of 5 to 9 percent are plausible for a rare yoga |
| Gajakesari | Verified with limitations | The simple form. Versions that also require Jupiter to be free of debilitation, combustion and enemy signs are common. The code reports those as weakening and does not exclude |
| Budhaditya | Verified with limitations | Correct as stated, but Mercury is never far from the Sun, so half of all charts have it. It tells one chart from another only through its tier. 8.1% are well supported |
| Chandra Mangala | Verified with limitations | Conjunction only. Some teachers include the mutual aspect |
| Parivartana | Verified and passed | A definition, not a judgment. The three kinds are named correctly from the houses |
| Vargottama | Verified and passed | A definition. It is a chart fact, listed with the yogas |
| Raja Yoga | **Potential defect, methodological** | Formed in 89.8% of charts. A combination found in nine charts out of ten cannot mark distinction. Causes. Any kendra lord with any trikona lord qualifies. The Lagna lord counts as both. A whole sign mutual aspect is enough. A single yogakaraka counts with no link at all. No minimum strength is required |
| Dhana Yoga | **Potential defect, methodological** | Formed in 66.5%, for the same reasons. Any two of four lords linked in any of three ways |
| Viparita Raja Yoga | **Potential defect, in the reading** | Formed in 56.8%, since one form of three is enough and a lord in its own house of difficulty qualifies. And every instance is labelled "Established, but weakened". The placement in house 6, 8 or 12 that defines the yoga is also the condition the tier treats as weakness. The label therefore carries no information for this yoga |
| Lagna lord rules | Verified with limitations | Plain placement rules, not classical named yogas. Reasonable as stated |

### What the high frequencies mean

The detection rules are permissive forms. They are not wrong in the sense of misreading a chart. Each fires exactly when its written condition holds, and 165 twin checks and the lordship audit confirm that. The weakness is in selectivity. The tier does most of the real work. Only 12% of Raja Yogas and 8.7% of Dhana Yogas are called well supported.

A reader who sees "Raja Yoga" on nearly every chart, their own and their family's, is entitled to doubt the feature.

## 5. Cases where a yoga is detected but its significance is not fully assessed

1. **Viparita Raja Yoga.** Always "weakened", as above.
2. **Parivartana.** Polarity is neutral. The Maha, Khala or Dainya kind is named, but the tier comes only from the two planets' condition.
3. **Raja and Dhana with several pairs.** All pairs are listed together and tiered as one. A strong pair and a weak pair give one blended label.
4. **Distance within a sign.** Conjunction is by sign. Planets 29 degrees apart count the same as planets 1 degree apart.
5. **No timing weight.** Whether the planets' periods fall in the person's lifetime is stated in the reading but does not affect the tier.

## 6. Twin and boundary behaviour

| Test | Result |
|---|---|
| Yoga results identical for twins with identical chart conditions | Passed, 10 datasets and 150 random pairs (T09) |
| Yogas change at a Lagna sign boundary | In all 10 boundary pairs, 2 to 7 yogas changed, each with a change of house lordship |
| Yogas change at a divisional Lagna boundary | None in 30 pairs, as expected, since detection uses D1 |

## 7. Recommended improvements, none implemented

Each would change interpretation logic and needs approval and a source.

| Rank | Proposal | Smallest form |
|---|---|---|
| 1 | Give Viparita Raja Yoga its own tier rule, so the defining placement is not counted against it | A special case in `interpret._tier` |
| 2 | Report Raja and Dhana Yoga per pair, and show in the summary only pairs that are at least "with qualifications" | Change in the reading, not in detection |
| 3 | State the frequency plainly in the yoga explanation, for example that most charts contain some form of Raja Yoga and that strength decides its weight | A sentence of text |
| 4 | Verify each rule against one named edition and record chapter and verse | Documentation, then tighten rules where the text requires |
| 5 | Decide whether Neecha Bhanga should be implemented or permanently left out | A product decision |
