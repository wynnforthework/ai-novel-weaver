#!/usr/bin/env python3
"""
Simple test script to verify pipeline API functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.api.v1.pipeline import router
from app.db.session import SessionLocal
from app.crud import novel as novel_crud

def test_basic_imports():
    """Test if basic imports work"""
    try:
        print("Testing basic imports...")
        from app.agents.orchestrator import PipelineOrchestrator
        from app.services.llm_service import LLMService
        print("✓ Basic imports successful")
        return True
    except Exception as e:
        print(f"✗ Import error: {e}")
        return False

def test_database_connection():
    """Test if database connection works"""
    try:
        print("Testing database connection...")
        db = SessionLocal()
        novels = novel_crud.get_novels(db, skip=0, limit=1)
        db.close()
        print(f"✓ Database connection successful, found {len(novels)} novels")
        return True
    except Exception as e:
        print(f"✗ Database error: {e}")
        return False

def test_orchestrator_creation():
    """Test if PipelineOrchestrator can be created"""
    try:
        print("Testing PipelineOrchestrator creation...")
        from app.agents.orchestrator import PipelineOrchestrator
        from app.services.llm_service import LLMService
        
        llm_service = LLMService()
        orchestrator = PipelineOrchestrator(1, llm_service)
        status = orchestrator.get_pipeline_status()
        print(f"✓ PipelineOrchestrator created successfully")
        print(f"  Status: {status}")
        return True
    except Exception as e:
        print(f"✗ PipelineOrchestrator error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    print("=== Pipeline API Test ===")
    
    tests = [
        test_basic_imports,
        test_database_connection,
        test_orchestrator_creation
    ]
    
    passed = 0
    for test in tests:
        if test():
            passed += 1
        print()
    
    print(f"=== Test Results: {passed}/{len(tests)} passed ===")
    
    if passed == len(tests):
        print("All tests passed! Pipeline API should work correctly.")
    else:
        print("Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    main() 