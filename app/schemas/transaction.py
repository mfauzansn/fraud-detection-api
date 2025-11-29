"""
Pydantic Schemas for Transaction Data
File: app/schemas/transaction.py

Defines data models untuk API requests dan responses
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime


# REQUEST SCHEMAS
# ============================================================

class TransactionInput(BaseModel):
    """
    Schema untuk single transaction input
    
    Ini adalah data yang user kirim ke API
    Semua field akan di-validate otomatis
    """
    
    # TRANSACTION AMOUNT
    amount: float = Field(
        ...,  # Required
        gt=0,  # Must be > 0
        description="Transaction amount in Rupiah",
        example=1500000
    )
    
    # TIME INFORMATION
    hour: int = Field(
        ...,
        ge=0,    # >= 0
        le=23,   # <= 23
        description="Hour of transaction (0-23)",
        example=14
    )
    
    day_of_week: int = Field(
        ...,
        ge=0,    # Monday = 0
        le=6,    # Sunday = 6
        description="Day of week (0=Monday, 6=Sunday)",
        example=2
    )
    
    # MERCHANT INFO
    merchant_category: str = Field(
        ...,
        description="Merchant category",
        example="online"
    )
    
    # LOCATION
    distance_from_home: float = Field(
        ...,
        ge=0,
        description="Distance from user's home in km",
        example=15.5
    )
    
    # TRANSACTION TYPE
    online_transaction: bool = Field(
        ...,
        description="Whether transaction is online",
        example=True
    )
    
    # OPTIONAL METADATA
    transaction_id: Optional[str] = Field(
        None,
        description="Optional transaction ID for tracking",
        example="TXN12345"
    )
    
    # CUSTOM VALIDATOR: Merchant category
    @validator('merchant_category')
    def validate_merchant_category(cls, value):
        """Validate merchant category"""
        allowed = ['grocery', 'retail', 'online', 'transfer']
        
        if value.lower() not in allowed:
            raise ValueError(
                f"merchant_category must be one of: {allowed}"
            )
        
        return value.lower()
    
    # CUSTOM VALIDATOR: Suspicious patterns
    @validator('amount')
    def check_amount(cls, value):
        """Check for suspicious amount patterns"""
        # Just warning, tidak throw error
        if value > 10000000:  # > 10 million
            print(f"⚠️  Large amount detected: {value:,.0f}")
        
        if value % 1000000 == 0:  # Round million
            print(f"⚠️  Round number detected: {value:,.0f}")
        
        return value
    
    class Config:
        json_schema_extra = {
            "example": {
                "amount": 1500000,
                "hour": 14,
                "day_of_week": 2,
                "merchant_category": "online",
                "distance_from_home": 15.5,
                "online_transaction": True,
                "transaction_id": "TXN12345"
            }
        }


class BatchTransactionInput(BaseModel):
    """
    Schema untuk batch predictions
    
    Kirim multiple transactions sekaligus
    """
    transactions: List[TransactionInput] = Field(
        ...,
        description="List of transactions to predict",
        min_items=1,      # Minimal 1 transaction
        max_items=100     # Maksimal 100 transactions per batch
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "transactions": [
                    {
                        "amount": 50000,
                        "hour": 10,
                        "day_of_week": 2,
                        "merchant_category": "grocery",
                        "distance_from_home": 5.0,
                        "online_transaction": False
                    },
                    {
                        "amount": 5000000,
                        "hour": 2,
                        "day_of_week": 6,
                        "merchant_category": "online",
                        "distance_from_home": 500.0,
                        "online_transaction": True
                    }
                ]
            }
        }


# RESPONSE SCHEMAS
# ============================================================

class PredictionOutput(BaseModel):
    """
    Schema untuk prediction response
    
    Ini adalah data yang API return ke user
    """
    
    # PREDICTION RESULT
    is_fraud: bool = Field(
        ...,
        description="Whether transaction is predicted as fraud"
    )
    
    fraud_probability: float = Field(
        ...,
        ge=0,
        le=1,
        description="Probability of fraud (0-1)"
    )
    
    risk_level: str = Field(
        ...,
        description="Risk level: LOW, MEDIUM, HIGH, CRITICAL"
    )
    
    # METADATA
    transaction_id: Optional[str] = Field(
        None,
        description="Transaction ID if provided in request"
    )
    
    prediction_timestamp: datetime = Field(
        default_factory=datetime.now,
        description="When prediction was made"
    )
    
    processing_time_ms: float = Field(
        ...,
        description="Processing time in milliseconds"
    )
    
    # MODEL INFO (optional)
    model_version: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "is_fraud": True,
                "fraud_probability": 0.87,
                "risk_level": "HIGH",
                "transaction_id": "TXN12345",
                "prediction_timestamp": "2024-11-19T10:30:00",
                "processing_time_ms": 45.2,
                "model_version": "xgboost_v1.0"
            }
        }


class BatchPredictionOutput(BaseModel):
    """Schema untuk batch prediction response"""
    
    predictions: List[PredictionOutput] = Field(
        ...,
        description="List of predictions"
    )
    
    total_processed: int = Field(
        ...,
        description="Total transactions processed"
    )
    
    total_frauds_detected: int = Field(
        ...,
        description="Number of frauds detected"
    )
    
    batch_processing_time_ms: float = Field(
        ...,
        description="Total batch processing time"
    )


class ModelInfo(BaseModel):
    """Schema untuk model information"""
    
    model_name: str
    model_version: str
    model_type: str
    training_date: Optional[str]
    accuracy: Optional[float]
    precision: Optional[float]
    recall: Optional[float]
    f1_score: Optional[float]
    feature_count: int
    feature_names: List[str]


class HealthResponse(BaseModel):
    """Schema untuk health check"""
    
    status: str = Field(..., description="API status")
    timestamp: datetime = Field(default_factory=datetime.now)
    model_loaded: bool = Field(..., description="Whether ML model is loaded")
    version: str = Field(..., description="API version")