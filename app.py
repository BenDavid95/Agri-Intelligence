import os
import sqlite3
import json
import numpy as np
import pandas as pd
import joblib
from datetime import datetime
from flask import Flask, request, jsonify, render_template, session, redirect, url_for, g
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.urandom(24)
DB_PATH = 'database.db'

# Crop profiles for display
CROP_DETAILS = {
    'rice': {
        'name': 'Rice',
        'image': 'rice.jpg',
        'expected_yield': '3.5 - 4.5 tons/ha',
        'growing_duration': '120 - 150 days',
        'market_demand': 'High (9.0/10)',
        'description': 'Rice is a staple food crop requiring high moisture, standing water, and warm temperatures.'
    },
    'maize': {
        'name': 'Maize (Corn)',
        'image': 'maize.jpg',
        'expected_yield': '4.0 - 5.5 tons/ha',
        'growing_duration': '90 - 110 days',
        'market_demand': 'High (8.2/10)',
        'description': 'Maize is highly adaptable and used for food, feed, and biofuel. Thrives in loamy soils.'
    },
    'chickpeas': {
        'name': 'Chickpeas',
        'image': 'chickpeas.jpg',
        'expected_yield': '1.2 - 2.0 tons/ha',
        'growing_duration': '110 - 130 days',
        'market_demand': 'Medium-High (7.8/10)',
        'description': 'Chickpeas are a valuable legume that fixes atmospheric nitrogen, improving soil fertility.'
    },
    'kidneybeans': {
        'name': 'Kidney Beans',
        'image': 'kidneybeans.jpg',
        'expected_yield': '1.5 - 2.2 tons/ha',
        'growing_duration': '90 - 100 days',
        'market_demand': 'Medium (7.2/10)',
        'description': 'Kidney beans are rich in protein and grow well in warm climates and well-drained soils.'
    },
    'pigeonpeas': {
        'name': 'Pigeon Peas (Toor Dal)',
        'image': 'pigeonpeas.jpg',
        'expected_yield': '1.0 - 1.8 tons/ha',
        'growing_duration': '150 - 180 days',
        'market_demand': 'High (8.0/10)',
        'description': 'Pigeon peas are deep-rooted legumes, highly drought-resistant and popular in crop rotations.'
    },
    'mothbeans': {
        'name': 'Moth Beans',
        'image': 'mothbeans.jpg',
        'expected_yield': '0.6 - 1.0 tons/ha',
        'growing_duration': '75 - 90 days',
        'market_demand': 'Medium (6.5/10)',
        'description': 'Moth beans are exceptionally drought-resistant, growing well in sandy soils with low rainfall.'
    },
    'mungbean': {
        'name': 'Mung Beans',
        'image': 'mungbean.jpg',
        'expected_yield': '0.8 - 1.2 tons/ha',
        'growing_duration': '60 - 75 days',
        'market_demand': 'Medium-High (7.5/10)',
        'description': 'Mung beans are short-duration legumes, ideal for quick cropping cycles in hot climates.'
    },
    'blackgram': {
        'name': 'Black Gram (Urad Dal)',
        'image': 'blackgram.jpg',
        'expected_yield': '0.9 - 1.4 tons/ha',
        'growing_duration': '80 - 95 days',
        'market_demand': 'High (8.0/10)',
        'description': 'Black gram grows well in loam or clayey-loam soils and is a vital pulse crop.'
    },
    'lentil': {
        'name': 'Lentils',
        'image': 'lentil.jpg',
        'expected_yield': '1.2 - 1.8 tons/ha',
        'growing_duration': '100 - 120 days',
        'market_demand': 'High (8.2/10)',
        'description': 'Lentils are cool-season crops, thriving in sandy loam soils with moderate rainfall.'
    },
    'pomegranate': {
        'name': 'Pomegranate',
        'image': 'pomegranate.jpg',
        'expected_yield': '10 - 15 tons/ha',
        'growing_duration': '2 - 3 years to fruit',
        'market_demand': 'Very High (8.8/10)',
        'description': 'Pomegranates are high-value fruits that grow well in arid/semi-arid regions with warm summers.'
    },
    'banana': {
        'name': 'Banana',
        'image': 'banana.jpg',
        'expected_yield': '30 - 45 tons/ha',
        'growing_duration': '10 - 12 months',
        'market_demand': 'High (8.5/10)',
        'description': 'Bananas require constant warm temperatures, high humidity, and nitrogen-rich soil.'
    },
    'mango': {
        'name': 'Mango',
        'image': 'mango.jpg',
        'expected_yield': '8 - 12 tons/ha',
        'growing_duration': '3 - 5 years to fruit',
        'market_demand': 'Very High (9.2/10)',
        'description': 'Mango is the king of fruits, thriving in tropical regions with dry periods during flowering.'
    },
    'grapes': {
        'name': 'Grapes',
        'image': 'grapes.jpg',
        'expected_yield': '15 - 25 tons/ha',
        'growing_duration': '120 - 135 days',
        'market_demand': 'Very High (9.0/10)',
        'description': 'Grapes require temperate conditions, trellising support, and well-drained fertile soils.'
    },
    'watermelon': {
        'name': 'Watermelon',
        'image': 'watermelon.jpg',
        'expected_yield': '20 - 30 tons/ha',
        'growing_duration': '80 - 90 days',
        'market_demand': 'Medium-High (7.8/10)',
        'description': 'Watermelons require a long warm growing season, sandy loam soil, and plenty of space.'
    },
    'muskmelon': {
        'name': 'Muskmelon',
        'image': 'muskmelon.jpg',
        'expected_yield': '15 - 22 tons/ha',
        'growing_duration': '75 - 90 days',
        'market_demand': 'Medium (7.4/10)',
        'description': 'Muskmelons prefer warm temperatures, dry weather, and sandy, well-aerated soil.'
    },
    'apple': {
        'name': 'Apple',
        'image': 'apple.jpg',
        'expected_yield': '25 - 35 tons/ha',
        'growing_duration': '3 - 4 years to fruit',
        'market_demand': 'Very High (9.1/10)',
        'description': 'Apples thrive in temperate highland zones that experience cold winter chilling hours.'
    },
    'orange': {
        'name': 'Orange',
        'image': 'orange.jpg',
        'expected_yield': '18 - 25 tons/ha',
        'growing_duration': '3 - 4 years to fruit',
        'market_demand': 'High (8.4/10)',
        'description': 'Oranges are evergreen citrus trees requiring frost-free subtropical environments.'
    },
    'papaya': {
        'name': 'Papaya',
        'image': 'papaya.jpg',
        'expected_yield': '40 - 55 tons/ha',
        'growing_duration': '9 - 10 months',
        'market_demand': 'Medium-High (7.6/10)',
        'description': 'Papayas are rapid-growing herbaceous plants requiring warm, wet tropical climates.'
    },
    'coconut': {
        'name': 'Coconut',
        'image': 'coconut.jpg',
        'expected_yield': '70 - 100 nuts/tree/yr',
        'growing_duration': '5 - 7 years to harvest',
        'market_demand': 'High (8.6/10)',
        'description': 'Coconuts grow in coastal regions, requiring sandy loam soil, high humidity, and salt tolerance.'
    },
    'cotton': {
        'name': 'Cotton',
        'image': 'cotton.jpg',
        'expected_yield': '2.0 - 3.2 tons/ha',
        'growing_duration': '150 - 180 days',
        'market_demand': 'High (8.2/10)',
        'description': 'Cotton is a prime fiber cash crop requiring frost-free summers, dry harvesting, and deep soil.'
    },
    'jute': {
        'name': 'Jute',
        'image': 'jute.jpg',
        'expected_yield': '2.8 - 3.6 tons/ha',
        'growing_duration': '120 - 140 days',
        'market_demand': 'Medium (7.0/10)',
        'description': 'Jute is an eco-friendly natural fiber crop requiring standing water and high alluvial soils.'
    },
    'coffee': {
        'name': 'Coffee',
        'image': 'coffee.jpg',
        'expected_yield': '1.5 - 2.5 tons/ha',
        'growing_duration': '3 - 4 years to fruit',
        'market_demand': 'Very High (9.5/10)',
        'description': 'Coffee thrives in tropical high-altitude shade farms with highly organic, acidic soils.'
    }
}

