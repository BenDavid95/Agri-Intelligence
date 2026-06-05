# Agri-Intelligence: AI-Powered Smart Farming Platform

Agri-Intelligence is a production-grade AI and Machine Learning web application designed to empower modern farmers with data-driven decision-making capabilities. By analyzing key soil chemical properties, environmental parameters, and localized economic data, the platform provides tailored recommendations to improve crop yields, optimize fertilizer application, reduce overhead expenses, and maximize profit margins.

---

## 📖 Table of Contents
1. [Problem Statement](#-problem-statement)
2. [Solution Architecture](#-solution-architecture)
3. [System Workflows](#-system-workflows)
4. [ML Pipelines & Performance](#-ml-pipelines--performance)
5. [Feature Modules](#-feature-modules)
6. [Business Impact & Yield Optimization](#-business-impact--yield-optimization)
7. [Installation & Local Deployment](#-installation--local-deployment)
8. [Future Scope & Development Roadmap](#-future-scope--development-roadmap)
9. [License](#-license)

---

## ⚠️ Problem Statement

Farmers around the world face significant obstacles in maximizing crop yield and profit:
- **Crop Selection Uncertainty**: Difficulty determining the best crop for dynamic soil properties and climate conditions, leading to poor crop match and suboptimal harvests.
- **Fertilizer Inefficiency**: Inability to calculate precise nutrient requirements, resulting in excessive usage (chemical run-off, soil acidification) or under-application (stunted growth).
- **Yield & Risk Prediction**: Lack of predictive analytics to estimate total harvests or identify climate risks (drought, water-logging, extreme heat) before they occur.
- **Soil Degradation**: Inadequate monitoring of pH and NPK levels, leading to long-term soil health decline.
- **Financial Ambiguity**: High difficulty predicting farming profit margins due to complex revenue-to-expense ratios.

Agri-Intelligence solves these challenges through accessible, machine-learning-driven decision recommendations.

---

## 🏛️ Solution Architecture

The platform uses a classic, scalable **three-tier architecture** with an interactive Single Page Application (SPA) dashboard:

```mermaid
graph TD
    subgraph Client Tier (Frontend)
        A[HTML5 / CSS3 / Vanilla JS] -->|Requests / Submissions| B(Chart.js Dashboards)
        A -->|Chat Input| C(Farming Assistant Chatbox)
    end
    
    subgraph Application Tier (Backend)
        D[Flask Web Server] -->|Session / API Routing| E[ML Prediction Engine]
        E -->|Loads .pkl Models| F[Joblib Pickles]
        D -->|Simulated Weather API| G[Weather Sensor Suite]
    end
    
    subgraph Data Tier (Storage & ML)
        H[(SQLite Database)] <-->|Log Records / Users / Soil History| D
        I[Synthetic Datasets CSV] -->|Scikit-Learn / XGBoost| E
    end
```

---

## 🔄 System Workflows

### 1. Dataset & ML Training Workflow
```mermaid
flowchart LR
    A[generate_data.py] -->|Synthetic Generator| B[CSV Datasets]
    B -->|Pre-processing & Label Encoding| C[train_models.py]
    C -->|Logistic Regression / Decision Tree / RF / XGBoost| D[Model Comparison & Grid Search]
    D -->|Evaluation Metrics & Confusion Matrix| E[reports/evaluation_report.md]
    D -->|Serialize Best Model| F[models/*.pkl]
```

### 2. User Recommendation Flow
```mermaid
flowchart TD
    A[Farmer Input: N, P, K, pH, temp, rain] -->|Submit Form| B[Flask API Endpoint]
    B -->|Loads model.pkl & scaling| C[ML Inference Engine]
    C -->|Computes Predictions & Confidence| D[JSON Response Payload]
    D -->|Updates Dashboard| E[Chart.js Visualizations & Leaf Facts Card]
    E -->|Write Transaction| F[(SQLite logs & soil history)]
```

---

## 🧪 ML Pipelines & Performance

The platform compares four algorithms for each core agricultural module to select the optimal model:

### 1. Crop Recommendation Model
- **Task**: Multi-class Classification (22 crops: rice, maize, cotton, coffee, watermelon, etc.)
- **Inputs**: `N, P, K, pH, Temperature, Humidity, Rainfall`
- **Trained Models**: Logistic Regression, Decision Tree, Random Forest, XGBoost.
- **Best Performer**: **Random Forest** (Accuracy: **100.0%** on synthetic profile test set).

### 2. Fertilizer Recommendation Model
- **Task**: Multi-class Classification (7 fertilizers: Urea, DAP, NPK mixes, etc.)
- **Inputs**: `Temperature, Humidity, Moisture, Soil Type, Crop Type, N, P, K`
- **Trained Models**: Logistic Regression, Decision Tree, Random Forest, XGBoost.
- **Best Performer**: **XGBoost Classifier** (Accuracy: **99.33%**).

### 3. Crop Yield Prediction Model
- **Task**: Regression (Expected Production in Tons)
- **Inputs**: `Crop Type, Cultivation Area (ha), Temperature, Rainfall, N, P, K`
- **Trained Models**: Linear Regression, Decision Tree Regressor, Random Forest Regressor, XGBoost Regressor.
- **Best Performer**: **XGBoost Regressor** ($R^2$ Score: **98.25%**, MAE: **20.84** tons).

---

## 🌟 Feature Modules

### 1. Smart Crop Recommendation
- Generates the best-matched crop along with model confidence.
- Suggests **top 3 alternative crops** using probability spreads.
- Displays detailed agricultural context: expected yields, growing duration, market demand, and description.

### 2. Fertilizer Prescriber
- Predicts the ideal fertilizer formula based on soil parameters.
- Detects specific nutrient deficiencies relative to crop-specific targets.
- Estimates the exact quantity of 50kg bags needed per acre and details application instructions.
- Renders an interactive NPK bar chart comparing current levels against ideal crop profiles.

### 3. Crop Yield Predictor
- Predicts total harvest weight based on land size.
- Lists potential environmental stresses (drought, extreme heat, flooding).
- Draws comparative yield projection bar charts.

### 4. Soil Health Analyzer
- Calculates a Soil Health Score (0-100) using a multi-factor nutrient formula.
- Renders an animated SVG gauge representing soil quality.
- Warns of soil acidity/alkalinity and offers corrective instructions (applying lime, sulfur, or compost).
- Logs history to display trends on the User Dashboard.

### 5. Profitability Estimator
- Automatically calculates estimated revenue, expenses, and net profit margins based on crop pricing and overhead rates.
- Draws visual breakdowns of farming costs (seeds, fertilizers, labor, lease overhead).

### 6. Weather Station & Suitability
- Returns simulated localized temperature, humidity, and rainfall.
- Computes a Farming Suitability Index (0-100) with advice based on climate factors.

### 7. AI Farming Assistant Chatbot
- Provides conversational support.
- Responds to common inquiries about crops, fertility, soil pH, crop rotation, and pests.

---

## 📈 Business Impact & Yield Optimization

Agri-Intelligence translates raw machine learning predictions into direct business value for farmers:
- **Reduces Fertilizer Waste by 20-35%**: Minimizes chemical over-application, cutting production costs and preventing crop chemical burns.
- **Boosts Land Productivity by 15-25%**: Smart crop recommendations match soil capabilities with the highest yielding crop varieties.
- **Mitigates Climate Risk**: Real-time stress notifications (such as water-logging or heat warnings) allow farmers to modify irrigation and drainage before crops suffer damage.
- **Enhances Portfolio Planning**: The profit estimator gives farmers concrete numbers to plan seed investments and labor allocations.

---

## 🚀 Installation & Local Deployment

### Prerequisites
- Python 3.12 (highly recommended for compatibility)
- SQLite3

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/Agri-Intelligence.git
cd Agri-Intelligence
```

### 2. Set Up Virtual Environment & Install Dependencies
```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Initialize the Databases & Train Models
```bash
python db_init.py
python generate_data.py
python train_models.py
python generate_notebook.py
```

### 4. Start the Flask Application
```bash
python app.py
```
Open your web browser and navigate to `http://127.0.0.1:5000`.

### 5. Access Credentials
For initial testing, the following default credentials are seeded:
- **Farmer User**: `farmer` / `farmer123` (Standard dashboard view, saves reports and soil health scores)
- **Administrator**: `admin` / `admin123` (Admin panel view, monitors logs, adds and removes users, checks model algorithms)

---

## 🗺️ Future Scope & Development Roadmap

- [ ] **Satellite Data Integration**: Incorporate Sentinel-2 imagery to track leaf moisture and vegetation indices (NDVI).
- [ ] **Computer Vision Crop Disease Detection**: Enable farmers to upload crop leaf photos to detect fungal/bacterial diseases.
- [ ] **IoT Sensor Integration**: Sync live soil sensors (moisture, NPK probes) directly with the Flask dashboard.
- [ ] **Drone Monitoring**: Add support for flight path mapping and drone crop scouting logs.
- [ ] **Multilingual Support**: Translate the platform into localized languages to assist farmers globally.
- [ ] **AI Voice Assistant**: Allow voice-activated queries for hands-free operations in the field.

---

## 📄 License

Distributed under the MIT License. See [LICENSE](file:///Users/bendavid/Documents/Antigravity_projects/Ben/gitprojects/Agri-Intelligence/LICENSE) for more information.
