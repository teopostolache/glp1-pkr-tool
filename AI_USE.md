# Who did what: people and artificial intelligence

*GLP-1 PKR Tool, version 14.1. This statement follows the practice of disclosing the use of generative AI in research software. It describes the tool in this repository, not the manuscript.*

## People

- The clinical question: what happens to psychotropic drug levels when a patient loses a large amount of body fat on a GLP-1 receptor agonist.
- The hypothesis that fat loss could raise the levels of lipophilic psychotropics (the "lipophilicity hypothesis", analysis B in the tool).
- The choice of what to test, and each decision to revise or withdraw.
- Two of the tests in the tool were proposed by colleagues in metabolic medicine: setting the fat-specific prediction against measures of body size (body surface area, weight, body mass index), and a mediation analysis of measured levels.

## Artificial intelligence

A generative AI model (Claude, Anthropic; several model versions during 2026), working under the direction of the first author:

- wrote the code of the tool (`index.html`), of the reference model (`reference/model_v14.py`) and of the tests;
- retrieved the drug values from the published tables, prescribing information and databases listed in `docs/drug_values_with_sources.md`;
- fitted the rule that relates fat partition to log P (85 compounds with measured values);
- ran the calculations and drew the charts;
- pointed out that the formula of the first versions, in which the level is inversely proportional to the volume of distribution, conflicts with mass balance at steady state. After review the authors withdrew the dose targets of those versions.

## What has been checked, and what has not

| Check | Status at this release |
|---|---|
| The page against a second implementation of the same equations (Python), 30 drugs | Done, automated (`tests/test_page.js`) |
| The curve function against Python | Done, automated; agreement to rounding error |
| Each drug value compared with its source by a second person | **Not yet done** |
| The kinetic argument reviewed by a pharmacokineticist outside the group | **Not yet done** |
| Predictions compared with measured drug levels in patients | **Not done; no such data were used** |

Both implementations were written with the same AI model, so their agreement shows that the page computes what the equations say; it does not show that the equations or the drug values are right.

## Limits of this statement

No patient data were used to build or test the tool. The authors are responsible for the content. Corrections are recorded in `ERRATA.md`.
