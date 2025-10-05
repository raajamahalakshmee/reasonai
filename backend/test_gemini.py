import os
import google.generativeai as genai
from dotenv import load_dotenv

def test_gemini_api():
    # Load environment variables from .env file in the same directory
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    load_dotenv(env_path)
    
    # Get API key from environment
    api_key = os.getenv('GEMINI_API_KEY')
    
    if not api_key:
        print("[ERROR] GEMINI_API_KEY not found in environment variables")
        print(f"Current working directory: {os.getcwd()}")
        print(f"Looking for .env file at: {env_path}")
        return False
    
    print(f"[KEY] Found GEMINI_API_KEY: {api_key[:5]}...{api_key[-5:]}")
    
    try:
        # Configure the Gemini API
        genai.configure(api_key=api_key)
        
        # List available models to debug
        print("\n[INFO] Listing available models...")
        try:
            models = genai.list_models()
            print("Available models:")
            for m in models:
                print(f"- {m.name} (supports generateContent: {m.supported_generation_methods}")
                
            # Try with the latest model
            print("\n[INFO] Trying with gemini-pro-latest model...")
            model = genai.GenerativeModel('gemini-pro-latest')
            response = model.generate_content("Say 'API is working' if you can read this.")
        except Exception as e:
            print(f"[ERROR] Error listing models: {str(e)}")
            raise
        
        print("[SUCCESS] Gemini API connection successful!")
        print("Response:", response.text)
        return True
        
    except Exception as e:
        print("[ERROR] Connecting to Gemini API:")
        print(str(e))
        return False

if __name__ == "__main__":
    test_gemini_api()
