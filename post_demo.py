"""
Demo 2: POST Request dengan Pydantic Validation
File: post_demo.py
Tujuan: Memahami request body dan validation
"""

# IMPORTS
# ============================================================
from fastapi import FastAPI, HTTPException
# FastAPI: Main framework
# HTTPException: Untuk return error responses

from pydantic import BaseModel, Field, validator
# BaseModel: Base class untuk data models
# Field: Untuk tambah validasi & metadata
# validator: Untuk custom validation rules

from typing import Optional
# Optional: Untuk field yang boleh kosong (nullable)

from datetime import datetime
# Untuk handle timestamps

# CREATE APP
# ============================================================
app = FastAPI(
    title="POST Request Demo",
    description="Belajar handle POST requests dengan validation",
    version="1.0.0"
)

# DATA MODEL 1: SIMPLE USER
# ============================================================
class User(BaseModel):
    """
    Model untuk user data
    
    BaseModel = Parent class dari Pydantic
    Semua field akan otomatis di-validate
    """
    
    # FIELD DEFINITIONS
    name: str
    # name HARUS string
    # Required field (tidak ada default value)
    
    email: str
    # email HARUS string
    # Required field
    
    age: int
    # age HARUS integer
    # Required field
    
    # EXAMPLE untuk documentation
    class Config:
        json_schema_extra = {
            "example": {
                "name": "John Doe",
                "email": "john@example.com",
                "age": 25
            }
        }
        # Example ini akan muncul di Swagger UI


# ENDPOINT: CREATE USER
# ============================================================
@app.post("/users")
def create_user(user: User):
    """
    Create new user
    
    Args:
        user (User): User object dari request body
                     FastAPI otomatis parse JSON → User object
                     
    Returns:
        dict: Success message dengan user data
        
    Validation otomatis:
    - name harus ada & harus string
    - email harus ada & harus string  
    - age harus ada & harus integer
    
    Kalau tidak sesuai → 422 Unprocessable Entity
    """
    
    # user sudah validated!
    # Tidak perlu manual checking
    
    return {
        "message": "User created successfully!",
        "user": user,
        # Pydantic auto-convert ke dict untuk JSON response
        "processed_at": datetime.now().isoformat()
    }


# DATA MODEL 2: TRANSACTION WITH VALIDATION
# ============================================================
class Transaction(BaseModel):
    """
    Transaction model dengan advanced validation
    """
    
    # AMOUNT dengan Field validation
    amount: float = Field(
        ...,  # ... = Required (sama seperti tidak kasih default)
        gt=0,  # Greater than 0
        description="Transaction amount in Rupiah",
        example=1500000
    )
    # Validasi:
    # - Must be float
    # - Must be > 0
    # - Automatic error jika negative atau 0
    
    # DESCRIPTION dengan constraints
    description: str = Field(
        ...,
        min_length=3,  # Minimal 3 characters
        max_length=100,  # Maksimal 100 characters
        description="Transaction description"
    )
    
    # CATEGORY dengan allowed values
    category: str = Field(
        ...,
        description="Transaction category",
        example="online"
    )
    
    # OPTIONAL FIELD
    transaction_id: Optional[str] = None
    # Optional = boleh None/null
    # Default = None jika tidak dikasih
    
    # CUSTOM VALIDATOR untuk category
    @validator('category')
    def validate_category(cls, value):
        """
        Custom validation untuk category
        
        Args:
            cls: Class reference
            value: Nilai category yang di-input
            
        Returns:
            str: Validated value
            
        Raises:
            ValueError: Jika category tidak valid
        """
        allowed_categories = ['online', 'retail', 'grocery', 'transfer']
        
        if value.lower() not in allowed_categories:
            raise ValueError(
                f"Category must be one of: {allowed_categories}"
            )
        
        return value.lower()  # Convert ke lowercase
    
    # CUSTOM VALIDATOR untuk amount (round numbers)
    @validator('amount')
    def check_round_number(cls, value):
        """
        Warning jika amount adalah round number
        (Round numbers sering suspicious di fraud detection)
        """
        if value % 1000000 == 0:  # Multiple of 1 million
            print(f"⚠️  Warning: Round number detected: {value}")
            # Tidak throw error, just warning
        
        return value
    
    # CONFIGURATION
    class Config:
        json_schema_extra = {
            "example": {
                "amount": 1500000,
                "description": "Payment to merchant ABC",
                "category": "online",
                "transaction_id": "TXN12345"
            }
        }


# ENDPOINT: CREATE TRANSACTION
# ============================================================
@app.post("/transactions")
def create_transaction(transaction: Transaction):
    """
    Create transaction dengan comprehensive validation
    
    Automatic validation:
    1. Type checking (float, str, etc)
    2. Field validation (gt, min_length, etc)
    3. Custom validation (category, round number)
    4. Required fields
    
    Returns 422 jika validation gagal dengan detail error
    """
    
    return {
        "status": "success",
        "message": "Transaction created",
        "transaction": transaction,
        "validated_at": datetime.now().isoformat()
    }


# DATA MODEL 3: NESTED MODELS
# ============================================================
class Address(BaseModel):
    """Model untuk address"""
    street: str
    city: str
    postal_code: str
    country: str = "Indonesia"  # Default value

class Customer(BaseModel):
    """Customer dengan nested address"""
    name: str
    email: str
    address: Address  # Nested model!
    # address harus berisi object yang match Address model

@app.post("/customers")
def create_customer(customer: Customer):
    """
    Endpoint dengan nested model
    
    Request body:
    {
        "name": "John",
        "email": "john@email.com",
        "address": {
            "street": "Jl. Sudirman No. 1",
            "city": "Jakarta",
            "postal_code": "12345",
            "country": "Indonesia"
        }
    }
    """
    return {
        "status": "success",
        "customer": customer
    }


# ERROR HANDLING EXAMPLE
# ============================================================
@app.get("/items/{item_id}")
def get_item(item_id: int):
    """
    Example dengan error handling
    """
    
    # Dummy database
    database = {
        1: {"name": "Item 1"},
        2: {"name": "Item 2"}
    }
    
    # Check if item exists
    if item_id not in database:
        # Raise HTTP exception
        raise HTTPException(
            status_code=404,  # Not Found
            detail=f"Item with ID {item_id} not found"
        )
    
    return database[item_id]