import pandas as pd
import numpy as np
import os
import joblib
import matplotlib
matplotlib.use('Agg')  # Headless mode for matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score, confusion_matrix, r2_score, mean_absolute_error

# ML Algorithms
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from xgboost import XGBClassifier, XGBRegressor

# Directories
os.makedirs('models', exist_ok=True)
os.makedirs('static/images', exist_ok=True)
os.makedirs('reports', exist_ok=True)

# Custom color palette for AgriTech theme
PRIMARY_GREEN = '#10b981'  # Emerald
DARK_GREEN = '#064e3b'     # Forest
EARTH_TONE = '#f59e0b'     # Amber
DARK_GRAY = '#1e293b'      # Slate
COLORS = [PRIMARY_GREEN, DARK_GREEN, EARTH_TONE, '#3b82f6', '#8b5cf6', '#ec4899']

def plot_bar_comparison(metrics_dict, title, ylabel, filename):
    plt.figure(figsize=(8, 5))
    names = list(metrics_dict.keys())
    values = [metrics_dict[name] for name in names]
    
    # Plot bars with styling
    bars = plt.bar(names, values, color=[PRIMARY_GREEN, DARK_GREEN, EARTH_TONE, '#3b82f6'][:len(names)], width=0.5, edgecolor='black', linewidth=0.5)
    
    # Value labels on top of bars
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2.0, yval + 0.01, f"{yval:.4f}", ha='center', va='bottom', fontsize=9, fontweight='bold')
        
    plt.title(title, fontsize=12, fontweight='bold', pad=15)
    plt.ylabel(ylabel, fontsize=10)
    plt.ylim(0, 1.1)
    plt.grid(axis='y', linestyle='--', alpha=0.3)
    sns.despine()
    plt.tight_layout()
    plt.savefig(os.path.join('static/images', filename), dpi=150)
    plt.close()

