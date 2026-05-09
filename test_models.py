import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')
genai.configure(api_key=api_key)

models_to_test = [
    'gemini-1.5-flash',
    'gemini-1.5-flash-8b',
    'gemini-1.5-pro',
    'gemini-pro',
    'gemini-2.0-flash-exp'
]

print("Testing which models work with your API key...")
print("=" * 60)

for model_name in models_to_test:
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Say 'hello'")
        print(f"✓ {model_name} - WORKS")
    except Exception as e:
        print(f"✗ {model_name} - FAILED: {str(e)[:50]}...")

print("=" * 60)
print("\nUse the first model that works in your sql_generator.py")
