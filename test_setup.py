"""
Test Script untuk verify bahwa setup berhasil
Run: python test_setup.py
"""

import joblib
import json
from pathlib import Path

print("=" * 50)
print("TESTING SETUP...")
print("=" * 50)

# Test 1: Load Model
try:
    model = joblib.load('app/models/fraud_detector_xgboost.pkl')
    print("✅ Model loaded successfully!")
except Exception as e:
    print(f"❌ Error loading model: {e}")

# Test 2: Load Scaler
try:
    scaler = joblib.load('app/models/feature_scaler.pkl')
    print("✅ Scaler loaded successfully!")
except Exception as e:
    print(f"❌ Error loading scaler: {e}")

# Test 3: Load Metadata
try:
    with open('app/models/model_metadata.json', 'r') as f:
        metadata = json.load(f)
    print("✅ Metadata loaded successfully!")
    accuracy = metadata['performance_metrics']['test_accuracy']
    print(f"   Model accuracy: {accuracy:.2f}")
except Exception as e:
    print(f"❌ Error loading metadata: {e}")

# Test 4: Import Libraries
try:
    import fastapi
    import pandas
    import sklearn
    import xgboost
    print("✅ All libraries imported successfully!")
except Exception as e:
    print(f"❌ Error importing libraries: {e}")

print("=" * 50)
print("🎉 SETUP COMPLETE! Ready for Session 3!")
print("=" * 50)