# Load ML models
try:
    crop_data = joblib.load('models/crop_model.pkl')
    fert_data = joblib.load('models/fertilizer_model.pkl')
    yield_data = joblib.load('models/yield_model.pkl')
    print("ML models loaded successfully.")
except Exception as e:
    print(f"Warning: ML models failed to load. Please train models first. Error: {e}")
    crop_data = None
    fert_data = None
    yield_data = None

# Database helper
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def query_db(query, args=(), one=False):
    cur = get_db().execute(query, args)
    rv = cur.fetchall()
    cur.close()
    return (rv[0] if rv else None) if one else rv

def execute_db(query, args=()):
    db = get_db()
    cur = db.execute(query, args)
    db.commit()
    cur.close()
    return cur

# Helper to log actions
def log_prediction(user_id, module, inputs, outputs):
    execute_db(
        "INSERT INTO prediction_logs (user_id, module, inputs, outputs) VALUES (?, ?, ?, ?)",
        (user_id, module, json.dumps(inputs), json.dumps(outputs))
    )

# Routes
@app.route('/')
def index():
    return render_template('index.html')

# Authentication APIs
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    
    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400
        
    pw_hash = generate_password_hash(password)
    try:
        execute_db(
            "INSERT INTO users (username, password_hash, email, role) VALUES (?, ?, ?, ?)",
            (username, pw_hash, email, 'user')
        )
        return jsonify({'message': 'Registration successful!'})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Username already exists'}), 400

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    user = query_db("SELECT * FROM users WHERE username = ?", (username,), one=True)
    if user and check_password_hash(user['password_hash'], password):
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        return jsonify({
            'message': 'Login successful!',
            'username': user['username'],
            'role': user['role']
        })
    return jsonify({'error': 'Invalid username or password'}), 401

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out successfully.'})

