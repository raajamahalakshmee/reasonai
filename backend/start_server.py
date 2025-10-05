#!/usr/bin/env python3
"""
Simple script to start the Reasona backend server
"""
import os
import sys
import subprocess
from pathlib import Path

def check_requirements():
    """Check if required packages are installed"""
    try:
        import fastapi
        import uvicorn
        import openai
        print("✓ All required packages are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing required package: {e}")
        print("Please install requirements: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists and has OpenAI API key"""
    env_path = Path(__file__).parent / '.env'
    
    if not env_path.exists():
        print("✗ .env file not found")
        print("Please create .env file with your OPENAI_API_KEY")
        return False
    
    with open(env_path, 'r') as f:
        content = f.read()
        
    if 'OPENAI_API_KEY=' not in content:
        print("✗ OPENAI_API_KEY not found in .env file")
        return False
    
    if 'your_openai_api_key_here' in content:
        print("✗ Please replace 'your_openai_api_key_here' with your actual OpenAI API key")
        return False
    
    print("✓ .env file configured")
    return True

def start_server():
    """Start the FastAPI server"""
    print("Starting Reasona Backend Server...")
    print("Server will be available at: http://localhost:8000")
    print("API documentation at: http://localhost:8000/docs")
    print("Press Ctrl+C to stop the server")
    
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "app:app", 
            "--host", "0.0.0.0", 
            "--port", "8000", 
            "--reload"
        ], cwd=Path(__file__).parent)
    except KeyboardInterrupt:
        print("\nServer stopped")

def main():
    print("Reasona Backend Startup Check")
    print("=" * 30)
    
    if not check_requirements():
        return
    
    if not check_env_file():
        return
    
    print("\n✓ All checks passed!")
    print("=" * 30)
    
    start_server()

if __name__ == "__main__":
    main()