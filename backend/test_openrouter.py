import os
import requests
from dotenv import load_dotenv

def test_openrouter_api():
    # Load environment variables
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    load_dotenv(env_path)
    
    api_key = os.getenv('OPENROUTER_API_KEY')
    
    if not api_key:
        print("[ERROR] OPENROUTER_API_KEY not found")
        return False
    
    print(f"[KEY] Found API key: {api_key[:10]}...")
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "openai/gpt-3.5-turbo",
        "messages": [{"role": "user", "content": "Say 'API working' if you can read this"}],
        "max_tokens": 10
    }
    
    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=10
        )
        
        print(f"[STATUS] Response code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("[SUCCESS] OpenRouter API working!")
            if result.get('choices'):
                print(f"Response: {result['choices'][0]['message']['content']}")
            return True
        else:
            print(f"[ERROR] API error: {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Connection failed: {str(e)}")
        return False

if __name__ == "__main__":
    test_openrouter_api()