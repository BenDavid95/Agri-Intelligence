import pandas as pd
import numpy as np
import os

# Create datasets directory if it doesn't exist
os.makedirs('datasets', exist_ok=True)

# Set random seed for reproducibility
np.random.seed(42)

def generate_crop_dataset(num_samples=2000):
    print("Generating Crop Recommendation Dataset...")
    
    # Define crop profiles: (N, P, K, pH, temp, humidity, rainfall)
    # format: label: (N_mean, N_std, P_mean, P_std, K_mean, K_std, ph_mean, ph_std, temp_mean, temp_std, hum_mean, hum_std, rain_mean, rain_std)
    crop_profiles = {
        'rice': (80, 5, 40, 3, 40, 3, 6.0, 0.3, 23, 2, 82, 3, 220, 15),
        'maize': (70, 5, 45, 3, 20, 2, 6.2, 0.3, 22, 2, 65, 4, 80, 10),
        'chickpeas': (40, 3, 60, 4, 80, 5, 7.3, 0.2, 18, 1.5, 16, 2, 80, 8),
        'kidneybeans': (20, 2, 58, 4, 20, 2, 5.7, 0.3, 20, 2, 21, 2, 100, 10),
        'pigeonpeas': (20, 2, 68, 4, 20, 2, 5.8, 0.4, 28, 2, 45, 4, 150, 15),
        'mothbeans': (22, 2, 48, 3, 20, 2, 6.8, 0.4, 28, 2, 53, 4, 50, 8),
        'mungbean': (22, 2, 47, 3, 20, 2, 6.7, 0.3, 28, 2, 85, 3, 50, 8),
        'blackgram': (40, 3, 47, 3, 20, 2, 7.1, 0.3, 29, 2, 65, 4, 65, 8),
        'lentil': (20, 2, 68, 4, 20, 2, 6.9, 0.3, 24, 2, 64, 4, 45, 8),
        'pomegranate': (20, 2, 18, 2, 40, 3, 6.4, 0.4, 22, 2, 90, 2, 105, 10),
        'banana': (100, 5, 82, 4, 50, 3, 5.9, 0.3, 27, 2, 80, 3, 100, 10),
        'mango': (20, 2, 27, 2, 30, 2, 5.7, 0.4, 32, 2, 50, 4, 95, 8),
        'grapes': (23, 2, 133, 5, 200, 8, 6.0, 0.2, 23, 2, 81, 2, 70, 5),
        'watermelon': (100, 5, 18, 2, 50, 3, 6.4, 0.3, 25, 2, 85, 3, 50, 5),
        'muskmelon': (100, 5, 18, 2, 50, 3, 6.3, 0.3, 28, 2, 92, 2, 23, 3),
        'apple': (24, 2, 137, 5, 200, 8, 5.9, 0.2, 22, 2, 92, 2, 112, 10),
        'orange': (20, 2, 10, 1, 10, 1, 7.0, 0.4, 22, 2, 92, 2, 112, 10),
        'papaya': (50, 4, 50, 4, 50, 4, 6.7, 0.3, 33, 2, 92, 2, 240, 20),
        'coconut': (20, 2, 10, 1, 30, 2, 5.9, 0.3, 27, 2, 96, 2, 220, 15),
        'cotton': (120, 6, 40, 3, 20, 2, 6.9, 0.4, 23, 2, 80, 3, 80, 8),
        'jute': (80, 5, 40, 3, 40, 3, 6.7, 0.3, 24, 2, 80, 3, 175, 12),
        'coffee': (100, 5, 28, 2, 30, 2, 6.7, 0.3, 25, 2, 57, 4, 150, 12)
    }
    
    data = []
    crops = list(crop_profiles.keys())
    samples_per_crop = num_samples // len(crops)
    
    for crop in crops:
        profile = crop_profiles[crop]
        for _ in range(samples_per_crop):
            row = {
                'N': int(max(0, np.random.normal(profile[0], profile[1]))),
                'P': int(max(0, np.random.normal(profile[2], profile[3]))),
                'K': int(max(0, np.random.normal(profile[4], profile[5]))),
                'temperature': round(np.random.normal(profile[8], profile[9]), 2),
                'humidity': round(min(100, max(0, np.random.normal(profile[10], profile[11]))), 2),
                'ph': round(min(14, max(0, np.random.normal(profile[6], profile[7]))), 2),
                'rainfall': round(max(0, np.random.normal(profile[12], profile[13])), 2),
                'label': crop
            }
            data.append(row)
            
    df = pd.DataFrame(data)
    # Shuffle dataset
    df = df.sample(frac=1).reset_index(drop=True)
    df.to_csv('datasets/crop_data.csv', index=False)
    print(f"Generated {len(df)} samples and saved to datasets/crop_data.csv")