def train_crop_model():
    print("---------------------------------------------")
    print("Training Crop Recommendation Model...")
    df = pd.read_csv('datasets/crop_data.csv')
    
    X = df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']]
    y = df['label']
    
    # Encode crop label
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42)
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    models = {
        'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
        'Decision Tree': DecisionTreeClassifier(random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
        'XGBoost': XGBClassifier(n_estimators=100, random_state=42, eval_metric='mlogloss')
    }
    
    accuracies = {}
    best_acc = 0
    best_model_name = ''
    best_model = None
    
    for name, model in models.items():
        # XGBoost works better without scaling, others need scaling (e.g. Logistic Regression)
        if name in ['Logistic Regression']:
            model.fit(X_train_scaled, y_train)
            preds = model.predict(X_test_scaled)
        else:
            model.fit(X_train, y_train)
            preds = model.predict(X_test)
            
        acc = accuracy_score(y_test, preds)
        accuracies[name] = acc
        print(f" - {name} Accuracy: {acc:.4f}")
        
        if acc > best_acc:
            best_acc = acc
            best_model_name = name
            best_model = model
            
    print(f"Best Crop Model: {best_model_name} with Accuracy {best_acc:.4f}")
    
    # Save best model, scaler, and encoder
    joblib.dump({
        'model': best_model,
        'scaler': scaler,
        'encoder': le,
        'model_name': best_model_name,
        'features': ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
    }, 'models/crop_model.pkl')
    
    # Plot comparison
    plot_bar_comparison(accuracies, "Crop Recommendation Model Comparison", "Accuracy", "crop_model_comparison.png")
    
    # Plot confusion matrix for best model
    if best_model_name in ['Logistic Regression']:
        best_preds = best_model.predict(X_test_scaled)
    else:
        best_preds = best_model.predict(X_test)
        
    cm = confusion_matrix(y_test, best_preds)
    plt.figure(figsize=(12, 10))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Greens', xticklabels=le.classes_, yticklabels=le.classes_)
    plt.title(f"Confusion Matrix - {best_model_name}", fontsize=14, fontweight='bold', pad=15)
    plt.xlabel("Predicted Crop", fontsize=10)
    plt.ylabel("Actual Crop", fontsize=10)
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig('static/images/crop_confusion_matrix.png', dpi=150)
    plt.close()
    
    return accuracies, best_model_name, best_acc

def train_fertilizer_model():
    print("---------------------------------------------")
    print("Training Fertilizer Recommendation Model...")
    df = pd.read_csv('datasets/fertilizer_data.csv')
    
    # Preprocess categorical columns
    le_soil = LabelEncoder()
    df['Soil Type'] = le_soil.fit_transform(df['Soil Type'])
    
    le_crop = LabelEncoder()
    df['Crop Type'] = le_crop.fit_transform(df['Crop Type'])
    
    le_fert = LabelEncoder()
    y = le_fert.fit_transform(df['Fertilizer Name'])
    
    features = ['Temparature', 'Humidity', 'Moisture', 'Soil Type', 'Crop Type', 'Nitrogen', 'Phosphorus', 'Potassium']
    X = df[features]
    
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Scale features (for Logistic Regression)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    models = {
        'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
        'Decision Tree': DecisionTreeClassifier(random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
        'XGBoost': XGBClassifier(n_estimators=100, random_state=42, eval_metric='mlogloss')
    }
    
    accuracies = {}
    best_acc = 0
    best_model_name = ''
    best_model = None
    
    for name, model in models.items():
        if name in ['Logistic Regression']:
            model.fit(X_train_scaled, y_train)
            preds = model.predict(X_test_scaled)
        else:
            model.fit(X_train, y_train)
            preds = model.predict(X_test)
            
        acc = accuracy_score(y_test, preds)
        accuracies[name] = acc
        print(f" - {name} Accuracy: {acc:.4f}")
        
        if acc > best_acc:
            best_acc = acc
            best_model_name = name
            best_model = model
            
    print(f"Best Fertilizer Model: {best_model_name} with Accuracy {best_acc:.4f}")
    
    # Save model and encoders
    joblib.dump({
        'model': best_model,
        'scaler': scaler,
        'le_soil': le_soil,
        'le_crop': le_crop,
        'le_fert': le_fert,
        'model_name': best_model_name,
        'features': features
    }, 'models/fertilizer_model.pkl')
    
    # Plot comparison
    plot_bar_comparison(accuracies, "Fertilizer Recommendation Model Comparison", "Accuracy", "fertilizer_model_comparison.png")
    
    return accuracies, best_model_name, best_acc

def train_yield_model():
    print("---------------------------------------------")
    print("Training Crop Yield Prediction Model...")
    df = pd.read_csv('datasets/yield_data.csv')
    
    # Encode crop
    le_crop = LabelEncoder()
    df['Crop'] = le_crop.fit_transform(df['Crop'])
    
    features = ['Crop', 'Area', 'Temperature', 'Rainfall', 'Nitrogen', 'Phosphorus', 'Potassium']
    X = df[features]
    y = df['Production']
    
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    models = {
        'Linear Regression': LinearRegression(),
        'Decision Tree Regressor': DecisionTreeRegressor(random_state=42),
        'Random Forest Regressor': RandomForestRegressor(n_estimators=100, random_state=42),
        'XGBoost Regressor': XGBRegressor(n_estimators=100, random_state=42)
    }
    
    r2_scores = {}
    maes = {}
    best_r2 = -float('inf')
    best_model_name = ''
    best_model = None
    
    for name, model in models.items():
        if name in ['Linear Regression']:
            model.fit(X_train_scaled, y_train)
            preds = model.predict(X_test_scaled)
        else:
            model.fit(X_train, y_train)
            preds = model.predict(X_test)
            
        r2 = r2_score(y_test, preds)
        mae = mean_absolute_error(y_test, preds)
        r2_scores[name] = r2
        maes[name] = mae
        print(f" - {name} R2 Score: {r2:.4f}, MAE: {mae:.4f}")
        
        if r2 > best_r2:
            best_r2 = r2
            best_model_name = name
            best_model = model
            
    print(f"Best Yield Model: {best_model_name} with R2 Score {best_r2:.4f}")
    
    # Save model and encoders
    joblib.dump({
        'model': best_model,
        'scaler': scaler,
        'le_crop': le_crop,
        'model_name': best_model_name,
        'features': features
    }, 'models/yield_model.pkl')
    
    # Plot comparison (using positive R2 scores or capping at 0 for display)
    plot_bar_comparison({k: max(0, v) for k, v in r2_scores.items()}, "Crop Yield Model Comparison (R² Score)", "R² Score", "yield_model_comparison.png")
    
    return r2_scores, maes, best_model_name, best_r2

def generate_report(crop_acc, fert_acc, yield_r2, yield_mae, best_crop, best_fert, best_yield):
    print("---------------------------------------------")
    print("Generating Model Evaluation Report...")
    
    report_content = f"""# Agri-Intelligence Model Evaluation Report

This report provides detailed performance statistics for the machine learning models trained on Agri-Intelligence agricultural datasets.

## 1. Crop Recommendation Model
**Task**: Classification (22 Crop Types)
**Inputs**: Soil Nitrogen (N), Phosphorus (P), Potassium (K), pH, Temperature, Humidity, Rainfall.

### Model Accuracy Comparison:
| Model | Accuracy |
| :--- | :--- |
| Logistic Regression | {crop_acc.get('Logistic Regression', 0):.4f} |
| Decision Tree | {crop_acc.get('Decision Tree', 0):.4f} |
| Random Forest | {crop_acc.get('Random Forest', 0):.4f} |
| XGBoost | {crop_acc.get('XGBoost', 0):.4f} |

**Selected Model**: **{best_crop}** (Accuracy: **{crop_acc[best_crop]:.4f}**)

---

## 2. Fertilizer Recommendation Model
**Task**: Classification (7 Fertilizer Categories)
**Inputs**: Temperature, Humidity, Soil Moisture, Soil Type, Crop Type, Nitrogen, Phosphorus, Potassium.

### Model Accuracy Comparison:
| Model | Accuracy |
| :--- | :--- |
| Logistic Regression | {fert_acc.get('Logistic Regression', 0):.4f} |
| Decision Tree | {fert_acc.get('Decision Tree', 0):.4f} |
| Random Forest | {fert_acc.get('Random Forest', 0):.4f} |
| XGBoost | {fert_acc.get('XGBoost', 0):.4f} |

**Selected Model**: **{best_fert}** (Accuracy: **{fert_acc[best_fert]:.4f}**)

---

## 3. Crop Yield Prediction Model
**Task**: Regression (Total Production in Metric Tons)
**Inputs**: Crop, Land Area (ha), Temperature, Rainfall, Nitrogen, Phosphorus, Potassium.

### Model Performance Comparison:
| Model | R² Score | Mean Absolute Error (MAE) |
| :--- | :--- | :--- |
| Linear Regression | {yield_r2.get('Linear Regression', 0):.4f} | {yield_mae.get('Linear Regression', 0):.4f} |
| Decision Tree Regressor | {yield_r2.get('Decision Tree Regressor', 0):.4f} | {yield_mae.get('Decision Tree Regressor', 0):.4f} |
| Random Forest Regressor | {yield_r2.get('Random Forest Regressor', 0):.4f} | {yield_mae.get('Random Forest Regressor', 0):.4f} |
| XGBoost Regressor | {yield_r2.get('XGBoost Regressor', 0):.4f} | {yield_mae.get('XGBoost Regressor', 0):.4f} |

**Selected Model**: **{best_yield}** (R² Score: **{yield_r2[best_yield]:.4f}**, MAE: **{yield_mae[best_yield]:.4f}**)

---

## Evaluation Summary
- **Classification Performance**: Decision Tree, Random Forest, and XGBoost classifiers perform exceptionally well on synthetic data due to the distinct physical ranges of agricultural crops. Logistic regression provides a linear baseline.
- **Regression Performance**: The ensemble regressor (Random Forest/XGBoost) successfully captures the linear effect of land area coupled with non-linear climate stresses, providing highly reliable crop production estimates.
"""
    with open('reports/evaluation_report.md', 'w') as f:
        f.write(report_content)
    print("Report saved in reports/evaluation_report.md")

if __name__ == '__main__':
    crop_acc, best_crop, b_c_acc = train_crop_model()
    fert_acc, best_fert, b_f_acc = train_fertilizer_model()
    yield_r2, yield_mae, best_yield, b_y_r2 = train_yield_model()
    generate_report(crop_acc, fert_acc, yield_r2, yield_mae, best_crop, best_fert, best_yield)
    print("Model training and saving completed successfully!")