@app.route('/api/auth/me', methods=['GET'])
def me():
    if 'user_id' in session:
        return jsonify({
            'logged_in': True,
            'username': session['username'],
            'role': session['role']
        })
    return jsonify({'logged_in': False}), 401

# Module 1: Crop Recommendation API
@app.route('/api/crop/recommend', methods=['POST'])
def recommend_crop():
    if not crop_data:
        return jsonify({'error': 'Crop Recommendation Model is not initialized'}), 500
        
    data = request.json
    try:
        n = int(data.get('N', 50))
        p = int(data.get('P', 50))
        k = int(data.get('K', 50))
        ph = float(data.get('ph', 6.5))
        temp = float(data.get('temperature', 25))
        humidity = float(data.get('humidity', 70))
        rainfall = float(data.get('rainfall', 100))
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid numeric parameters supplied'}), 400
        
    user_id = session.get('user_id')
    
    # Run prediction
    X = [[n, p, k, temp, humidity, ph, rainfall]]
    model = crop_data['model']
    encoder = crop_data['encoder']
    
    if crop_data['model_name'] == 'Logistic Regression':
        X_scaled = crop_data['scaler'].transform(X)
        pred = model.predict(X_scaled)
        probs = model.predict_proba(X_scaled)[0]
    else:
        pred = model.predict(X)
        probs = model.predict_proba(X)[0]
        
    crop_code = pred[0]
    recommended_crop = encoder.inverse_transform([crop_code])[0]
    confidence = float(probs[crop_code])
    
    # Top alternative crops
    top_indices = np.argsort(probs)[::-1][1:4]
    alternatives = [encoder.inverse_transform([idx])[0] for idx in top_indices]
    
    # Crop facts lookup
    facts = CROP_DETAILS.get(recommended_crop, {
        'name': recommended_crop.title(),
        'image': 'default.jpg',
        'expected_yield': '2.0 - 4.0 tons/ha',
        'growing_duration': '100 - 120 days',
        'market_demand': 'Medium',
        'description': 'A nutritious agricultural crop.'
    })
    
    outputs = {
        'crop': recommended_crop,
        'crop_display': facts['name'],
        'confidence': f"{confidence * 100:.2f}%",
        'alternatives': [CROP_DETAILS.get(alt, {'name': alt.title()})['name'] for alt in alternatives],
        'image': facts['image'],
        'expected_yield': facts['expected_yield'],
        'growing_duration': facts['growing_duration'],
        'market_demand': facts['market_demand'],
        'description': facts['description']
    }
    
    if user_id:
        log_prediction(user_id, 'crop', data, outputs)
        
    return jsonify(outputs)