def generate_fertilizer_dataset(num_samples=1500):
    print("Generating Fertilizer Recommendation Dataset...")
    
    # Categories
    soil_types = ['Sandy', 'Loamy', 'Black', 'Red', 'Clay']
    crop_types = ['Rice', 'Maize', 'Sugarcane', 'Cotton', 'Tobacco', 'Paddy', 'Barley', 'Wheat', 'Millets', 'Oil seeds', 'Pulses']
    fertilizers = ['Urea', 'DAP', '14-35-14', '28-28', '17-17-17', '20-20', '10-26-26']
    
    data = []
    for _ in range(num_samples):
        soil = np.random.choice(soil_types)
        crop = np.random.choice(crop_types)
        temp = round(np.random.uniform(15, 40), 2)
        humidity = round(np.random.uniform(30, 95), 2)
        moisture = round(np.random.uniform(20, 70), 2)
        
        # We determine Nitrogen, Phosphorus, Potassium based on some logic and map to a fertilizer label
        # Example: if N is deficient, Urea is needed. If P is deficient, DAP is needed.
        # Let's create realistic ranges for N, P, K
        n = int(np.random.uniform(10, 150))
        p = int(np.random.uniform(5, 150))
        k = int(np.random.uniform(5, 100))
        
        # Rule-based mapping for synthetic target:
        if n < 40 and p > 60 and k < 40:
            target = 'DAP'
        elif n < 50 and p < 40 and k < 30:
            target = '17-17-17'
        elif n > 100 and p < 30 and k < 30:
            target = 'Urea'
        elif n > 70 and p > 70 and k < 30:
            target = '28-28'
        elif n < 40 and p > 80 and k > 60:
            target = '10-26-26'
        elif n < 50 and p > 70 and k < 50:
            target = '14-35-14'
        else:
            target = '20-20'
            
        data.append({
            'Temparature': temp,
            'Humidity': humidity,
            'Moisture': moisture,
            'Soil Type': soil,
            'Crop Type': crop,
            'Nitrogen': n,
            'Phosphorus': p,
            'Potassium': k,
            'Fertilizer Name': target
        })
        
    df = pd.DataFrame(data)
    df.to_csv('datasets/fertilizer_data.csv', index=False)
    print(f"Generated {len(df)} samples and saved to datasets/fertilizer_data.csv")

def generate_yield_dataset(num_samples=1500):
    print("Generating Crop Yield Prediction Dataset...")
    
    crops = ['rice', 'maize', 'cotton', 'banana', 'mango', 'grapes', 'watermelon', 'coffee']
    base_yields_per_ha = {
        'rice': 3.5,
        'maize': 4.2,
        'cotton': 2.1,
        'banana': 35.0,
        'mango': 8.5,
        'grapes': 18.0,
        'watermelon': 25.0,
        'coffee': 1.8
    }
    
    data = []
    for _ in range(num_samples):
        crop = np.random.choice(crops)
        area = round(np.random.uniform(0.5, 50.0), 2)
        temp = round(np.random.uniform(15, 38), 2)
        rainfall = round(np.random.uniform(40, 260), 2)
        
        # Nutrients
        n = int(np.random.uniform(10, 130))
        p = int(np.random.uniform(10, 130))
        k = int(np.random.uniform(10, 100))
        
        # Calculate yield per hectare with some non-linear terms representing stress factors
        base = base_yields_per_ha[crop]
        
        # Nutrient factor (optimum values)
        n_factor = 1.0 - abs(n - 80) / 200.0
        p_factor = 1.0 - abs(p - 45) / 200.0
        k_factor = 1.0 - abs(k - 40) / 200.0
        nutrient_mult = max(0.5, (n_factor + p_factor + k_factor) / 3.0)
        
        # Climate factor
        temp_factor = 1.0 - abs(temp - 25) / 50.0
        rain_factor = 1.0 - abs(rainfall - 130) / 400.0
        climate_mult = max(0.6, (temp_factor + rain_factor) / 2.0)
        
        yield_per_ha = base * nutrient_mult * climate_mult * np.random.uniform(0.9, 1.1)
        production = round(yield_per_ha * area, 2)
        
        data.append({
            'Crop': crop,
            'Area': area,
            'Temperature': temp,
            'Rainfall': rainfall,
            'Nitrogen': n,
            'Phosphorus': p,
            'Potassium': k,
            'Production': production
        })
        
    df = pd.DataFrame(data)
    df.to_csv('datasets/yield_data.csv', index=False)
    print(f"Generated {len(df)} samples and saved to datasets/yield_data.csv")

if __name__ == '__main__':
    generate_crop_dataset()
    generate_fertilizer_dataset()
    generate_yield_dataset()
    print("All datasets generated successfully!")
