#!/usr/bin/env python3
"""
Test script to check if all models can be imported without errors
"""
import sys
import os

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

def test_model_imports():
    """Test importing all models"""
    try:
        print("Testing model imports...")
        
        # Test importing novel models
        print("1. Importing novel models...")
        from app.db.models import novel as novel_model
        print("   ✅ Novel models imported successfully")
        
        # Test importing memory models
        print("2. Importing memory models...")
        from app.db.models import memory as memory_model
        print("   ✅ Memory models imported successfully")
        
        # Test importing task models
        print("3. Importing task models...")
        from app.db.models import task as task_model
        print("   ✅ Task models imported successfully")
        
        # Test importing inspiration models
        print("4. Importing inspiration models...")
        from app.db.models import inspiration as inspiration_model
        print("   ✅ Inspiration models imported successfully")
        
        # Test importing all models together
        print("5. Testing all models together...")
        from app.db.session import engine
        
        # Try to create all tables
        print("   Creating tables...")
        novel_model.Base.metadata.create_all(bind=engine)
        memory_model.Base.metadata.create_all(bind=engine)
        task_model.Base.metadata.create_all(bind=engine)
        inspiration_model.Base.metadata.create_all(bind=engine)
        print("   ✅ All tables created successfully")
        
        print("\n🎉 All model imports successful!")
        return True
        
    except Exception as e:
        print(f"\n❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_model_imports()
    if success:
        print("\n✅ Model import test passed!")
    else:
        print("\n❌ Model import test failed!")
        sys.exit(1) 