#!/usr/bin/env python3
"""
Simple test to check model imports
"""
import sys
import os

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

def test_imports():
    """Test importing models step by step"""
    try:
        print("Testing imports step by step...")
        
        # Test 1: Import session
        print("1. Importing session...")
        from app.db.session import Base
        print("   ✅ Session imported")
        
        # Test 2: Import memory models
        print("2. Importing memory models...")
        from app.db.models.memory import NovelMemory
        print("   ✅ Memory models imported")
        
        # Test 3: Import novel models
        print("3. Importing novel models...")
        from app.models.novel import Novel
        print("   ✅ Novel models imported")
        
        # Test 4: Import task models
        print("4. Importing task models...")
        from app.db.models.task import Task
        print("   ✅ Task models imported")
        
        print("\n🎉 All imports successful!")
        return True
        
    except Exception as e:
        print(f"\n❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_imports()
    if not success:
        sys.exit(1) 