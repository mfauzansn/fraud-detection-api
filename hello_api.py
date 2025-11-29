"""
Demo 1: Hello World API
File: hello_api.py
Tujuan: Memahami dasar-dasar FastAPI
"""

# IMPORT SECTION
# ============================================================
from fastapi import FastAPI
# Import FastAPI class - ini adalah core dari framework
# Fungsi: Untuk membuat aplikasi API

# CREATE APPLICATION
# ============================================================
app = FastAPI(title="My First API")
# Membuat instance FastAPI application
# Parameter 'title' akan muncul di documentation
# 'app' ini adalah aplikasi kita - semua routes akan ditambahkan ke sini

# ENDPOINT 1: ROOT ENDPOINT
# ============================================================
@app.get("/")
# Decorator: Mendefinisikan HTTP method (GET) dan path ("/")
# "/" = root URL, contoh: http://localhost:8000/
# @app.get artinya: ketika ada GET request ke "/", jalankan function di bawah

def read_root():
    """
    Function yang akan dipanggil ketika user akses "/"
    
    Returns:
        dict: Response dalam format JSON
    """
    return {"message": "Hello, World!"}
    # FastAPI otomatis convert dict Python → JSON
    # Response: {"message": "Hello, World!"}


# ENDPOINT 2: PATH PARAMETER
# ============================================================
@app.get("/hello/{name}")
# {name} = path parameter (variable di URL)
# Contoh: /hello/John → name = "John"
#         /hello/Alice → name = "Alice"

def say_hello(name: str):
    # Parameter 'name' diambil dari URL
    # Type hint 'str' = FastAPI validate bahwa name adalah string
    """
    Endpoint dengan path parameter
    
    Args:
        name (str): Nama dari URL path
        
    Returns:
        dict: Greeting message
        
    Example:
        GET /hello/John → {"message": "Hello, John!"}
    """
    return {"message": f"Hello, {name}!"}
    # f-string untuk insert variable ke string
    # Jika name="John", response: {"message": "Hello, John!"}


# ENDPOINT 3: QUERY PARAMETERS
# ============================================================
@app.get("/greet")
# Tanpa {parameter} di path = query parameters
# Query parameters ada di URL setelah '?'
# Contoh: /greet?name=John&age=25

def greet(name: str = "Guest", age: int = 0):
    # Default values: name="Guest", age=0
    # Jika tidak dikasih, akan pakai default
    # Type hints: name harus string, age harus integer
    """
    Endpoint dengan query parameters
    
    Args:
        name (str): Nama user (default: "Guest")
        age (int): Umur user (default: 0)
        
    Returns:
        dict: Greeting dengan info umur
        
    Examples:
        GET /greet → name="Guest", age=0
        GET /greet?name=John → name="John", age=0
        GET /greet?name=John&age=25 → name="John", age=25
    """
    return {
        "greeting": f"Hello, {name}!",
        "age": age,
        "message": f"You are {age} years old"
    }
    # Return dict dengan multiple keys
    # FastAPI convert ke JSON:
    # {
    #   "greeting": "Hello, John!",
    #   "age": 25,
    #   "message": "You are 25 years old"
    # }