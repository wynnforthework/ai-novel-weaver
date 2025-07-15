#!/usr/bin/env python3
"""
Simple API test
"""

import requests
import json

def test_api_endpoints():
    """Test API endpoints"""
    base_url = "http://localhost:8000"
    
    endpoints = [
        "/api/v1/pipeline/novels/1/pipeline/status",
        "/api/v1/pipeline/novels/1/quality", 
        "/api/v1/pipeline/agents"
    ]
    
    for endpoint in endpoints:
        url = base_url + endpoint
        try:
            print(f"Testing {url}...")
            response = requests.get(url, timeout=10)
            print(f"  Status: {response.status_code}")
            if response.status_code == 200:
                print("  ✓ Success")
            else:
                print(f"  ✗ Error: {response.text}")
        except Exception as e:
            print(f"  ✗ Exception: {e}")
        print()

if __name__ == "__main__":
    test_api_endpoints() 