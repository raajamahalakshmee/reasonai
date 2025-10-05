import os
from openai import OpenAI
from dotenv import load_dotenv

def test_openai_api():
    # Load environment variables from .env file in the same directory
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    load_dotenv(env_path)
    
    # Get API key from environment
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        print("[ERROR] OPENAI_API_KEY not found in environment variables")
        print(f"Current working directory: {os.getcwd()}")
        print(f"Looking for .env file at: {env_path}")
        return False
    
    if api_key == 'your_openai_api_key_here':
        print("[ERROR] Please replace 'your_openai_api_key_here' with your actual OpenAI API key")
        return False
    
    print(f"[KEY] Found OPENAI_API_KEY: {api_key[:8]}...{api_key[-4:]}")
    
    try:
        # Initialize OpenAI client
        client = OpenAI(api_key=api_key)
        
        print("\n[INFO] Testing OpenAI API connection...")
        
        # Test with a simple request
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": "Say 'API is working' if you can read this."}
            ],
            max_tokens=10
        )
        
        print("[SUCCESS] OpenAI API connection successful!")
        print("Response:", response.choices[0].message.content)
        return True
        
    except Exception as e:
        error_str = str(e)
        if "quota" in error_str.lower() or "429" in error_str:
            print("[WARNING] OpenAI API quota exceeded")
            print("The backend will run in demo mode with sample responses")
            print("To use full AI features, please check your OpenAI billing and usage")
            return "demo_mode"
        else:
            print("[ERROR] Connecting to OpenAI API:")
            print(error_str)
            return False

if __name__ == "__main__":
    test_openai_api()