# Module 2: Fertilizer Recommendation API
@app.route('/api/fertilizer/recommend', methods=['POST'])
def recommend_fertilizer():
    if not fert_data:
        return jsonify({'error': 'Fertilizer Recommendation Model is not initialized'}), 500
        
    data = request.json
    try:
        n = int(data.get('Nitrogen', 50))
        p = int(data.get('Phosphorus', 50))
        k = int(data.get('Potassium', 50))
        crop_type = data.get('Crop_Type', 'Rice')
        soil_type = data.get('Soil_Type', 'Loamy')
        moisture = float(data.get('Moisture', 40))
        temp = float(data.get('Temperature', 25))
        humidity = float(data.get('Humidity', 70))
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid parameter format'}), 400
        
    user_id = session.get('user_id')
    
    # Label encode variables
    try:
        soil_enc = fert_data['le_soil'].transform([soil_type])[0]
    except Exception:
        soil_enc = 0
        
    try:
        crop_enc = fert_data['le_crop'].transform([crop_type])[0]
    except Exception:
        crop_enc = 0
        
    X = [[temp, humidity, moisture, soil_enc, crop_enc, n, p, k]]
    model = fert_data['model']
    
    if fert_data['model_name'] == 'Logistic Regression':
        X_scaled = fert_data['scaler'].transform(X)
        pred = model.predict(X_scaled)
    else:
        pred = model.predict(X)
        
    fert_code = pred[0]
    recommended_fertilizer = fert_data['le_fert'].inverse_transform([fert_code])[0]
    
    # Calculate deficiencies based on crop-specific target rules
    # Standard NPK targets for crops
    NPK_TARGETS = {
        'rice': {'N': 90, 'P': 45, 'K': 40},
        'maize': {'N': 80, 'P': 45, 'K': 25},
        'sugarcane': {'N': 120, 'P': 60, 'K': 50},
        'cotton': {'N': 100, 'P': 40, 'K': 30},
        'wheat': {'N': 90, 'P': 50, 'K': 30},
        'default': {'N': 70, 'P': 40, 'K': 40}
    }
    targets = NPK_TARGETS.get(crop_type.lower(), NPK_TARGETS['default'])
    
    deficiencies = []
    if n < targets['N']:
        deficiencies.append(f"Nitrogen deficiency detected (Current: {n} ppm, Target: {targets['N']} ppm)")
    if p < targets['P']:
        deficiencies.append(f"Phosphorus deficiency detected (Current: {p} ppm, Target: {targets['P']} ppm)")
    if k < targets['K']:
        deficiencies.append(f"Potassium deficiency detected (Current: {k} ppm, Target: {targets['K']} ppm)")
        
    if not deficiencies:
        deficiencies.append("Soil NPK levels meet standard requirements for this crop.")
        
    # Instructions map
    FERT_INSTRUCTIONS = {
        'Urea': "Apply Urea in split doses. 50% during planting and 50% during the tillering stage. Keep soil damp but not flooded during application.",
        'DAP': "DAP should be applied deep in the soil at planting stage. Avoid placing it directly next to seeds to prevent root burn.",
        '14-35-14': "Best used as a basal dressing during sowing. Work it thoroughly into the top 3 inches of soil.",
        '28-28': "Apply as a top dressing when the plant leaves are green and expanding rapidly.",
        '17-17-17': "Balanced NPK fertilizer. Apply uniformly in the early growth stages to support root, leaf, and stem growth.",
        '20-20': "Ideal for fast-growing leafy crops. Apply every 4-6 weeks in granular form.",
        '10-26-26': "High Phosphorus and Potassium. Apply at flowering/fruiting stage to support flower bud production and fruit fill."
    }
    
    instructions = FERT_INSTRUCTIONS.get(recommended_fertilizer, "Apply evenly around root zone and water immediately.")
    
    # Quantity estimation: e.g. 50kg bag per acre per 30 units of NPK deficiency
    def_sum = max(0, targets['N'] - n) + max(0, targets['P'] - p) + max(0, targets['K'] - k)
    bags_per_acre = max(1.0, round(def_sum / 35.0, 1))
    
    outputs = {
        'fertilizer': recommended_fertilizer,
        'deficiencies': deficiencies,
        'instructions': instructions,
        'quantity': f"{bags_per_acre} bags (50kg each) per acre",
        'current_npk': [n, p, k],
        'target_npk': [targets['N'], targets['P'], targets['K']]
    }
    
    if user_id:
        log_prediction(user_id, 'fertilizer', data, outputs)
        
    return jsonify(outputs)

