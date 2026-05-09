import os
import google.generativeai as genai
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

class SQLGeneratorDynamic:
    
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env file")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
    
    def build_schema_context(self, table_info):
        context = "You are a SQL expert. Generate SQLite queries based on user questions.\n\n"
        context += "DATABASE SCHEMA:\n\n"
        
        for table_name, info in table_info.items():
            context += f"Table: {table_name}\n"
            for col_name, col_type in info['schema'].items():
                context += f"- {col_name} ({col_type})\n"
            context += f"Total rows: {info['row_count']}\n\n"
        
        context += """
IMPORTANT RULES:
1. Generate ONLY the SQL query, no explanations
2. Use SQLite syntax (strftime for dates, not DATE_FORMAT)
3. Always use table aliases for clarity
4. For "last month", use: strftime('%Y-%m', date_column) = strftime('%Y-%m', 'now', '-1 month')
5. For "top N", use ORDER BY DESC LIMIT N
6. Join tables when needed
7. Use DISTINCT when counting unique items
8. Format dates as YYYY-MM-DD
9. Return ONLY valid SELECT statements
10. Table names with underscores should be used exactly as shown

Now generate SQL for the following question:
"""
        
        return context
    
    def generate_sql(self, user_question, table_info):
        try:
            schema_context = self.build_schema_context(table_info)
            prompt = schema_context + f"\n\nUser: \"{user_question}\"\nSQL:"
            
            response = self.model.generate_content(prompt)
            sql_query = response.text.strip()
            
            sql_query = sql_query.replace('```sql', '').replace('```', '').strip()
            
            if sql_query.startswith('SQL:'):
                sql_query = sql_query[4:].strip()
            
            lines = sql_query.split('\n')
            for i, line in enumerate(lines):
                if line.strip().upper().startswith('SELECT'):
                    sql_query = '\n'.join(lines[i:])
                    break
            
            sql_query = sql_query.strip()
            if sql_query.endswith(';'):
                sql_query = sql_query[:-1].strip()
            
            return sql_query
            
        except Exception as e:
            return f"ERROR: {str(e)}"