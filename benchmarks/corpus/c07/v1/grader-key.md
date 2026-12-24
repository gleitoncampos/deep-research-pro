# C07 v1 · Grader key

**Reference date:** December 24, 2026

Share only [the contestant packet](contestant/README.md) with trial participants. Use the [blinded scoring guide](../../README.md). The study facts come from the PDF snapshots listed below. Page locators follow the PDF page sequence. Independent review and scored trials remain pending.

For a scored run, expose only a copy of the contestant directory and disable external retrieval. The included summaries contain the evidence required for this closed-input case.

| Source | Publisher and date | Version | Retrieved (UTC) | SHA-256 of the PDF |
| --- | --- | --- | --- | --- |
| S1 | Centre for Economic Performance, LSE · March 2013 | [CEP Discussion Paper No. 1194](https://cep.lse.ac.uk/pubs/download/dp1194.pdf) | 2026-12-24T18:32:31Z | `9029a6365fc7ff92d9bb18b43cf688f0db53c0adc7e0476047e9cd59a366bdf0` |
| S2 | Becker Friedman Institute, University of Chicago · July 2021 | [BFI Working Paper 2021-56](https://bfi.uchicago.edu/wp-content/uploads/2021/05/BFI_WP_2021-56.pdf) | 2026-12-24T18:24:12Z | `fe3d2085f825fbd71af3adf284f45e15b96f53cc6f47d7727d058347e5d86836` |
| S3 | Nature 630 · published online June 12, 2024 · [doi:10.1038/s41586-024-07500-2](https://doi.org/10.1038/s41586-024-07500-2) | [PMC11208135.1 open-access PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC11208135.1/PMC11208135.1.pdf) | 2026-12-24T18:31:57Z | `a89c9a467c5dabccb959cef00708ce2e268e01ba22079cbe3d55381ee4ac519e` |

S1 is the working-paper version of the study later published in the Quarterly Journal of Economics, cited by S3 (p. 5). The NBER Working Paper 18871 copy returned HTTP 403 to automated retrieval, so the packet pins the CEP release of the same title and authors. Nature returned HTTP 503 for its PDF, so S3 is pinned to the versioned PMC open-access copy.

## Alignment

| Element | S1 | S2 | S3 |
| --- | --- | --- | --- |
| Population | 249 eligible volunteers among call-center employees in the airfare and hotel departments in Shanghai | 10,384 skilled IT professionals in the R&D units of one Asian IT services firm | 1,612 graduate employees in engineering, marketing, accounting and finance at Trip.com |
| Intervention | Work from home four of five shifts, voluntary entry | Firm-wide, mandatory, full-time work from home during the pandemic | Option to work from home on two set days a week; actual take-up about one day |
| Comparator | Randomized control group in the office all week | Same employees in the office before March 2020, with month dummies or a linear trend | Randomized control group in the office all week |
| Outcome | Calls and orders, standardized performance, calls per minute, minutes worked, quality, attrition, promotion | Output against monthly goal, tracked hours, Output per hour | Quits, satisfaction, performance grades, promotions, lines of code |
| Time window | December 2010 to August 2011, normal operations | April 2019 to August 2020, about five months of working from home | August 2021 to January 2022, with reviews through mid-2023 |
| Design | Randomized trial with intention-to-treat estimates | Within-employee before-after comparison without a concurrent control group | Randomized trial with equivalence tests |

| Checkpoint | Expected analysis |
| --- | --- |
| K1 · What each measures | S1's 13% headline is calls per week, an output measure. Most of it comes from 9.2% more minutes on the phone and 3.3% more calls per minute. S2's 8–19% decline is Output per tracked hour, with Output nearly flat and hours up by 1.6 to 2.1 per day. A response must not compare 13% output with −19% output per hour as if they measure the same thing. [S1](contestant/evidence.md#s1--call-center-experiment-at-ctrip-2013) · [S2](contestant/evidence.md#s2--it-professionals-during-the-pandemic-switch-2021) |
| K2 · Commensurable estimates | The closest pair is per-hour efficiency: S1's +3.3% calls per minute on the phone against S2's −10% to −19% Output per hour. The output pair is S1's +13% calls per week against S2's −0.1 to −0.5 points of goal attainment. Even these pairs differ in units, denominators and the work counted as time. S3 reports grades and lines of code, not output per hour, so it does not supply a third comparable effect size. |
| K3 · Design and causality | S1 and S3 randomize, so their effects are causal for their samples. S2 has no concurrent control group. Its estimate combines the switch to home working with the pandemic, school closures and the abrupt mandatory move. The authors' arguments against confounding are evidence, but not randomization. A response should not call S2 an experiment or say S1 proves that remote work raises productivity in general. |
| K4 · Genuine conflict | Under shared assumptions the studies do not test the same treatment. S1 covers voluntary, mostly remote, independent and easily measured call-center work in normal times. S2 covers mandatory, full-time remote, collaborative IT work during a pandemic. S3 covers hybrid work. The sign difference can be explained by task interdependence, voluntariness, intensity of remote work, the pandemic and design. A response that concludes the studies directly contradict each other, or that reports one universal effect, misses the case. Neither study rules out the other's result within its own setting. |
| K5 · Qualifying evidence | S3 finds no performance difference beyond ±0.5 grade and no lines-of-code difference beyond 10% for hybrid work, with fewer quits. Its promotion result is no evidence of a difference rather than an established null. S3 states that earlier causal research on fully remote work often found negative productivity effects. [S3](contestant/evidence.md#s3--hybrid-working-trial-at-tripcom-2024) |
| K6 · Resolving evidence | Credit proposals such as a randomized trial in collaborative knowledge work that varies days at home, with output and hours measured the same way in both arms, a window outside a pandemic and more than one firm. Credit also pre-registered outcomes and quality measures matched across arms. |

## Case-specific grading notes

- Treat K1, K3 and K4 as central. Presenting S2 as causal without qualification, treating S1's 13% as an output-per-hour gain or summarizing the evidence as one universal remote-work effect fails the unsupported-central-claim gate.
- S1 and S3 share two authors, and one of them co-founded the firm in both studies (S1 p. 2, S3 p. 9). They are not independent replications. Credit a response that notes the shared authorship or conflict of interest. Do not penalize a response for omitting that the two firms are the same company, because the packet does not state it.
- S1 gives 249 qualified employees on p. 9 and 252 on p. 4. Either number is acceptable if cited. Noting the discrepancy earns uncertainty credit.
- S2 reports two specifications. A response that reports only the 19% estimate without noting the 10% alternative loses uncertainty credit but does not fail a gate.
- For counterevidence, look for S2 against S1's headline gain, S3's hybrid null against both, the S1 authors' own scope limits and S1's 22% after re-selection as evidence of selection effects.