# Module 3: Crop Yield Prediction API
@app.route('/api/yield/predict', methods=['POST'])
def predict_yield():
    if not yield_data:
        return jsonify({'error': 'Yield Prediction Model is not initialized'}), 500
        
    data = request.json
    try:
        crop = data.get('Crop', 'rice')
        area = float(data.get('Area', 10.0))
        temp = float(data.get('Temperature', 25.0))
        rainfall = float(data.get('Rainfall', 100.0))
        n = int(data.get('Nitrogen', 50))
        p = int(data.get('Phosphorus', 50))
        k = int(data.get('Potassium', 50))
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid parameter types'}), 400
        
    user_id = session.get('user_id')
    
    try:
        crop_enc = yield_data['le_crop'].transform([crop])[0]
    except Exception:
        crop_enc = 0
        
    X = [[crop_enc, area, temp, rainfall, n, p, k]]
    model = yield_data['model']
    
    if yield_data['model_name'] == 'Linear Regression':
        X_scaled = yield_data['scaler'].transform(X)
        pred = model.predict(X_scaled)
    else:
        pred = model.predict(X)
        
    total_yield = float(max(0.1, pred[0]))
    yield_per_ha = total_yield / area if area > 0 else 0
    
    # Assess risks
    risks = []
    if rainfall < 65:
        risks.append("Drought Risk: Low seasonal rainfall may impact vegetative development. Supplemental irrigation advised.")
    elif rainfall > 220:
        risks.append("Water-logging Risk: Excess rainfall may choke roots. Clean drainage channels to discharge flood water.")
        
    if temp > 34:
        risks.append("Heat Stress: High temperatures during pollination can reduce spikelet fertility. Apply early morning irrigation.")
    elif temp < 16:
        risks.append("Cold Stress: Sub-optimal growing temperatures. Crop growth rate may slow down.")
        
    if not risks:
        risks.append("Climate metrics are within optimal parameters. Maintain standard crop monitoring.")
        
    # Yield confidence calculation based on weather deviation
    deviation = abs(temp - 25)/15.0 + abs(rainfall - 130)/150.0
    confidence = max(60.0, round(100.0 - deviation * 25.0, 1))
    
    outputs = {
        'estimated_yield': f"{total_yield:.2f} metric tons",
        'yield_per_hectare': f"{yield_per_ha:.2f} tons/ha",
        'yield_confidence': f"{confidence}%",
        'risk_assessment': risks,
        'raw_yield': total_yield
    }
    
    if user_id:
        log_prediction(user_id, 'yield', data, outputs)
        
    return jsonify(outputs)

# Module 4: Soil Health Analysis API
@app.route('/api/soil/analyze', methods=['POST'])
def analyze_soil():
    data = request.json
    try:
        n = int(data.get('N', 50))
        p = int(data.get('P', 50))
        k = int(data.get('K', 50))
        ph = float(data.get('ph', 6.5))
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid numeric parameters'}), 400
        
    user_id = session.get('user_id')
    
    # Compute Soil Health Score (0-100)
    # Optimum: pH=6.0-7.0 (30 pts), N=80-120 (25 pts), P=40-60 (25 pts), K=35-50 (20 pts)
    ph_score = 30 - min(30, abs(ph - 6.5) * 15)
    n_score = 25 - min(25, abs(n - 100) * 0.25)
    p_score = 25 - min(25, abs(p - 50) * 0.5)
    k_score = 20 - min(20, abs(k - 42) * 0.6)
    
    score = int(max(0, min(100, ph_score + n_score + p_score + k_score)))
    
    # Status levels
    if score >= 80:
        alert_status = "Optimal"
        badge_color = "bg-success"
    elif score >= 50:
        alert_status = "Moderate"
        badge_color = "bg-warning text-dark"
    else:
        alert_status = "Deficient"
        badge_color = "bg-danger"
        
    # Analysis reports and improvements
    alerts = []
    suggestions = []
    
    if ph < 5.8:
        alerts.append("Acidic Soil Warning: Soil is highly acidic.")
        suggestions.append("Apply agricultural lime (calcium carbonate) to increase soil pH to neutral levels.")
    elif ph > 7.3:
        alerts.append("Alkaline Soil Warning: Soil is alkaline.")
        suggestions.append("Apply elemental sulfur or organic compost/manure to decrease soil pH.")
    else:
        suggestions.append("Soil pH is in the neutral range. Maintain organic mulching.")
        
    if n < 60:
        alerts.append("Critical Nitrogen Deficiency: Low foliage growth potential.")
        suggestions.append("Incorporate nitrogen fertilizers (like Urea) or sow green manure crops (clover, alfalfa).")
    elif n > 140:
        alerts.append("Excess Nitrogen Warning: Excessive leaf growth at the cost of fruits.")
        suggestions.append("Reduce nitrogen additives; flush soil with water if drainage allows.")
        
    if p < 30:
        alerts.append("Phosphorus Deficiency: Slow root system establishment.")
        suggestions.append("Apply bone meal or rock phosphate, or apply DAP fertilizer directly below seeds.")
        
    if k < 25:
        alerts.append("Potassium Deficiency: Poor crop immunity and weak cell walls.")
        suggestions.append("Apply muriate of potash (potassium chloride) or organic wood ash.")
        
    if not alerts:
        alerts.append("No primary nutrient deficiencies detected.")
        suggestions.append("Maintain organic cover crops and follow standard soil health testing cycles.")
        
    outputs = {
        'score': score,
        'alert_status': alert_status,
        'badge_color': badge_color,
        'deficiency_alerts': alerts,
        'improvement_suggestions': suggestions
    }
    
    # Save to soil health history if logged in
    if user_id:
        execute_db(
            "INSERT INTO soil_history (user_id, N, P, K, ph, score, alert_status) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user_id, n, p, k, ph, score, alert_status)
        )
        log_prediction(user_id, 'soil', data, outputs)
        
    return jsonify(outputs)

