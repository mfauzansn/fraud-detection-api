"""
ML Prediction Service
File: app/services/predictor.py

Handles ML model loading dan predictions
Isolasi ML logic dari API logic (separation of concerns)
"""

import joblib
import json
import numpy as np
import pandas as pd
from typing import Dict, List
import time

from app.config import settings, get_risk_level, encode_merchant_category
from app.schemas.transaction import TransactionInput, PredictionOutput


class FraudPredictor:
    """
    Fraud Detection Predictor
    
    Responsibilities:
    1. Load ML model & scaler
    2. Preprocess input data
    3. Make predictions
    4. Format results
    """
    
    def __init__(self):
        """Initialize predictor with model and scaler"""
        
        print("Loading fraud detection model...")
        
        # LOAD MODEL
        try:
            self.model = joblib.load(settings.MODEL_PATH)
            print(f"✅ Model loaded from: {settings.MODEL_PATH}")
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            raise
        
        # LOAD SCALER
        try:
            self.scaler = joblib.load(settings.SCALER_PATH)
            print(f"✅ Scaler loaded from: {settings.SCALER_PATH}")
        except Exception as e:
            print(f"❌ Error loading scaler: {e}")
            raise
        
        # LOAD METADATA
        try:
            with open(settings.METADATA_PATH, 'r') as f:
                self.metadata = json.load(f)
            print(f"✅ Metadata loaded from: {settings.METADATA_PATH}")
        except Exception as e:
            print(f"⚠️  Warning: Could not load metadata: {e}")
            self.metadata = {}
        
        print("🎉 Predictor initialized successfully!\n")
    
    
    def preprocess_transaction(self, transaction: TransactionInput) -> np.ndarray:
        """
        Preprocess single transaction untuk prediction
        
        Steps:
        1. Extract features dari transaction
        2. Encode categorical features
        3. Create feature array
        4. Scale features
        
        Args:
            transaction (TransactionInput): Input transaction
            
        Returns:
            np.ndarray: Processed features ready for model
        """
        
        # STEP 1: Encode merchant category
        # Ubah 'online' → 2, 'retail' → 1, etc
        merchant_encoded = encode_merchant_category(
            transaction.merchant_category
        )
        
        # STEP 2: Create feature array
        # Order HARUS sama dengan training!
        # [amount, hour, day_of_week, merchant_category_encoded,
        #  distance_from_home, online_transaction]
        
        features = np.array([
            transaction.amount,
            transaction.hour,
            transaction.day_of_week,
            merchant_encoded,
            transaction.distance_from_home,
            int(transaction.online_transaction)  # True → 1, False → 0
        ])
        
        # STEP 3: Reshape untuk scaler
        # Scaler expects 2D array (n_samples, n_features)
        features_2d = features.reshape(1, -1)
        # reshape(1, -1):
        # 1 = 1 sample
        # -1 = auto-calculate columns (6 features)
        # Result shape: (1, 6)
        
        # STEP 4: Scale features
        # Gunakan scaler yang sama dari training
        features_scaled = self.scaler.transform(features_2d)
        
        return features_scaled
    
    
    def predict_single(self, transaction: TransactionInput) -> PredictionOutput:
        """
        Predict single transaction
        
        Args:
            transaction (TransactionInput): Input transaction
            
        Returns:
            PredictionOutput: Prediction result
        """
        
        # Track processing time
        start_time = time.time()
        
        # STEP 1: Preprocess
        features = self.preprocess_transaction(transaction)
        
        # STEP 2: Get prediction
        # model.predict() → [0] atau [1]
        # model.predict_proba() → [[prob_class_0, prob_class_1]]
        
        # Get probability of fraud (class 1)
        fraud_proba = self.model.predict_proba(features)[0][1]
        # [0] = first sample
        # [1] = probability of class 1 (fraud)
        
        # Get binary prediction
        is_fraud = bool(fraud_proba > settings.FRAUD_THRESHOLD)
        # fraud_proba > 0.5 → True (Fraud)
        # fraud_proba <= 0.5 → False (Legitimate)
        
        # STEP 3: Determine risk level
        risk_level = get_risk_level(fraud_proba)
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # STEP 4: Create response
        return PredictionOutput(
            is_fraud=is_fraud,
            fraud_probability=round(fraud_proba, 4),  # Round to 4 decimals
            risk_level=risk_level,
            transaction_id=transaction.transaction_id,
            processing_time_ms=round(processing_time, 2),
            model_version=self.metadata.get('model_type', 'xgboost')
        )
    
    
    def predict_batch(self, transactions: List[TransactionInput]) -> Dict:
        """
        Predict multiple transactions
        
        Args:
            transactions (List[TransactionInput]): List of transactions
            
        Returns:
            Dict: Batch prediction results
        """
        
        start_time = time.time()
        
        # Predict each transaction
        predictions = []
        fraud_count = 0
        
        for transaction in transactions:
            # Predict single transaction
            pred = self.predict_single(transaction)
            predictions.append(pred)
            
            # Count frauds
            if pred.is_fraud:
                fraud_count += 1
        
        # Calculate batch processing time
        batch_time = (time.time() - start_time) * 1000
        
        return {
            "predictions": predictions,
            "total_processed": len(transactions),
            "total_frauds_detected": fraud_count,
            "batch_processing_time_ms": round(batch_time, 2)
        }
    
    
    def get_model_info(self) -> Dict:
        """
        Get model information
        
        Returns:
            Dict: Model metadata
        """
        
        return {
            "model_name": "Fraud Detection Model",
            "model_version": "1.0.0",
            "model_type": self.metadata.get('model_type', 'xgboost'),
            "training_date": self.metadata.get('training_date'),
            "accuracy": self.metadata.get('test_accuracy'),
            "precision": self.metadata.get('precision'),
            "recall": self.metadata.get('recall'),
            "f1_score": self.metadata.get('f1_score'),
            "feature_count": len(settings.FEATURE_NAMES),
            "feature_names": settings.FEATURE_NAMES
        }


# GLOBAL PREDICTOR INSTANCE
# ============================================================
# Single instance, di-load sekali saat aplikasi start
# Reused untuk semua predictions (efficient!)

predictor = None

def get_predictor() -> FraudPredictor:
    """
    Get predictor instance (singleton pattern)
    
    Returns:
        FraudPredictor: Global predictor instance
    """
    global predictor
    
    if predictor is None:
        predictor = FraudPredictor()
    
    return predictor