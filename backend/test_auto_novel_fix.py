#!/usr/bin/env python3
"""
Test script to verify the auto-novel endpoint fix
"""
import requests
import json

def test_auto_novel_endpoint():
    """Test the auto-novel endpoint with JSON body"""
    url = "http://localhost:8000/api/v1/tasks/auto-novel"
    
    # Test data
    test_data = {
        "idea": "测试小说想法：一个关于时间旅行的科幻故事",
        "target_chapters": 10,
        "auto_create_content": True
    }
    
    try:
        print("Testing auto-novel endpoint...")
        print(f"URL: {url}")
        print(f"Data: {json.dumps(test_data, ensure_ascii=False, indent=2)}")
        
        response = requests.post(
            url,
            headers={"Content-Type": "application/json"},
            json=test_data,
            timeout=10
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Success! Response:")
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print("❌ Error! Response:")
            try:
                error_data = response.json()
                print(json.dumps(error_data, ensure_ascii=False, indent=2))
            except:
                print(f"Raw response: {response.text}")
                
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure the backend server is running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    test_auto_novel_endpoint()