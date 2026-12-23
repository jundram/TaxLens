# Explainable Peer-Group Anomaly Detection in Individual Tax Returns

Master of Data Science capstone project, Sydney Polytechnic Institute. A four-stage
framework applied to the ATO 2022–23 individual sample file (321,890 records, 2% sample).

| Stage | What it does | Method |
|---|---|---|
| 1 | Groups taxpayers into peer groups | K-Means on income composition and scale (compared with Gaussian mixture and Ward) |
| 2 | Finds unusual returns within each peer group | Isolation Forest per segment, compared with one population-wide forest |
| 3 | Tests how learnable the anomaly rule is | Random Forest and gradient boosting trained on the Isolation Forest flags |
| 4 | Explains segments and flags | SHAP (surrogate model for segments, TreeExplainer for the forests) |

The sample file has no audit outcomes, so the evaluation uses no compliance labels.
**A flag means a return is statistically unusual for its peer group. It is not evidence
of error, non-compliance or fraud.**

## Report

The full capstone report (36 pages):
[Explainable Peer-Group Anomaly Detection in Individual Tax Returns (PDF)](paper/Jargalsaikhan_2026_Explainable_Peer-Group_Anomaly_Detection_ATO_Tax_Returns.pdf)

## Contents

```
paper/                            the capstone report (PDF)
taxpayer_framework.py             the complete pipeline
requirements.txt                  package versions used for the results
figures/                          report figures (aggregate only)
tables/                           result tables (aggregate only)
results/summary.json              headline numbers (aggregate only)
tools/check_confidentiality.py    check to run before every push
```

## Data and confidentiality

The sample file is used under a Deed of Confidentiality with the Australian Taxation
Office. **It is not in this repository and cannot be shared.** Researchers can apply to
the ATO for their own access.

Rules applied to everything published here:

* no taxpayer identifier, individual return or individual explanation;
* no figure draws a mark for a single taxpayer. The segment map, score distributions,
  histograms and SHAP value charts show only groups of at least 10 records;
* no count between 1 and 9. Where the missing number could be worked out from a total,
  a second cell is hidden as well;
* no minimum or maximum amounts. An upper percentile is shown only if at least 10 records lie above it;
* record-level scores, the run log and per-segment amount thresholds are written to
  `local_only/` next to the data file, outside this repository.

## How to run

```bash
pip install -r requirements.txt
python taxpayer_framework.py
```

**Without the ATO file** the script generates a synthetic dataset with the same columns, so
the code can be checked. Those outputs go to `outputs_synthetic/` and are not the report's results.

**With the ATO file**, keep it outside this folder, at `../data/2023_sample_file_SA4.csv`, or
set `ATO_SAMPLE_FILE` to its path. A full run takes about 35 minutes and updates `figures/`,
`tables/` and `results/`. The random seed is fixed at 42.

Before pushing:

```bash
python tools/check_confidentiality.py
```
