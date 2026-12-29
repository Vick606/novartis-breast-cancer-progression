# Data audit

## Cohort and outcome checks

The supplied training table contains 1,146 unique patients, all from the observational registry. There are 606 documented progression events and 540 censored observations. All follow-up times exceed Day 99.

The six visible test records are placeholders. They cannot establish the distribution or outcomes of the hidden trial cohort.

## Linked records

Eight linked tables contain vital signs, ECOG performance status, ECG measurements, two questionnaires and prior medication, radiotherapy and surgery records. Patients can have multiple records or no records in a table. Check identifier alignment before aggregation.

## Missingness and coding

- Blank adverse-event breakdowns often accompany a zero total. Some patients have positive totals with blank breakdowns because rare terms were pruned.
- Unknown and not-applicable codes carry meaning. Preserve them until the feature's encoding is defined.
- A change between assessments requires at least two observed days. A missing change should remain distinguishable from a measured change of zero.
- Study-specific fields may be constant or unavailable in the registry. Their usefulness in the trial cohort cannot be learned from registry labels alone.

## Implications for validation

Check missingness by feature block and keep all learned transformations inside training folds. Evaluate sensitivity to missing prior-treatment information. Such masking is a stress test and does not measure trial performance.
