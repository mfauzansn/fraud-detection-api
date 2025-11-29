import os

def check_null_bytes(directory):
    """Check all Python files for null bytes"""
    
    for root, dirs, files in os.walk(directory):
        # Skip venv folder
        if 'venv' in root or '__pycache__' in root:
            continue
            
        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(root, file)
                
                try:
                    with open(filepath, 'rb') as f:
                        content = f.read()
                        
                    if b'\x00' in content:
                        print(f"❌ NULL BYTES FOUND: {filepath}")
                        print(f"   Content preview: {repr(content[:50])}")
                    else:
                        print(f"✅ OK: {filepath}")
                        
                except Exception as e:
                    print(f"⚠️  Error reading {filepath}: {e}")

if __name__ == "__main__":
    check_null_bytes("app")
    check_null_bytes("tests")