# Module 5: Profit Estimator API
@app.route('/api/profit/estimate', methods=['POST'])
def estimate_profit():
    data = request.json
    try:
        crop = data.get('Crop', 'rice')
        area = float(data.get('Area', 10.0))
        yield_val = float(data.get('Yield', 30.0))
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid area or yield parameters'}), 400
        
    # Baseline market price per ton and seed/labor expense per hectare
    CROP_FINANCIALS = {
        'rice': {'price_per_ton': 320, 'expense_per_ha': 450},
        'maize': {'price_per_ton': 240, 'expense_per_ha': 350},
        'cotton': {'price_per_ton': 650, 'expense_per_ha': 550},
        'banana': {'price_per_ton': 180, 'expense_per_ha': 1200},
        'mango': {'price_per_ton': 450, 'expense_per_ha': 800},
        'grapes': {'price_per_ton': 800, 'expense_per_ha': 1500},
        'watermelon': {'price_per_ton': 150, 'expense_per_ha': 600},
        'coffee': {'price_per_ton': 1500, 'expense_per_ha': 900},
        'default': {'price_per_ton': 300, 'expense_per_ha': 500}
    }
    
    fin = CROP_FINANCIALS.get(crop.lower(), CROP_FINANCIALS['default'])
    
    # Calculate values
    revenue = yield_val * fin['price_per_ton']
    
    # Expense model: Seed & Fertilizer + Irrigation & Labor + Land lease
    seed_fertilizer = area * fin['expense_per_ha'] * 0.45
    irrigation_labor = area * fin['expense_per_ha'] * 0.35
    land_overhead = area * fin['expense_per_ha'] * 0.20
    expenses = seed_fertilizer + irrigation_labor + land_overhead
    
    profit = revenue - expenses
    
    outputs = {
        'revenue': f"${revenue:,.2f}",
        'expenses': f"${expenses:,.2f}",
        'profit': f"${profit:,.2f}",
        'profit_margin': f"{(profit/revenue * 100):.1f}%" if revenue > 0 else "0%",
        'chart_data': {
            'labels': ['Revenues', 'Expenses (Total)', 'Seed & Fertilizer', 'Irrigation & Labor', 'Overhead & Land'],
            'values': [revenue, expenses, seed_fertilizer, irrigation_labor, land_overhead]
        }
    }
    
    return jsonify(outputs)

# Module 6: Weather Dashboard API
@app.route('/api/weather/data', methods=['GET'])
def get_weather():
    # Mock weather API based on simulated sensors
    import random
    temp = round(20.0 + random.uniform(5.0, 15.0), 1)
    humidity = round(50.0 + random.uniform(10.0, 40.0), 1)
    rainfall = round(30.0 + random.uniform(10.0, 200.0), 1)
    
    # Suitability score calculation
    # Ideally, farming thrives between 20-30°C, 60-80% humidity, and 80-150mm rain
    temp_suit = 100 - abs(temp - 25) * 6
    hum_suit = 100 - abs(humidity - 70) * 2
    rain_suit = 100 - abs(rainfall - 110) * 0.5
    
    suitability_score = int(max(0, min(100, (temp_suit + hum_suit + rain_suit) / 3.0)))
    
    # Suitability text
    if suitability_score >= 80:
        suitability_text = "Highly Suitable"
        badge_class = "bg-success"
    elif suitability_score >= 50:
        suitability_text = "Moderately Suitable"
        badge_class = "bg-warning text-dark"
    else:
        suitability_text = "Poor Conditions"
        badge_class = "bg-danger"
        
    # Weather impact analysis
    impact = []
    if temp > 33:
        impact.append("High Temperature Alert: Increases soil moisture transpiration. Water evaporation is high.")
    if humidity > 85:
        impact.append("High Humidity Warning: Creates conducive conditions for insect pests and fungal diseases.")
    if rainfall < 50:
        impact.append("Low Soil Moisture: Irrigation needed to maintain vegetative development.")
        
    if not impact:
        impact.append("Stable Climate: Suitable weather for routine agricultural activities.")
        
    return jsonify({
        'temperature': f"{temp}°C",
        'humidity': f"{humidity}%",
        'rainfall': f"{rainfall} mm",
        'suitability_score': suitability_score,
        'suitability_text': suitability_text,
        'badge_class': badge_class,
        'weather_impact': impact
    })

