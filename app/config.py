"""
Configuration Management
File: app/config.py

Menyimpan semua configuration settings
Menggunakan environment variables untuk security
"""

from pydantic_settings import BaseSettings
# BaseSettings: Pydantic untuk handle settings & env vars

from typing import List
import os

class Settings(BaseSettings):
    """
    Application settings
    
    Baca dari environment variables (.env file)
    Fallback ke default values jika tidak ada
    """
    
    # APPLICATION INFO
    APP_NAME: str = "Fraud Detection API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "API for detecting fraudulent transactions using ML"
    
    # API SETTINGS
    API_V1_PREFIX: str = "/api/v1"
    # Prefix untuk semua API endpoints
    # Contoh: /api/v1/predict
    # Kenapa versioning? Untuk backward compatibility
    
    # MODEL PATHS
    MODEL_PATH: str = "app/models/fraud_detector_xgboost.pkl"
    SCALER_PATH: str = "app/models/feature_scaler.pkl"
    METADATA_PATH: str = "app/models/model_metadata.json"
    
    # PREDICTION SETTINGS
    FRAUD_THRESHOLD: float = 0.5
    # Threshold untuk classify fraud
    # Probability > 0.5 → Fraud
    # Probability <= 0.5 → Legitimate
    
    # RISK LEVELS
    RISK_LEVELS: dict = {
        "low": (0.0, 0.3),      # 0% - 30%
        "medium": (0.3, 0.6),    # 30% - 60%
        "high": (0.6, 0.85),     # 60% - 85%
        "critical": (0.85, 1.0)  # 85% - 100%
    }
    
    # FEATURE NAMES (sesuai training data)
    FEATURE_NAMES: List[str] = [
        'amount',
        'hour',
        'day_of_week',
        'merchant_category_encoded',
        'distance_from_home',
        'online_transaction'
    ]
    
    # MERCHANT CATEGORIES MAPPING
    MERCHANT_CATEGORIES: dict = {
        'grocery': 0,
        'retail': 1,
        'online': 2,
        'transfer': 3
    }
    
    # CORS SETTINGS (untuk frontend)
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",  # React default
        "http://localhost:8080",  # Vue default
        "http://localhost:4200",  # Angular default
    ]
    
    # LOGGING
    LOG_LEVEL: str = "INFO"
    
    class Config:
        # Load from .env file
        env_file = ".env"
        env_file_encoding = 'utf-8'
        case_sensitive = True


# CREATE GLOBAL SETTINGS INSTANCE
# ============================================================
settings = Settings()
# Single instance, dipakai di seluruh aplikasi
# Import dengan: from app.config import settings

# UTILITY FUNCTIONS
# ============================================================
def get_risk_level(probability: float) -> str:
    """
    Determine risk level based on fraud probability
    
    Args:
        probability (float): Fraud probability (0-1)
        
    Returns:
        str: Risk level (LOW, MEDIUM, HIGH, CRITICAL)
    """
    for level, (min_prob, max_prob) in settings.RISK_LEVELS.items():
        if min_prob <= probability < max_prob:
            return level.upper()
    
    return "CRITICAL"  # Default for probability >= 0.85


def encode_merchant_category(category: str) -> int:
    """
    Encode merchant category to numeric value
    
    Args:
        category (str): Category name
        
    Returns:
        int: Encoded value
        
    Raises:
        ValueError: If category not found
    """
    category_lower = category.lower()
    
    if category_lower not in settings.MERCHANT_CATEGORIES:
        raise ValueError(
            f"Invalid category. Must be one of: {list(settings.MERCHANT_CATEGORIES.keys())}"
        )
    
    return settings.MERCHANT_CATEGORIES[category_lower]


# VALIDATION
# ============================================================
def validate_paths():
    """
    Validate that all required model files exist
    
    Raises:
        FileNotFoundError: If any required file is missing
    """
    required_files = [
        settings.MODEL_PATH,
        settings.SCALER_PATH,
        settings.METADATA_PATH
    ]
    
    for filepath in required_files:
        if not os.path.exists(filepath):
            raise FileNotFoundError(
                f"Required file not found: {filepath}"
            )
    
    print("✅ All model files found")


# Run validation on import
try:
    validate_paths()
except FileNotFoundError as e:
    print(f"⚠️  Warning: {e}")