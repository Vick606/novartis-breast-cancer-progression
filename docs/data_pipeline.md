# Data pipeline

## Inputs

The competition download contains patient-level training and test tables, plus linked tables for vital signs, performance status, ECG, questionnaires and prior treatment. Patient identifiers connect the tables.

## Loading and validation

The local loader preserves identifiers as strings and reads the encoded clinical fields as numeric values. It checks for missing or malformed identifiers, duplicate patient rows and linked records without a matching patient.

Training outcomes are separated from predictors. The outcome checks require a binary progression indicator and follow-up beyond Day 99. Learned preprocessing is fitted later within each training fold.

## Missing values

Missing measurements and absent linked records can have different meanings. The feature pipeline retains that distinction where possible. Imputation and scaling are fitted using training data only.

## Reproducibility

Download the data from Kaggle after accepting the competition rules. Place it under `novartis-breastcancer/` locally. Data files and patient-level outputs are excluded from Git.
