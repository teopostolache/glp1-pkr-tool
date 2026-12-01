# GLP-1 PKR Tool: model comparison (version 14.1)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24728747.svg)](https://doi.org/10.5281/zenodo.24728747)

> A research and educational tool. It sets three competing predictions of what happens to a psychotropic drug level when a patient loses weight on a GLP-1 receptor agonist side by side, so that they can be tested against measured levels. **It gives no dose recommendations.**

**[Launch the tool](https://teopostolache.github.io/glp1-pkr-tool/)** · runs in the browser · nothing you enter leaves your device

---

## Important change from earlier versions

Versions up to 2.9 (April 2026) computed an expected rise in steady-state concentration from the loss of fat and suggested dose targets. That calculation assumed that concentration is inversely proportional to volume of distribution. At steady state the average concentration equals dose rate ÷ clearance and does not depend on volume of distribution, so those dose targets do not follow. They have been withdrawn. **Do not use output from an earlier version to adjust a dose.**

## What the tool shows

For 30 psychotropics and each GLP-1 receptor agonist regimen, at an unchanged dose:

| Analysis | Question it asks | Formula |
|---|---|---|
| **A · body size** | What if clearance follows body size? | Baseline ÷ current body surface area (Mosteller), and by weight or BMI for comparison. The same for every drug. |
| **B · lipophilicity hypothesis** | What if the level follows the volume lost from fat? | 1 ÷ (1 − share of the drug in fat × fraction of fat lost) − 1 |
| **C · mass balance** | What if clearance is unchanged? | Average level unchanged; a small transient while weight is falling; predicted change in half-life, peak and trough from a model in which fat is a store that exchanges with blood |

For the selected drug the tool also draws the level over one dosing interval before and after weight loss (analysis C), with the difference between the two curves and a table of the values.

Measured levels before and during treatment can be entered. The tool then reports the exponent θ in *level ratio = (weight ratio)^θ*: 0 under mass balance, 0.5 if clearance follows surface area, 1 if it follows weight. Cases can be saved to a log and exported as CSV for analysis.

## Where the values come from

- **Volume of distribution, clearance, protein binding:** Lombardo, Berellini and Obach, *Drug Metab Dispos* 2018 (intravenous data for 1352 drugs), and current US prescribing information.
- **Share of each drug in fat:** from the fat-to-plasma ratio. In order of preference: human studies of distribution volume in obese and lean adults (diazepam, alprazolam, lorazepam, carbamazepine); ratios measured in animals (chlorpromazine, haloperidol, valproate); and for the other drugs a rule from log P fitted to 85 compounds with measured ratios (Pearce et al., *J Pharmacokinet Pharmacodyn* 2017).
- **Body composition during weight loss:** tirzepatide and semaglutide DXA substudies (SURMOUNT-1, STEP 1); other agents estimated.
- **Body-size formulas:** Mosteller 1987; Janmahasatian 2005; Watson 1980; Bird 2003.
- **Drug-level reference ranges:** AGNP consensus guidelines.

The notes at the foot of the tool give every formula and source.

## What it is not

- None of the three models is validated against drug levels in patients treated with GLP-1 receptor agonists, and they disagree.
- The share of a drug in fat is an estimate; for most drugs it rests on a rule accurate to about threefold.
- Clearance is assumed unchanged in analysis C. It can change with weight loss.
- **Do not change a dose on the basis of this output.** Examine the patient, and measure a drug level where a level is meaningful.

## How the tool was made

The clinical question, the hypothesis and the decisions are the authors'. A generative AI model (Claude, Anthropic) wrote the code, retrieved the drug values from published sources, ran the calculations and drew the charts under the direction of the first author, and pointed out the conflict between the original formula and mass balance. What has and has not been checked by people is stated in [`AI_USE.md`](AI_USE.md). Errors found and corrected are listed in [`ERRATA.md`](ERRATA.md).

## Files

| File | Content |
|---|---|
| `index.html` | The tool: one self-contained page, no dependencies |
| `reference/model_v14.py`, `reference/fat_rule.json` | The same model in Python (needs NumPy and SciPy). `python3 model_v14.py` prints the results for the 30 drugs |
| `docs/drug_values_with_sources.md` | Every drug value with its source |
| `tests/` | Expected values from the Python model and a test that compares the page with them |
| `AI_USE.md` | Who did what: people and AI; what has been checked |
| `ERRATA.md` | Errors found and corrected |
| `CITATION.cff` | Citation metadata |
| `LICENSE` | MIT License |

## Reproducing the numbers

```
cd reference && python3 model_v14.py            # results for 30 drugs
cd ../tests && python3 make_curves_expected.py  # reference curves
cd .. && node tests/test_page.js                # compares the page with the Python model
```

The test passes when the page and the Python model agree within 0.25 percentage points for every drug (the page stores drug values rounded to three or four figures), and when the function that computes the curves agrees with Python to rounding error.

## Version history

- **14.1** (December 2026): chart of the level over one dosing interval, before and after weight loss, for the selected drug; statement of how the tool was made; reference model, sourced drug values and tests added to the repository. The model and the drug values are unchanged from version 14.
- **14** (18 November 2026): model comparison in place of a single estimate; body surface area; drug values from published tables and human studies; fat modelled as a store that exchanges with blood; doses per day; exponent θ for measured levels; exportable log. Dose targets withdrawn.
- **2.9** (April 2026) and earlier: single estimate and dose targets from the fat-loss formula. Withdrawn; kept in the repository history only.

## Citation

Postolache TT. *GLP-1 PKR Tool: model comparison* (version 14.1) [software]. Zenodo; 2026. https://doi.org/10.5281/zenodo.24728747

The tool runs at https://teopostolache.github.io/glp1-pkr-tool/ and its code is at https://github.com/teopostolache/glp1-pkr-tool. A manuscript describing the analysis is in preparation.

## License

[MIT License](LICENSE)

## Author and contact

Teodor T. Postolache, MD, University of Maryland School of Medicine.
