# Errors found and corrected

| Version in which it was corrected | Error | How it was found | Correction |
|---|---|---|---|
| 14 (November 2026) | Versions up to 2.9 computed a rise in the steady-state level from the loss of fat, as if the level were inversely proportional to the volume of distribution, and suggested dose targets. At steady state the average level equals dose rate ÷ clearance and does not depend on volume. | Pointed out by the AI model during revision of the manuscript (see `AI_USE.md`); accepted by the authors after review | Dose targets withdrawn. The original formula is kept as analysis B, labelled as a hypothesis, beside a body-size analysis (A) and a mass-balance analysis (C) |
| 14 (November 2026) | Several drug values in earlier versions did not match published sources; five volumes of distribution differed by two- to threefold (for example chlorpromazine 20 instead of 10 L/kg; fluphenazine 10 instead of 2.9 L/kg). | Each value was looked up again in an intravenous dataset, current prescribing information and human studies | Values replaced; each is now listed with its source in `docs/drug_values_with_sources.md`, with what was changed |
| 14 (November 2026) | In earlier versions the share of each drug held in fat was an estimate based mainly on log P. | Test against measured fat partition for 85 compounds: log P explains about two thirds of the variance in the unbound ratio, and the share in fat also depends on protein binding and on the rest of the volume | Share in fat computed from human studies of obese and lean adults where they exist, otherwise from the fitted rule, with a range |
| 14.1 (December 2026) | The version label on the page read "Version 3.3 (v14)". | Reading the page | Label reads "Version 14.1" |

Reports of further errors are welcome through the issue tracker of the repository.
