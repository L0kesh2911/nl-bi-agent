import os
import google.generativeai as genai
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

class SQLGenerator:
    
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env file")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
        self.schema_context = """
You are a SQL expert. Generate SQLite queries based on user questions.

DATABASE SCHEMA:

Table: customers
- customer_id (INTEGER, PRIMARY KEY)
- customer_name (TEXT)
- email (TEXT)
- segment (TEXT): 'Enterprise', 'SMB', or 'Individual'
- signup_date (DATE)
- country (TEXT)
- city (TEXT)
- status (TEXT): 'Active' or 'Churned'
- lifetime_value (REAL)

Table: products
- product_id (INTEGER, PRIMARY KEY)
- product_name (TEXT)
- category (TEXT): 'Electronics', 'Clothing', 'Home', 'Sports', 'Books'
- price (REAL)
- cost (REAL)
- stock_quantity (INTEGER)
- supplier (TEXT)

Table: orders
- order_id (INTEGER, PRIMARY KEY)
- customer_id (INTEGER, FOREIGN KEY)
- order_date (DATE)
- total_amount (REAL)
- status (TEXT): 'Completed', 'Pending', 'Cancelled', 'Refunded'
- payment_method (TEXT): 'Credit Card', 'PayPal', 'Bank Transfer', 'Crypto'
- shipping_country (TEXT)

Table: order_items
- item_id (INTEGER, PRIMARY KEY)
- order_id (INTEGER, FOREIGN KEY)
- product_id (INTEGER, FOREIGN KEY)
- quantity (INTEGER)
- unit_price (REAL)
- discount (REAL): 0 to 1 (e.g., 0.1 = 10% discount)

IMPORTANT RULES:
1. Generate ONLY the SQL query, no explanations
2. Use SQLite syntax (strftime for dates, not DATE_FORMAT)
3. Always use table aliases for clarity
4. For "last month", use: strftime('%Y-%m', order_date) = strftime('%Y-%m', 'now', '-1 month')
5. For "top N", use ORDER BY DESC LIMIT N
6. For revenue calculations, filter by status = 'Completed'
7. Join tables when needed (e.g., customer names with orders)
8. Use DISTINCT when counting unique items
9. Format dates as YYYY-MM-DD
10. Return ONLY valid SELECT statements

EXAMPLES:

User: "What were our top 5 products last month?"
SQL: SELECT p.product_name, SUM(oi.quantity) as total_sold FROM order_items oi JOIN products p ON oi.product_id = p.product_id JOIN orders o ON oi.order_id = o.order_id WHERE strftime('%Y-%m', o.order_date) = strftime('%Y-%m', 'now', '-1 month') AND o.status = 'Completed' GROUP BY p.product_id ORDER BY total_sold DESC LIMIT 5

User: "Show me revenue by country"
SQL: SELECT shipping_country, SUM(total_amount) as revenue FROM orders WHERE status = 'Completed' GROUP BY shipping_country ORDER BY revenue DESC

User: "Which customers haven't ordered in 90 days?"
SQL: SELECT c.customer_id, c.customer_name, c.email, MAX(o.order_date) as last_order FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id GROUP BY c.customer_id HAVING last_order < date('now', '-90 days') OR last_order IS NULL

Now generate SQL for the following question:
"""
    
    def generate_sql(self, user_question):
        try:
            prompt = self.schema_context + f"\n\nUser: \"{user_question}\"\nSQL:"
            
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
    
    def generate_with_context(self, user_question, previous_query=None, previous_result=None):
        context = self.schema_context
        
        if previous_query and previous_result:
            context += f"\n\nPREVIOUS CONTEXT:\nQuestion: {user_question}\nSQL: {previous_query}\n"
        
        context += f"\n\nUser: \"{user_question}\"\nSQL:"
        
        try:
            response = self.model.generate_content(context)
            sql_query = response.text.strip()
            sql_query = sql_query.replace('```sql', '').replace('```', '').strip()
            
            if sql_query.startswith('SQL:'):
                sql_query = sql_query[4:].strip()
            
            return sql_query
            
        except Exception as e:
            return f"ERROR: {str(e)}"