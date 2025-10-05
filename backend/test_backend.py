import requests
import json

def test_backend():
    base_url = "http://localhost:8000"
    
    print("Testing Reasona Backend...")
    print("=" * 30)
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Health Check: {data.get('status', 'unknown')}")
            if data.get('mode') == 'demo':
                print("  Running in demo mode (OpenAI quota exceeded)")
        else:
            print(f"✗ Health Check Failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("✗ Server not running. Start with: uvicorn app:app --reload")
        return
    
    # Test simplify endpoint
    try:
        test_data = {
            "text": "The utilization of sophisticated methodologies facilitates comprehensive understanding.",
            "simplificationLevel": "moderate",
            "tone": "friendly",
            "outputFormat": "simplified"
        }
        
        response = requests.post(f"{base_url}/simplify", json=test_data)
        if response.status_code == 200:
            result = response.json()
            print("✓ Simplify Endpoint Working")
            print(f"  Mode: {result.get('result', {}).get('mode', 'unknown')}")
        else:
            print(f"✗ Simplify Failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Simplify Error: {e}")
    
    print("\nBackend is ready for use!")

if __name__ == "__main__":
    test_backend()