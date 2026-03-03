
import sys
import os
sys.path.append(os.getcwd())
try:
    from app.main import app
    print("app.main imported successfully")
except Exception as e:
    import traceback
    print("Failed to import app.main:")
    traceback.print_exc()
