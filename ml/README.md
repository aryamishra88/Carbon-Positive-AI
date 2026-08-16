# CarbonPositive AI — Machine Learning Pipelines & Research

This directory contains machine learning models, feature engineering pipelines, training datasets, and exploratory research notebooks supporting decision modeling for afforestation and carbon sequestration.

---

## Directory Hierarchy

| Directory | Purpose | Contents |
| :--- | :--- | :--- |
| `models/` | Serialized model artifacts & inference graphs | PyTorch / Scikit-learn / XGBoost weights, ONNX exports, metadata configs |
| `datasets/` | Formatted training, validation, and test splits | Feature-engineered tabular matrices, spatial cross-validation folds |
| `notebooks/` | Interactive research & development | Jupyter notebooks for exploratory data analysis (EDA), hyperparameter tuning, model validation |

---

## Model Focus Areas (Planned Roadmap)

1. **Species-Site Suitability Classifier**: Multi-class ecological niche modeling (predicting probability of native tree survival given climate, soil, and elevation).
2. **Biomass & Carbon Sequestration Estimators**: Tree allometry and growth progression modeling for Indian forest types.
3. **Canopy Growth Forecasting**: Temporal modeling of canopy density changes across afforested sites.
