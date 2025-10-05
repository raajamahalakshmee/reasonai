import os
import google.generativeai as genai
from dotenv import load_dotenv

def test_gemini_api():
    # Load environment variables
    load_dotenv()
    
    # Get API key from environment
    api_key = os.getenv('GEMINI_API_KEY')
    
    if not api_key:
        print("Error: GEMINI_API_KEY not found in environment variables")
        return False
    
    try:
        # Configure the Gemini API
        genai.configure(api_key=api_key)
        
        # Create a simple text generation request
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content("Say 'API is working' if you can read this.")
        
        print("✅ Gemini API connection successful!")
        print("Response:", response.text)
        return True
        
    except Exception as e:
        print("❌ Error connecting to Gemini API:")
        print(str(e))
        return False

if __name__ == "__main__":
    test_gemini_api()
