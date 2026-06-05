import json
import os

def generate_notebook():
    print("Generating notebooks/Model_Training.ipynb...")
    os.makedirs('notebooks', exist_ok=True)
    
    notebook = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# Agri-Intelligence: Model Training and Evaluation Pipeline\n",
                    "\n",
                    "This notebook outlines the machine learning pipeline used for the **Agri-Intelligence Smart Farming Platform**. It covers three main tasks:\n",
                    "1. **Crop Recommendation** (Multi-class Classification)\n",
                    "2. **Fertilizer Recommendation** (Multi-class Classification)\n",
                    "3. **Crop Yield Prediction** (Regression)\n",
                    "\n",
                    "We train and compare four algorithms for each module:\n",
                    "- **Logistic Regression** / **Linear Regression**\n",
                    "- **Decision Tree**\n",
                    "- **Random Forest**\n",
                    "- **XGBoost**"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "import pandas as pd\n",
                    "import numpy as np\n",
                    "import matplotlib.pyplot as plt\n",
                    "import seaborn as sns\n",
                    "import os\n",
                    "import joblib\n",
                    "\n",
                    "from sklearn.model_selection import train_test_split\n",
                    "from sklearn.preprocessing import LabelEncoder, StandardScaler\n",
                    "from sklearn.metrics import accuracy_score, confusion_matrix, r2_score, mean_absolute_error\n",
                    "\n",
                    "from sklearn.linear_model import LogisticRegression, LinearRegression\n",
                    "from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor\n",
                    "from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor\n",
                    "from xgboost import XGBClassifier, XGBRegressor\n",
                    "\n",
                    "sns.set_theme(style=\"whitegrid\")\n",
                    "print(\"Libraries imported successfully!\")"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 1. Crop Recommendation Model Training\n",
                    "\n",
                    "We load the crop recommendation dataset, perform train-test split, scale features, and train the classifiers."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Load Crop Dataset\n",
                    "df_crop = pd.read_csv('../datasets/crop_data.csv')\n",
                    "print(\"Dataset shape:\", df_crop.shape)\n",
                    "df_crop.head()"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Preprocessing and Splitting\n",
                    "X_crop = df_crop[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']]\n",
                    "y_crop = df_crop['label']\n",
                    "\n",
                    "le_crop = LabelEncoder()\n",
                    "y_crop_encoded = le_crop.fit_transform(y_crop)\n",
                    "\n",
                    "X_train, X_test, y_train, y_test = train_test_split(X_crop, y_crop_encoded, test_size=0.2, random_state=42)\n",
                    "\n",
                    "scaler = StandardScaler()\n",
                    "X_train_scaled = scaler.fit_transform(X_train)\n",
                    "X_test_scaled = scaler.transform(X_test)\n",
                    "\n",
                    "# Models to train\n",
                    "crop_models = {\n",
                    "    'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),\n",
                    "    'Decision Tree': DecisionTreeClassifier(random_state=42),\n",
                    "    'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),\n",
                    "    'XGBoost': XGBClassifier(n_estimators=100, random_state=42, eval_metric='mlogloss')\n",
                    "}\n",
                    "\n",
                    "crop_accuracies = {}\n",
                    "for name, model in crop_models.items():\n",
                    "    if name == 'Logistic Regression':\n",
                    "        model.fit(X_train_scaled, y_train)\n",
                    "        preds = model.predict(X_test_scaled)\n",
                    "    else:\n",
                    "        model.fit(X_train, y_train)\n",
                    "        preds = model.predict(X_test)\n",
                    "    acc = accuracy_score(y_test, preds)\n",
                    "    crop_accuracies[name] = acc\n",
                    "    print(f\"{name} Accuracy: {acc:.4f}\")"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Plot Accuracy Comparison\n",
                    "plt.figure(figsize=(8, 5))\n",
                    "sns.barplot(x=list(crop_accuracies.keys()), y=list(crop_accuracies.values()), palette='viridis')\n",
                    "plt.title('Crop Recommendation Model Accuracy Comparison', fontsize=14, fontweight='bold')\n",
                    "plt.ylabel('Accuracy Score')\n",
                    "plt.ylim(0, 1.05)\n",
                    "for i, v in enumerate(crop_accuracies.values()):\n",
                    "    plt.text(i, v + 0.01, f\"{v:.4f}\", ha='center', fontweight='bold')\n",
                    "plt.tight_layout()\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 2. Fertilizer Recommendation Model Training\n",
                    "\n",
                    "Next, we train classifiers to predict the best fertilizer option depending on NPK, Crop Type, Soil Type, and environment stats."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Load Fertilizer Dataset\n",
                    "df_fert = pd.read_csv('../datasets/fertilizer_data.csv')\n",
                    "df_fert.head()"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Encode Categorical Variables\n",
                    "le_soil = LabelEncoder()\n",
                    "df_fert['Soil Type'] = le_soil.fit_transform(df_fert['Soil Type'])\n",
                    "\n",
                    "le_crop_f = LabelEncoder()\n",
                    "df_fert['Crop Type'] = le_crop_f.fit_transform(df_fert['Crop Type'])\n",
                    "\n",
                    "le_fert = LabelEncoder()\n",
                    "y_fert = le_fert.fit_transform(df_fert['Fertilizer Name'])\n",
                    "\n",
                    "features_f = ['Temparature', 'Humidity', 'Moisture', 'Soil Type', 'Crop Type', 'Nitrogen', 'Phosphorus', 'Potassium']\n",
                    "X_fert = df_fert[features_f]\n",
                    "\n",
                    "X_train_f, X_test_f, y_train_f, y_test_f = train_test_split(X_fert, y_fert, test_size=0.2, random_state=42)\n",
                    "\n",
                    "# Scaling for Logistic Regression\n",
                    "scaler_f = StandardScaler()\n",
                    "X_train_f_scaled = scaler_f.fit_transform(X_train_f)\n",
                    "X_test_f_scaled = scaler_f.transform(X_test_f)\n",
                    "\n",
                    "fert_models = {\n",
                    "    'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),\n",
                    "    'Decision Tree': DecisionTreeClassifier(random_state=42),\n",
                    "    'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),\n",
                    "    'XGBoost': XGBClassifier(n_estimators=100, random_state=42, eval_metric='mlogloss')\n",
                    "}\n",
                    "\n",
                    "fert_accuracies = {}\n",
                    "for name, model in fert_models.items():\n",
                    "    if name == 'Logistic Regression':\n",
                    "        model.fit(X_train_f_scaled, y_train_f)\n",
                    "        preds = model.predict(X_test_f_scaled)\n",
                    "    else:\n",
                    "        model.fit(X_train_f, y_train_f)\n",
                    "        preds = model.predict(X_test_f)\n",
                    "    acc = accuracy_score(y_test_f, preds)\n",
                    "    fert_accuracies[name] = acc\n",
                    "    print(f\"{name} Accuracy: {acc:.4f}\")"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Plot Fertilizer Accuracy Comparison\n",
                    "plt.figure(figsize=(8, 5))\n",
                    "sns.barplot(x=list(fert_accuracies.keys()), y=list(fert_accuracies.values()), palette='magma')\n",
                    "plt.title('Fertilizer Recommendation Model Accuracy Comparison', fontsize=14, fontweight='bold')\n",
                    "plt.ylabel('Accuracy Score')\n",
                    "plt.ylim(0, 1.05)\n",
                    "for i, v in enumerate(fert_accuracies.values()):\n",
                    "    plt.text(i, v + 0.01, f\"{v:.4f}\", ha='center', fontweight='bold')\n",
                    "plt.tight_layout()\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## 3. Crop Yield Prediction Model Training\n",
                    "\n",
                    "We train regressors to estimate the total production yield based on land size and growing parameters."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Load Yield Dataset\n",
                    "df_yield = pd.read_csv('../datasets/yield_data.csv')\n",
                    "df_yield.head()"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Encode Crop for Yield Regressor\n",
                    "le_crop_y = LabelEncoder()\n",
                    "df_yield['Crop'] = le_crop_y.fit_transform(df_yield['Crop'])\n",
                    "\n",
                    "features_y = ['Crop', 'Area', 'Temperature', 'Rainfall', 'Nitrogen', 'Phosphorus', 'Potassium']\n",
                    "X_yield = df_yield[features_y]\n",
                    "y_yield = df_yield['Production']\n",
                    "\n",
                    "X_train_y, X_test_y, y_train_y, y_test_y = train_test_split(X_yield, y_yield, test_size=0.2, random_state=42)\n",
                    "\n",
                    "scaler_y = StandardScaler()\n",
                    "X_train_y_scaled = scaler_y.fit_transform(X_train_y)\n",
                    "X_test_y_scaled = scaler_y.transform(X_test_y)\n",
                    "\n",
                    "yield_models = {\n",
                    "    'Linear Regression': LinearRegression(),\n",
                    "    'Decision Tree Regressor': DecisionTreeRegressor(random_state=42),\n",
                    "    'Random Forest Regressor': RandomForestRegressor(n_estimators=100, random_state=42),\n",
                    "    'XGBoost Regressor': XGBRegressor(n_estimators=100, random_state=42)\n",
                    "}\n",
                    "\n",
                    "yield_r2_scores = {}\n",
                    "for name, model in yield_models.items():\n",
                    "    if name == 'Linear Regression':\n",
                    "        model.fit(X_train_y_scaled, y_train_y)\n",
                    "        preds = model.predict(X_test_y_scaled)\n",
                    "    else:\n",
                    "        model.fit(X_train_y, y_train_y)\n",
                    "        preds = model.predict(X_test_y)\n",
                    "    r2 = r2_score(y_test_y, preds)\n",
                    "    yield_r2_scores[name] = r2\n",
                    "    print(f\"{name} R2 Score: {r2:.4f}\")"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Plot Yield R2 Comparison\n",
                    "plt.figure(figsize=(8, 5))\n",
                    "sns.barplot(x=list(yield_r2_scores.keys()), y=[max(0, val) for val in yield_r2_scores.values()], palette='crest')\n",
                    "plt.title('Crop Yield Model R² Comparison', fontsize=14, fontweight='bold')\n",
                    "plt.ylabel('R² Score')\n",
                    "plt.ylim(0, 1.05)\n",
                    "for i, v in enumerate(yield_r2_scores.values()):\n",
                    "    plt.text(i, max(0, v) + 0.01, f\"{v:.4f}\", ha='center', fontweight='bold')\n",
                    "plt.tight_layout()\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "## Summary\n",
                    "The model training pipeline has successfully evaluated multiple classification and regression algorithms. The best performing models are saved in the `models/` directory for integration with the Flask web application."
                ]
            }
        ],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python",
                "version": "3.12.0"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }
    
    with open('notebooks/Model_Training.ipynb', 'w') as f:
        json.dump(notebook, f, indent=2)
    print("Jupyter Notebook created at notebooks/Model_Training.ipynb")

if __name__ == '__main__':
    generate_notebook()
