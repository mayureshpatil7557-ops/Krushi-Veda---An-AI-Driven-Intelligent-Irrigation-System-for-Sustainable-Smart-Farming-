"""
Retrain ML Models with Proper Rain Handling and Varied Durations
Fixes the issues found in diagnostic
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, accuracy_score, mean_absolute_error
import joblib
import os

print("\n" + "="*70)
print("🔄 RETRAINING ML MODELS - IMPROVED VERSION")
print("="*70)

# Load data
data_file = 'data.csv'
if not os.path.exists(data_file):
    print("❌ data.csv not found!")
    exit(1)

df = pd.read_csv(data_file)
print(f"\n✓ Loaded {len(df)} records from data.csv")

# ==================== DATA CLEANING ====================
print("\n" + "-"*70)
print("DATA CLEANING")
print("-"*70)

# Remove rows with missing values
original_len = len(df)
df = df.dropna(subset=['soil_moisture', 'temperature', 'humidity', 'light_intensity'])
print(f"Removed {original_len - len(df)} rows with missing values")

# Remove duplicate rows
original_len = len(df)
df = df.drop_duplicates()
print(f"Removed {original_len - len(df)} duplicate rows")

# CRITICAL FIX: Don't water when raining!
# Set watered=0 and pump_duration=0 for all rain=1 rows
rain_watered = df[(df['rain'] == 1) & (df['watered'] == 1)]
if len(rain_watered) > 0:
    print(f"\n⚠️  Found {len(rain_watered)} rows where system watered while raining!")
    print("   Fixing: Setting watered=0 for all rain=1 rows...")
    df.loc[df['rain'] == 1, 'watered'] = 0
    df.loc[df['rain'] == 1, 'pump_duration'] = 0

print(f"\n✓ Clean dataset: {len(df)} rows")

# ==================== FEATURE ENGINEERING ====================
print("\n" + "-"*70)
print("CREATING IMPROVED DURATION LABELS")
print("-"*70)

# Create better duration categories based on soil moisture
def calculate_ideal_duration(row):
    """Calculate ideal duration based on conditions"""
    if row['watered'] == 0:
        return 0
    
    soil = row['soil_moisture']
    temp = row['temperature']
    
    # Base duration on soil dryness
    if soil < 15:
        base = 120
    elif soil < 20:
        base = 90
    elif soil < 25:
        base = 70
    elif soil < 30:
        base = 50
    else:
        base = 30
    
    # Adjust for temperature
    if temp > 32:
        base = int(base * 1.2)
    elif temp > 28:
        base = int(base * 1.1)
    
    return min(180, max(10, base))

# Apply ideal durations
df['ideal_duration'] = df.apply(calculate_ideal_duration, axis=1)

# Show duration distribution
print("\nOriginal duration distribution:")
print(df[df['watered']==1]['pump_duration'].value_counts().head())

print("\nIdeal duration distribution:")
print(df[df['watered']==1]['ideal_duration'].value_counts().head())

# Use ideal durations for training
df['pump_duration'] = df['ideal_duration']

# ==================== PREPARE DATA ====================
print("\n" + "-"*70)
print("PREPARING TRAINING DATA")
print("-"*70)

# Features
feature_cols = ['soil_moisture', 'temperature', 'humidity', 'light_intensity', 'rain']
X = df[feature_cols]

# Targets
y_classification = df['watered']
y_regression = df['pump_duration']

print(f"\nFeatures: {feature_cols}")
print(f"Samples: {len(X)}")
print(f"Watered: {y_classification.sum()} ({y_classification.sum()/len(y_classification)*100:.1f}%)")
print(f"Not watered: {(y_classification==0).sum()} ({(y_classification==0).sum()/len(y_classification)*100:.1f}%)")

# Split data
X_train, X_test, y_class_train, y_class_test = train_test_split(
    X, y_classification, test_size=0.2, random_state=42, stratify=y_classification
)

# For regression, only use watered samples
X_reg = X[y_classification == 1]
y_reg = y_regression[y_classification == 1]

X_reg_train, X_reg_test, y_reg_train, y_reg_test = train_test_split(
    X_reg, y_reg, test_size=0.2, random_state=42
)

print(f"\nClassification:")
print(f"  Train: {len(X_train)} samples")
print(f"  Test: {len(X_test)} samples")

print(f"\nRegression:")
print(f"  Train: {len(X_reg_train)} samples")
print(f"  Test: {len(X_reg_test)} samples")

# ==================== SCALE FEATURES ====================
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)
X_reg_train_scaled = scaler.transform(X_reg_train)
X_reg_test_scaled = scaler.transform(X_reg_test)

print("\n✓ Features scaled")

# ==================== TRAIN CLASSIFICATION MODEL ====================
print("\n" + "-"*70)
print("TRAINING CLASSIFICATION MODEL")
print("-"*70)

clf = RandomForestClassifier(
    n_estimators=100,
    max_depth=10,
    min_samples_split=5,
    random_state=42,
    class_weight='balanced'  # Handle class imbalance
)

clf.fit(X_train_scaled, y_class_train)
print("✓ Classification model trained")

# Evaluate
y_pred_train = clf.predict(X_train_scaled)
y_pred_test = clf.predict(X_test_scaled)

train_acc = accuracy_score(y_class_train, y_pred_train)
test_acc = accuracy_score(y_class_test, y_pred_test)

print(f"\nAccuracy:")
print(f"  Train: {train_acc*100:.2f}%")
print(f"  Test: {test_acc*100:.2f}%")

print("\nClassification Report:")
print(classification_report(y_class_test, y_pred_test, target_names=['No Water', 'Water']))

# ==================== TRAIN REGRESSION MODEL ====================
print("\n" + "-"*70)
print("TRAINING REGRESSION MODEL")
print("-"*70)

reg = RandomForestRegressor(
    n_estimators=100,
    max_depth=10,
    min_samples_split=5,
    random_state=42
)

reg.fit(X_reg_train_scaled, y_reg_train)
print("✓ Regression model trained")

# Evaluate
y_reg_pred_train = reg.predict(X_reg_train_scaled)
y_reg_pred_test = reg.predict(X_reg_test_scaled)

train_mae = mean_absolute_error(y_reg_train, y_reg_pred_train)
test_mae = mean_absolute_error(y_reg_test, y_reg_pred_test)

print(f"\nMean Absolute Error (seconds):")
print(f"  Train: {train_mae:.1f}s")
print(f"  Test: {test_mae:.1f}s")

print(f"\nDuration Statistics (Test Set):")
print(f"  Actual - Mean: {y_reg_test.mean():.1f}s, Min: {y_reg_test.min():.1f}s, Max: {y_reg_test.max():.1f}s")
print(f"  Predicted - Mean: {y_reg_pred_test.mean():.1f}s, Min: {y_reg_pred_test.min():.1f}s, Max: {y_reg_pred_test.max():.1f}s")

# ==================== SAVE MODELS ====================
print("\n" + "-"*70)
print("SAVING MODELS")
print("-"*70)

os.makedirs('model', exist_ok=True)

joblib.dump(clf, 'model/model_classification.joblib')
print("✓ Saved: model/model_classification.joblib")

joblib.dump(reg, 'model/model_regression.joblib')
print("✓ Saved: model/model_regression.joblib")

joblib.dump(scaler, 'model/scaler.joblib')
print("✓ Saved: model/scaler.joblib")

# ==================== TEST SCENARIOS ====================
print("\n" + "-"*70)
print("TESTING IMPROVED MODELS")
print("-"*70)

test_scenarios = [
    {'name': 'Very Dry + Hot', 'soil': 15, 'temp': 35, 'hum': 40, 'light': 85000, 'rain': 0},
    {'name': 'Moderately Dry', 'soil': 26, 'temp': 28, 'hum': 60, 'light': 65000, 'rain': 0},
    {'name': 'Dry + RAINING', 'soil': 25, 'temp': 22, 'hum': 95, 'light': 15000, 'rain': 1},
    {'name': 'Wet Soil', 'soil': 60, 'temp': 26, 'hum': 68, 'light': 60000, 'rain': 0},
]

for scenario in test_scenarios:
    features = np.array([[
        scenario['soil'], scenario['temp'], scenario['hum'],
        scenario['light'], scenario['rain']
    ]])
    features_scaled = scaler.transform(features)
    
    class_pred = clf.predict(features_scaled)[0]
    reg_pred = reg.predict(features_scaled)[0] if class_pred == 1 else 0
    
    decision = "WATER" if class_pred == 1 else "DON'T WATER"
    print(f"\n{scenario['name']}:")
    print(f"  Soil: {scenario['soil']}%, Temp: {scenario['temp']}°C, Rain: {'Yes' if scenario['rain'] else 'No'}")
    print(f"  Decision: {decision}")
    if class_pred == 1:
        print(f"  Duration: {reg_pred:.1f}s")

print("\n" + "="*70)
print("✅ RETRAINING COMPLETE!")
print("="*70)
print("\nNext steps:")
print("1. Restart your backend: cd backend && python app.py")
print("2. Backend will load new models automatically")
print("3. Test with simulator or dashboard")
print("4. Models now properly handle rain and varied durations!")
print("="*70 + "\n")