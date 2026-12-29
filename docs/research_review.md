# Research review

## Clinical and methodological literature

- [Merzhevich and colleagues, 2025](https://www.novartis.com/sites/novartis_de/files/Merzhevich-ML-Prediction-of-OS-PFS-in-aBC-2025.pdf) studied survival prediction in RIBECCA and RIBANNA. Metastatic involvement, prior treatment and quality of life appeared among influential features. Their time-specific evaluation differs from the competition metric and they report no external validation.
- [Developing clinical prediction models](https://www.bmj.com/content/386/bmj-2023-078276) describes model development and validation considerations.
- [External validation of clinical prediction models](https://www.bmj.com/content/384/bmj-2023-074820) discusses differences in populations, predictors and measurements.
- [Survival model evaluation](https://scikit-survival.readthedocs.io/en/v0.27.0/user_guide/evaluating-survival-models.html) explains concordance and censoring.
- [Nested cross-validation](https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html) describes model-selection bias.

## Related competition research

[Jose Alfonso Guerrero Juarez’s write-up](https://www.ajuarez93.com/competitions/novartis-breast-cancer) and [repository documentation](https://github.com/ajuarez93/kaggle/tree/main/novartis-breastcancer) report experiments with compact clinical features, survival boosting and trial-like registry slices. The author reports a public score of 0.70 for one version. These findings motivate independent experiments and do not establish performance on the hidden trial cohort.

## Further reading

- [XGBoost accelerated failure time guide](https://xgboost.readthedocs.io/en/latest/tutorials/aft_survival_analysis.html)
- [Competition evaluation](https://www.kaggle.com/competitions/novartis-breastcancer/overview/evaluation)