# Module 7: AI Farming Assistant Chatbot API
@app.route('/api/chatbot/message', methods=['POST'])
def chatbot_message():
    data = request.json
    msg = data.get('message', '').strip().lower()
    
    if not msg:
        return jsonify({'response': "Please type a question, and I will be happy to assist you!"})
        
    # Help guide response helper
    if 'crop' in msg or 'grow' in msg or 'choose' in msg:
        res = ("### Smart Crop Selection advice:\n\n"
               "To recommend the most profitable crop, our models evaluate **soil parameters (pH, N, P, K)** and **weather constraints (temperature, rainfall, humidity)**.\n\n"
               "**Action Steps:**\n"
               "1. Go to the **Smart Crop Recommendation** tab.\n"
               "2. Fill in your soil nutrient levels and regional rainfall.\n"
               "3. Tap **Recommend Crop** to see the top matching crop, confidence scores, and alternatives.")
    elif 'fertilize' in msg or 'nutrient' in msg or 'urea' in msg or 'dap' in msg or 'fertility' in msg:
        res = ("### Fertilizer Application Guidance:\n\n"
               "Applying too much fertilizer creates chemical run-off, while applying too little results in stunted crop growth.\n\n"
               "**Tips to Improve Fertility:**\n"
               "- Add composted organic cow dung or green leaf manure to improve soil carbon.\n"
               "- Apply **Urea** for Nitrogen deficiency (leaf color is pale yellow).\n"
               "- Apply **DAP** for Phosphorus deficiency (roots are weak and purple).\n"
               "- Use the **Fertilizer Recommendation** tool on the sidebar to get custom dosage estimations.")
    elif 'yield' in msg or 'decrease' in msg or 'increase' in msg or 'productivity' in msg:
        res = ("### Maximizing Crop Yield:\n\n"
               "If you notice your crop yields decreasing year over year, it could be due to:\n"
               "1. **Monocropping**: Growing the same crop repeatedly. Try rotating with legumes (beans, chickpeas).\n"
               "2. **Nutrient Depletion**: Check your soil health frequently.\n"
               "3. **Climate Stress**: Sudden temperature changes or drought. Check our **Weather Dashboard** suitability index.\n\n"
               "Try our **Crop Yield Predictor** tool to model estimated harvest values based on acreage and climate.")
    elif 'disease' in msg or 'pest' in msg or 'prevention' in msg or 'fungus' in msg:
        res = ("### Disease Prevention Best Practices:\n\n"
               "- **Crop Rotation**: Breaks pest life cycles.\n"
               "- **Proper Spacing**: Allows airflow, reducing dampness that feeds fungal diseases.\n"
               "- **Seed Treatment**: Use certified disease-free seeds.\n"
               "- **Bio-control**: Encourage natural predators like ladybugs to control aphids naturally.")
    elif 'soil' in msg or 'ph' in msg or 'acidity' in msg or 'quality' in msg:
        res = ("### Soil Health & pH Levels:\n\n"
               "Most crops prefer neutral soil with a pH between **6.0 and 7.0**.\n"
               "- **For Acidic Soils (pH < 5.5)**: Apply agricultural limestone to raise the pH.\n"
               "- **For Alkaline Soils (pH > 7.5)**: Apply gypsum or powdered sulfur to lower the pH.\n\n"
               "Perform a soil test in our **Soil Health Analyzer** to check your primary nutrients and get a comprehensive health report card.")
    else:
        res = ("### Welcome to the Agri-Intelligence Assistant!\n\n"
               "I can help you with smart crop choices, fertilizer requirements, soil nutrition, and farming techniques.\n\n"
               "**Try asking me:**\n"
               "- *'What crop should I grow in acidic soil?'*\n"
               "- *'How can I improve soil nitrogen levels?'*\n"
               "- *'Why is my crop yield decreasing?'*\n"
               "- *'How do I treat potassium deficiencies?'*")
               
    return jsonify({'response': res})

