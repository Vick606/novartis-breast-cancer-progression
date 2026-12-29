# Missingness and coding decisions

## Findings from Phase 2

Missing values have several meanings in the supplied tables. The data dictionary and related totals help distinguish them.

| Observation | Interpretation |
|---|---|
| 974 patients had zero SAE totals and blank SOC breakdowns | The blank breakdown accompanies no recorded events. |
| 15 patients had positive SAE totals and blank SOC breakdowns | Rare coded terms can be absent from the breakdown. Preserve the total. |
| 775 CTCAE and 228 medical-history records had zero totals and blank SOC breakdowns | The corresponding positive-total, all-blank cases were not observed in these checks. |
| Prior medication contained 747 missing response values | A blank response does not establish stable disease or no progression. |

Counts refer to the supplied training data. Some are patient counts and others refer to linked-table values.

## Encoding decisions

- Retain supplied totals even when coded breakdowns sum to less than the total.
- Preserve unknown and not-applicable codes such as `ETHNIC` 97/98 and `HISTGRAD` 99.
- Require two observed assessment days for a change measure. Keep missing change separate from an observed zero change.
- Fit imputation and categorical encoding on each training fold. Apply the fitted transformations to its validation fold.

## Limits

The registry and trial use different collection practices. Missingness patterns learned from the registry may not transfer. The six visible test placeholders cannot establish the hidden trial's missingness distribution.
