# Competition brief

## Objective

The [Novartis competition](https://www.kaggle.com/competitions/novartis-breastcancer) asks participants to rank the risk of earlier disease progression using patient history and records through Day 99 of treatment.

Each prediction is a finite numeric risk score. Higher values indicate earlier expected progression. The submission contains `USUBJID` and `prediction`, with one row per test patient.

## Evaluation

The [competition evaluation](https://www.kaggle.com/competitions/novartis-breastcancer/overview/evaluation) uses Harrell's concordance index separately for the clinical-trial and observational groups. The two scores receive equal weight. Censored observations contribute where patient pairs are comparable.

The training data contains only observational patients. Local cross-validation therefore measures one part of the competition metric. Trial performance remains unknown until competition evaluation.

## Data access

Download the data from the [competition data page](https://www.kaggle.com/competitions/novartis-breastcancer/data) after accepting the rules. The files include patient-level tables and linked longitudinal and prior-treatment records.

Keep downloaded files outside version control. The visible test files contain six placeholders and are replaced during scoring. Submission code must handle the test size dynamically.

## Submission requirements

The competition accepts notebook submissions. A successful offline run must produce `submission.csv` within the stated runtime limit. Check the [competition rules](https://www.kaggle.com/competitions/novartis-breastcancer/rules) for current requirements and sharing terms.

The project owner reports a current allowance of up to three submissions per day and that the best two submissions are used for final scoring. Treat this as user-reported policy and verify the Kaggle competition page/UI before the final selection. The daily allowance is a maximum, not a target.
