import re

class QueryValidator:
    
    DANGEROUS_KEYWORDS = [
        'DROP', 'DELETE', 'TRUNCATE', 'ALTER', 'CREATE', 
        'INSERT', 'UPDATE', 'REPLACE', 'EXEC', 'EXECUTE',
        'GRANT', 'REVOKE', 'PRAGMA'
    ]
    
    ALLOWED_KEYWORDS = [
        'SELECT', 'FROM', 'WHERE', 'JOIN', 'LEFT', 'RIGHT',
        'INNER', 'OUTER', 'ON', 'GROUP BY', 'ORDER BY',
        'HAVING', 'LIMIT', 'OFFSET', 'AS', 'DISTINCT',
        'COUNT', 'SUM', 'AVG', 'MIN', 'MAX', 'AND', 'OR',
        'IN', 'BETWEEN', 'LIKE', 'IS', 'NULL', 'NOT'
    ]
    
    def __init__(self):
        self.max_query_length = 2000
    
    def validate(self, sql_query):
        if not sql_query or not isinstance(sql_query, str):
            return False, "empty or invalid query"
        
        sql_upper = sql_query.upper().strip()
        
        if len(sql_query) > self.max_query_length:
            return False, f"query too long (max {self.max_query_length} characters)"
        
        if not sql_upper.startswith('SELECT'):
            return False, "only SELECT queries allowed"
        
        for keyword in self.DANGEROUS_KEYWORDS:
            pattern = r'\b' + keyword + r'\b'
            if re.search(pattern, sql_upper):
                return False, f"dangerous operation detected: {keyword}"
        
        semicolon_count = sql_query.count(';')
        if semicolon_count > 1:
            return False, "multiple statements not allowed"
        
        if '--' in sql_query or '/*' in sql_query:
            return False, "comments not allowed"
        
        return True, "query validated successfully"
    
    def sanitize(self, sql_query):
        sql_query = sql_query.strip()
        
        if sql_query.endswith(';'):
            sql_query = sql_query[:-1].strip()
        
        sql_query = re.sub(r'\s+', ' ', sql_query)
        
        return sql_query