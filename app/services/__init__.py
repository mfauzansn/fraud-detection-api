"""
Service modules
"""
from app.services.predictor import FraudPredictor, get_predictor

__all__ = ["FraudPredictor", "get_predictor"]