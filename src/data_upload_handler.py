import pandas as pd
import sqlite3
import hashlib
from pathlib import Path
import re

class DataUploadHandler:
    
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
    
    def clean_column_name(self, col_name):
        col_name = str(col_name).strip()
        col_name = re.sub(r'[^a-zA-Z0-9_]', '_', col_name)
        col_name = re.sub(r'_+', '_', col_name)
        col_name = col_name.strip('_')
        
        if col_name[0].isdigit():
            col_name = 'col_' + col_name
        
        return col_name.lower()
    
    def generate_table_name(self, file_name):
        base_name = Path(file_name).stem
        base_name = re.sub(r'[^a-zA-Z0-9_]', '_', base_name)
        base_name = re.sub(r'_+', '_', base_name)
        base_name = base_name.strip('_').lower()
        
        hash_suffix = hashlib.md5(file_name.encode()).hexdigest()[:6]
        table_name = f"uploaded_{base_name}_{hash_suffix}"
        
        return table_name
    
    def infer_sql_type(self, dtype):
        if pd.api.types.is_integer_dtype(dtype):
            return 'INTEGER'
        elif pd.api.types.is_float_dtype(dtype):
            return 'REAL'
        elif pd.api.types.is_bool_dtype(dtype):
            return 'INTEGER'
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            return 'DATE'
        else:
            return 'TEXT'
    
    def get_table_schema(self, table_name):
        cursor = self.conn.cursor()
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        schema = {}
        for col in columns:
            col_name = col[1]
            col_type = col[2]
            schema[col_name] = col_type
        
        return schema
    
    def upload_csv(self, uploaded_file):
        try:
            df = pd.read_csv(uploaded_file)
            
            if len(df) == 0:
                return None, "file is empty"
            
            if len(df) > 100000:
                return None, "file too large (max 100,000 rows)"
            
            df.columns = [self.clean_column_name(col) for col in df.columns]
            
            for col in df.columns:
                if df[col].dtype == 'object':
                    try:
                        df[col] = pd.to_datetime(df[col])
                    except:
                        pass
            
            table_name = self.generate_table_name(uploaded_file.name)
            
            df.to_sql(table_name, self.conn, if_exists='replace', index=False)
            
            schema = self.get_table_schema(table_name)
            
            cursor = self.conn.cursor()
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            row_count = cursor.fetchone()[0]
            
            return {
                'table_name': table_name,
                'schema': schema,
                'row_count': row_count,
                'column_count': len(schema),
                'columns': list(schema.keys())
            }, None
            
        except Exception as e:
            return None, f"error processing file: {str(e)}"
    
    def get_sample_data(self, table_name, limit=5):
        try:
            cursor = self.conn.cursor()
            cursor.execute(f"SELECT * FROM {table_name} LIMIT {limit}")
            rows = cursor.fetchall()
            
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = [col[1] for col in cursor.fetchall()]
            
            return pd.DataFrame(rows, columns=columns)
        except Exception as e:
            return None
    
    def list_uploaded_tables(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name LIKE 'uploaded_%'
            ORDER BY name
        """)
        tables = cursor.fetchall()
        return [table[0] for table in tables]
    
    def delete_table(self, table_name):
        try:
            cursor = self.conn.cursor()
            cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
            self.conn.commit()
            return True, None
        except Exception as e:
            return False, str(e)
    
    def get_table_info(self, table_name):
        schema = self.get_table_schema(table_name)
        
        cursor = self.conn.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        row_count = cursor.fetchone()[0]
        
        return {
            'table_name': table_name,
            'schema': schema,
            'row_count': row_count,
            'column_count': len(schema),
            'columns': list(schema.keys())
        }