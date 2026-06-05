# Agri-Intelligence Model Evaluation Report

This report provides detailed performance statistics for the machine learning models trained on Agri-Intelligence agricultural datasets.

## 1. Crop Recommendation Model
**Task**: Classification (22 Crop Types)
**Inputs**: Soil Nitrogen (N), Phosphorus (P), Potassium (K), pH, Temperature, Humidity, Rainfall.

### Model Accuracy Comparison:
| Model | Accuracy |
| :--- | :--- |
| Logistic Regression | 0.9899 |
| Decision Tree | 0.9975 |
| Random Forest | 1.0000 |
| XGBoost | 0.9899 |

**Selected Model**: **Random Forest** (Accuracy: **1.0000**)

---

## 2. Fertilizer Recommendation Model
**Task**: Classification (7 Fertilizer Categories)
**Inputs**: Temperature, Humidity, Soil Moisture, Soil Type, Crop Type, Nitrogen, Phosphorus, Potassium.

### Model Accuracy Comparison:
| Model | Accuracy |
| :--- | :--- |
| Logistic Regression | 0.8533 |
| Decision Tree | 0.9800 |
| Random Forest | 0.9367 |
| XGBoost | 0.9933 |

**Selected Model**: **XGBoost** (Accuracy: **0.9933**)

---

## 3. Crop Yield Prediction Model
**Task**: Regression (Total Production in Metric Tons)
**Inputs**: Crop, Land Area (ha), Temperature, Rainfall, Nitrogen, Phosphorus, Potassium.

### Model Performance Comparison:
| Model | R² Score | Mean Absolute Error (MAE) |
| :--- | :--- | :--- |
| Linear Regression | 0.2271 | 186.4840 |
| Decision Tree Regressor | 0.9615 | 27.5822 |
| Random Forest Regressor | 0.9801 | 20.7863 |
| XGBoost Regressor | 0.9825 | 20.8462 |

**Selected Model**: **XGBoost Regressor** (R² Score: **0.9825**, MAE: **20.8462**)

---

## Evaluation Summary
- **Classification Performance**: Decision Tree, Random Forest, and XGBoost classifiers perform exceptionally well on synthetic data due to the distinct physical ranges of agricultural crops. Logistic regression provides a linear baseline.
- **Regression Performance**: The ensemble regressor (Random Forest/XGBoost) successfully captures the linear effect of land area coupled with non-linear climate stresses, providing highly reliable crop production estimates.
