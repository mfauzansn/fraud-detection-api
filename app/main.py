"""
Main FastAPI Application
File: app/main.py

Entry point untuk fraud detection API
Defines all API endpoints
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

import time
from datetime import datetime

# IMPORT OUR MODULES
from app.config import settings
from app.schemas.transaction import (
    TransactionInput,
    BatchTransactionInput,
    PredictionOutput,
    BatchPredictionOutput,
    ModelInfo,
    HealthResponse
)
from app.services.predictor import get_predictor


# CREATE FASTAPI APPLICATION
# ============================================================
app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    docs_url="/docs",      # Swagger UI
    redoc_url="/redoc",    # ReDoc
    openapi_url="/openapi.json"  # OpenAPI schema
)


# ADD CORS MIDDLEWARE
# ============================================================
# CORS = Cross-Origin Resource Sharing
# Allows frontend (React/Vue/Angular) to call our API

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    # Allow these origins to call API
    allow_credentials=True,
    # Allow cookies
    allow_methods=["*"],
    # Allow all HTTP methods (GET, POST, etc)
    allow_headers=["*"],
    # Allow all headers
)


# STARTUP EVENT
# ============================================================
@app.on_event("startup")
async def startup_event():
    """
    Run when application starts
    
    Good place to:
    - Load ML models
    - Connect to database
    - Initialize caches
    - Run health checks
    """
    print("=" * 60)
    print(f"🚀 Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    print("=" * 60)
    
    # Load predictor (this will load model & scaler)
    try:
        get_predictor()
        print("✅ Predictor ready")
    except Exception as e:
        print(f"❌ Failed to initialize predictor: {e}")
        # Could raise error to prevent app from starting
        # raise e
    
    print("=" * 60)
    print("📚 API Documentation:")
    print("   Swagger UI: http://localhost:8000/docs")
    print("   ReDoc:      http://localhost:8000/redoc")
    print("=" * 60)


# SHUTDOWN EVENT
# ============================================================
@app.on_event("shutdown")
async def shutdown_event():
    """Run when application shuts down"""
    print("\n" + "=" * 60)
    print("🛑 Shutting down application...")
    print("=" * 60)


# ENDPOINT 1: HEALTH CHECK
# ============================================================
@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["System"],
    summary="Health Check",
    description="Check if API is running and model is loaded"
)
async def health_check():
    """
    Health check endpoint
    
    Returns:
        HealthResponse: API health status
        
    Usage:
        GET /health
        
    Response:
        {
            "status": "healthy",
            "timestamp": "2024-11-19T10:30:00",
            "model_loaded": true,
            "version": "1.0.0"
        }
    """
    
    # Check if predictor is loaded
    try:
        predictor = get_predictor()
        model_loaded = True
    except:
        model_loaded = False
    
    return HealthResponse(
        status="healthy" if model_loaded else "unhealthy",
        model_loaded=model_loaded,
        version=settings.APP_VERSION
    )


# ENDPOINT 2: MODEL INFO
# ============================================================
@app.get(
    f"{settings.API_V1_PREFIX}/model/info",
    response_model=ModelInfo,
    tags=["Model"],
    summary="Get Model Information",
    description="Retrieve ML model metadata and performance metrics"
)
async def get_model_info():
    """
    Get model information
    
    Returns:
        ModelInfo: Model metadata
        
    Usage:
        GET /api/v1/model/info
        
    Response:
        {
            "model_name": "Fraud Detection Model",
            "model_version": "1.0.0",
            "model_type": "xgboost",
            "accuracy": 0.88,
            "feature_names": [...]
        }
    """
    
    try:
        predictor = get_predictor()
        model_info = predictor.get_model_info()
        return model_info
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving model info: {str(e)}"
        )


# ENDPOINT 3: SINGLE PREDICTION
# ============================================================
@app.post(
    f"{settings.API_V1_PREFIX}/predict",
    response_model=PredictionOutput,
    tags=["Prediction"],
    summary="Predict Single Transaction",
    description="Predict whether a transaction is fraudulent",
    status_code=status.HTTP_200_OK
)
async def predict_transaction(transaction: TransactionInput):
    """
    Predict single transaction
    
    Args:
        transaction (TransactionInput): Transaction data
        
    Returns:
        PredictionOutput: Prediction result
        
    Raises:
        HTTPException: If prediction fails
        
    Usage:
        POST /api/v1/predict
        Body: {
            "amount": 1500000,
            "hour": 14,
            "day_of_week": 2,
            "merchant_category": "online",
            "distance_from_home": 15.5,
            "online_transaction": true
        }
        
    Response:
        {
            "is_fraud": true,
            "fraud_probability": 0.87,
            "risk_level": "HIGH",
            "processing_time_ms": 45.2
        }
    """
    
    try:
        # Get predictor
        predictor = get_predictor()
        
        # Make prediction
        result = predictor.predict_single(transaction)
        
        return result
        
    except ValueError as e:
        # Validation error (e.g., invalid category)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
        
    except Exception as e:
        # Unexpected error
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


# ENDPOINT 4: BATCH PREDICTION
# ============================================================
@app.post(
    f"{settings.API_V1_PREFIX}/predict/batch",
    response_model=BatchPredictionOutput,
    tags=["Prediction"],
    summary="Predict Batch Transactions",
    description="Predict multiple transactions at once (max 100)",
    status_code=status.HTTP_200_OK
)
async def predict_batch(batch: BatchTransactionInput):
    """
    Predict multiple transactions
    
    Args:
        batch (BatchTransactionInput): Batch of transactions
        
    Returns:
        BatchPredictionOutput: Batch prediction results
        
    Usage:
        POST /api/v1/predict/batch
        Body: {
            "transactions": [
                {...transaction 1...},
                {...transaction 2...},
                {...transaction 3...}
            ]
        }
        
    Response:
        {
            "predictions": [...],
            "total_processed": 3,
            "total_frauds_detected": 1,
            "batch_processing_time_ms": 135.5
        }
    """
    
    try:
        # Get predictor
        predictor = get_predictor()
        
        # Make batch prediction
        result = predictor.predict_batch(batch.transactions)
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch prediction failed: {str(e)}"
        )


# ENDPOINT 5: ROOT
# ============================================================
@app.get(
    "/",
    tags=["System"],
    summary="API Root",
    description="Welcome message and API information"
)
async def root():
    """
    Root endpoint
    
    Returns basic API information
    """
    return {
        "message": f"Welcome to {settings.APP_NAME}!",
        "version": settings.APP_VERSION,
        "documentation": "/docs",
        "endpoints": {
            "health": "/health",
            "model_info": f"{settings.API_V1_PREFIX}/model/info",
            "predict": f"{settings.API_V1_PREFIX}/predict",
            "batch_predict": f"{settings.API_V1_PREFIX}/predict/batch"
        }
    }


# CUSTOM ERROR HANDLERS
# ============================================================
@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Handle 404 errors"""
    return JSONResponse(
        status_code=404,
        content={
            "error": "Not Found",
            "message": "The requested endpoint does not exist",
            "path": str(request.url),
            "suggestion": "Visit /docs for API documentation"
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Handle 500 errors"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred",
            "suggestion": "Please try again or contact support"
        }
    )


# FOR DEVELOPMENT
# ============================================================
if __name__ == "__main__":
    import uvicorn
    
    # Run server
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,      # Auto-reload on code changes
        log_level="info"
    )