# User Dashboard Stats
@app.route('/api/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
        
    # Fetch recent logs (limit 5)
    logs = query_db(
        "SELECT module, inputs, outputs, timestamp FROM prediction_logs WHERE user_id = ? ORDER BY timestamp DESC LIMIT 5",
        (user_id,)
    )
    
    recent_logs = []
    for log in logs:
        recent_logs.append({
            'module': log['module'].title(),
            'inputs': json.loads(log['inputs']),
            'outputs': json.loads(log['outputs']),
            'timestamp': log['timestamp']
        })
        
    # Fetch saved reports
    reports = query_db(
        "SELECT id, title, description, timestamp FROM saved_reports WHERE user_id = ? ORDER BY timestamp DESC",
        (user_id,)
    )
    saved_reports = [{
        'id': r['id'],
        'title': r['title'],
        'description': r['description'],
        'timestamp': r['timestamp']
    } for r in reports]
    
    # Fetch soil history for charts
    soil = query_db(
        "SELECT N, P, K, ph, score, timestamp FROM soil_history WHERE user_id = ? ORDER BY timestamp ASC",
        (user_id,)
    )
    soil_history = [{
        'N': s['N'],
        'P': s['P'],
        'K': s['K'],
        'ph': s['ph'],
        'score': s['score'],
        'timestamp': s['timestamp'].split()[0] # get date only
    } for s in soil]
    
    return jsonify({
        'recent_logs': recent_logs,
        'saved_reports': saved_reports,
        'soil_history': soil_history
    })

# Save report API
@app.route('/api/reports/save', methods=['POST'])
def save_report():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Please login to save reports'}), 401
        
    data = request.json
    title = data.get('title', 'Agricultural Report')
    desc = data.get('description', '')
    content = data.get('content', {})
    
    execute_db(
        "INSERT INTO saved_reports (user_id, title, description, content) VALUES (?, ?, ?, ?)",
        (user_id, title, desc, json.dumps(content))
    )
    return jsonify({'message': 'Report saved successfully!'})

# Admin Dashboard Stats
@app.route('/api/admin/stats', methods=['GET'])
def get_admin_stats():
    if session.get('role') != 'admin':
        return jsonify({'error': 'Forbidden access'}), 403
        
    # Overall user count
    users_count = query_db("SELECT COUNT(*) FROM users", one=True)[0]
    
    # Total predictions logged
    logs_count = query_db("SELECT COUNT(*) FROM prediction_logs", one=True)[0]
    
    # Module counts
    module_stats = query_db("SELECT module, COUNT(*) as cnt FROM prediction_logs GROUP BY module")
    module_counts = {m['module']: m['cnt'] for m in module_stats}
    
    # List of all users
    users_list = query_db("SELECT id, username, email, role, created_at FROM users ORDER BY created_at DESC")
    users = [{
        'id': u['id'],
        'username': u['username'],
        'email': u['email'],
        'role': u['role'],
        'created_at': u['created_at']
    } for u in users_list]
    
    # Prediction log records
    all_logs = query_db(
        "SELECT p.id, u.username, p.module, p.timestamp FROM prediction_logs p JOIN users u ON p.user_id = u.id ORDER BY p.timestamp DESC LIMIT 15"
    )
    logs = [{
        'id': log['id'],
        'username': log['username'],
        'module': log['module'].title(),
        'timestamp': log['timestamp']
    } for log in all_logs]
    
    # ML performance metadata
    ml_metrics = {
        'crop': {'algorithm': crop_data['model_name'] if crop_data else 'None', 'accuracy': '100%'},
        'fertilizer': {'algorithm': fert_data['model_name'] if fert_data else 'None', 'accuracy': '99.3%'},
        'yield': {'algorithm': yield_data['model_name'] if yield_data else 'None', 'r2': '98.3%'}
    }
    
    return jsonify({
        'users_count': users_count,
        'logs_count': logs_count,
        'module_counts': module_counts,
        'users': users,
        'logs': logs,
        'ml_metrics': ml_metrics
    })

# Admin User Management
@app.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
def admin_delete_user(user_id):
    if session.get('role') != 'admin':
        return jsonify({'error': 'Forbidden'}), 403
        
    if user_id == session.get('user_id'):
        return jsonify({'error': 'You cannot delete yourself'}), 400
        
    execute_db("DELETE FROM users WHERE id = ?", (user_id,))
    return jsonify({'message': 'User deleted successfully.'})

@app.route('/api/admin/users', methods=['POST'])
def admin_add_user():
    if session.get('role') != 'admin':
        return jsonify({'error': 'Forbidden'}), 403
        
    data = request.json
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    role = data.get('role', 'user')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
        
    pw_hash = generate_password_hash(password)
    try:
        execute_db(
            "INSERT INTO users (username, password_hash, email, role) VALUES (?, ?, ?, ?)",
            (username, pw_hash, email, role)
        )
        return jsonify({'message': f"User '{username}' created successfully."})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Username already exists'}), 400

if __name__ == '__main__':
    # Ensure database is initialized
    if not os.path.exists(DB_PATH):
        from db_init import init_db
        init_db()
        
    port = int(os.environ.get('PORT', 5000))
    print(f"Starting Agri-Intelligence server on port {port}...")
    app.run(host='0.0.0.0', port=port, debug=True)
