import os
import google.generativeai as genai
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

class ResultSummarizer:
    
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env file")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
    
    def generate_summary(self, user_question, sql_query, df):
        if df is None or len(df) == 0:
            return None
        
        if len(df) > 100:
            sample_df = df.head(10)
            data_preview = f"Showing first 10 of {len(df)} rows:\n{sample_df.to_string(index=False)}"
        else:
            data_preview = df.to_string(index=False)
        
        prompt = f"""
You are a business analyst explaining query results to a non-technical user.

USER QUESTION: "{user_question}"

SQL QUERY EXECUTED:
{sql_query}

RESULTS:
{data_preview}

Generate a concise 2-3 sentence summary that:
1. States what the query found (number of results)
2. Highlights the key insight or pattern
3. Provides business context if relevant

Be specific with numbers. Use clear, professional language. No jargon.

SUMMARY:
"""
        
        try:
            response = self.model.generate_content(prompt)
            summary = response.text.strip()
            return summary
        except Exception as e:
            return None