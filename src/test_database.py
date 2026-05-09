import sqlite3
from pathlib import Path

def test_database():
    db_path = Path(__file__).parent.parent / 'data' / 'cloudcart.db'
    
    if not db_path.exists():
        print(f"database not found at {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("=" * 60)
    print("DATABASE VERIFICATION")
    print("=" * 60)
    
    print("\n1. table counts:")
    tables = ['customers', 'products', 'orders', 'order_items']
    for table in tables:
        cursor.execute(f'SELECT COUNT(*) FROM {table}')
        count = cursor.fetchone()[0]
        print(f"   {table}: {count:,} rows")
    
    print("\n2. sample customer data:")
    cursor.execute('SELECT * FROM customers LIMIT 3')
    for row in cursor.fetchall():
        print(f"   {row}")
    
    print("\n3. sample product data:")
    cursor.execute('SELECT product_name, category, price FROM products LIMIT 3')
    for row in cursor.fetchall():
        print(f"   {row}")
    
    print("\n4. sample order data:")
    cursor.execute('''
        SELECT o.order_id, c.customer_name, o.order_date, o.total_amount, o.status
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        LIMIT 3
    ''')
    for row in cursor.fetchall():
        print(f"   {row}")
    
    print("\n5. business queries test:")
    
    cursor.execute('''
        SELECT SUM(total_amount) as total_revenue
        FROM orders
        WHERE status = 'Completed'
    ''')
    revenue = cursor.fetchone()[0]
    print(f"   total completed revenue: ${revenue:,.2f}")
    
    cursor.execute('''
        SELECT category, COUNT(*) as product_count
        FROM products
        GROUP BY category
        ORDER BY product_count DESC
    ''')
    print(f"   products by category:")
    for row in cursor.fetchall():
        print(f"      {row[0]}: {row[1]} products")
    
    cursor.execute('''
        SELECT 
            strftime('%Y-%m', order_date) as month,
            COUNT(*) as order_count,
            SUM(total_amount) as revenue
        FROM orders
        WHERE status = 'Completed'
        GROUP BY month
        ORDER BY month DESC
        LIMIT 6
    ''')
    print(f"   monthly revenue (last 6 months):")
    for row in cursor.fetchall():
        print(f"      {row[0]}: {row[1]} orders, ${row[2]:,.2f}")
    
    cursor.execute('''
        SELECT 
            p.product_name,
            SUM(oi.quantity) as total_sold
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.status = 'Completed'
        GROUP BY p.product_id
        ORDER BY total_sold DESC
        LIMIT 5
    ''')
    print(f"   top 5 selling products:")
    for row in cursor.fetchall():
        print(f"      {row[0]}: {row[1]} units")
    
    cursor.execute('''
        SELECT status, COUNT(*) as count
        FROM customers
        GROUP BY status
    ''')
    print(f"   customer status:")
    for row in cursor.fetchall():
        print(f"      {row[0]}: {row[1]} customers")
    
    conn.close()
    
    print("\n" + "=" * 60)
    print("DATABASE VERIFICATION COMPLETE ✓")
    print("=" * 60)
    print("\nready for text-to-sql implementation")

if __name__ == '__main__':
    test_database()
