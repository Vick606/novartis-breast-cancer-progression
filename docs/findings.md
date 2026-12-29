# Findings and limitations

## Baseline results

The Phase 9 longitudinal-plus-prior Cox configuration with penalty 1.0 achieved a mean registry validation C-index of 0.6122 across two repeated five-fold splits. The longitudinal-only comparison reached 0.6059. Masking prior-treatment features at validation reduced the first configuration to 0.6039.

Submission 01 completed an offline Kaggle run and received a reported public score of 0.67. Its SciPy implementation used an L2-penalized Cox model with Efron handling of tied events.

## Interpretation

Prior-treatment features appeared useful in registry validation. Their transfer to trial patients is uncertain. The repeated splits reuse the same patients and earlier experiments informed feature choices. The reported local scores are exploratory estimates.

## Next questions

- Which clinical feature blocks remain useful under plausible changes in data availability?
- Does shallow survival boosting improve matched registry validation or add complementary rankings?
- Can a fixed blend improve held-out rankings without relying on trial labels we do not have?
