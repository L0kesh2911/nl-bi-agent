import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')

if not api_key:
    print("ERROR: GEMINI_API_KEY not found in .env file")
    exit()

print(f"API Key found (first 10 chars): {api_key[:10]}...")
print("=" * 60)

genai.configure(api_key=api_key)

print("\nListing all available models...\n")

try:
    models = genai.list_models()
    
    print("Available models:")
    print("=" * 60)
    
    for model in models:
        print(f"\nModel: {model.name}")
        print(f"  Display name: {model.display_name}")
        print(f"  Supported methods: {model.supported_generation_methods}")
    
    print("\n" + "=" * 60)
    print("\nModels that support 'generateContent':")
    print("=" * 60)
    
    for model in models:
        if 'generateContent' in model.supported_generation_methods:
            print(f"✓ {model.name}")
    
except Exception as e:
    print(f"ERROR: {str(e)}")
    print("\nThis might mean:")
    print("1. Your API key is invalid")
    print("2. Your API key doesn't have the right permissions")
    print("3. You need to enable the Gemini API in Google Cloud Console")
